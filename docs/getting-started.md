# Getting Started

## 1. Understand the framework

Read:
1. `governance/core-principles.md`
2. `governance/execution-policy.md`
3. `governance/approval-policy.md`
4. `governance/definition-of-done.md`

## 2. Define the project

Copy `templates/project-brief.md` into the project workspace and fill in the desired outcome, scope, constraints, and acceptance criteria.

## 3. Establish the Manager

Configure the selected runtime so the Engineering Manager is the primary human-facing coordinator. The Manager should have access to governance policies and project artifacts.

## 4. Configure specialists

Expose only the specialist roles needed for the project. Use role definitions under `agents/`. Do not start every role by default.

## 5. Configure controls

Map approval boundaries to enforceable runtime permissions. Confirm that paid providers are disabled unless explicitly authorized. Configure resource limits and workspace isolation where supported.

## 6. Validate before real work

Run tests for:
- Manager-only human interaction;
- specialist delegation;
- task-state persistence;
- approval-required actions being blocked without approval;
- evidence capture;
- safe handling of failures and resource limits.

## 7. Start with a small task

Choose a low-risk, reversible task. Verify the full lifecycle from request through delegation, review, verification, and report before expanding autonomy.
