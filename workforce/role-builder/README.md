# Role Builder

## Responsibility

Compose or adapt role profiles from task demand and validated capabilities. Role Builder defines accountability; it does not provision a worker or grant permissions.

## Role profile schema

A role profile should define:

- role ID, name, purpose, and whether it is core, reusable specialist, or project-specific;
- accountable responsibilities and expected deliverables;
- required and optional capabilities;
- required evidence/proficiency for each capability;
- permitted tools and workspace scope (subject to runtime enforcement);
- explicit exclusions and escalation conditions;
- reporting line and coordination interfaces;
- review/verification obligations;
- lifecycle owner and version.

## Build rules

1. Prefer an existing role profile if it covers the task's accountability and capability needs.
2. Compose a project-specific role only when existing profiles cannot express the required responsibility boundary cleanly.
3. Keep role scope narrow enough to assign measurable tasks.
4. Do not combine incompatible duties merely to reduce worker count (for example, implementation and independent verification of the same change).
5. Preserve independent review where risk or Definition of Done requires it.
6. A new role must identify the actual available capabilities that fulfill it. If none do, report a capability gap.
7. Role creation never grants tools, permissions, model access, or approval authority.

## Output

A versioned role profile, capability mapping, responsibility boundary, and validation result. Worker instantiation is handled by the runtime adapter.
