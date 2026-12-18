# OEW Architecture

## Conceptual layers

### 1. Human authority layer
The Project Owner defines goals, constraints, acceptable risk, and approval decisions.

### 2. Governance layer (OEW)
Defines principles, roles, task contracts, approval boundaries, workflows, quality gates, and durable records.

### 3. Workforce architecture layer
Translates project demand into capabilities, role profiles, workforce plans, adaptive team structures, and capacity-aware assignments. It validates that available workers and runtime features can actually satisfy task requirements. See `workforce/`.

### 4. Orchestration layer
The Engineering Manager decomposes objectives, directs workforce planning, assigns specialists, sequences work, tracks progress, orchestrates reviews, integrates results, and reports to the owner. Optional sub-team leads coordinate bounded workstreams and report to the Manager.

### 5. Specialist execution layer
Role-focused workers perform bounded engineering tasks and return artifacts and evidence.

### 6. Runtime adapter layer
A runtime such as OpenHands provides model execution, tools, workspaces, delegation primitives, and interaction surfaces. The adapter maps OEW concepts to actual runtime capabilities and declares unsupported controls.

### 7. Model/provider layer
Inference may be local, free-tier, or paid according to deployment-owner configuration and policy.

## Interaction model

`Project Owner → Engineering Manager → Workforce Architecture → Specialist Workers / Optional Team Leads → Reviews & Verification → Engineering Manager → Project Owner`

Specialists and team leads do not bypass the Manager for routine coordination. Approval-gated decisions return to the Project Owner.

## Adaptive workforce model

OEW does not prescribe a fixed number of agents or a mandatory hierarchy. The Manager derives capability demand from tasks and risks, validates available workers, and selects the minimum sufficient organization. Flat teams are the default; temporary workstream leads or multi-workstream structures are introduced only when coordination complexity warrants them. Structure may change during a project, but task ownership, approvals, decisions, and evidence must remain traceable.

A capability or role definition does not create technical ability, tools, permissions, or runtime support. Unsupported capabilities must be reported as gaps, not simulated as successful execution.

## Shared source of truth

A project deployment should persist:
- project brief and requirements;
- architecture and interface contracts;
- capability requirements and validation evidence;
- role profiles and workforce plans;
- task contracts and task states;
- decision and approval log;
- review reports and verification evidence;
- known risks, blockers, resource constraints, and release status.

## Portability boundary

Core policies, workforce specifications, and templates are runtime-independent. Runtime-specific configuration, tool mappings, permission enforcement, worker lifecycle, scheduling, and persistence mechanisms belong under `integrations/<runtime>/`.

## Security note

Prompt instructions alone are not a hard security boundary. Where possible, approval gates, workspace isolation, and permissions must be enforced by runtime capabilities, tool permissions, operating-system controls, or external policy enforcement. If a control cannot be enforced, the adapter must declare the limitation and document compensating controls.
