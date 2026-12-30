# Verification: ticket-009

- `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s operations -p test_dockuri_manifest.py -v`: `Ran 2 tests in 0.158s OK` (zero skips, recursive `_assert_closed_schema` over all 4 operations, multi-type `live_decode` checks).
- CoTutorial `29eb3cb` `_classify_output_schema` over `operations/dockuri.json`: `TOTAL: 4 NON_CLOSED: []`.
- `PYTHONDONTWRITEBYTECODE=1 ruff check operations/test_dockuri_manifest.py`: `All checks passed!`.
- `PYTHONDONTWRITEBYTECODE=1 ./project/governance-check.sh`: `GOV-PASS: passed (0 errors, 0 warnings)`.
- Secret/host-path leak scan: `LEAK_HITS: []`; zero edits to `operations/check.py`; `grants_execution_authority: false`.
