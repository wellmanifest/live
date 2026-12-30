# SPDX-License-Identifier: Apache-2.0
"""Conformance and live read-only invocation tests for operations/dockuri.json."""

from __future__ import annotations

import importlib
import inspect
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OPS_DIR = ROOT / "operations"
MANIFEST_PATH = OPS_DIR / "dockuri.json"
SECRET_PATTERN = re.compile(
    r"(?:"
    + "gh"
    + r"p_|"
    + "github_"
    + r"pat_|"
    + "sk"
    + r"-[A-Za-z0-9_-]{12,}|"
    + "AK"
    + r"IA[0-9A-Z]{16}|"
    + "PRIV"
    + r"ATE KEY|"
    + r"bearer\s+[A-Za-z0-9._-]{16,})",
    re.IGNORECASE,
)


def _load_strict(path: Path) -> dict:
    def unique_object(pairs: list[tuple[str, object]]) -> dict:
        result: dict = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


class LiveDockuriManifestTests(unittest.TestCase):
    def test_manifest_is_closed_read_only_and_secret_free(self) -> None:
        raw_text = MANIFEST_PATH.read_text(encoding="utf-8")
        self.assertIsNone(SECRET_PATTERN.search(raw_text))

        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "wellmanifest-live")
        self.assertEqual(manifest["repository"], "https://github.com/wellmanifest/live")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertEqual(len(ops), 4)
        self.assertEqual(len({op["id"] for op in ops}), 4)
        self.assertEqual(len({op["uri"] for op in ops}), 4)

        for op in ops:
            self.assertTrue(op["uri"].startswith("proc://wellmanifest-live/"))
            self.assertTrue(op["uri"].endswith("/v1"))
            self.assertTrue(op["effects"])
            self.assertTrue(set(op["effects"]).issubset({"pure", "read"}))
            self.assertEqual(op["inputSchema"]["type"], "object")
            self.assertIs(op["inputSchema"]["additionalProperties"], False)
            self._assert_closed_schema(op["outputSchema"], f"{op['id']}.outputSchema")

    def _assert_closed_schema(self, schema: object, path: str) -> None:
        self.assertIsInstance(schema, dict, path)
        assert isinstance(schema, dict)
        self.assertTrue(schema, path)
        if "const" in schema:
            return
        if "enum" in schema:
            self.assertIsInstance(schema["enum"], list, path)
            self.assertTrue(schema["enum"], path)
            return
        for kw in ("anyOf", "oneOf"):
            if kw in schema:
                self.assertIsInstance(schema[kw], list, path)
                self.assertTrue(schema[kw], path)
                for idx, branch in enumerate(schema[kw]):
                    self._assert_closed_schema(branch, f"{path}.{kw}[{idx}]")
                return
        schema_type = schema.get("type")
        if isinstance(schema_type, list):
            self.assertTrue(schema_type, path)
            self.assertTrue(all(isinstance(item, str) and item for item in schema_type), path)
            return
        self.assertIsInstance(schema_type, str, path)
        if schema_type == "object":
            additional = schema.get("additionalProperties")
            self.assertNotIsInstance(additional, type(None), path)
            self.assertIsNot(additional, True, path)
            if "properties" in schema:
                self.assertIs(additional, False, path)
                for key, value in schema["properties"].items():
                    self._assert_closed_schema(value, f"{path}.properties.{key}")
            else:
                self._assert_closed_schema(additional, f"{path}.additionalProperties")
        elif schema_type == "array":
            if "prefixItems" in schema:
                self.assertIsInstance(schema["prefixItems"], list, path)
                for idx, item in enumerate(schema["prefixItems"]):
                    self._assert_closed_schema(item, f"{path}.prefixItems[{idx}]")
            self.assertIn("items", schema, path)
            self._assert_closed_schema(schema["items"], f"{path}.items")
        else:
            self.assertIn(schema_type, {"string", "integer", "number", "boolean", "null"}, path)

    def test_all_four_runtime_refs_resolve_match_signatures_and_invoke(self) -> None:
        if str(OPS_DIR) not in sys.path:
            sys.path.insert(0, str(OPS_DIR))
        manifest = _load_strict(MANIFEST_PATH)
        resolved: dict[str, object] = {}
        for op in manifest["operations"]:
            rel_path, symbol = op["runtimeRef"].split(":", 1)
            self.assertTrue(rel_path.startswith("operations/"), rel_path)
            mod_name = rel_path.removeprefix("operations/").removesuffix(".py")
            module = importlib.import_module(mod_name)
            target = getattr(module, symbol, None)
            self.assertTrue(callable(target), f"{op['runtimeRef']} is not callable")
            params = set(inspect.signature(target).parameters)
            self.assertTrue(set(op["inputSchema"]["required"]).issubset(params))
            self.assertTrue(set(op["inputSchema"]["properties"]).issubset(params))
            resolved[op["id"]] = target

        self.assertEqual(resolved["live_canonical"]({"b": 2, "a": 1}), b'{"a":1,"b":2}')
        self.assertEqual(len(resolved["live_digest"]({"a": 1})), 64)
        self.assertEqual(resolved["live_decode"](b'{"ok":true}'), {"ok": True})
        self.assertEqual(resolved["live_decode"](b'[1,true,null,"x"]'), [1, True, None, "x"])
        self.assertEqual(resolved["live_decode"](b"42"), 42)
        self.assertIs(resolved["live_decode"](b"false"), False)
        self.assertEqual(resolved["live_decode"](b'"hi"'), "hi")
        self.assertIsNone(resolved["live_decode"](b"null"))
        self.assertIsInstance(resolved["live_case_id"]("sig-01", 1), str)


if __name__ == "__main__":
    unittest.main()
