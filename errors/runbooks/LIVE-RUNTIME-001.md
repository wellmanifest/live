# LIVE-RUNTIME-001: An operation failed or stopped making progress

## Error DSL

```log-error-dsl
{"category":"RUNTIME","causes":["The dependency is unavailable or slow.","An access, quota or policy check blocked execution.","Repeated attempts share a failing input."],"code":"LIVE-RUNTIME-001","doNot":["Do not convert a missing result into success.","Never use a model opinion as permission to restart a service or change access."],"meaning":"The failure belongs to the evaluated operation. A successful transport acknowledgement only confirms delivery.","owner":"service:wellpulse","relatedEventTypes":["error_raised","remediation_started","remediation_completed"],"remediation":["Check the operation outcome and its failure class. Compare its start and completion.","Confirm the active service and approved scope before repeating a bounded read-only probe."],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"An operation failed or stopped making progress","verification":["Verify the actual operation result against its expected output.","Observe an equivalent time window after the repair and retain the independent evidence digest."],"version":1}
```

## Situation

A producer reports an unsuccessful operation, a blocked dependency, a repeated failure cluster or a rate increase.

## Meaning

The failure belongs to the evaluated operation. A successful transport acknowledgement only confirms delivery.

- The dependency is unavailable or slow.
- An access, quota or policy check blocked execution.
- Repeated attempts share a failing input.

## Safe resolution

- Check the operation outcome and its failure class. Compare its start and completion.
- Confirm the active service and approved scope before repeating a bounded read-only probe.

## Verification

- Verify the actual operation result against its expected output.
- Observe an equivalent time window after the repair and retain the independent evidence digest.

## Do not

- Do not convert a missing result into success.
- Never use a model opinion as permission to restart a service or change access.

## Related events

- error_raised
- remediation_started
- remediation_completed

See the [case history and review protocol](../../docs/information/live.md) and
the [diagnostic index](../README.md).
