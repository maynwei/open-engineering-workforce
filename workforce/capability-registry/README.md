# Capability Registry

## Responsibility

Maintain a deployment/project-visible catalogue of capabilities that may be required and the evidence-backed capabilities available from workers or runtime integrations.

## Capability record

Each capability record should include:

- stable capability ID and human-readable name;
- concise description and task types it supports;
- required knowledge/tools/runtime features, if any;
- proficiency or assurance level, using a deployment-defined scale;
- evidence source, validation date, and confidence;
- constraints, exclusions, and known limitations;
- whether the capability is declared, observed, tested, or independently verified.

## Evidence levels

- **Declared:** supplied by a worker, model profile, operator, or configuration; not yet tested.
- **Observed:** seen in prior work, but not validated against a current acceptance test.
- **Tested:** passed a defined capability test in a stated environment/version.
- **Verified:** tested and independently reviewed with current evidence.

Do not treat self-description, model marketing claims, or a role name as verified capability. Evidence can expire when the model, tools, runtime, permissions, or environment changes.

## Registry behavior

- Support project-local and deployment-wide entries with explicit scope.
- Permit capability aliases while preserving canonical IDs.
- Track unavailable, degraded, and temporarily constrained capabilities.
- Never infer access to a tool, secret, network, device, or paid service from a capability label.
- Expose only the minimum registry information needed for a task.
- Keep sensitive credentials and personal data out of registry records.
