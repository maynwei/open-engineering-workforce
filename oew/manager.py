"""
OEW AI Engineering Manager MVP Implementation with MVP 4 Independent QA & Persistence
"""

import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from oew.models import TaskContract, TaskState, ApprovalRequest, ExecutionResult, QAFinding
from oew.adapter import RuntimeAdapter, MockOpenHandsAdapter
from oew.dag import TaskDAG
from oew.persistence import OEWRepository

class EngineeringManager:
    """
    The AI Engineering Manager is the sole human-facing coordinator and
    accountable orchestrator of the OEW workforce.
    Integrated with independent QA specialist review, revision retry loops, and SQLite persistence.
    """

    def __init__(self, runtime_adapter: Optional[RuntimeAdapter] = None, repository: Optional[OEWRepository] = None, project_id: str = "default-project"):
        self.runtime_adapter = runtime_adapter or MockOpenHandsAdapter()
        self.project_id = project_id
        self.repository = repository or OEWRepository()
        
        # Load state from persistence layer
        self.project_context = self.repository.load_project(self.project_id)
        self.tasks = self.repository.load_tasks(self.project_id)
        self.approval_requests = self.repository.load_approvals()
        self.decision_log = self.repository.load_decision_logs()

        # Run recovery on startup for tasks left In Progress or QA Review
        recovered = self.repository.recover_interrupted_tasks()
        if recovered:
            self.decision_log.append(f"Recovery protocol triggered: {len(recovered)} interrupted task(s) marked for reconciliation.")
            self.repository.add_decision_log(self.decision_log[-1])
            self.tasks = self.repository.load_tasks(self.project_id)

    def _validate_transition(self, current_state: TaskState, target_state: TaskState) -> bool:
        """Enforce strict valid state machine transitions."""
        valid_transitions = {
            TaskState.PLANNED: [TaskState.IN_PROGRESS, TaskState.CANCELLED, TaskState.BLOCKED],
            TaskState.QUEUED: [TaskState.IN_PROGRESS, TaskState.CANCELLED, TaskState.BLOCKED],
            TaskState.IN_PROGRESS: [TaskState.REVIEW, TaskState.AWAITING_APPROVAL, TaskState.BLOCKED, TaskState.CANCELLED],
            TaskState.REVIEW: [TaskState.QA_REVIEW, TaskState.BLOCKED, TaskState.IN_PROGRESS],
            TaskState.QA_REVIEW: [TaskState.VERIFIED, TaskState.REVISION_REQUIRED, TaskState.BLOCKED],
            TaskState.REVISION_REQUIRED: [TaskState.IN_PROGRESS, TaskState.BLOCKED],
            TaskState.VERIFIED: [TaskState.COMPLETED, TaskState.BLOCKED],
            TaskState.AWAITING_APPROVAL: [TaskState.IN_PROGRESS, TaskState.BLOCKED, TaskState.CANCELLED],
            TaskState.BLOCKED: [TaskState.IN_PROGRESS, TaskState.PLANNED],
            TaskState.COMPLETED: [],
            TaskState.CANCELLED: []
        }
        return target_state in valid_transitions.get(current_state, [])

    def transition_task(self, task_id: str, target_state: TaskState) -> bool:
        """Manager authority to transition task state with validation and persistence."""
        if task_id not in self.tasks:
            return False
        contract = self.tasks[task_id]
        if not self._validate_transition(contract.state, target_state):
            log_msg = f"Rejected invalid state transition for task {task_id}: {contract.state} -> {target_state}"
            self.decision_log.append(log_msg)
            self.repository.add_decision_log(log_msg)
            return False

        old_state = contract.state
        contract.state = target_state
        self.repository.save_task(self.project_id, contract)

        log_msg = f"Task {task_id} transitioned state: {old_state} -> {target_state}"
        self.decision_log.append(log_msg)
        self.repository.add_decision_log(log_msg)

        # Propagate BLOCKED/CANCELLED to dependent tasks so dependents never run with failed or cancelled prerequisites.
        if target_state in (TaskState.BLOCKED, TaskState.CANCELLED):
            self.propagate_failures()

        return True

    def intake_request(self, objective: str, constraints: List[str], expected_outcome: str) -> Dict[str, Any]:
        """Accept an engineering request."""
        if not objective or not objective.strip():
            return {
                "status": "clarification_needed",
                "message": "Essential information missing: objective cannot be empty."
            }
        
        self.project_context = {
            "objective": objective,
            "constraints": constraints,
            "expected_outcome": expected_outcome
        }
        self.repository.save_project(self.project_id, self.project_context)
        
        log_msg = f"Intake request accepted: {objective}"
        self.decision_log.append(log_msg)
        self.repository.add_decision_log(log_msg)

        return {
            "status": "accepted",
            "message": "Request successfully received and understood.",
            "context": self.project_context
        }

    def decompose_and_plan(self, task_breakdown: List[Dict[str, Any]]) -> List[TaskContract]:
        """Break work into task contracts, optionally wiring explicit dependencies."""
        contracts = []
        for item in task_breakdown:
            task_id = item.get("task_id") or f"task-{uuid.uuid4().hex[:6]}"
            if task_id in self.tasks:
                raise ValueError(f"Duplicate task ID '{task_id}' in decomposition.")
            dependencies = list(item.get("dependencies", []))
            contract = TaskContract(
                task_id=task_id,
                title=item.get("title", "Untitled Task"),
                owner_role=item.get("owner_role", "Software Engineer"),
                objective=item.get("objective", ""),
                scope=item.get("scope", []),
                inputs=item.get("inputs", []),
                outputs=item.get("outputs", []),
                acceptance_criteria=item.get("acceptance_criteria", []),
                state=TaskState.PLANNED,
                dependencies=dependencies,
            )
            self.tasks[task_id] = contract
            self.repository.save_task(self.project_id, contract)
            contracts.append(contract)

            log_msg = f"Created task contract {task_id}: {contract.title} assigned to {contract.owner_role}"
            self.decision_log.append(log_msg)
            self.repository.add_decision_log(log_msg)
        return contracts

    def request_approval(self, action: str, reason: str, scope: List[str], risks: str, alternatives: List[str], cost_impact: str) -> ApprovalRequest:
        """Enforce approval requirements."""
        req_id = f"appr-{uuid.uuid4().hex[:6]}"
        request = ApprovalRequest(
            request_id=req_id,
            action=action,
            reason=reason,
            scope=scope,
            risks=risks,
            alternatives=alternatives,
            cost_impact=cost_impact,
            approved=None
        )
        self.approval_requests[req_id] = request
        self.repository.save_approval(request)

        log_msg = f"Approval gate triggered for action: {action} (ID: {req_id})"
        self.decision_log.append(log_msg)
        self.repository.add_decision_log(log_msg)
        return request

    def resolve_approval(self, request_id: str, approved: bool) -> bool:
        """Explicit human decision on an approval request."""
        if request_id in self.approval_requests:
            self.approval_requests[request_id].approved = approved
            self.repository.save_approval(self.approval_requests[request_id])

            log_msg = f"Approval request {request_id} resolved: approved={approved}"
            self.decision_log.append(log_msg)
            self.repository.add_decision_log(log_msg)
            return True
        return False

    def execute_task(self, task_id: str) -> ExecutionResult:
        """Execute task contract via specialist worker and land in REVIEW state."""
        if task_id not in self.tasks:
            return ExecutionResult(success=False, output="", error="Task not found")

        contract = self.tasks[task_id]

        # Validate dependency references before execution.
        for prereq_id in contract.dependencies:
            if prereq_id not in self.tasks:
                return ExecutionResult(
                    success=False, output="",
                    error=f"Task '{task_id}' depends on unknown task '{prereq_id}'.",
                )
            if prereq_id == task_id:
                return ExecutionResult(
                    success=False, output="",
                    error=f"Task '{task_id}' cannot depend on itself (self-dependency).",
                )

        # Validate the complete task graph (unknown/self deps, cycles) before execution.
        try:
            self.validate_task_graph()
        except ValueError as exc:
            return ExecutionResult(success=False, output="", error=str(exc))

        # A dependent task may not execute before all prerequisites are COMPLETED.
        incomplete = [
            pid for pid in contract.dependencies
            if self.tasks.get(pid) is None or self.tasks[pid].state != TaskState.COMPLETED
        ]
        if incomplete:
            return ExecutionResult(
                success=False, output="",
                error=(
                    f"Task '{task_id}' cannot execute: prerequisite(s) not completed: "
                    + ", ".join(incomplete)
                ),
            )

        # Prevent duplicate execution if already reviewed, verified, or completed
        if contract.state in (TaskState.REVIEW, TaskState.QA_REVIEW, TaskState.VERIFIED, TaskState.COMPLETED):
            return ExecutionResult(success=True, output="Task already executed or under review.", evidence=contract.evidence)

        # Transition to In Progress
        if contract.state in (TaskState.PLANNED, TaskState.REVISION_REQUIRED, TaskState.QUEUED):
            if not self.transition_task(task_id, TaskState.IN_PROGRESS):
                return ExecutionResult(success=False, output="", error="Invalid state transition to In Progress")

        # Check approval gates
        gated_keywords = ["production release", "paid-service", "delete", "destructive", "credential"]
        for keyword in gated_keywords:
            if keyword in contract.objective.lower() or any(keyword in s.lower() for s in contract.scope):
                self.transition_task(task_id, TaskState.AWAITING_APPROVAL)
                self.request_approval(
                    action=contract.title,
                    reason=f"Objective matches gated restriction: {keyword}",
                    scope=contract.scope,
                    risks="Potential service disruption or data/financial risk.",
                    alternatives=["Delay deployment", "Use staging environment"],
                    cost_impact="Standard deployment cost"
                )
                return ExecutionResult(
                    success=False,
                    output="Execution paused: gated action requires explicit approval.",
                    error="Approval required"
                )

        # Delegate to runtime adapter
        result = self.runtime_adapter.execute_task(contract.owner_role, contract)

        if result.success:
            contract.evidence = result.evidence
            self.transition_task(task_id, TaskState.REVIEW)
        else:
            if result.is_transient and contract.retry_count < contract.max_retries:
                contract.retry_count += 1
                self.transition_task(task_id, TaskState.QUEUED)
                self.repository.save_task(self.project_id, contract)
                return self.execute_task(task_id)
            else:
                self.transition_task(task_id, TaskState.BLOCKED)
                contract.error_message = result.error
                self.repository.save_task(self.project_id, contract)

        return result

    def qa_inspect_task(self, task_id: str) -> QAFinding:
        """
        MVP 4 Independent QA Specialist Inspection:
        QA Engineer independently verifies task outputs, files, and criteria.
        Enforces role separation and preserves findings historically.
        """
        contract = self.tasks[task_id]
        
        # Enforce Rule 9: QA cannot review its own implementation work
        if contract.owner_role == "QA Engineer":
            finding = QAFinding(
                finding_id=f"qa-{uuid.uuid4().hex[:6]}",
                task_id=task_id,
                reviewer_role="QA Engineer",
                status="FAIL",
                explanation="Conflict of interest: QA cannot approve work it implemented.",
                timestamp=datetime.utcnow().isoformat()
            )
            contract.qa_findings.append(finding)
            self.repository.save_qa_finding(finding)
            return finding

        self.transition_task(task_id, TaskState.QA_REVIEW)

        # Delegate QA inspection to runtime adapter using distinct QA Engineer role
        qa_contract = TaskContract(
            task_id=f"{task_id}-qa",
            title=f"QA Audit: {contract.title}",
            owner_role="QA Engineer",
            objective=f"Independently audit implementation for task {task_id} against criteria: {contract.acceptance_criteria}",
            scope=contract.scope,
            inputs=contract.outputs,
            outputs=[],
            acceptance_criteria=contract.acceptance_criteria
        )

        qa_exec = self.runtime_adapter.execute_task("QA Engineer", qa_contract)

        status = "PASS" if qa_exec.success else "FAIL"
        explanation = qa_exec.output if qa_exec.success else (qa_exec.error or "QA verification tests failed.")
        criteria_checklist = {ac: qa_exec.success for ac in contract.acceptance_criteria}

        finding = QAFinding(
            finding_id=f"qa-{uuid.uuid4().hex[:6]}",
            task_id=task_id,
            reviewer_role="QA Engineer",
            status=status,
            explanation=explanation,
            test_results=[qa_exec.output],
            criteria_checklist=criteria_checklist,
            evidence=qa_exec.evidence,
            implementation_reference=qa_exec.execution_reference or f"rev-{contract.qa_revision_count}",
            timestamp=datetime.utcnow().isoformat()
        )

        contract.qa_findings.append(finding)
        self.repository.save_qa_finding(finding)
        self.repository.save_task(self.project_id, contract)

        log_msg = f"QA inspection completed for task {task_id}: status={status}"
        self.decision_log.append(log_msg)
        self.repository.add_decision_log(log_msg)

        return finding

    def verify_task(self, task_id: str) -> bool:
        """
        4. Verification & Final State Transition:
        Triggers Independent QA inspection. If QA passes, Engineering Manager
        transitions task through Verified to Completed. If QA fails, handles revision control loop.
        """
        if task_id not in self.tasks:
            return False

        contract = self.tasks[task_id]
        if contract.state != TaskState.REVIEW:
            return False

        # Step 1: Run Independent QA Review
        qa_res = self.qa_inspect_task(task_id)

        if qa_res.status == "PASS":
            if self.transition_task(task_id, TaskState.VERIFIED):
                if self.transition_task(task_id, TaskState.COMPLETED):
                    log_msg = f"Task {task_id} successfully verified via Independent QA and marked Completed."
                    self.decision_log.append(log_msg)
                    self.repository.add_decision_log(log_msg)
                    return True
            return False

        elif qa_res.status == "FAIL":
            if contract.qa_revision_count < contract.max_qa_revisions:
                contract.qa_revision_count += 1
                self.transition_task(task_id, TaskState.REVISION_REQUIRED)
                self.repository.save_task(self.project_id, contract)
                
                log_msg = f"QA failed for task {task_id}. Revision required ({contract.qa_revision_count}/{contract.max_qa_revisions}). Re-executing..."
                self.decision_log.append(log_msg)
                self.repository.add_decision_log(log_msg)
                
                # Re-execute implementation worker with new revision reference
                exec_res = self.execute_task(task_id)
                if exec_res.success:
                    return self.verify_task(task_id)
                return False
            else:
                self.transition_task(task_id, TaskState.BLOCKED)
                contract.error_message = f"QA failed: max revisions ({contract.max_qa_revisions}) exceeded."
                self.repository.save_task(self.project_id, contract)
                return False
        else:
            self.transition_task(task_id, TaskState.BLOCKED)
            contract.error_message = f"QA blocked: {qa_res.explanation}"
            self.repository.save_task(self.project_id, contract)
            return False

    def _build_task_dag(self) -> TaskDAG:
        """Build a TaskDAG from the current task contracts."""
        dag = TaskDAG()
        for contract in self.tasks.values():
            dag.add_task(contract)
        return dag

    def validate_task_graph(self) -> None:
        """Validate the complete task graph before execution.

        Raises ValueError for duplicate IDs, unknown dependencies, self-dependencies,
        or circular dependencies.
        """
        self._build_task_dag().validate()

    def get_ready_task_ids(self) -> List[str]:
        """Return task IDs whose prerequisites are all COMPLETED and that are ready to execute."""
        self.validate_task_graph()
        return self._build_task_dag().get_ready_task_ids()

    def get_wavefront(self) -> List[str]:
        """Return the executable wavefront: task IDs that may be scheduled now.

        A dependent task is never scheduled before all its prerequisites are COMPLETED.
        """
        return self.get_ready_task_ids()

    def propagate_failures(self) -> None:
        """Propagate BLOCKED/CANCELLED prerequisite states to dependent tasks."""
        dag = self._build_task_dag()
        previous_states = {task_id: contract.state for task_id, contract in self.tasks.items()}
        dag.propagate_failures()
        for task_id, contract in self.tasks.items():
            if previous_states.get(task_id) != contract.state:
                log_msg = f"Task {task_id} blocked due to prerequisite failure: {contract.error_message}"
                self.decision_log.append(log_msg)
                self.repository.add_decision_log(log_msg)
                self.repository.save_task(self.project_id, contract)

    def generate_report(self) -> Dict[str, Any]:
        """Final reporting."""
        completed = [t.task_id for t in self.tasks.values() if t.state == TaskState.COMPLETED]
        blocked = [t.task_id for t in self.tasks.values() if t.state == TaskState.BLOCKED]
        pending_approvals = [req.request_id for req in self.approval_requests.values() if req.approved is None]

        return {
            "project_context": self.project_context,
            "total_tasks": len(self.tasks),
            "completed_tasks": completed,
            "blocked_tasks": blocked,
            "pending_approvals": pending_approvals,
            "decision_log": self.decision_log
        }
