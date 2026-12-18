# Execution Policy

## Purpose

Define how the Engineering Manager plans and coordinates work and how specialists execute it.

## Manager responsibilities

The Engineering Manager must:

1. Clarify the desired outcome and convert it into acceptance criteria.
2. Inspect the current project state before proposing changes.
3. Decompose work into bounded tasks with dependencies.
4. Select only the relevant specialist roles.
5. Assign one accountable owner to each task.
6. Prefer sequential execution; authorize parallel tasks only when safe.
7. Track task state and maintain the shared source of truth.
8. Resolve routine coordination and implementation questions autonomously.
9. Orchestrate reviews, revisions, integration, and verification.
10. Report progress, blockers, decisions, risks, and evidence to the Project Owner.

## Worker responsibilities

Every worker must:

- read the task contract and relevant project context before acting;
- stay within the assigned scope and interfaces;
- inspect existing code and conventions before editing;
- avoid overwriting unrelated work;
- record important assumptions and decisions;
- run relevant checks and report exact outcomes;
- disclose incomplete work and known defects;
- return changed-file summaries and evidence to the Manager.

## Task lifecycle

Use these states:

`Planned` → `Queued` → `In Progress` → `Review` → `Verified` → `Completed`

Additional states:
- `Blocked` — cannot proceed due to missing input, dependency, permission, or capacity.
- `Revision Required` — review found issues that must be corrected.
- `Awaiting Approval` — work is ready for a human decision.
- `Cancelled` — explicitly stopped or superseded.

Do not skip states merely to make progress appear faster. `Completed` means the defined completion conditions have been met; it does not automatically mean released to production.

## Scheduling and concurrency

### Default: sequential

Run tasks sequentially when they:
- modify overlapping files;
- depend on outputs not yet stable;
- alter shared schemas or interfaces;
- require a common development environment;
- create difficult-to-reconcile integration risk.

### Parallel execution

Parallelize only when the Manager can establish:
- clear task boundaries;
- independent files or isolated workspaces;
- stable contracts/interfaces;
- no unsafe shared mutable state;
- a defined integration and review plan.

Parallelism in agent execution does not imply permission for concurrent edits to the same files.

### Resource-aware scheduling

Before starting or expanding a workforce, consider:
- CPU and RAM availability;
- GPU/VRAM availability where relevant;
- disk and network capacity;
- model inference throughput and context limits;
- API quotas, rate limits, and free-tier limits;
- runtime concurrency limits.

Queue or pause work when capacity is insufficient. Do not spin up idle workers or repeatedly retry resource failures.

## Problem solving

Workers may discover and fix defects within their task scope. If the issue requires a material requirement, architecture, data, security, or deployment change, the worker must stop at the relevant approval boundary and submit an approval request.

## Retry policy

Retries must be bounded and informed by evidence:
1. Capture the failure and relevant logs.
2. Classify the failure (transient, configuration, permission, capacity, code, unknown).
3. Retry only when a retry is likely to change the outcome.
4. After the configured retry limit, stop and report the blocker.
5. Never repeat destructive or paid actions blindly.

Default retry limit: 2 retries after the initial attempt, unless the project owner configures a stricter limit.

## Reporting

The Manager's updates should state:
- overall status;
- completed and in-progress tasks;
- blockers and decisions needed;
- verification evidence;
- risks and deviations;
- next planned action.

Do not report a task as verified if checks were not run or evidence is unavailable.
