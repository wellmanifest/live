"""Validate the public corpus, export questions, or score private structured answers offline."""

import argparse
import hashlib
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator

from .check import ROOT, Invalid, canonical, decode, digest, read, require

MODELS = ("d1:2b", "qwen3.5:4b")
# Pin both inputs before export. A schema-valid sentence can still contain private text.
SCHEMA_SHA256 = "01ec90f4be4f9c7423a737730a3cec2dab3b6dddabbc61f3918dd1697710f5a1"
SUITE_SHA256 = "e94bfa1c38d30b3361370316541c64834c4cea4d49a3d01672ee2176148bd75c"


def suite(root=ROOT):
    folder = Path(root) / "models"
    require(not folder.is_symlink() and folder.is_dir(), "LIVE-CHALLENGE-PATH")
    raw = read(folder / "challenge.schema.json")
    require(hashlib.sha256(raw).hexdigest() == SCHEMA_SHA256, "LIVE-CHALLENGE-SCHEMA")
    gold = decode(read(folder / "challenge.v1.json"))
    require(Draft202012Validator(decode(raw)).is_valid(gold), "LIVE-CHALLENGE-SHAPE")
    rows = gold["cases"]
    require(
        [row["id"] for row in rows] == [f"scene-{i:02}" for i in range(1, 7)]
        and len({row["observation"] for row in rows}) == 6
        and sorted(Counter(row["expected"] for row in rows).values()) == [2, 2, 2]
        and sorted(row["options"].index(row["expected"]) for row in rows) == [0, 0, 1, 1, 2, 2],
        "LIVE-CHALLENGE-BALANCE",
    )
    require(digest(gold) == SUITE_SHA256, "LIVE-CHALLENGE-DIGEST")
    return gold


def questions(gold):
    """Export a new, closed question list without the answer key."""
    require(digest(gold) == SUITE_SHA256, "LIVE-CHALLENGE-DIGEST")
    return {
        "schema": "wellmanifest.live/questions/v1",
        "cases": [
            {"id": row["id"], "observation": row["observation"], "options": list(row["options"])}
            for row in gold["cases"]
        ],
    }


def _collect(data, fingerprint, expected):
    require(
        isinstance(data, dict)
        and set(data) == {"schema", "questions_sha256", "attempts"}
        and data["schema"] == "wellmanifest.live/attempts/v1"
        and data["questions_sha256"] == fingerprint
        and isinstance(data["attempts"], list)
        and len(data["attempts"]) <= len(expected) * len(MODELS) * 3,
        "LIVE-CHALLENGE-INPUT",
    )
    groups = {}
    for item in data["attempts"]:
        require(
            isinstance(item, dict)
            and set(item) == {"id", "model", "attempt", "status", "suggestion"}
            and isinstance(item["id"], str)
            and item["id"] in expected
            and item["model"] in MODELS
            and type(item["attempt"]) is int
            and 1 <= item["attempt"] <= 3,
            "LIVE-CHALLENGE-ATTEMPT",
        )
        history = groups.setdefault((item["id"], item["model"]), [])
        require(
            item["attempt"] == len(history) + 1 and (not history or history[-1] is None),
            "LIVE-CHALLENGE-ORDER",
        )
        value = item["suggestion"]
        if item["status"] == "accepted":
            require(value in expected[item["id"]]["options"], "LIVE-CHALLENGE-CHOICE")
        else:
            require(
                item["status"] in ("timeout", "unavailable", "invalid") and value is None,
                "LIVE-CHALLENGE-STATUS",
            )
        history.append(value)
    return groups


def grade(gold, answers):
    fingerprint = digest(questions(gold))
    expected = {item["id"]: item for item in gold["cases"]}
    groups = _collect(answers, fingerprint, expected)
    scores = {}
    for model in MODELS:
        counts = dict.fromkeys(
            (
                "not_attempted",
                "first_missing",
                "first_correct",
                "correct",
                "wrong",
                "missing",
                "retries",
            ),
            0,
        )
        for identifier, item in expected.items():
            history = groups.get((identifier, model), [])
            counts["not_attempted"] += int(not history)
            counts["retries"] += max(0, len(history) - 1)
            first, last = (history[0], history[-1]) if history else (None, None)
            counts["first_missing"] += int(first is None)
            counts["first_correct"] += int(first == item["expected"])
            if last is None:
                counts["missing"] += 1
            elif last == item["expected"]:
                counts["correct"] += 1
            else:
                counts["wrong"] += 1
        scores[model] = counts
    return {
        "schema": "wellmanifest.live/score/v1",
        "authority": "none",
        "questions_sha256": fingerprint,
        "questions_per_model": len(expected),
        "passed": all(item["correct"] == len(expected) for item in scores.values()),
        "models": scores,
    }


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument("--questions", action="store_true", help="Export blinded questions")
    modes.add_argument("--grade", type=Path, help="Score an attempts/v1 file")
    args = cli.parse_args(argv)
    try:
        gold = suite()
        if args.questions:
            result = questions(gold)
        elif args.grade:
            result = grade(gold, decode(read(args.grade)))
        else:
            result = {
                "authority": "none",
                "suite_sha256": SUITE_SHA256,
                "questions_sha256": digest(questions(gold)),
                "scenes": len(gold["cases"]),
            }
        print(canonical(result).decode("ascii"))
        return int(result.get("passed") is False)
    except (Invalid, OSError, TypeError, RecursionError, ValueError):
        print('{"authority":"none","code":"LIVE-CHALLENGE-INVALID"}', file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
