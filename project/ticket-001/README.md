# Ticket 001: Define versioned anomaly records and evidence for diagnostic feedback

- **ID**: ticket-001
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-17

## Goal and scope

Implement the [operator contract](../../docs/information/live.md). SESSION_EXECUTION_AUTHORIZATION covers the requested public project, local tests and a separate pull request for independent verification.

## Acceptance criteria

- [x] AC-01: Require a bounded, versioned record and consistent evidence, links, diagnoses, verified outcomes and revisions.
- [x] AC-02: Check safe examples and typed error documentation against the adopted Logs contract and reject corrupted records.
- [x] AC-03: Provide an indexed guide, executable policy and CI checks for the catalog.

## Tracking boundary

The managed baseline was allocated locally before any product work. Raw observations and operational logs stay in private recovery storage.
