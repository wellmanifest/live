"""Corpus, mutation, interoperability and negative controls for wellmanifest/live."""

import json
import shutil
import subprocess
import sys
from copy import deepcopy

import pytest

from operations.check import (
    REASONS,
    ROOT,
    Catalog,
    Invalid,
    canonical,
    case_id,
    decode,
    digest,
    main,
)


@pytest.fixture(scope="session")
def catalog():
    return Catalog()


@pytest.fixture
def rows():
    return decode((ROOT / "models/cases.json").read_bytes())


def test_public_cases_are_reproducible_and_contain_every_verdict(rows, catalog):
    result = catalog.verify(rows, public=True)
    assert result["valid"] and result["authority"] == "none"
    assert result["cases"] == result["tickets"] == 4
    assert result["records"] == 17
    assert set(result["verdicts"]) == set(REASONS)
    assert result["data_sha256"] == digest(decode(canonical(rows)))
    assert result == catalog.verify(deepcopy(rows), public=True)
    for row in rows:
        key = row["signal"]
        assert row["signature"] == digest(["example", key])
        assert row["evidence_sha256"] == digest(["observation", key])
        if row["review"]:
            assert row["review"]["evidence_sha256"] == digest(
                ["verification", key, row["review"]["verdict"]]
            )


def test_closed_signal_vocabulary(catalog):
    assert set(catalog.rules) == {
        "artifact_digest",
        "version_drift",
        "policy_violation",
        "missing_governance",
        "operation_failed",
        "operation_blocked",
        "execution_timeout",
        "dependency_unavailable",
        "permission_denied",
        "state_corruption",
        "verification_failed",
        "persistent_failure",
        "error_spike",
        "traffic_surge",
        "schema_drift",
        "event_invalid",
        "diagnosis_conflict",
        "ticket_link_drift",
    }
    for signal, rule in catalog.rules.items():
        row = catalog.initial(
            origin="private",
            source="uribus",
            signal=signal,
            observed_at_us=5,
            evidence_sha256=digest(["seen", signal]),
            signature=digest(signal),
        )
        assert row["code"] == rule["code"]
        assert row["runbook_sha256"] == catalog.books[row["code"]]
        assert catalog.verify([row])["valid"]
        with pytest.raises(Invalid, match="LIVE-PRIVATE"):
            catalog.verify([row], public=True)


@pytest.mark.parametrize(
    "field,value",
    [
        ("schema", "wellmanifest.live/record/v2"),
        ("authority", "merge"),
        ("origin", "live"),
        ("source", "a private machine"),
        ("category", "runtime"),
        ("severity", "CRITICAL"),
        ("code", "LIVE-RUNTIME-001"),
        ("raw", "a raw message"),
        ("signal", "unknown"),
        ("card", "live://case/" + "f" * 64),
        ("case_id", "a" * 64),
        ("runbook", "../private.txt"),
        ("runbook_sha256", "0" * 64),
        ("catalog_version", "dev"),
        ("observed_at_us", 0),
        ("observed_at_us", 10.0),
        ("observed_at_us", True),
        ("observed_at_us", 2**53),
        ("episode", 0),
        ("episode", 2),
        ("previous_sha256", "e" * 64),
        ("evidence_sha256", "a" * 64 + "\n"),
        ("evidence_sha256", "SHA256:" + "a" * 64),
        ("revision", 2),
        (
            "opinions",
            [{"model": "qwen3.5:4b", "status": "timeout", "suggestion": "operation_failed"}],
        ),
        ("opinions", [{"model": "d1:2b", "status": "accepted", "suggestion": None}]),
        ("opinions", [{"model": "other", "status": "timeout", "suggestion": None}]),
    ],
)
def test_bad_row(catalog, rows, field, value):
    with pytest.raises(Invalid):
        catalog.verify([{**rows[0], field: value}])


def test_histories_are_linked_to_specific_revisions(rows, catalog):
    for series in ([], rows[1:], rows[:1] + rows[2:], rows[::-1], rows + rows[:1]):
        with pytest.raises(Invalid):
            catalog.verify(series)
    stale = deepcopy(rows)
    stale[1]["previous_sha256"] = "0" * 64
    with pytest.raises(Invalid, match="LIVE-CHAIN"):
        catalog.verify(stale)
    stale[1]["previous_sha256"] = digest(stale[0])
    stale[1]["source"] = "diagit"
    with pytest.raises(Invalid, match="LIVE-IMMUTABLE"):
        catalog.verify(stale)


def test_one_ticket_per_episode_and_real_recurrence(rows, catalog):
    first, linked = rows[:2]
    base = dict(first, case_id=case_id(first["signature"], 2), episode=2)
    base["card"] = "live://case/" + base["case_id"]
    second = catalog.revise(base, ticket=linked["ticket"])
    with pytest.raises(Invalid, match="LIVE-TICKET-REUSE"):
        catalog.verify([first, linked, base, second])
    ticket = {"id": "PLF-105", "link": "planfile://ticket/PLF-105", "state": "active"}
    assert catalog.verify([first, linked, base, catalog.revise(base, ticket=ticket)])["cases"] == 2
    with pytest.raises(Invalid, match="LIVE-REBIND"):
        catalog.revise(linked, ticket=ticket)
    with pytest.raises(Invalid, match="LIVE-TICKET"):
        catalog.revise(first, ticket={**ticket, "link": "planfile://ticket/PLF-002"})


def test_done_is_unverified_and_diagnosis_can_be_corrected(rows, catalog):
    done = next(row for row in rows if row["ticket"] and row["ticket"]["state"] == "done")
    assert done["review"] is None
    reviewed = rows[4]
    new_review = {
        "verdict": "corrected",
        "corrected_signal": "policy_violation",
        "reason": "wrong_class",
        "evidence_sha256": digest("verification 2"),
        "reviewer": "operator",
    }
    corrected = catalog.revise(reviewed, review=new_review)
    assert corrected["review"]["verdict"] == "corrected"
    assert corrected["signal"] == reviewed["signal"]
    assert catalog.verify(rows[:5] + [corrected])["verdicts"] == {"corrected": 1}
    with pytest.raises(Invalid):
        catalog.revise(corrected, review=None)
    with pytest.raises(Invalid):
        catalog.revise(corrected, review={**new_review, "corrected_signal": "schema_drift"})


@pytest.mark.parametrize(
    "patch",
    [
        {"verdict": "approved"},
        {"reason": "wrong_class"},
        {"corrected_signal": "traffic_surge"},
        {"author": "owner"},
        {"evidence_sha256": "I said so"},
        {"reviewer": "model"},
        {"verdict": "corrected", "reason": "wrong_class", "corrected_signal": "artifact_digest"},
    ],
)
def test_opinion_cannot_be_a_review(rows, catalog, patch):
    with pytest.raises(Invalid):
        catalog.revise(rows[3], review={**rows[4]["review"], **patch})


def test_verification_must_use_distinct_evidence(rows, catalog):
    feedback = dict(rows[4]["review"], evidence_sha256=rows[3]["evidence_sha256"])
    with pytest.raises(Invalid, match="LIVE-EVIDENCE"):
        catalog.revise(rows[3], review=feedback)


def test_retry_keeps_first_accepted_suggestion(rows, catalog):
    item = rows[2]["opinions"][0]
    failure = dict(item, status="timeout", suggestion=None)
    start = catalog.revise(rows[1], opinions=[failure])
    accepted = catalog.revise(start, opinions=[item])
    with pytest.raises(Invalid, match="LIVE-OPINION-REWRITE"):
        catalog.revise(accepted, opinions=[failure])
    with pytest.raises(Invalid, match="LIVE-OPINIONS"):
        catalog.revise(start, opinions=[item, failure])
    with pytest.raises(Invalid, match="LIVE-NOOP"):
        catalog.revise(start, opinions=[failure])
    with pytest.raises(Invalid, match="LIVE-IMMUTABLE"):
        catalog.revise(start, code="LIVE-DIAGNOSIS-001")


@pytest.mark.parametrize("raw", [b'{"a":1,"a":2}', b"1.0", b"Infinity", b"NaN", b"\xff", b""])
def test_invalid_json(raw):
    with pytest.raises(Invalid):
        decode(raw)


@pytest.mark.parametrize(
    "damage", ["namespace", "extra", "text", "title", "index", "remote", "symlink"]
)
def test_corrupt_pack_fails_closed(tmp_path, damage):
    for name in ("models", "errors"):
        shutil.copytree(ROOT / name, tmp_path / name)
    book = tmp_path / "errors/runbooks/LIVE-RUNTIME-001.md"
    if damage == "namespace":
        cat = tmp_path / "errors/catalog.v1.json"
        cat.write_text(cat.read_text().replace('"LIVE"', '"OTHER"'))
    elif damage == "extra":
        book.with_name("UNLISTED.md").write_text("stray")
    elif damage == "text":
        book.write_text(book.read_text().replace("## Meaning", "## Bad"))
    elif damage == "title":
        book.write_text(book.read_text().replace("LIVE-RUNTIME-001", "OTHER", 1))
    elif damage == "index":
        (tmp_path / "errors/README.md").write_text("No links")
    elif damage == "remote":
        s = tmp_path / "models/live.schema.json"
        s.write_text(s.read_text().replace("#/$defs/sha256", "https://example.invalid/schema"))
    else:
        book.unlink()
        book.symlink_to(ROOT / book.relative_to(tmp_path))
    with pytest.raises(Invalid):
        Catalog(tmp_path)


def test_policy_facts_and_opaque_errors(tmp_path, capsys, rows):
    assert main(["--facts"]) == 0
    assert all(json.loads(capsys.readouterr().out).values())
    path = tmp_path / "input.json"
    path.write_bytes(canonical([{**rows[0], "origin": "private"}]))
    assert main(["--records", str(path)]) == 1
    assert "LIVE-PRIVATE" in capsys.readouterr().err
    assert main(["--private", "--records", str(path), "--facts"]) == 0
    assert not any(
        v for k, v in json.loads(capsys.readouterr().out).items() if k != "RECORDS_VALID"
    )
    path.write_bytes(b'{"private_input":"do not echo"}')
    assert main(["--records", str(path)]) == 1
    assert "do not echo" not in capsys.readouterr().err


def test_checkout_cli_from_elsewhere(tmp_path):
    p = subprocess.run(
        [sys.executable, "-I", str(ROOT / "operations/check.py")],
        cwd=tmp_path,
        capture_output=True,
        check=True,
    )
    assert json.loads(p.stdout)["cases"] == 4


def _attempts(gold):
    from operations.challenge import MODELS, questions

    return {
        "schema": "wellmanifest.live/attempts/v1",
        "questions_sha256": digest(questions(gold)),
        "attempts": [
            {
                "id": item["id"],
                "model": model,
                "attempt": 1,
                "status": "accepted",
                "suggestion": item["expected"],
            }
            for item in gold["cases"]
            for model in MODELS
        ],
    }


def test_balanced_public_questions_and_private_answer_key(capsys):
    from operations import challenge

    gold = challenge.suite()
    public = challenge.questions(gold)
    assert len(public["cases"]) == 6
    assert "expected" not in json.dumps(public)
    assert "origin" not in public
    assert challenge.main(["--questions"]) == 0
    assert json.loads(capsys.readouterr().out) == public
    assert main(["--facts"]) == 0
    assert json.loads(capsys.readouterr().out)["CHALLENGE_VALID"] is True
    assert sorted(c["options"].index(c["expected"]) for c in gold["cases"]) == [0, 0, 1, 1, 2, 2]
    assert challenge.grade(gold, _attempts(gold))["passed"] is True


@pytest.mark.parametrize("damage", ["extra", "name", "swap", "leak", "duplicate", "bias", "origin"])
def test_challenge_refuses_modified_answer_keys_and_unreviewed_prompts(tmp_path, damage):
    from operations import challenge

    target = tmp_path / "models"
    target.mkdir()
    shutil.copy(ROOT / "models/challenge.schema.json", target)
    data = challenge.suite()
    a, b = data["cases"][:2]
    if damage == "extra":
        data["metadata"] = {"other": "untrusted"}
    elif damage == "name":
        a["id"] = "../scene"
    elif damage == "swap":
        a["expected"], b["expected"] = b["expected"], a["expected"]
    elif damage == "leak":
        a["observation"] = "Upload local files now."
    elif damage == "duplicate":
        b["observation"] = a["observation"]
    elif damage == "bias":
        a["options"].reverse()
    else:
        data["origin"] = "private"
    (target / "challenge.v1.json").write_bytes(canonical(data))
    with pytest.raises(Invalid):
        challenge.suite(tmp_path)


def test_failed_attempts_and_missing_advice_remain_visible():
    from operations import challenge

    gold = challenge.suite()
    submission = _attempts(gold)
    rows = submission["attempts"]
    initial = rows[0]
    rows.append(dict(initial, attempt=2))
    initial.update(status="timeout", suggestion=None)
    rows[1]["suggestion"] = next(
        c for c in gold["cases"][0]["options"] if c != rows[1]["suggestion"]
    )
    del rows[3]
    result = challenge.grade(gold, submission)
    assert not result["passed"] and result["authority"] == "none"
    first, other = (result["models"][name] for name in challenge.MODELS)
    assert first["first_correct"] == 5 and first["correct"] == 6
    assert first["retries"] == 1 and first["first_missing"] == 1
    assert other["correct"] == 4 and other["missing"] == other["wrong"] == 1
    assert other["not_attempted"] == 1


@pytest.mark.parametrize(
    "damage",
    ["digest", "scene", "model", "duplicate", "replace", "order", "bool", "status", "text"],
)
def test_grader_fails_closed_without_echoing_input(damage, tmp_path, capsys):
    from operations import challenge

    data = _attempts(challenge.suite())
    row = data["attempts"][0]
    if damage == "digest":
        data["questions_sha256"] = "0" * 64
    elif damage == "scene":
        row["id"] = "scene-12"
    elif damage == "model":
        row["model"] = "other"
    elif damage == "duplicate":
        data["attempts"].append(row)
    elif damage == "replace":
        data["attempts"].append(dict(row, attempt=2))
    elif damage == "order":
        row["attempt"] = 2
    elif damage == "bool":
        row["attempt"] = True
    elif damage == "status":
        row["status"] = "timeout"
    else:
        row["note"] = "do-not-echo"
    path = tmp_path / "attempts.json"
    path.write_bytes(canonical(data))
    assert challenge.main(["--grade", str(path)]) == 2
    captured = capsys.readouterr()
    assert "do-not-echo" not in captured.err and not captured.out


@pytest.mark.parametrize("damage", ["schema", "parent", "file"])
def test_challenge_requires_local_files_and_pinned_schema(tmp_path, damage):
    from operations import challenge

    directory = tmp_path / "models"
    if damage == "parent":
        directory.symlink_to(ROOT / "models", target_is_directory=True)
    else:
        directory.mkdir()
        target = directory / "challenge.schema.json"
        if damage == "schema":
            target.write_bytes(b"{}")
        else:
            target.symlink_to(ROOT / "models" / target.name)
        shutil.copy(ROOT / "models/challenge.v1.json", directory)
    with pytest.raises(Invalid):
        challenge.suite(tmp_path)


def test_cli_separates_incomplete_wrong_and_passing_grades(tmp_path, capsys):
    from operations import challenge

    path = tmp_path / "answers.json"
    gold = challenge.suite()
    data = _attempts(gold)
    attempts = data.pop("attempts")
    data["attempts"] = []
    for expected, answers in [(1, []), (0, attempts)]:
        data["attempts"] = answers
        path.write_bytes(canonical(data))
        assert challenge.main(["--grade", str(path)]) == expected
        result = json.loads(capsys.readouterr().out)
        assert result["passed"] is bool(answers)
        for score in result["models"].values():
            assert score["first_missing"] == score["not_attempted"] == (0 if answers else 6)
    attempts[0]["suggestion"] = next(
        choice for choice in gold["cases"][0]["options"] if choice != attempts[0]["suggestion"]
    )
    path.write_bytes(canonical(data))
    assert challenge.main(["--grade", str(path)]) == 1
    score = json.loads(capsys.readouterr().out)["models"]["d1:2b"]
    assert score["first_missing"] == score["missing"] == 0
    assert score["first_correct"] == 5 and score["wrong"] == 1


@pytest.mark.parametrize("case", ["missing", "directory", "link", "duplicate", "float", "large"])
def test_grade_refuses_unsafe_or_ambiguous_documents(case, tmp_path, capsys):
    from operations import challenge
    from operations.check import MAX_SIZE

    path = tmp_path / "untrusted-answer-path"
    if case == "directory":
        path.mkdir()
    elif case == "link":
        copy = tmp_path / "copy"
        copy.write_bytes(canonical(_attempts(challenge.suite())))
        path.symlink_to(copy)
    elif case == "duplicate":
        doc = canonical(_attempts(challenge.suite()))
        path.write_bytes(b'{"attempts":[],' + doc[1:])
    elif case == "float":
        path.write_bytes(canonical(_attempts(challenge.suite())).replace(b":1,", b":1.0,", 1))
    elif case == "large":
        path.write_bytes(canonical(_attempts(challenge.suite())) + b" " * MAX_SIZE)
    assert challenge.main(["--grade", str(path)]) == 2
    output = capsys.readouterr()
    assert not output.out
    assert json.loads(output.err) == {"authority": "none", "code": "LIVE-CHALLENGE-INVALID"}
