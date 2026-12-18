"""
OEW Task Dependency Graph (DAG) and Safety Validation
"""

from typing import List, Dict, Optional
from oew.models import TaskContract, TaskState

class TaskDAG:
    """
    Manages task dependency graphs, validates DAG rules (duplicate IDs, unknown dependencies,
    self-dependencies, circular dependencies), identifies ready tasks, wavefronts, and propagates failures.
    """

    def __init__(self, tasks: Optional[Dict[str, TaskContract]] = None):
        self.tasks: Dict[str, TaskContract] = {}
        if tasks:
            for contract in tasks.values():
                self.add_task(contract)

    def add_task(self, contract: TaskContract) -> None:
        if contract.task_id in self.tasks:
            raise ValueError(f"Duplicate task ID '{contract.task_id}' rejected in DAG.")
        self.tasks[contract.task_id] = contract

    def validate(self) -> None:
        """
        Validates the complete DAG:
        1. Reject duplicate task IDs (handled on add_task).
        2. Reject dependencies referencing unknown task IDs.
        3. Reject self-dependencies.
        4. Detect and reject circular dependencies (DFS cycle detection).
        """
        task_ids = set(self.tasks.keys())
        for task_id, contract in self.tasks.items():
            for prereq_id in contract.dependencies:
                # Self-dependency check
                if prereq_id == task_id:
                    raise ValueError(f"Task '{task_id}' cannot depend on itself (self-dependency).")
                # Unknown dependency check
                if prereq_id not in task_ids:
                    raise ValueError(f"Task '{task_id}' depends on unknown task ID '{prereq_id}'.")

        # Circular dependency detection using DFS (0: visiting, 1: visited)
        color: Dict[str, int] = {}

        def dfs(node: str) -> None:
            state = color.get(node)
            if state == 0:
                raise ValueError(f"Circular dependency detected involving task '{node}'.")
            if state == 1:
                return
            color[node] = 0
            for prereq_id in self.tasks[node].dependencies:
                dfs(prereq_id)
            color[node] = 1

        for task_id in self.tasks:
            if task_id not in color:
                dfs(task_id)

    def get_ready_tasks(self) -> List[TaskContract]:
        """
        A task is ready only when:
        - Its state is PLANNED or QUEUED
        - All its prerequisites are TaskState.COMPLETED.
        Tasks with incomplete prerequisites remain pending.
        Does NOT automatically mark a task COMPLETED merely because its dependencies are complete.
        """
        self.validate()
        ready = []
        for task_id, contract in self.tasks.items():
            if contract.state not in (TaskState.PLANNED, TaskState.QUEUED):
                continue
            all_prereqs_completed = True
            for prereq_id in contract.dependencies:
                prereq = self.tasks.get(prereq_id)
                if not prereq or prereq.state != TaskState.COMPLETED:
                    all_prereqs_completed = False
                    break
            if all_prereqs_completed:
                ready.append(contract)
        return ready

    def get_ready_task_ids(self) -> List[str]:
        """Returns task IDs of tasks currently ready for execution."""
        return [contract.task_id for contract in self.get_ready_tasks()]

    def get_wavefront(self) -> List[TaskContract]:
        """
        Returns executable wavefront (all ready tasks that can be scheduled).
        """
        return self.get_ready_tasks()

    def propagate_failures(self) -> None:
        """
        If a prerequisite becomes BLOCKED or CANCELLED, dependent tasks must become BLOCKED
        with an explicit reason. Repeats until fixed point (transitive propagation).
        """
        changed = True
        while changed:
            changed = False
            for task_id, contract in self.tasks.items():
                if contract.state in (TaskState.COMPLETED, TaskState.VERIFIED, TaskState.BLOCKED, TaskState.CANCELLED):
                    continue
                for prereq_id in contract.dependencies:
                    prereq = self.tasks.get(prereq_id)
                    if prereq and prereq.state in (TaskState.BLOCKED, TaskState.CANCELLED):
                        if contract.state != TaskState.BLOCKED:
                            contract.state = TaskState.BLOCKED
                            contract.error_message = f"Prerequisite task '{prereq_id}' became {prereq.state.value}."
                        changed = True
                        break
