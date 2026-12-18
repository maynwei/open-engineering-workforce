# Capability Validator

## Responsibility

Determine whether a proposed worker/runtime combination can safely perform the assigned task with the required level of assurance.

## Validation checks

1. Required capabilities are present in the registry.
2. Evidence level meets the task's required threshold.
3. Required tools and runtime features are actually available.
4. Permissions are sufficient but not broader than necessary.
5. Model/context limits are compatible with the task, where known.
6. Workspace, network, data, and resource constraints are satisfied.
7. Required independent review can be provided.
8. The worker understands task scope, prohibited actions, and escalation boundaries.

## Result states

- **Eligible:** all required checks pass with sufficient evidence.
- **Conditionally eligible:** work may proceed only with named compensating controls or a reduced scope approved by the Manager.
- **Ineligible:** a mandatory capability, permission, control, or evidence requirement is missing.
- **Unknown:** insufficient information to make a reliable determination.

Unknown is not equivalent to eligible. The Manager must not overstate capability. If ineligible or unknown, identify the gap and propose a different worker, tool, bounded task, or human contribution.

## Revalidation

Revalidate when model/provider, runtime version, tool configuration, permissions, workspace, or task risk materially changes. Retain the environment/version and evidence used for each validation.
