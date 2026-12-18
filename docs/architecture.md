# OEW Architecture

## Conceptual layers

### 1. Human authority layer
The Project Owner defines goals, constraints, acceptable risk, and approval decisions.

### 2. Governance layer (OEW)
Defines principles, roles, task contracts, approval boundaries, workflows, quality gates, and durable records.

### 3. Orchestration layer
The Engineering Manager decomposes objectives, assigns specialists, sequences work, tracks progress, orchestrates reviews, integrates results, and reports to the owner.

### 4. Specialist execution layer
Role-focused workers perform bounded engineering tasks and return artifacts and evidence.

### 5. Runtime adapter layer
A runtime such as OpenHands provides model execution, tools, workspaces, delegation primitives, and interaction surfaces. The adapter maps OEW concepts to actual runtime capabilities.

### 6. Model/provider layer
Inference may be local, free-tier, or paid according to deployment-owner configuration and policy.

## Interaction model

`Project Owner → Engineering Manager → Specialist Workers → Reviews/Verification → Engineering Manager → Project Owner`

Specialists do not bypass the Manager for routine coordination. Approval-gated decisions return to the Project Owner.

## Shared source of truth

A project deployment should persist:
- project brief and requirements;
- architecture and interface contracts;
- task contracts and task states;
- decision and approval log;
- review reports and verification evidence;
- known risks, blockers, and release status.

## Portability boundary

Core policies and templates are runtime-independent. Runtime-specific configuration, tool mappings, permission enforcement, and delegation behavior belong under `integrations/<runtime>/`.

## Security note

Prompt instructions alone are not a hard security boundary. Where possible, approval gates and permissions must be enforced by runtime capabilities, tool permissions, operating-system controls, or external policy enforcement.
