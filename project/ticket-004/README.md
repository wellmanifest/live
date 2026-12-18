# Ticket 004: Verify monitoring coverage and receipt links for advisory model changes

- **ID**: ticket-004
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Provide synthetic conformance data for a monitor whose advisory producer changes model routes. Check coverage, terminal outcomes and independent gateway receipts separately. SESSION_EXECUTION_AUTHORIZATION covers the requested pilot, local checks and a public PR for independent review. No raw observations, model calls, package release, monitor configuration or deployment.

## Acceptance criteria

- [ ] AC-01: Distinguish a missing route from a missing result. Include the old and new model routes, receipt delay, duplicate records and both edges of the observation window.
- [ ] AC-02: Check that a terminal failure is a result, that an unrelated receipt cannot certify a client request and that contradictory or ambiguous evidence stays visible.
- [ ] AC-03: Verify the synthetic corpus offline, run the Live checks and compare the vectors to the observed edge cases without publishing any operational inputs.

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
