"""Fine-tune the bi-encoder with in-batch and hard negatives (InfoNCE)."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from ranking_eval import Store, git_commit

from . import loop, nn
from .config import BiConfig, load, model_path
from .data import load_catalogue
from .mining import mine
from .paths import DATA, RESULTS, RUNS
from .provenance import info
from .text import product_texts


def epoch_pairs(pairs: pd.DataFrame, config: BiConfig, seed: int, epoch: int) -> pd.DataFrame:
    """(query, positive, weight), at most `positives_per_query` per query, freshly sampled."""
    rng = np.random.default_rng([seed, epoch])
    out = []
    for i, row in enumerate(pairs.itertuples(index=False)):
        choices = [(p, 1.0) for p in row.exact]
        if config.substitute == "weak_positive":
            choices += [(p, config.weak_weight) for p in row.substitute]
        take = rng.permutation(len(choices))[: config.positives_per_query]
        out += [(i, *choices[j]) for j in take]
    frame = pd.DataFrame(out, columns=["query", "product_id", "weight"])
    return frame.iloc[rng.permutation(len(frame))].reset_index(drop=True)


def contrastive_loss(
    q: torch.Tensor,
    d: torch.Tensor,
    positive: torch.Tensor,
    blocked: torch.Tensor,
    weight: torch.Tensor,
    temperature: float,
) -> torch.Tensor:
    """Cross-entropy of each query against every document in the batch.

    `positive[i]` is the column of query i's positive. `blocked[i, j]` marks other documents that
    are also relevant to query i, so they are not pushed away.
    """
    logits = (q @ d.T) / temperature
    logits = logits.masked_fill(blocked, float("-inf"))
    each = torch.nn.functional.cross_entropy(logits, positive, reduction="none")
    return (each * weight).sum() / weight.sum()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--smoke", action="store_true", help="200 queries, 20 steps, not stored")
    args = parser.parse_args()
    config = load(BiConfig, args.config)
    started = info()
    torch.manual_seed(args.seed)
    name = f"{config.name}_s{args.seed}" + ("_smoke" if args.smoke else "")

    pairs = pd.read_parquet(DATA / "training_pairs.parquet")
    pairs = pairs[pairs["exact"].map(len) > 0].reset_index(drop=True)
    if args.smoke:
        pairs = pairs.head(200)
    negatives = pd.DataFrame(columns=["query_id", "product_id", "origin"])
    if config.negatives != "in_batch":
        sources = [RUNS / "bm25_tuned" / "train.B.parquet"]
        if config.negatives == "self":
            sources.append(RUNS / f"{config.dense_run}_s{args.seed}" / "train.B.parquet")
        # A pool several times larger than one draw, so epochs see different negatives.
        negatives = mine(
            pairs,
            [pd.read_parquet(s) for s in sources],
            substitute_negative=config.substitute == "negative",
            per_query=config.hard_negatives * 5,
            unjudged_share=config.unjudged_share,
            ranks=config.unjudged_ranks,
            seed=args.seed,
        )
        origin = negatives["origin"].value_counts()
        print("mined", origin.to_dict(), flush=True)
    pools = {
        origin: {q: g.to_numpy() for q, g in part.groupby("query_id")["product_id"]}
        for origin, part in negatives.groupby("origin")
    }
    drawn = {"judged": 0, "unjudged": 0}
    cap = int(config.hard_negatives * config.unjudged_share)

    def draw(row: int, rng: np.random.Generator) -> list[str]:
        """Hard negatives for one query. Unjudged ones never exceed `cap`."""
        q, out = pairs["query_id"][row], []
        for origin, limit in (("unjudged", cap), ("judged", config.hard_negatives)):
            pool = pools.get(origin, {}).get(q, ())
            n = min(limit - len(out) if origin == "judged" else limit, len(pool))
            out += list(rng.choice(pool, n, replace=False)) if n else []
            drawn[origin] += n
        return out

    relevant = [
        {*r.exact, *(() if config.substitute == "negative" else r.substitute)}
        for r in pairs.itertuples(index=False)
    ]

    catalogue = load_catalogue()
    needed = {p for r in pairs.itertuples(index=False) for p in (*r.exact, *r.substitute)}
    needed |= set(negatives["product_id"])
    catalogue = catalogue[catalogue["product_id"].isin(needed)]
    texts = dict(zip(catalogue["product_id"], product_texts(catalogue, config.fields), strict=True))

    model, tok = nn.load_bi(model_path(config.base)), nn.tokenizer(model_path(config.base))
    epochs = [epoch_pairs(pairs, config, args.seed, e) for e in range(config.epochs)]
    per_epoch = min(len(e) for e in epochs) // config.batch_size
    steps = 20 if args.smoke else per_epoch * config.epochs
    if per_epoch == 0:
        raise SystemExit("not enough pairs for one batch")
    queries = list(pairs["query"])

    def loss_at(step: int) -> torch.Tensor:
        epoch, i = divmod(step, per_epoch)
        epoch %= config.epochs
        rng = np.random.default_rng([args.seed, 1, step])
        batch = epochs[epoch].iloc[i * config.batch_size : (i + 1) * config.batch_size]
        rows, products = batch["query"].to_numpy(), list(batch["product_id"])
        for r in rows:
            products += draw(r, rng)
        products = list(dict.fromkeys(products))
        column = {p: j for j, p in enumerate(products)}
        positive = torch.tensor([column[p] for p in batch["product_id"]], device=nn.DEVICE)
        blocked = torch.zeros(len(rows), len(products), dtype=torch.bool)
        for a, r in enumerate(rows):
            also = [column[p] for p in relevant[r] if p in column]
            blocked[a, also] = True
        blocked = blocked.to(nn.DEVICE)
        blocked[torch.arange(len(rows), device=nn.DEVICE), positive] = False
        q = tok(
            [nn.QUERY_PREFIX + queries[r] for r in rows],
            truncation=True,
            max_length=64,
            padding=True,
            return_tensors="pt",
            return_token_type_ids=False,
        )
        d = tok(
            [texts[p] for p in products],
            truncation=True,
            max_length=config.max_length,
            padding=True,
            return_tensors="pt",
            return_token_type_ids=False,
        )
        weight = torch.tensor(batch["weight"].to_numpy(), device=nn.DEVICE, dtype=torch.float32)
        q_emb, d_emb = nn.embed(model, q.to(nn.DEVICE)), nn.embed(model, d.to(nn.DEVICE))
        return contrastive_loss(
            q_emb.float(), d_emb.float(), positive, blocked, weight, config.temperature
        )

    out = RUNS / name
    loop.fit(
        model,
        loss_at,
        steps=steps,
        lr=config.lr,
        seed=args.seed,
        out=out,
        key=config.model_dump_json(),
    )
    loop.save(
        model, tok, out, {**config.model_dump(), "seed": args.seed, "steps": steps, **started}
    )
    (out / "config.yaml").write_text(yaml.safe_dump(config.model_dump()))
    if not args.smoke:
        store, commit = Store(RESULTS), git_commit()
        topic = f"training/{name}"
        store.add_fact(
            topic, "pairs per epoch", len(epochs[0]), "count", "sampled positives", commit
        )
        store.add_fact(topic, "steps", steps, "count", f"batch {config.batch_size}", commit)
        if sum(drawn.values()):
            # The cap is per query slot; queries without labelled negatives push the share up.
            share = drawn["unjudged"] / sum(drawn.values())
            store.add_fact(
                topic,
                "unjudged share of drawn negatives",
                share,
                "ratio",
                "realised in training",
                commit,
            )
        n_pos = sum(len(e) for e in pairs["exact"])
        for kind, count in negatives["origin"].value_counts().items():
            store.add_fact(
                topic, f"mined {kind}", count, "count", str(sorted(config.unjudged_ranks)), commit
            )
        store.add_fact(
            topic,
            "hard negatives per exact positive",
            len(negatives) / n_pos,
            "ratio",
            "mined pool / Exact pairs",
            commit,
        )


if __name__ == "__main__":
    main()
