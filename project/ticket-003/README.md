# Ticket 003: Distinguish sensor declarations from observed alarms in synthetic URI Bus fixtures

- **ID**: ticket-003
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

Publish a test corpus of synthetic URI Bus observations to catch false alarms on declared Cotutorial sensors. Separate alarms and ambiguous live readings from a declaration linked to an active template and planned step. Use the [test vectors](../../tests/fixtures/uribus-sensors.v1.json) with their [lineage and alarm tests](../../tests/test_uribus_sensors.py).

SESSION_EXECUTION_AUTHORIZATION covers the requested pilot, local checks and a public PR for independent review. No raw events, production identifiers, model calls, package release or deployment.

## Acceptance criteria

- [x] AC-01: Verify a safe synthetic declaration with its template and step. Preserve actual alert and critical observations, healthy readings and unknown measurements as distinct controls.
- [x] AC-02: Reject broken signal expectations, malformed identities and missing or changed lineage. Check the same examples against the pinned producer and detector in an isolated replay.
- [x] AC-03: Run the existing Live, Logs, Wellman and Welllint checks. Keep the package, public schema and runbook contents unchanged.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 47 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
