"""Write the static results page, results/index.html, from the results store.

python scripts/results_page.py [--split test]
"""

import argparse
import html
import re
import subprocess
import sys
from pathlib import Path

from ranking_eval import Store, git_commit
from render_docs import Renderer

REPO = Path(__file__).resolve().parents[1]
SYSTEMS_A = "0/random,1/bm25_default,1/bm25_tuned,2/bge_zero,3/bm25_minilm_tuned,3/bm25_minilm_d100,4b/dense_finetuned,4/fused,5/fused_teacher,6c/labels_only_torch,6c/labels_tinit_torch,6t/both_losses_torch,6t/fused_student_torch,6/fused_student,7/gated_student"
SYSTEMS_B = SYSTEMS_A.replace("0/random", "0/bm25_top50_shuffled")
STYLE = """
:root{color-scheme:light;--bg:#fff;--ink:#191919;--muted:#666;--line:#e6e6e6}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:26px;margin:0 0 4px}h2{font-size:19px;margin:40px 0 8px}
p{max-width:72ch}.muted{color:var(--muted)}
.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}
th,td{text-align:left;padding:6px 14px 6px 0;border-bottom:1px solid var(--line);white-space:nowrap}
th{color:var(--muted);font-weight:600}figure{margin:16px 0}figure svg{max-width:100%;height:auto}
"""


def as_html(markdown: str) -> str:
    """A Markdown table as an HTML table that scrolls inside its own box."""
    rows = [
        [html.escape(c.strip()) for c in line.strip().strip("|").split("|")]
        for line in markdown.splitlines()
        if not re.fullmatch(r"[|\s-]+", line)
    ]
    head = "".join(f'<th scope="col">{c}</th>' for c in rows[0])
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows[1:])
    return f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def figure(name: str, caption: str) -> str:
    path = REPO / "docs" / "figures" / name
    if not path.exists():
        return f"<p class=muted>{html.escape(caption)}: TBD</p>"
    svg = path.read_text()
    svg = svg[svg.index("<svg") :]
    # Ids are only unique within one file, and several figures share this page.
    prefix = path.stem + "-"
    svg = re.sub(r'\bid="', f'id="{prefix}', svg)
    svg = re.sub(r'(href="#|url\(#)', rf"\g<1>{prefix}", svg)
    return f"<figure>{svg}<figcaption class=muted>{html.escape(caption)}</figcaption></figure>"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", default="test")
    split = parser.parse_args().split
    show = Renderer(Store(REPO / "results" / "results.sqlite"))
    command = [sys.executable, "scripts/latency_table.py", "final"]
    loads = subprocess.run(command, cwd=REPO, check=True, capture_output=True, text=True).stdout
    parts = [
        "<h1>Product search ranking on Amazon ESCI, US English</h1>",
        f"<p class=muted>Every number is read from the results store at commit {git_commit()[:10]}. "
        f"Split: {split}. Intervals are 95% bootstrap intervals over queries.</p>",
        "<h2>Full corpus (Protocol B)</h2>",
        "<p>Search over the whole US catalogue. Products without a label count as 0, so labelling "
        "more products could move these values up or down. The condensed value leaves unlabelled products out.</p>",
        as_html(show.table(split, "B", "ndcg@10,ndcg@10_condensed,recall@100,irrelevant@5,unjudged@10", SYSTEMS_B)),
        "<h2>Judged pool (Protocol A)</h2>",
        "<p>Ranking only the products that were labelled for each query. Random order already scores "
        "high here. Not comparable with the table above. Rows named torch run the reranker in PyTorch and are comparable with each other, not with row 6.</p>",
        as_html(show.table(split, "A", "ndcg@10,ndcg_full,mrr@10,exact@1,irrelevant@5", SYSTEMS_A)),
        "<h2>Comparisons</h2>",
        "<p>Primary comparisons were fixed before any result existed. The others are exploratory.</p>",
        as_html(show.comparisons(split)),
        "<h2>Slices</h2>",
        "<p>p-values are adjusted for all slice tests of this split (Benjamini-Hochberg).</p>",
        as_html(show.comparisons(split, "slices")),
        "<h2>Latency and cost</h2>",
        "<p>Load test of the container image on 4 cores and 8 GB, with clients on another machine. "
        "The cost is projected from a public price, not billed.</p>",
        as_html(loads),
        "<h2>Is the gate worth it?</h2>",
        figure("gate_tradeoff.svg", "Dev split. Each point spends the same rerank CPU time."),
        "<h2>Rerank depth and missing labels</h2>",
        figure("depth.svg", "Dev split, teacher, three seeds, Protocol B. Bands are 95% intervals."),
        "<h2>Calibration</h2>",
        figure("reliability.svg", "Policy split, cross-fitted by query, judged pool."),
    ]  # fmt: skip
    page = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>ESCI search ranking: results</title><style>{STYLE}</style></head>"
        f"<body><main>{''.join(parts)}</main></body></html>\n"
    )
    (REPO / "results" / "index.html").write_text(page)
    print("results/index.html", len(page), "bytes")


if __name__ == "__main__":
    main()
