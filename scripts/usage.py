"""Store resource use as facts, so that documents quote it from the results store.

GPU-hours count every esci-gpu job as one whole GPU for its wall time, also when it ran on a
slice of a GPU, so the number is an upper bound. AWS was never used (no credentials, D02).
"""

import subprocess

from ranking_eval import Store, git_commit

out = subprocess.run(
    ["sacct", "-u", subprocess.getoutput("whoami"), "-S", "2026-12-20", "--name=esci-gpu",
     "-X", "-n", "-P", "-o", "ElapsedRaw"],
    capture_output=True, text=True, check=True,
).stdout.split()  # fmt: skip
hours = sum(int(s) for s in out) / 3600
scratch = int(subprocess.getoutput("du -sb $ESCI_WORK").split()[0]) / 1e9
facts = {
    "gpu_hours": (hours, "hours", f"{len(out)} GPU jobs, whole GPU x wall time, cap 40"),
    "scratch_gb": (scratch, "GB", "data, models, indices and runs on scratch"),
    "aws_usd": (0.0, "USD", "no AWS credentials on this machine; nothing was created; cap 50"),
}
Store("results/results.sqlite").add_facts("usage", facts, git_commit(), replace_topic=True)
print({k: round(v[0], 2) for k, v in facts.items()})
