"""Offline test vectors for advisory monitors, one independent plan per example.

Each example contains a synthetic projection. Read plans and terminal results
from the advisory producer and gateway observations from an independent source.
Compare the four facts reported by the consumer with expected. Live CI verifies
the fixture offline. Running a specific consumer is a separate check.

Preserve a unique ASCII occurrence suffix in plan-<occurrence> and
result-<occurrence>. The outcome must reference the original plan and route.
Compare the SHA-256 of the suffix bytes to the gateway's request digest.
This checks linkage. Verify source authenticity separately.

Use event time in microseconds. The window includes its start and excludes its
end. A result at the plan timestamp is allowed. At the grace boundary a missing
result becomes overdue. Keep a separate backlog for earlier plans. Gateway
evidence may arrive after the client exits, but cannot settle the plan itself.
"""

from hashlib import sha256
from pathlib import Path

import pytest

from operations.check import decode, digest, read

CORPUS = Path(__file__).parent / "fixtures" / "observation-coverage.v1.json"
PIN = "dc0052a2cec382cd69764bc21db8598f049e356330d58e33482a0c79afb2b30a"
TERMINAL = {"succeeded", "failed", "canceled"}


def unique(rows):
    """Collapse exact copies. Keep conflicting copies for review."""
    return list({digest(row): row for row in rows}.values())


def transport(result, receipts, occurrence):
    key = sha256(occurrence.encode("ascii")).hexdigest()
    claimed = result["receipt_id"]
    matching = []
    for row in unique(receipts):
        if row["client_request_id_sha256"] == key:
            matching.append(row)
        elif claimed is not None and row["receipt_id"] == claimed:
            return "conflict", None
    if not matching:
        return "unverified", None
    if len(matching) > 1:
        return "ambiguous", None
    receipt = matching[0]
    status = receipt["http_status"]
    if claimed is None and result["http_status"] is None:
        return "gateway_only", status
    if claimed != receipt["receipt_id"] or result["http_status"] != status:
        return "conflict", None
    return "matched", status


def expected_facts(window, monitored, plan, results, gateway):
    """Compute coverage, outcome and transport evidence independently."""
    start, end = window["since_us"], window["until_us"]
    time = plan["at_us"]
    if not start <= time < end:
        return "outside_window", None, None, None
    coverage = "covered" if plan["uri"] in monitored else "missing"
    occurrence = plan["event_id"].removeprefix("plan-")
    outcomes = unique(
        row
        for row in results
        if time <= row["at_us"] < end
        and row["uri"] == plan["uri"]
        and row["causation_id"] == plan["event_id"]
        and row["event_id"] == "result-" + occurrence
        and row["status"] in TERMINAL
    )
    if not outcomes:
        outcome = "pending" if end - time < window["grace_us"] else "overdue"
        return coverage, outcome, None, None
    if len(outcomes) > 1:
        return coverage, "conflict", None, None
    receipts = (row for row in gateway if time <= row["at_us"] < end)
    result = outcomes[0]
    return coverage, result["status"], *transport(result, receipts, occurrence)


SUITE = decode(read(CORPUS))


@pytest.fixture(scope="module")
def corpus():
    suite = SUITE
    assert digest(suite) == PIN
    assert suite["schema"] == "wellmanifest.live/advisory-route-tests/v1"
    assert suite["origin"] == "synthetic"
    rows = suite["examples"]
    assert len(rows) == len({row["id"] for row in rows}) == 34
    assert len({row["plan"]["event_id"] for row in rows}) == len(rows)
    return suite


def test_model_change_is_observable_even_with_a_result(corpus):
    rows = {row["id"]: row for row in corpus["examples"]}
    old, new = rows["original-route"], rows["changed-route"]
    assert old["monitored"] == new["monitored"] == [old["plan"]["uri"]]
    assert new["plan"]["uri"] != old["plan"]["uri"]
    assert old["expected"]["coverage"] == "covered"
    assert new["expected"] == {**old["expected"], "coverage": "missing"}
    assert new["expected"]["outcome"] == "succeeded"


def test_matrix_covers_independent_evidence(corpus):
    expected = [row["expected"] for row in corpus["examples"]]
    assert {row["outcome"] for row in expected} == TERMINAL | {
        None,
        "pending",
        "overdue",
        "conflict",
    }
    assert {row["transport"] for row in expected} == {
        None,
        "matched",
        "gateway_only",
        "unverified",
        "ambiguous",
        "conflict",
    }
    assert {row["http_status"] for row in expected if row["outcome"] == "failed"} == {
        None,
        200,
        503,
    }


@pytest.mark.parametrize("row", SUITE["examples"], ids=lambda row: row["id"])
def test_expected_facts(corpus, row):
    inputs = {field: row[field] for field in ("monitored", "plan", "results", "gateway")}
    facts = expected_facts(corpus["window"], **inputs)
    fields = ("coverage", "outcome", "transport", "http_status")
    assert dict(zip(fields, facts, strict=True)) == row["expected"]
