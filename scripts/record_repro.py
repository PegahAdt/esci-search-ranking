"""Store the result of the last clean-container reproduction (slurm/reproduce.sh) as facts."""

import re
import sys

from ranking_eval import Store, git_commit

log, job = sys.argv[1], sys.argv[2]
text = open(log).read()
seconds = float(re.search(r"wall clock, clone to result: (\d+)s", text)[1])
match = re.search(r"reproduced (\S+) .*committed (\S+) ", text)
context = f"SLURM job {job}, fresh clone, clean container, system 1 dev Protocol B nDCG@10"
facts = {
    "seconds": (seconds, "s", context),
    "reproduced": (float(match[1]), "ndcg", context),
    "committed": (float(match[2]), "ndcg", context),
}
Store("results/results.sqlite").add_facts("repro", facts, git_commit(), replace_topic=True)
print(facts)
