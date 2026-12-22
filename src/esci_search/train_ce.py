"""Train a cross-encoder: the teacher on labels, or a shorter student on labels and teacher scores."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn.functional as F
from ranking_eval import OFFICIAL_GAINS, per_query_metrics

from . import loop, nn
from .config import CrossConfig, load, model_path
from .data import load_catalogue, load_split
from .paths import RUNS
from .provenance import info, text_settings
from .text import product_texts


def keep_layers(model, layers: list[int]) -> None:
    """Drop transformer layers in place, keeping the embeddings, the chosen layers and the head."""
    encoder = getattr(model, model.base_model_prefix).encoder
    encoder.layer = torch.nn.ModuleList(encoder.layer[i] for i in layers)
    model.config.num_hidden_layers = len(layers)


def unlabelled(top: pd.DataFrame, train: pd.DataFrame, depth: int, per_query: int) -> pd.DataFrame:
    """Up to `per_query` products from the first `depth` ranks that nobody judged for the query."""
    text_of = train.drop_duplicates("query_id").set_index("query_id")["query"]
    top = top[top["query_id"].isin(text_of.index)]
    top = top.sort_values(["query_id", "score", "product_id"], ascending=[True, False, True])
    top = top.groupby("query_id", sort=False).head(depth)[["query_id", "product_id"]]
    judged = train[["query_id", "product_id"]].assign(judged=True)
    top = top.merge(judged, how="left", on=["query_id", "product_id"])
    top = top[top["judged"].isna()].drop(columns="judged").sample(frac=1, random_state=0)
    top = top.groupby("query_id").head(per_query)
    return top.assign(query=text_of.loc[top["query_id"]].to_numpy(), target=np.float32(np.nan))


def ranking_loss(student: torch.Tensor, teacher: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
    """KL divergence between the two softmax distributions over one query's products (ListNet style)."""
    s = F.log_softmax(student.masked_fill(~mask, -1e4), dim=1)
    t = F.log_softmax(teacher.masked_fill(~mask, -1e4), dim=1)
    return ((t.exp() * (t - s)) * mask).sum(dim=1).mean()


def combined_loss(student, target, teacher, mask, losses: list[str]) -> torch.Tensor:
    """Sum of the chosen losses, each averaged over real (unpadded) products."""
    total = student.new_zeros(())
    if "labels" in losses:
        labelled = mask & ~torch.isnan(target)
        total = total + F.binary_cross_entropy_with_logits(student[labelled], target[labelled])
    if "logits" in losses:
        total = total + F.mse_loss(student[mask], teacher[mask])
    if "ranking" in losses:
        total = total + ranking_loss(student, teacher, mask)
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--smoke", action="store_true", help="200 queries, 20 steps")
    args = parser.parse_args()
    config = load(CrossConfig, args.config)
    started = info()
    if set(config.losses) - {"labels"} and not config.teacher:
        raise SystemExit("distillation losses need a teacher")
    torch.manual_seed(args.seed)
    out = RUNS / (f"{config.name}_s{args.seed}" + ("_smoke" if args.smoke else ""))

    def with_text(split: str) -> pd.DataFrame:
        queries, qrels = load_split(split)
        frame = qrels.merge(queries[["query_id", "query"]], on="query_id")
        return frame.merge(texts, on="product_id")

    catalogue = load_catalogue()
    texts = pd.DataFrame(
        {"product_id": catalogue["product_id"], "text": product_texts(catalogue, config.fields)}
    )
    train = with_text("train")
    if args.smoke:
        train = train[train["query_id"].isin(train["query_id"].unique()[:200])]
    train = train.sort_values(["query_id", "product_id"]).reset_index(drop=True)
    train["target"] = train["label"].map(OFFICIAL_GAINS).astype(np.float32)
    if config.candidates:
        if set(config.losses) == {"labels"}:
            raise SystemExit("unlabelled candidates need a distillation loss")
        top = pd.read_parquet(RUNS / config.candidates / "train.B.parquet")
        extra = unlabelled(top, train, config.candidate_depth, config.candidates_per_query)
        extra = extra.merge(texts, on="product_id")
        train = pd.concat([train, extra], ignore_index=True)
        train = train.sort_values(["query_id", "product_id"]).reset_index(drop=True)
        print("unlabelled candidates", len(extra), flush=True)
    train["teacher"] = np.float32(0)
    base = config.base
    if config.teacher:
        path = model_path(f"{config.teacher}_s{args.seed}")
        teacher = nn.load_cross(path)
        # The teacher reads the product text it was trained on, which may be longer than ours.
        fields, length = text_settings(path, config.fields, config.max_length)
        long = pd.Series(product_texts(catalogue, fields), index=catalogue["product_id"])
        pairs = list(train["query"]), long.loc[train["product_id"]].tolist()
        train["teacher"] = nn.score_pairs(teacher, nn.tokenizer(path), *pairs, length)
        del teacher
    if base.endswith("_seed"):  # start from the teacher of the same seed
        base = base.removesuffix("_seed") + f"_s{args.seed}"
    model, tok = nn.load_cross(model_path(base)), nn.tokenizer(model_path(base))
    if config.layers is not None:
        keep_layers(model, config.layers)
    print("parameters", sum(p.numel() for p in model.parameters()), flush=True)

    # Lists of at most `products_per_query` rows; longer pools are cut into several lists.
    lists = []
    rng = np.random.default_rng(args.seed)
    for rows in train.groupby("query_id").indices.values():
        rows = rng.permutation(rows)
        lists += [
            rows[i : i + config.products_per_query]
            for i in range(0, len(rows), config.products_per_query)
        ]
    lists = [x for x in lists if len(x) > 1]
    per_epoch = max(1, len(lists) // config.queries_per_batch)
    orders = [
        np.random.default_rng([args.seed, e]).permutation(len(lists)) for e in range(config.epochs)
    ]
    query, text = train["query"].to_numpy(), train["text"].to_numpy()
    target, taught = train["target"].to_numpy(), train["teacher"].to_numpy()

    def loss_at(step: int) -> torch.Tensor:
        epoch, i = divmod(step, per_epoch)
        chosen = [
            lists[j]
            for j in orders[epoch % config.epochs][
                i * config.queries_per_batch : (i + 1) * config.queries_per_batch
            ]
        ]
        flat = np.concatenate(chosen)
        mask = torch.zeros(len(chosen), config.products_per_query, dtype=torch.bool)
        for a, rows in enumerate(chosen):
            mask[a, : len(rows)] = True
        mask = mask.to(nn.DEVICE)
        batch = tok(
            list(query[flat]),
            list(text[flat]),
            truncation="only_second",
            max_length=config.max_length,
            padding=True,
            return_tensors="pt",
        )
        logits = model(**batch.to(nn.DEVICE)).logits.squeeze(-1).float()

        def grid(values: torch.Tensor) -> torch.Tensor:
            return torch.zeros(mask.shape, device=nn.DEVICE).masked_scatter(mask, values)

        y = torch.from_numpy(target[flat]).to(nn.DEVICE)
        t = torch.from_numpy(taught[flat]).to(nn.DEVICE)
        return combined_loss(grid(logits), grid(y), grid(t), mask, config.losses)

    steps = 20 if args.smoke else per_epoch * config.epochs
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
    dev = with_text("dev")
    dev["score"] = nn.score_pairs(
        model, tok, list(dev["query"]), list(dev["text"]), config.max_length
    )
    result = per_query_metrics(dev, dev, list(dev["query_id"].unique()), "A")
    print("dev protocol A:", {k: round(float(np.nanmean(v)), 4) for k, v in result.items()})


if __name__ == "__main__":
    main()
