"""Source-only conformance vectors for URI Bus consumers.

Feed each example's record in order to a fresh detector and compare its single
signal with expect. JSON null means no ticket. The Live test checks the corpus.
A passing consumer replay requires a separate run against that consumer.

The two declaration groups come from emit_tutorial_uribus_jsonl in
cotutorial/cotutorial@159d57b6a532ca9a5ab5c4bdbca6afa607096bfe. Both use a
synthetic one-step tutorial. URI Bus identities follow the record builder at
uritime/uribus@2ca4de13c3a6f82bcda0316a7935f45397aeaab5. That identity omits
metadata. The full-corpus pin below also covers metadata and expected labels.
"""

from collections import Counter
from pathlib import Path

import pytest

from operations.check import Catalog, decode, digest, read

CORPUS = Path(__file__).parent / "fixtures" / "uribus-sensors.v1.json"
PIN = "76ddc0287860f1a4852eaeca9014a5fcbae1be794ae3b4e0d366a8fe0e3767ec"


@pytest.fixture(scope="module")
def examples():
    payload = decode(read(CORPUS))
    assert digest(payload) == PIN
    assert payload["schema"] == "wellmanifest.live/uribus-sensor-tests/v1"
    assert payload["origin"] == "synthetic"
    rows = payload["examples"]
    assert len(rows) == len({row["id"] for row in rows}) == 18
    return {row["id"]: row for row in rows}


def test_complete_records_have_distinct_uribus_identities(examples):
    seen = set()
    for example in examples.values():
        record = example["record"]
        assert record["schema"] == "uritime.urtlog.record/v2"
        identity = {
            "kind": record["kind"],
            "uri": record["uri"]["raw"],
            "at_us": record["urt"]["at_us"],
            "run": record["run_id"],
            "cause": record["causation_id"],
            "status": record["status"],
        }
        event_id = "evt-" + digest(identity)[:16]
        assert record["event_id"] == event_id and event_id not in seen
        assert record["dsl"].endswith(f"STATUS({record['status']})")
        seen.add(event_id)


def test_separate_lifecycle_review_and_alarm_outcomes(examples):
    totals = Counter(row["expect"] for row in examples.values())
    assert totals == {None: 7, "event_invalid": 7, "operation_failed": 4}
    rules = Catalog().rules
    assert rules["event_invalid"]["check"] == "inspect_source"
    assert rules["operation_failed"]["category"] == "runtime"
    assert examples["observed-ready"]["record"]["status"] == "ok"
    assert examples["observed-ready"]["expect"] is None


@pytest.mark.parametrize(
    ("mode", "kind", "status"), [("plan", "intent", "planned"), ("template", "template", "defined")]
)
def test_declaration_links_to_the_step_and_its_template(examples, mode, kind, status):
    group = [examples[f"{mode}-{name}"] for name in ("root", "step", "declaration")]
    assert all(row["expect"] is None for row in group)
    root, step, sensor = [row["record"] for row in group]
    assert (root["kind"], root["status"]) == ("template", "active")
    assert (step["kind"], step["status"]) == (kind, status)
    assert (sensor["kind"], sensor["status"]) == ("sensor", "unknown")
    assert root["event_id"] == step["causation_id"] == sensor["causation_id"]
    assert root["urt"]["at_us"] < step["urt"]["at_us"] < sensor["urt"]["at_us"]
    assert all(record["source"] == "cotutorial" for record in (root, step, sensor))
    assert sensor["metadata"]["step_id"] == step["metadata"]["step_id"]
    assert sensor["metadata"]["declared"] is True
    assert sensor["inputs"] == sensor["outputs"] == []


@pytest.mark.parametrize("level", ["alert", "critical"])
@pytest.mark.parametrize("marker", [False, True])
def test_an_alarm_takes_precedence_over_a_declaration_flag(examples, level, marker):
    example = examples[f"{level}-with-marker" if marker else f"observed-{level}"]
    record = example["record"]
    assert (record["kind"], record["status"]) == ("sensor", level)
    assert record["metadata"].get("declared", False) is marker
    assert example["expect"] == "operation_failed"


def test_uncertain_readings_stay_visible_for_review(examples):
    # Unknown is a valid wire status. These records lack the evidence to infer
    # a declaration. A review signal does not prove a broken wire record.
    controls = {
        "observed-unknown": lambda r: "declared" not in r["metadata"],
        "declared-false": lambda r: r["metadata"]["declared"] is False,
        "integer-marker": lambda r: type(r["metadata"]["declared"]) is int,
        "unexpected-reading": lambda r: "value" in r["metadata"],
        "missing-cause": lambda r: r["causation_id"] is None,
        "foreign-source": lambda r: r["source"] != "cotutorial",
        "declared-with-output": lambda r: bool(r["outputs"]),
    }
    for name, check in controls.items():
        record = examples[name]["record"]
        assert (record["kind"], record["status"]) == ("sensor", "unknown")
        assert check(record), name
        assert examples[name]["expect"] == "event_invalid", name
