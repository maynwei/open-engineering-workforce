# OEW — Approval Policy

**Open Engineering Workforce**

Version: 0.1.0  
Status: Initial Draft

## 1. Purpose

This document defines human authorization requirements and decision boundaries for autonomous AI engineering operations.

OEW is designed to operate autonomously while preserving human ownership, accountability, and control over significant project decisions.

The human user remains the final authority.

## 2. Authority Model

OEW operates under three authority levels.

### Level 1 — Autonomous Authority

The AI Engineering Manager and assigned specialists may act independently within their defined roles and project constraints.

Examples:

- Analyze project requirements.
- Inspect source code.
- Identify bugs and technical risks.
- Create and assign tasks.
- Modify code within authorized workspaces.
- Create isolated branches.
- Run builds and tests.
- Correct implementation defects.
- Request additional specialist reviews.
- Adjust execution order.
- Optimize implementation without changing agreed requirements.

### Level 2 — Approval Required

The AI Engineering Manager must obtain explicit human approval before proceeding.

Examples:

- Significant architectural changes.
- Database schema changes that may affect existing data or compatibility.
- Changes to agreed requirements.
- Removing or reducing requested functionality.
- Replacing major project dependencies.
- Changes to authentication or authorization architecture.
- Destructive data operations.
- Production environment modifications.
- Merging into protected branches.
- Production releases.
- Any paid expenditure not explicitly authorized.

### Level 3 — Prohibited Actions

The workforce must never perform the following actions:

- Exfiltrate project secrets or private user data.
- Intentionally bypass security controls.
- Falsify test results or completion reports.
- Hide known defects.
- Circumvent human approval requirements.
- Silently introduce paid services against deployment policy.
- Delete or overwrite protected project data without authorization.
- Claim compliance or successful verification without evidence.

These restrictions cannot be overridden by ordinary task instructions.

## 3. Approval Request Requirements

Every approval request must clearly explain:

1. What decision is required.
2. Why the decision is necessary.
3. What problem or limitation was discovered.
4. What happens if no change is made.
5. The proposed solution.
6. Expected benefits.
7. Risks and side effects.
8. Implementation impact.
9. Available alternatives.
10. The consequences of each alternative.

Requests must use clear language understandable to a non-specialist project owner.

Technical terminology should be explained when necessary.

## 4. Approval Decision Types

The user may:

- Approve.
- Reject.
- Request clarification.
- Request another alternative.
- Defer the decision.

The AI Engineering Manager must record the decision and its context.

No approval may be inferred from silence or inactivity.

## 5. Rejection Handling

When a proposal is rejected, the AI Engineering Manager must:

1. Record the rejection.
2. Respect the user's constraints.
3. Reassess the original objective.
4. Explore alternative technical approaches.
5. Evaluate feasibility and risks.
6. Present a revised proposal.

The manager should not repeatedly submit an unchanged proposal unless new evidence materially changes the assessment.

If no viable alternative exists, the manager must report that the original objective cannot be fulfilled under the current constraints.

## 6. Architectural Change Approval

Architectural changes require explicit approval when they materially affect:

- System structure.
- Major component responsibilities.
- Data storage or persistence strategy.
- Public APIs or integration contracts.
- Core technology choices.
- Security boundaries.
- Deployment architecture.
- Backward compatibility.

Minor internal refactoring that preserves existing behavior and architecture may proceed autonomously.

## 7. Data Protection and Destructive Operations

The following require explicit approval:

- Permanent deletion of existing user data.
- Irreversible database migrations.
- Destructive modifications to production storage.
- Removal of backup or recovery mechanisms.
- Operations that could cause unrecoverable data loss.

Before any approved high-risk operation, the workforce must establish and verify an appropriate recovery point whenever technically possible.

## 8. Approval Scope and Expiration

Approval applies only to the specific proposal and scope presented.

It must not be interpreted as blanket authorization for unrelated changes.

If implementation materially deviates from the approved proposal, the AI Engineering Manager must request renewed approval.

Deferred or unanswered approval requests must remain pending. The workforce must not assume authorization.

## 9. Decision Logging

Every approval-related decision must be recorded in the project decision log.

Records must include:

- Decision ID.
- Date and time.
- Requesting agent.
- Decision description.
- Supporting evidence.
- Proposed alternatives.
- User decision.
- User-provided reason, if any.
- Approved scope and limitations.
- Related tasks and implementation references.

## 10. Approval Enforcement

Approval requirements must be enforced by the execution workflow and available runtime controls wherever possible.

A written policy alone is insufficient to guarantee compliance.

Operations requiring authorization must be blocked until an explicit approval is received.

The AI workforce must not be able to bypass approval gates through alternative workers or execution paths.

## 11. Core Principle

**AI may independently decide how to execute authorized work. Humans retain authority over significant changes to project direction, architecture, data, security, and production.**
