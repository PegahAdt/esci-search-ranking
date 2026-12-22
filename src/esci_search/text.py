"""Text handling shared by training, indexing and serving, so they cannot drift apart."""

import re

import pandas as pd

FIELDS = {
    "title": ["title"],
    "title_brand": ["title", "brand"],
    "title_brand_bullets": ["title", "brand", "bullet_point"],
    "all": ["title", "brand", "bullet_point", "description", "color"],
}
_SPACE = re.compile(r"\s+")
_TAG = re.compile(r"<[^>]{1,200}>")
_TOKEN = re.compile(r"[a-z0-9]+")


def clean(text: str) -> str:
    return _SPACE.sub(" ", _TAG.sub(" ", text)).strip()


def normalise_query(query: str) -> str:
    """The authoritative rule for the leakage test.

    sql/02_constraints.sql does the same for ASCII; its C locale leaves other letters alone.
    """
    return _SPACE.sub(" ", query).strip().lower()


def tokens(text: str) -> list[str]:
    return _TOKEN.findall(text.lower())


def product_texts(catalogue: pd.DataFrame, fields: str) -> list[str]:
    columns = [catalogue[c].fillna("").tolist() for c in FIELDS[fields]]
    return [clean(" ".join(p for p in parts if p)) for parts in zip(*columns, strict=True)]
