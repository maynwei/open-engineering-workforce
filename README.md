# Open Engineering Workforce (OEW)

**A runtime-agnostic governance framework for autonomous AI engineering teams.**

OEW defines how an AI engineering workforce should be organized, governed, coordinated, reviewed, and operated. It is not an agent runtime, coding platform, or model provider.

- **OEW** supplies governance, workforce architecture, role/capability definitions, workflows, task contracts, approval gates, and quality standards.
- **OpenHands** is the initial execution runtime targeted by this repository.
- **Models and inference providers** are deployment choices. A deployment may use free-tier services, paid APIs, or local models.

## Core operating model

A human Project Owner works with one **AI Engineering Manager**. The Manager is the sole human-facing coordinator and is responsible for planning, task decomposition, workforce design, specialist selection, delegation, sequencing, progress tracking, review orchestration, integration, and reporting.

Specialists perform bounded work under explicit task contracts. They do not independently redefine project goals or bypass approval gates.

## Design principles

1. One accountable Engineering Manager; no human-managed agent swarm.
2. Dynamic, capability-driven workforce composition; no fixed team size or mandatory hierarchy.
3. Minimum sufficient organization; flat teams by default, temporary leads when coordination complexity warrants them.
4. Sequential-first execution; parallelize only independent work.
5. Autonomous investigation and implementation within approved scope.
6. Explicit human approval for material, risky, destructive, production, or paid actions.
7. Evidence-based completion; a worker's claim of completion is not proof.
8. Shared source of truth for requirements, decisions, interfaces, workforce, and task state.
9. Runtime/provider neutrality and resource-aware scheduling.
10. Human authority over scope, risk acceptance, and release.

## Repository map

- `governance/` — non-negotiable policies and controls.
- `agents/` — reusable role definitions and responsibilities.
- `workforce/` — capability registry, role composition, workforce planning, team orchestration, capacity management, and capability validation specifications.
- `workflows/` — repeatable engineering processes.
- `templates/` — portable project and task artifacts.
- `integrations/openhands/` — initial runtime adapter contract and status.
- `docs/` — architecture, onboarding, roadmap, and terminology.

## Current status

The repository contains the OEW governance and workforce architecture specifications. These documents define intended behavior; they do **not** mean dynamic worker creation, capacity enforcement, persistent recovery, or the OpenHands adapter are already implemented or tested. See `docs/roadmap.md` and `integrations/openhands/implementation-status.md` for implementation status.

## Getting started

1. Read `governance/core-principles.md`.
2. Read `governance/execution-policy.md` and `governance/approval-policy.md`.
3. Review `agents/engineering-manager/ROLE.md`.
4. Review `workforce/README.md` and its component specifications.
5. Follow `workflows/project-onboarding/WORKFLOW.md`.
6. Create a project brief using `templates/project-brief.md`.
7. Configure an execution runtime according to `integrations/openhands/README.md`.

## Deployment cost policy

OEW does not require a paid model provider. A deployment owner may choose free-tier, paid, or local inference. OEW itself must not silently switch to a paid provider. Any paid usage must be explicitly configured and authorized by the deployment owner.

## License

No license has been selected yet. Until a license is added, do not assume that this repository grants broad permission to reuse, modify, or redistribute its contents.
