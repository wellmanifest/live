"""An opt-in observation policy, independent of Live's catalog checks.

With the approved Welllint runtime prepared, try both inputs from the project root.

    cd tests/fixtures/monitor-policy
    welllint check --mode standard --root . --facts facts/covered.json --json
    welllint check --mode standard --root . --facts facts/unmonitored.json --json

Expect exit 0 then 1. In a consumer, give --repo and the same private --events
file to successive checks. Use a separate stream per monitor. Link a reported
violation to the checked input and rule ID before requesting any repair.

Evaluate one plan at a time. Feed complete Boolean facts from a trusted reader.
If a survey fails, mark OBSERVATION_AVAILABLE false and keep earlier incidents
open until a complete survey verifies a repair. Outside the window, use a
separate backlog. A missing report or an absent signal cannot settle a ticket.

HAS_RESULT includes conflicting terminal events. HTTP_REPORTED_AS_VERIFIED
is the monitor's assertion of proof, distinct from a client's own HTTP field.
HTTP_CORROBORATED requires an independent receipt for the same occurrence.
The examples below translate the reviewed projections into policy inputs.
The test neither authenticates a reader nor connects to a service.

Every run checks the exact policy and all 512 expected decisions against the
reviewed Welllint 0.1.0 table digest. The GitHub job must also recompute them
with the real compiler. Set WELLLINT_RUNTIME to run that comparison locally.
"""

import os
from hashlib import sha256
from itertools import product
from pathlib import Path

from operations.check import decode, digest, read

ROOT = Path(__file__).resolve().parents[1]
SUITE = decode(read(ROOT.parent / "observation-coverage.v1.json"))
KEY = "LIVE_OBSERVATION"
TERMINAL = {"succeeded", "failed", "canceled"}


def project(example):
    row = example["expected"]
    window = SUITE["window"]
    age = window["until_us"] - example["plan"]["at_us"]
    proof = row["transport"] in {"matched", "gateway_only"}
    return {
        "OBSERVATION_AVAILABLE": True,
        "IN_WINDOW": row["coverage"] != "outside_window",
        "ROUTE_MONITORED": example["plan"]["uri"] in example["monitored"],
        "GRACE_ELAPSED": age >= window["grace_us"],
        "HAS_RESULT": row["outcome"] in TERMINAL | {"conflict"},
        "RESULT_DISPUTED": row["outcome"] == "conflict",
        "RECEIPT_DISPUTED": row["transport"] in {"ambiguous", "conflict"},
        "HTTP_REPORTED_AS_VERIFIED": row["http_status"] is not None,
        "HTTP_CORROBORATED": proof,
    }


def test_input_examples_change_only_the_observed_route():
    assert digest(SUITE) == "dc0052a2cec382cd69764bc21db8598f049e356330d58e33482a0c79afb2b30a"
    assert SUITE["origin"] == "synthetic" and len(SUITE["examples"]) == 34
    rows = {r["id"]: r for r in SUITE["examples"]}
    old = decode(read(ROOT / "facts" / "covered.json"))
    changed = decode(read(ROOT / "facts" / "unmonitored.json"))
    assert old == project(rows["original-route"])
    assert changed == project(rows["changed-route"])
    assert old["ROUTE_MONITORED"] is True
    assert changed == {**old, "ROUTE_MONITORED": False}
    assert all(type(v) is bool for r in (old, changed) for v in r.values())


# The field order fixes the meaning of each table index.
FIELDS = (
    "OBSERVATION_AVAILABLE",
    "IN_WINDOW",
    "ROUTE_MONITORED",
    "GRACE_ELAPSED",
    "HAS_RESULT",
    "RESULT_DISPUTED",
    "RECEIPT_DISPUTED",
    "HTTP_REPORTED_AS_VERIFIED",
    "HTTP_CORROBORATED",
)
POLICY_HASH = "22ed9d179267f826610bc4204ce77c35edb8c088bb7f81d01eef7c9ea4d4ad15"
TABLE_HASH = "d3b19c62775bb8dd4440070df0e7eaa0feaaebe1cf816b183425d372359e390a"


def faults(facts):
    """Independent expected findings for one complete observation."""
    assert set(facts) == set(FIELDS) and all(type(v) is bool for v in facts.values())
    if not facts["OBSERVATION_AVAILABLE"]:
        return {"LIVE-INPUT-001"}
    if not facts["IN_WINDOW"]:
        return set()
    violations = set()
    if not facts["ROUTE_MONITORED"]:
        violations.add("LIVE-ROUTE-001")
    if facts["GRACE_ELAPSED"] and not facts["HAS_RESULT"]:
        violations.add("LIVE-DEADLINE-001")
    if facts["RESULT_DISPUTED"]:
        violations.add("LIVE-RESULT-001")
    if facts["RECEIPT_DISPUTED"]:
        violations.add("LIVE-RECEIPT-001")
    disputed = facts["RECEIPT_DISPUTED"] or facts["RESULT_DISPUTED"]
    if facts["HTTP_REPORTED_AS_VERIFIED"] and (
        disputed or not facts["HAS_RESULT"] or not facts["HTTP_CORROBORATED"]
    ):
        violations.add("LIVE-HTTP-001")
    return violations


def compare_compiler(inputs, table):
    """Replay the pinned decisions and every omission using the project's CI toolchain."""
    from welllint.contracts import Runtime
    from welllint.project import check

    runtime = Runtime(Path(os.environ["WELLLINT_RUNTIME"]))

    def run(facts):
        result = check(ROOT, runtime, "standard", repository="wellmanifest/live", facts=facts)
        assert result["authority"] == "none"
        assert set(result["documents"]) == {KEY}
        profile = result["documents"][KEY]
        assert profile["owner"] == "wellmanifest/live" and profile["version"] == 1
        assert profile["assignments"] == 512 and len(profile["rules"]) == 6
        assert profile["satisfying"] == 136
        return result

    for facts, expected in zip(inputs, table, strict=True):
        result = run(facts)
        assert result["documents"][KEY]["evaluated"]
        assert result["valid"] is (not expected)
        assert result["errors"] == len(expected)
        assert [(f["code"], f["subject"]) for f in result["findings"]] == [
            ("STD-VIOLATION", subject) for subject in expected
        ], facts
    for name in FIELDS:
        result = run({k: True for k in FIELDS if k != name})
        assert not result["valid"] and not result["documents"][KEY]["evaluated"]
        assert [(f["code"], f["subject"]) for f in result["findings"]] == [("STD-EVIDENCE", name)]


def test_policy_and_all_assignments():
    assert sha256(read(ROOT / "monitor.policy")).hexdigest() == POLICY_HASH
    inputs = [dict(zip(FIELDS, bits, strict=True)) for bits in product((False, True), repeat=9)]
    table = [sorted(f"{KEY}/{rule}" for rule in faults(facts)) for facts in inputs]
    assert len(table) == 512 and table.count([]) == 136
    assert digest(table) == TABLE_HASH
    if os.environ.get("GITHUB_ACTIONS") == "true" or "WELLLINT_RUNTIME" in os.environ:
        compare_compiler(inputs, table)


def test_published_observations():
    for example in SUITE["examples"]:
        row = example["expected"]
        rejected = set()
        if row["coverage"] == "missing":
            rejected.add("LIVE-ROUTE-001")
        if row["outcome"] == "overdue":
            rejected.add("LIVE-DEADLINE-001")
        if row["outcome"] == "conflict":
            rejected.add("LIVE-RESULT-001")
        if row["transport"] in {"ambiguous", "conflict"}:
            rejected.add("LIVE-RECEIPT-001")
        assert faults(project(example)) == rejected, example["id"]


def test_an_http_claim_needs_specific_evidence():
    rows = {r["id"]: project(r) for r in SUITE["examples"]}
    for name in ("client-only", "wrong-request-hash", "receipt-too-late", "just-within-grace"):
        facts = rows[name]
        assert not faults(facts)
        assert faults({**facts, "HTTP_REPORTED_AS_VERIFIED": True}) == {"LIVE-HTTP-001"}
    for condition, rule in [
        ("RECEIPT_DISPUTED", "LIVE-RECEIPT-001"),
        ("RESULT_DISPUTED", "LIVE-RESULT-001"),
        ("HAS_RESULT", "LIVE-DEADLINE-001"),
    ]:
        changed = {**rows["original-route"], condition: condition != "HAS_RESULT"}
        assert faults(changed) == {rule, "LIVE-HTTP-001"}


def test_lost_input_never_proves_conformance():
    facts = decode(read(ROOT / "facts" / "unmonitored.json"))
    assert faults({**facts, "OBSERVATION_AVAILABLE": False}) == {"LIVE-INPUT-001"}
