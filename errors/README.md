# Live error catalog

The [adopter catalog](catalog.v1.json) pins [Wellmanifest Logs 0.5.0](https://github.com/wellmanifest/logs/blob/182034ff2f6bad30ff02083b2bcfc978134835dc/contracts/logs.contract.v0.5.json).
Each diagnostic family has a default log severity. A case has its own urgency
from the [signal vocabulary](../models/live.schema.json). A blocked dependency
can require less urgent handling than suspected state corruption.

| Runbook | Logs category | Default | Meaning |
|---|---|---|---|
| [LIVE-CONTRACT-001](runbooks/LIVE-CONTRACT-001.md) | CONTRACT | ERROR | A declared contract failed validation |
| [LIVE-DIAGNOSIS-001](runbooks/LIVE-DIAGNOSIS-001.md) | DOCUMENTATION | WARNING | A diagnostic signal needs review |
| [LIVE-RUNTIME-001](runbooks/LIVE-RUNTIME-001.md) | RUNTIME | ERROR | An operation failed or stopped making progress |

Use the [review protocol](../docs/information/live.md) to link the case to Planfile.
