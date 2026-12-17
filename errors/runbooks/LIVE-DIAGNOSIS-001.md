# LIVE-DIAGNOSIS-001: A diagnostic signal needs review

## Error DSL

```log-error-dsl
{"category":"DOCUMENTATION","causes":["A documented extension was classified as schema drift.","A detector grouped unrelated attempts.","A review refers to an earlier revision."],"code":"LIVE-DIAGNOSIS-001","doNot":["Do not close a ticket or suppress a signal solely because an adviser suggested it.","Do not copy raw events, prompts or user text into a public record."],"meaning":"A proposed classification may be wrong. The evidence and the decision about it have separate histories.","owner":"service:wellpulse","relatedEventTypes":["validation_started","validation_failed","validation_passed"],"remediation":["Resolve the recorded ticket and case links against the original local store.","Compare the observation with the schema and a control from the same time window.","Record a verdict with separate evidence and preserve the original diagnosis."],"schema":"wellmanifest.logs/error/v1","severity":"WARNING","title":"A diagnostic signal needs review","verification":["Recompute the revision chain and read back the ticket note.","For a correction, replay both the original and a known valid example before changing the detector."],"version":1}
```

## Situation

An observation has an unfamiliar shape, the two advisers disagree, or a ticket and its record no longer match.

## Meaning

A proposed classification may be wrong. The evidence and the decision about it have separate histories.

- A documented extension was classified as schema drift.
- A detector grouped unrelated attempts.
- A review refers to an earlier revision.

## Safe resolution

- Resolve the recorded ticket and case links against the original local store.
- Compare the observation with the schema and a control from the same time window.
- Record a verdict with separate evidence and preserve the original diagnosis.

## Verification

- Recompute the revision chain and read back the ticket note.
- For a correction, replay both the original and a known valid example before changing the detector.

## Do not

- Do not close a ticket or suppress a signal solely because an adviser suggested it.
- Do not copy raw events, prompts or user text into a public record.

## Related events

- validation_started
- validation_failed
- validation_passed

See the [case history and review protocol](../../docs/information/live.md) and
the [diagnostic index](../README.md).
