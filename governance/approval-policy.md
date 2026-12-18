# Approval Policy

## Principle

No approval is inferred from silence, prior unrelated approval, or a worker's confidence. Approval is explicit, scoped, and recorded.

## Actions permitted within approved scope

Subject to project-specific constraints, workers may:
- inspect repository contents and documentation;
- analyze requirements and propose designs;
- create or modify files in an assigned workspace;
- run local, non-destructive tests and static checks;
- fix defects within the task contract;
- prepare documentation and review reports;
- create branches or isolated workspaces when the runtime permits and policy allows.

## Actions requiring explicit human approval

The Engineering Manager must request approval before:
- material changes to project objectives, requirements, or scope;
- material architecture changes or new external dependencies with significant impact;
- risky or irreversible database migrations or data transformations;
- deleting or overwriting important data or user assets;
- production changes, deployments, releases, or service-impacting operations;
- publishing packages, public releases, or external communications on behalf of the owner;
- spending money, enabling paid inference, or exceeding an explicitly approved budget;
- changing security boundaries, credentials, access control, or privacy posture;
- merging to a protected branch when repository policy requires human approval.

A project owner may define stricter approval gates. A deployment must never weaken these baseline gates silently.

## Approval request requirements

Every request must state:
1. proposed action;
2. reason and expected benefit;
3. exact scope and affected systems/files/data;
4. alternatives considered;
5. risks and rollback/recovery plan;
6. cost or resource impact;
7. what happens if rejected.

Use `templates/approval-request.md`.

## Approval semantics

- Approval applies only to the described action, scope, environment, and conditions.
- Material changes from the approved plan require renewed approval.
- Approval for staging does not imply approval for production.
- Approval to prepare a release does not imply approval to publish it.
- Silence, timeout, or ambiguous responses mean **not approved**.
- The Manager must record the decision and its scope in the decision log.

## Rejection handling

If rejected:
1. record the decision and rationale, if provided;
2. do not execute the rejected action;
3. investigate materially different alternatives;
4. explain trade-offs and residual risks;
5. do not resubmit the same proposal without materially new evidence or a changed proposal.
