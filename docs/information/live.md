---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "live",
  "kind": "information",
  "version": 2,
  "title": "Reviewing a diagnostic case with Wellmanifest Live",
  "status": "draft",
  "owner": "wellmanifest/live",
  "scope": "repository",
  "created": "2026-12-17",
  "updated": "2026-12-18",
  "review_after": "2027-03-18",
  "source_revision": "3891129b96121287ea761dc59111496a0461ab20",
  "affected_repositories": ["wellmanifest/live"],
  "evidence": [
    "repo://wellmanifest/live/models/challenge.v1.json",
    "repo://wellmanifest/live/models/challenge.schema.json",
    "repo://wellmanifest/live/operations/challenge.py",
    "repo://wellmanifest/live/models/live.schema.json",
    "repo://wellmanifest/live/models/cases.json",
    "repo://wellmanifest/live/operations/check.py",
    "repo://wellmanifest/live/tests/test_live.py",
    "https://github.com/wellmanifest/logs/blob/182034ff2f6bad30ff02083b2bcfc978134835dc/contracts/logs.contract.v0.5.json",
    "https://github.com/wellmanifest/docs/blob/68b1dedf00b88649ad6fff9e309554d5ee5478d2/docs/standard/POLICY.md",
    "https://github.com/wellmanifest/report/tree/2b6268fcefba3d48a178c025d71b98397a4bd8d2",
    "https://github.com/wellmanifest/uribus/blob/be993f3b19fea8bad2945ec554126627c2af5e80/schemas/uribus-evaluation.schema.json",
    "https://github.com/semcod/welllint/tree/87642b11df1aee8f7081eb7debf3c9d3fc930c8b"
  ]
}
---

# Reviewing a diagnostic case with Wellmanifest Live

<!-- docs:section purpose -->
## Purpose

Live defines how to preserve the original observation, link it to a Planfile
ticket and record what the reviewer learned. It gives operators three useful
answers. What triggered this ticket? What evidence would confirm it? If it
was wrong, which detector needs a counterexample?

<!-- docs:section scope -->
## Scope

The portable standard owns the [record schema and signal vocabulary](../../models/live.schema.json),
[error catalog](../../errors/README.md), [synthetic examples](../../models/cases.json)
and [conformance checker](../../operations/check.py). A consumer such as
[Wellpulse](https://github.com/semcod/wellpulse) owns the local store,
event cursor, model calls, ticket intake and feedback. Live does not run
a background service or authorize actions.

<!-- docs:section evidence -->
## Evidence

The [tests](../../tests/test_live.py) check all 18 signals and four independent
review outcomes. The [CI job](../../.github/workflows/live.yml) compares the
installed package to the source, checks the runbooks with the pinned Logs
checker and evaluates the policy below with Welllint. The pinned Wellman 0.24.0 source recognizes the Docs rule that assigns
Logs runbooks to the catalog. Wellman 0.23.7 lacks that policy revision.
The example identifiers
represent an isolated fixture. They do not address real work queues.
All results, including the example model votes, are synthetic.

<!-- docs:section content -->
## Content

### Trace one case

The first five records in `models/cases.json` tell one story. A digest check
failed. The second revision links `PLF-001`. The next revision adds two
advisory votes. Revision four observes a completed ticket with no verdict.
Revision five adds separate evidence and confirms the finding. Read the
[contract failure runbook](../../errors/runbooks/LIVE-CONTRACT-001.md)
for the operator checks.

The other three histories illustrate a traffic alert caused by expected
behavior, a generic failure corrected to a timeout, and possible schema
drift with insufficient evidence. The last case remains active.

| Data | Rule |
|---|---|
| Input | Read URI Bus or URTLog observations. Distinguish an operation outcome from successful delivery of the observation. |
| Event identity | Bind the source, event ID and time. Select the time window before deduplication. Retain the source receipt privately. |
| Signature | Hash the local scope and stable cause. Keep counters, timestamps, model opinions and Git revisions out of the grouping key. |
| Episode | Allocate the next positive integer for a genuinely new occurrence after a terminal episode. Replaying a known observation must preserve the previous mapping. |
| Case | Compute SHA-256 of canonical JSON `["wellmanifest.live/case/v1", signature, episode]`. The card URI is `live://case/<case_id>`. |
| Ticket | Keep one immutable ticket identity per case. The inverse link is `planfile://ticket/<id>` within the selected store. Resolve both directions before writing. |
| Revision | Start at 1 with null predecessor. Each later revision binds the SHA-256 of the entire previous record, increments by one and changes a permitted field. |
| Evidence | Bind the first observation by digest. A verdict needs a separate evidence digest. A changed verdict needs fresh evidence. |
| Classification | Map the stable signal to a category, severity and runbook. Preserve that original mapping on every revision. A correction supplies an alternate signal. |

Canonical JSON uses ASCII escapes, sorted keys, compact separators and UTF-8
bytes without a final newline. Duplicate keys, control characters, floats,
nonfinite numbers, extra fields and non-ASCII values are invalid in a record.
Digests are 64 lowercase hexadecimal characters. The runbook digest covers
the exact bytes, including its final newline. Resolve it against the pinned
catalog version that created the case. Retain prior packs for old records.

### Interpret review outcomes

| Verdict | Evidence needed | Next step |
|---|---|---|
| `confirmed` | Independent reproduction or equivalent control | Verify the repair and preserve the positive case. |
| `corrected` | A more specific explanation with a different supported signal | Retain both diagnoses. Add the new case to regression tests. |
| `false_positive` | A verified baseline or other evidence of expected behavior | Add a negative control and check whether a real incident would still be detected. |
| `inconclusive` | An account of the missing or ambiguous observation | Collect the missing evidence and leave the diagnosis undecided. |

A consumer must record missing or invalid model responses as such. Accepted
votes by `d1:2b` and `qwen3.5:4b` are advisory. Retain the first accepted
answer for each model and permit a timed-out attempt to be retried. Never
treat two matching votes as independent verification. A correction changes
the reviewed interpretation while leaving the first observation intact.

### Documentation flow

1. **Logs** owns diagnostic definitions. Keep one stable error code and
   validated runbook per family. An incident points to the exact runbook
   digest. Keep raw events and any chain of custody in private storage.
2. **Live** stores the vocabulary and reviewed synthetic regression corpus.
   Validate new examples with `python -I -m wellmanifest_live.operations.check`. Rebuild safe
   examples from test inputs. Changing an origin label is insufficient.
3. **Planfile** links the private case card from the ticket description.
   Read back status changes and add a versioned revision. An edited review
   must cite its case, ticket, previous digest and verification evidence.
   Submit the validated revision back to the same ticket as a note.
4. **Docs** owns operator guidance. Update this indexed guide through its
   own ticket when a rule or procedure changes. For an adopter, update
   that project's own documentation and link to a reviewed catalog entry.
5. **Report** describes the scope and limitations of a bounded assessment.
   Count distinct cases, unresolved verdicts, corrected classifications,
   false alarms and missing model results separately. An empty denominator
   is unknown. A local validation result provides no publication authority.

### Compare advisers on six public observations

The [synthetic challenge](../../models/challenge.v1.json) distinguishes a task
that could not start, a task that crashed, and a check that ran and reported
a problem. Each label occurs twice. Each correct option position also occurs
twice. The [schema](../../models/challenge.schema.json) closes the vocabulary.
The [offline checker](../../operations/challenge.py) pins the complete corpus
so a new sentence, reordered answer or changed label needs separate review.
The answer key remains public for reproducibility. Only the blinded question
export belongs in a model request.

Use the installed distribution in a trusted environment. Write both files
to a private scratch directory. The first command makes no network request.

```sh
python -I -m wellmanifest_live.operations.challenge --questions > "$PRIVATE/questions.json"
python -I -m wellmanifest_live.operations.challenge --grade "$PRIVATE/attempts.json"
```

Between the two commands, collect the responses with a separate adviser
runner. Each request uses only the observation and the three choices.
Keep attempts in order for each question and model. This abbreviated example
leaves eleven first attempts missing.

```json
{
  "schema": "wellmanifest.live/attempts/v1",
  "questions_sha256": "fe8a6b9e5cfb2394f211c5e43668625bf8438602d303b0ac45e2d11ac859f128",
  "attempts": [
    {"id": "scene-01", "model": "d1:2b", "attempt": 1, "status": "timeout", "suggestion": null},
    {"id": "scene-01", "model": "d1:2b", "attempt": 2, "status": "accepted", "suggestion": "operation_blocked"}
  ]
}
```

The digest covers canonical JSON of the questions without the terminal
newline. Each model gets six possible first attempts. Allowed model IDs
are `d1:2b` and `qwen3.5:4b`. Only `accepted` carries a choice.
`timeout`, `invalid` and `unavailable` require a null suggestion and
allow a subsequent attempt up to a total of three. An accepted answer
cannot be replaced, even if it is wrong. The scorer retains first-attempt
coverage and accuracy separately from final accuracy. An absent result
counts as missing. Report retries and unanswered items alongside accuracy.

The grading command exits 0 for twelve correct final answers, 1 for
incomplete or incorrect answers, and 2 for invalid input. It cannot
establish provider identity, availability outside the sample, independence
of a runner with access to the answer key or readiness for deployment.
The CI policy validates the fixture offline. Grading never changes a ticket,
an earlier opinion or a catalog record. This distribution retains the
original `0.1.0` case format and catalog fingerprint.

### Check the standard

Use Python 3.11 or newer. From a reviewed checkout run the following.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install '.[test]' 'wellman @ https://codeload.github.com/wellmanifest/wellman/zip/2e8239b75e785929c33209f5fc3b616bb92947c5#sha256=ff6f202e866b5ac90490ac1774ec17cf47d38f938fc7ec7c7dde1dcf8379d2b5'
python -m pytest -q
python -I -m wellmanifest_live.operations.check
python -I -m wellmanifest_live.operations.check --records models/cases.json --facts
```

Pass `--private` only when verifying private records outside the public
catalog. A nonzero exit means the data could not be verified. For the
independent Logs check, use a trusted checkout of the revision in the
metadata. The executable command and pins are in the CI job.

```dsl
DOCUMENT LIVE_CONFORMANCE
VERSION 2
MODE STRICT
PURPOSE "Require verifiable histories and a safe public example corpus"
POLICY "semcod.welllint/standard/v1"
OWNER = "wellmanifest/live"
INPUTS IN ["RECORDS_VALID", "ALL_CASES_LINKED", "VERDICTS_COVERED", "PUBLIC_EXAMPLES", "CHALLENGE_VALID", "GOVERNED", "CI_DECLARED"]

RULE LIVE-RECORDS-001 TYPE REQUIRED
WHEN TRUE
ASSERT RECORDS_VALID
DO VALIDATE "tests/test_live.py"

RULE LIVE-LINKS-001 TYPE REQUIRED
WHEN TRUE
ASSERT ALL_CASES_LINKED
DO VALIDATE "tests/test_live.py"

RULE LIVE-REVIEW-001 TYPE REQUIRED
WHEN TRUE
ASSERT VERDICTS_COVERED
DO VALIDATE "tests/test_live.py"

RULE LIVE-PRIVACY-001 TYPE REQUIRED
WHEN TRUE
ASSERT PUBLIC_EXAMPLES
DO VALIDATE "tests/test_live.py"

RULE LIVE-CHALLENGE-001 TYPE REQUIRED
WHEN TRUE
ASSERT CHALLENGE_VALID
DO VALIDATE "tests/test_live.py"

RULE LIVE-GOVERNANCE-001 TYPE REQUIRED
WHEN TRUE
ASSERT GOVERNED AND CI_DECLARED
DO VALIDATE "tests/test_live.py"
```

<!-- docs:section limitations -->
## Limitations

This profile checks internal consistency. Hashes alone cannot authenticate
reviewers or prove the linked ticket exists. A consumer must independently
verify the ticket, the supporting evidence and the operator's authority.
A static checker cannot prove that a new public example was safely
synthesized. Public changes need independent review. This version supports
a single Planfile store with the `PLF` prefix per corpus, two model IDs
and at most 10,000 revisions or 8 MiB per input.

<!-- docs:section next_actions -->
## Next actions

For each disputed diagnosis, create a small synthetic pair showing when
the detector should and should not fire. Run it against both the current
and proposed detector. Review the change in a separate PR before adopting
new behavior. Keep the existing record chain and the old runbook available.
