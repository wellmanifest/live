# Ticket 005: Exercise route coverage and evidence rules with a portable Policy DSL fixture

- **ID**: ticket-005
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-18

## Goal and scope

Make the observation coverage examples executable as a separate strict Policy DSL fixture. Identify coverage failures and disputed evidence without mixing task outcome with monitor conformance. SESSION_EXECUTION_AUTHORIZATION covers the requested pilot, local checks and a public PR for independent review. No raw observations, model calls, package release, monitor configuration or deployment.

## Acceptance criteria

- [ ] AC-01: Supply a strict profile with stable findings for route, deadline, contradictory results and unsupported transport claims. Fail closed if observation inputs are unavailable.
- [ ] AC-02: Evaluate the published observation examples and independent counterexamples. Include a working and a failing Boolean input file for offline use.
- [ ] AC-03: Check Live, the pinned DSL runtime and the packaged adapters. Verify that a terminal failure is allowed, and an unmonitored success fails under the same evidence conditions.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 53 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
