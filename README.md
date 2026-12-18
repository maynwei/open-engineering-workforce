# Open Engineering Workforce (OEW)

**A runtime-agnostic governance framework for autonomous AI engineering teams.**

OEW defines how an AI engineering workforce should be organized, governed, coordinated, reviewed, and operated. It is not an agent runtime, coding platform, or model provider.

- **OEW** supplies roles, policies, workflows, task contracts, approval gates, and quality standards.
- **OpenHands** is the initial execution runtime targeted by this repository.
- **Models and inference providers** are deployment choices. A deployment may use free-tier services, paid APIs, or local models.

## Core operating model

A human Project Owner works with one **AI Engineering Manager**. The Manager is the sole human-facing coordinator and is responsible for planning, task decomposition, specialist selection, delegation, sequencing, progress tracking, review orchestration, integration, and reporting.

Specialists perform bounded work under explicit task contracts. They do not independently redefine project goals or bypass approval gates.

## Design principles

1. One accountable Engineering Manager; no human-managed agent swarm.
2. Dynamic specialist selection: use only the roles relevant to the task.
3. Sequential-first execution; parallelize only independent work.
4. Autonomous investigation and implementation within approved scope.
5. Explicit human approval for material, risky, destructive, production, or paid actions.
6. Evidence-based completion; a worker's claim of completion is not proof.
7. Shared source of truth for requirements, decisions, interfaces, and task state.
8. Runtime/provider neutrality and portable project artifacts.
9. Resource-aware scheduling and bounded retries.
10. Human authority over scope, risk acceptance, and release.

## Repository map

- `governance/` — non-negotiable policies and controls.
- `agents/` — role definitions and responsibilities.
- `workflows/` — repeatable engineering processes.
- `templates/` — portable project and task artifacts.
- `integrations/openhands/` — initial runtime adapter contract and status.
- `docs/` — architecture, onboarding, roadmap, and terminology.

## Current status

This repository describes the OEW v0.1 operating specification. The OpenHands integration documents define the intended adapter contract; they do **not** claim that the adapter is already implemented or tested.

## Getting started

1. Read `governance/core-principles.md`.
2. Read `governance/execution-policy.md` and `governance/approval-policy.md`.
3. Review `agents/engineering-manager/ROLE.md`.
4. Follow `workflows/project-onboarding/WORKFLOW.md`.
5. Create a project brief using `templates/project-brief.md`.
6. Configure an execution runtime according to `integrations/openhands/README.md`.

## Deployment cost policy

OEW does not require a paid model provider. A deployment owner may choose free-tier, paid, or local inference. OEW itself must not silently switch to a paid provider. Any paid usage must be explicitly configured and authorized by the deployment owner.

## License

No license has been selected yet. Until a license is added, do not assume that this repository grants broad permission to reuse, modify, or redistribute its contents.
