"""Hard negatives for the bi-encoder.

Labelled Complement and Irrelevant products are safe negatives. An unjudged product that ranks
high may simply be a relevant item nobody labelled, so those are taken only from lower ranks and
their share of each query's slots is capped. A third of the training queries have no labelled
negative at all; they then get only the capped number of unjudged ones, not a full set.
"""

import numpy as np
import pandas as pd


def mine(
    pairs: pd.DataFrame,
    runs: list[pd.DataFrame],
    *,
    substitute_negative: bool,
    per_query: int,
    unjudged_share: float,
    ranks: tuple[int, int],
    seed: int,
) -> pd.DataFrame:
    """Up to `per_query` negatives for each training query, with their origin.

    `runs` are ranking files on train queries (query_id, product_id, score), best first.
    """
    rng = np.random.default_rng(seed)
    lower: dict[str, set[str]] = {q: set() for q in pairs["query_id"]}
    high: dict[str, set[str]] = {q: set() for q in pairs["query_id"]}
    for run in runs:
        rank = run.groupby("query_id", sort=False).cumcount() + 1
        for kept, target in (
            (run[(rank > ranks[0]) & (rank <= ranks[1])], lower),
            (run[rank <= ranks[0]], high),
        ):
            for q, group in kept.groupby("query_id", sort=False)["product_id"]:
                if q in target:
                    target[str(q)].update(group)
    out = []
    for row in pairs.itertuples(index=False):
        judged = {*row.exact, *row.substitute, *row.negative}
        safe = list(row.negative) + (list(row.substitute) if substitute_negative else [])
        # Near the top of either list means possibly relevant, whatever the other list says.
        unjudged = sorted(lower[row.query_id] - high[row.query_id] - judged)
        n_unjudged = min(len(unjudged), int(per_query * unjudged_share))
        n_safe = min(len(safe), per_query - n_unjudged)
        for product in rng.choice(safe, n_safe, replace=False) if n_safe else []:
            out.append((row.query_id, str(product), "judged"))
        for product in rng.choice(unjudged, n_unjudged, replace=False) if n_unjudged else []:
            out.append((row.query_id, str(product), "unjudged"))
    return pd.DataFrame(out, columns=["query_id", "product_id", "origin"])
