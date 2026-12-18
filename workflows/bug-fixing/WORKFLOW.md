# Workflow: Bug Fixing

## Trigger
A defect is reported or discovered.

## Steps
1. Manager records observed behavior, expected behavior, environment, and impact.
2. Software Engineer reproduces or investigates the defect.
3. Manager selects additional specialists if the defect crosses UI, data, security, or infrastructure boundaries.
4. Engineer identifies root cause before implementing a fix where practical.
5. Engineer implements the smallest safe in-scope correction.
6. Engineer adds a regression test or explains why one is not feasible.
7. QA verifies reproduction, fix, and relevant regression scenarios.
8. Manager reviews evidence and integrates the change.
9. Manager reports residual uncertainty and any follow-up work.

## Escalation
If the fix requires a material architecture, data, security, or scope change, stop at the approval boundary and request approval.
