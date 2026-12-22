"""Print stored facts of the topics given (prefix match) as a Markdown table."""

import sys

from ranking_eval import Store
from ranking_eval.report import table

store, rows = Store("results/results.sqlite"), []
for prefix in sys.argv[1:]:
    query = "SELECT topic, name, value, unit, context FROM facts WHERE topic LIKE ? ORDER BY topic, name"
    for topic, name, value, unit, context in store.db.execute(query, (prefix + "%",)):
        rows.append([topic, name, f"{value:.4g}", unit, context])
print(table(["Topic", "Name", "Value", "Unit", "Context"], rows))
