# Ticket 002: Publish six synthetic runtime observations and verify independent classifications

- **ID**: ticket-002
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-18

## Goal and scope

Define a public, reproducible challenge that separates an operation failure from a blocked operation or a failed check. Assess missing and retried votes separately. See the [operator guide](../../docs/information/live.md).

SESSION_EXECUTION_AUTHORIZATION covers the requested feedback loop, isolated validation and public submission for independent review. Publish only safe examples and contracts. No service changes, production tickets or release.

## Acceptance criteria

- [x] AC-01: Pin a balanced synthetic corpus with six distinct public observations, validate the question set and withhold the answer key from exported prompts.
- [x] AC-02: Grade duplicate, incorrect, missing and retried answers without consulting a provider, changing historical opinions or printing untrusted input.
- [x] AC-03: Keep case and runbook conformance compatible, check the installed package and fail the DSL policy on a malformed challenge.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 72/100 |
| Complexity | L |
| Estimated effort | 84 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
