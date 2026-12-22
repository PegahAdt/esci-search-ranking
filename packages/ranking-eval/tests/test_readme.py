import re
import shlex
from pathlib import Path

from ranking_eval.cli import build_parser

README = (Path(__file__).parents[1] / "README.md").read_text()


def test_quickstart_runs(capsys):
    code = re.search(r"```python\n(.*?)```", README, re.S)[1]
    exec(code, {})
    out = capsys.readouterr().out
    assert out.startswith("+") and "not worse by more than 0.005: " in out


def test_documented_commands_parse():
    lines = [line for line in README.splitlines() if line.startswith("ranking-eval ")]
    assert len(lines) == 5
    for line in lines:
        build_parser().parse_args(shlex.split(line)[1:])
