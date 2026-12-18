# OpenHands Integration

## Purpose

This directory defines how OEW governance is intended to map onto OpenHands as the initial execution runtime.

OpenHands is an execution environment, not the OEW specification itself. OEW should remain portable to other runtimes through future adapters.

## Integration objectives

- expose one Engineering Manager as the human-facing coordinator;
- provide specialist role instructions as bounded worker contexts;
- preserve shared project artifacts and task state;
- enforce approval gates before sensitive actions;
- support isolated workspaces or branches where available;
- collect tool outputs and verification evidence;
- respect deployment resource and provider configuration.

## Important status notice

The documents in this directory are an adapter design contract, not proof of a working integration. Runtime capabilities, hooks, delegation behavior, permission controls, and persistence must be validated against the selected OpenHands version before claiming implementation.

## Suggested implementation sequence

1. Verify the exact OpenHands version and deployment mode.
2. Map OEW Manager responsibilities to supported orchestration mechanisms.
3. Map specialist roles to supported agent/team/task mechanisms.
4. Define how task contracts and decision logs persist.
5. Implement approval gates using actual runtime permissions and explicit human interaction.
6. Validate workspace isolation and concurrency behavior.
7. Add end-to-end tests for delegation, review, blocked actions, and reporting.
8. Document known limitations and version compatibility.

See `capability-contract.md` and `implementation-status.md`.
