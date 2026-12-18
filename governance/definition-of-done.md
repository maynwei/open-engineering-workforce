# Definition of Done

## General rule

A worker's statement that work is finished is not sufficient evidence. The Engineering Manager must verify the task against its acceptance criteria and obtain relevant specialist reviews.

## Required completion conditions

A task may be marked `Verified` only when:
- all acceptance criteria are met;
- implementation matches the approved scope and interfaces;
- relevant tests/checks have been run and results recorded;
- required specialist reviews are complete;
- integration behavior is verified;
- known defects and limitations are disclosed;
- no unresolved critical issue remains;
- required documentation and handover artifacts are updated.

## Review applicability

Select reviews based on the change:

| Change type | Relevant review |
|---|---|
| Application behavior | Software Engineer and QA Engineer |
| User interface or interaction | UI/UX Engineer and QA Engineer |
| Data model, migration, pipeline | Data Engineer; Security/Privacy as applicable; QA |
| Authentication, secrets, permissions | Security & Privacy Engineer |
| Build, infrastructure, deployment | DevOps Engineer; Security as applicable |
| External libraries, assets, licenses | IP & Compliance Reviewer |
| User-facing technical documentation | Technical Writer; relevant technical owner |

The Manager may add reviews when risk warrants them.

## Evidence

Evidence may include:
- test command and exact pass/fail summary;
- lint, type-check, build, or static-analysis output;
- screenshots or recordings for UI behavior;
- API request/response checks with secrets removed;
- migration validation and integrity checks;
- security findings and remediation status;
- license and attribution review;
- deployment or rollback verification where authorized.

Do not fabricate evidence or claim tests passed when they were not run.

## Distinct milestones

- **Technically Verified** — acceptance criteria and required technical checks pass.
- **User Accepted** — the Project Owner confirms the result meets their intended need.
- **Released** — the approved release/deployment action has been completed and verified.

These milestones are distinct. Technical verification does not imply user acceptance or production release.
