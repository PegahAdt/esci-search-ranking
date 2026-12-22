import runpy
from pathlib import Path

import pytest

facts_of = runpy.run_path(str(Path(__file__).parents[1] / "scripts" / "record_load.py"))["facts_of"]


@pytest.mark.parametrize(("p95", "failed", "ok"), [(200, 0, 1), (200, 1, 0), (501, 0, 0)])
def test_budget_needs_low_latency_and_no_lost_requests(p95, failed, ok):
    row = {"MODE": "closed", "VUS": 5, "latency": {"p95": p95}, "failed": failed, "dropped": 0}
    row |= {"qps": 5.0, "cpu_s_per_query": 0.2, "rss_bytes": 1000, "rerank_rate": 1.0}
    assert facts_of({"rows": [row]}, {"usd_per_hour": 1.0})["meets_budget"][0] == ok
