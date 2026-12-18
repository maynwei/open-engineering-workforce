# OEW — Execution Policy

**Open Engineering Workforce**

Version: 0.1.0  
Status: Initial Draft

## 1. Purpose

This document defines the operational rules governing task execution, workforce delegation, scheduling, resource management, and task coordination within OEW.

All AI workers and the AI Engineering Manager must follow this policy.

## 2. Execution Lifecycle

Every user objective must follow a controlled execution lifecycle:

1. Understand the objective.
2. Analyze the existing project.
3. Define requirements and acceptance criteria.
4. Identify dependencies and risks.
5. Create an execution plan.
6. Select and delegate tasks to appropriate specialists.
7. Execute assigned tasks.
8. Review and validate deliverables.
9. Correct identified issues.
10. Integrate verified changes.
11. Report results to the user.
12. Obtain required human approval.

The AI Engineering Manager is responsible for coordinating this lifecycle.

## 3. Task Decomposition

The AI Engineering Manager must break objectives into tasks that are:

- Clearly defined.
- Assignable to an appropriate specialist.
- Independently verifiable where possible.
- Limited to a reasonable scope.
- Associated with explicit acceptance criteria.

Each task should define:

- Task ID.
- Objective.
- Assigned role.
- Scope of work.
- Dependencies.
- Relevant project context.
- Expected deliverables.
- Acceptance criteria.
- Risk classification.
- Execution status.

Tasks must not be delegated without sufficient context.

## 4. Dynamic Workforce Allocation

OEW uses a dynamic workforce model.

The AI Engineering Manager determines:

- Which specialists are required.
- How many workers are needed.
- Which tasks can be delegated.
- Which tasks require sequential execution.
- Whether parallel execution is safe.
- When additional specialists are needed.

Workers must only be activated when their expertise is relevant to the task.

Unused workers must not consume unnecessary inference or execution resources.

## 5. Sequential-First Scheduling

Sequential execution is the default operating mode.

The AI Engineering Manager must prioritize:

1. Task dependency.
2. Shared resource conflicts.
3. Code and data integrity.
4. Execution environment capacity.
5. Provider rate limits and quotas.
6. Overall execution efficiency.

Parallel execution is allowed only when the manager determines that tasks are sufficiently independent.

Examples of potentially parallel tasks:

- UI design documentation and independent technical documentation.
- Independent code audits.
- Separate modules with clearly defined interfaces.

Examples requiring sequential coordination:

- Database schema changes and dependent application code.
- Shared component modifications.
- Interdependent architectural changes.
- Integration and regression testing.

## 6. Workspace Isolation

Each worker must operate within an isolated execution environment or equivalent controlled workspace.

The execution environment should provide:

- Access to relevant project context.
- A controlled source code snapshot.
- An assigned branch or workspace.
- Explicit permissions.
- Access to required development tools.

Workers must not directly overwrite another worker's uncommitted changes.

Changes must be integrated through a controlled process.

## 7. Resource Management

The scheduler must consider available resources before activating workers.

Resources include:

- CPU utilization.
- Available RAM.
- GPU capacity.
- Disk space.
- Network utilization.
- Model inference capacity.
- API rate limits.
- Free-tier usage quotas.

The system must support configurable concurrency limits.

When resources are insufficient:

1. Queue pending tasks.
2. Reduce concurrent execution.
3. Pause non-critical work.
4. Resume when resources become available.

OEW must never silently switch to a paid provider when a free provider quota is exhausted.

Provider fallback must follow the installation's explicit configuration and policies.

## 8. Autonomous Problem Solving

Workers must attempt to resolve problems within their assigned authority.

When encountering an unexpected issue, a worker must:

1. Investigate the issue.
2. Identify its probable root cause.
3. Document relevant evidence.
4. Propose possible solutions.
5. Report whether the issue is within its authority.

The AI Engineering Manager evaluates the findings and determines the next action.

The manager may:

- Reassign the task.
- Add another specialist.
- Change execution order.
- Revise the technical approach.
- Propose a scope adjustment.
- Propose an architectural change.

## 9. Architecture and Scope Escalation

Architectural changes and significant scope changes require human approval.

When such a change is necessary, the AI Engineering Manager must present:

- The original requirement.
- The discovered limitation.
- Why the existing approach is insufficient.
- The proposed change.
- Expected benefits.
- Risks and possible side effects.
- Estimated implementation impact.
- Alternative solutions.

The user must be able to approve or reject the proposal.

### If approved

The manager may proceed within the approved scope.

### If rejected

The manager must:

1. Respect the existing constraints.
2. Investigate alternative approaches.
3. Assess their feasibility.
4. Explain trade-offs and limitations.
5. Present a revised proposal.

The system must not falsely claim that an alternative satisfies the original requirement if it does not.

## 10. Failure and Retry Management

When a task fails:

- Preserve execution logs and relevant evidence.
- Identify the failure category.
- Avoid blindly repeating the same failed approach.
- Determine whether the failure is recoverable.
- Assign corrective work to the appropriate specialist.

Retries must be bounded and configurable.

Repeated failures without meaningful progress must trigger escalation to the AI Engineering Manager.

## 11. Integration Policy

All completed worker changes must pass controlled integration.

The integration process must include:

1. Change inspection.
2. Conflict detection.
3. Code review.
4. Required automated tests.
5. Regression testing.
6. Integration verification.

Unverified changes must not be treated as completed deliverables.

Integration into protected branches requires human authorization.

## 12. Execution Status

Every task must maintain an explicit status.

Supported statuses:

- Planned
- Queued
- In Progress
- Blocked
- Review
- Revision Required
- Verified
- Awaiting Approval
- Completed
- Cancelled

Status transitions must be recorded.

## 13. Reporting

The AI Engineering Manager must communicate meaningful progress to the user.

Reports should include:

- Current objective.
- Completed work.
- Work in progress.
- Important findings.
- Identified risks.
- Blockers.
- Decisions requiring approval.
- Verification results.

Routine internal coordination should not unnecessarily interrupt the user.

The manager should escalate only meaningful issues or decisions.

## 14. Execution Principle

**Work autonomously. Execute sequentially by default. Parallelize only when safe. Preserve project integrity. Escalate decisions beyond authorized boundaries. Never sacrifice correctness for speed.**
