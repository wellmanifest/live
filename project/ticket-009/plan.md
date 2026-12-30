# Plan: ticket-009

Replace `"outputSchema": {}` on `live_decode` in `operations/dockuri.json` with a closed float-free JSON-value `anyOf` schema, and extend `operations/test_dockuri_manifest.py` with recursive `_assert_closed_schema` validation and multi-type `live_decode` checks. Zero edits to `operations/check.py`.
