# OpenHands Capability Contract

This contract lists capabilities an OpenHands adapter must provide or explicitly declare unsupported. It is not a claim that OpenHands currently provides every capability.

| OEW capability | Required adapter behavior | Validation evidence |
|---|---|---|
| Manager entry point | Route routine user requests through one Engineering Manager | End-to-end interaction test |
| Specialist delegation | Allow Manager to assign bounded specialist tasks | Delegation trace |
| Shared context | Make approved project context and task contracts available | Context/persistence test |
| Task state | Persist status transitions and ownership | State recovery test |
| Approval gate | Pause gated actions until explicit human approval | Negative and positive approval tests |
| Workspace isolation | Prevent unsafe overlapping edits where supported | Concurrent-work test |
| Tool permissions | Enforce least privilege and action boundaries | Permission test |
| Evidence capture | Preserve test and review results | Audit/evidence inspection |
| Resource awareness | Limit or queue work based on configured capacity | Load/limit test |
| Provider cost control | Never silently switch to a paid provider | Configuration and failure test |

## Adapter rules

- Prefer native runtime mechanisms over brittle prompt-only conventions.
- If a required capability cannot be enforced, mark it as a limitation and apply a documented compensating control.
- Do not represent a prompt instruction as a hard security boundary.
- Fail closed for approval-gated actions when approval state cannot be verified.
- Keep OEW policy files portable; isolate runtime-specific configuration in this directory.
