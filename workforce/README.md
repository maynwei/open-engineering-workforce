# Workforce Architecture

## Purpose

The Workforce Architecture layer determines what capabilities a project needs, which available workers can provide them, and how those workers should be organized and scheduled. It converts project demand into an adaptive workforce structure.

This is a framework specification, not an assertion that every runtime already supports dynamic agent creation, delegation, isolation, or scheduling. Runtime adapters must declare which controls are implemented, simulated, or unsupported.

## Operating rules

1. **Capability before title.** Select workers based on demonstrated capabilities and task requirements, not job titles alone.
2. **No fixed team size.** Workforce size and hierarchy follow project complexity, risk, dependencies, and available capacity.
3. **Minimum sufficient structure.** Use the smallest organization that can safely deliver the outcome. Do not create layers without a coordination need.
4. **One accountable owner per task.** Contributors may be many; task accountability remains singular.
5. **Manager remains accountable.** The Engineering Manager owns workforce composition, delegation, coordination, review orchestration, and reporting.
6. **Human authority is unchanged.** A team lead or specialist cannot change objectives, approval boundaries, or release authority.
7. **Capability honesty.** A role definition describes required work; it does not create missing expertise, tools, permissions, or runtime features.
8. **Reassess continuously.** Re-evaluate structure when scope, risk, dependencies, workload, or capability gaps materially change.
9. **Resource-aware activation.** A worker is not activated until its task, dependencies, permissions, workspace, and resource budget are ready.
10. **Auditable changes.** Record workforce composition changes, their rationale, assignments, and relevant capability evidence.

## Conceptual model

- **Capability:** a specific, assessable ability required to perform work (for example, Android UI implementation, SQL migration review, threat modeling, or release packaging).
- **Role:** an accountability and responsibility profile that groups one or more capabilities with boundaries and expected outputs.
- **Worker:** an execution instance made available by a runtime, model, human contributor, or other approved executor.
- **Team:** a temporary coordination structure of roles/workers organized around a project or workstream.
- **Team lead:** an optional coordination role for a bounded sub-team. It reports to the Engineering Manager and cannot override project governance.

A role may be fulfilled by one worker, several workers with distinct task ownership, or a worker that covers multiple compatible capabilities. Do not assume a one-to-one mapping between role, agent, model, and runtime process.

## Workforce lifecycle

1. **Discover demand:** derive required outcomes, tasks, risk domains, dependencies, and expected evidence from the project brief and backlog.
2. **Model capabilities:** express each task's required capabilities, proficiency/evidence expectations, tools, permissions, and constraints.
3. **Resolve roles:** reuse an existing role when suitable; compose a project-specific role when responsibilities do not fit; avoid creating a new role for a one-off label when a task contract is sufficient.
4. **Validate supply:** check available workers, model/tool support, runtime capabilities, permissions, context limits, and resource availability.
5. **Design structure:** select the minimum sufficient flat team or introduce sub-team leads only where coordination complexity warrants them.
6. **Assign and schedule:** give each task one accountable owner, explicit boundaries, dependencies, workspace, and verification requirements.
7. **Monitor and adapt:** reassess after blockers, scope changes, failed reviews, resource pressure, or new discoveries.
8. **Close down:** release unused workers/resources and retain the final workforce plan and audit record.

## Adaptive organization patterns

These are patterns, not user-facing tiers or hard limits:

- **Flat:** Engineering Manager coordinates specialists directly. Default for small and medium work.
- **Workstream-led:** a temporary lead coordinates a cohesive domain (for example, mobile, data, or infrastructure) and reports consolidated status to the Manager.
- **Multi-workstream:** multiple leads coordinate independent domains with explicit interfaces and integration ownership. Use only when the dependency graph and coordination load justify it.

The Manager may move between patterns during a project. Restructuring must not change approved scope or authority.

## Required records

A deployment should persist:
- capability requirements and their provenance;
- capability registry entries and validation evidence;
- role profiles and version/history;
- workforce plan and organization graph;
- worker availability, permissions, and resource constraints;
- task-to-role/worker assignments;
- structure changes and rationale;
- capability gaps, limitations, and owner decisions.

See the component specifications in this directory. Runtime-specific implementation belongs under `integrations/<runtime>/`.
