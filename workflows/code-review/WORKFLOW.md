# Workflow: Code Review

## Trigger
A task is submitted for review or a change is ready for integration.

## Review sequence
1. Manager confirms task contract and changed-file scope.
2. Software Engineer or designated technical reviewer checks correctness, maintainability, and consistency.
3. QA checks acceptance criteria and test evidence.
4. Security, Data, UI/UX, DevOps, or IP review is added when relevant.
5. Reviewers classify findings as:
   - **Blocker** — unsafe, incorrect, or materially incomplete; must fix.
   - **Major** — significant defect or requirement gap; must fix before verification.
   - **Minor** — limited issue; fix or explicitly document disposition.
   - **Observation** — non-blocking improvement or follow-up.
6. Manager consolidates findings and assigns revisions.
7. After revisions, relevant checks are rerun.
8. Manager records the review outcome and integration decision.

## Review integrity
Reviewers must inspect actual changes and evidence. A summary written by the implementer is not a substitute for reviewing the implementation.
