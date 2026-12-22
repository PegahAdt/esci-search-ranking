# Phase 1 evidence

Commit 12d489c, 2026-12-21.

## `sed -n '/check_name/,/normalised text/p' $ESCI_WORK/runs/esci-data-12167099.out`

```
                               check_name     got    ok
0                 test judgments = 181701  181701  True
1                     test queries = 8956    8956  True
2                train judgments = 419653  419653  True
3                   train queries = 20888   20888  True
4  dropped queries not duplicated in test       0  True
5               every query has one split       0  True
6      official test queries outside test       0  True
7    normalised text shared across splits       0  True
```

## `pytest packages tests/test_core.py`

```
...............................                                          [100%]
31 passed in 26.36s
```

## `mypy packages/ranking-eval/src --config-file packages/ranking-eval/pyproject.toml`

```
Success: no issues found in 9 source files
```
