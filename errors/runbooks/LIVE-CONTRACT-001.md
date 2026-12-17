# LIVE-CONTRACT-001: A declared contract failed validation

## Error DSL

```log-error-dsl
{"category":"CONTRACT","causes":["One side of a generated pair changed.","The installed parser or governance pin differs from the intended one."],"code":"LIVE-CONTRACT-001","doNot":["Never replace an expected digest with the observed value without reviewing the source.","Keep the failure visible when a checker is unavailable."],"meaning":"The checked inputs did not satisfy the selected contract. Confirm which revision and dialect apply.","owner":"service:wellpulse","relatedEventTypes":["validation_failed","remediation_completed"],"remediation":["Identify the trusted revision and compare its source to the reported artifact.","Regenerate only the affected projection in an authorized ticket."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"A declared contract failed validation","verification":["Replay the original failure and then the candidate fix.","Check that a deliberately broken fixture still fails and verify the corresponding CI result."],"version":1}
```

## Situation

Welllint reports a digest mismatch, inconsistent package versions, an invalid rule or a missing control.

## Meaning

The checked inputs did not satisfy the selected contract. Confirm which revision and dialect apply.

- One side of a generated pair changed.
- The installed parser or governance pin differs from the intended one.

## Safe resolution

- Identify the trusted revision and compare its source to the reported artifact.
- Regenerate only the affected projection in an authorized ticket.

## Verification

- Replay the original failure and then the candidate fix.
- Check that a deliberately broken fixture still fails and verify the corresponding CI result.

## Do not

- Never replace an expected digest with the observed value without reviewing the source.
- Keep the failure visible when a checker is unavailable.

## Related events

- validation_failed
- remediation_completed

See the [case history and review protocol](../../docs/information/live.md) and
the [diagnostic index](../README.md).
