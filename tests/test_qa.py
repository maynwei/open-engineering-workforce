"""
Comprehensive Unit & Integration Tests for MVP 4 Independent QA
"""

import unittest
import tempfile
import os
from oew.persistence import OEWRepository
from oew.manager import EngineeringManager
from oew.adapter import MockOpenHandsAdapter, RuntimeAdapter
from oew.models import TaskState, TaskContract, ExecutionResult, QAFinding

class StatefulMockAdapter(RuntimeAdapter):
    """Configurable mock adapter for testing QA pass, fail, and revision flows."""
    def __init__(self, qa_behavior: str = "pass"):
        super().__init__("stateful-mock")
        self.qa_behavior = qa_behavior
        self.execution_count = 0

    def execute_task(self, worker_role: str, task_contract: TaskContract) -> ExecutionResult:
        self.execution_count += 1
        if worker_role == "QA Engineer":
            if self.qa_behavior == "pass":
                return ExecutionResult(success=True, output="QA tests passed successfully.", evidence=["All criteria met"], execution_reference=f"qa-ref-{self.execution_count}")
            elif self.qa_behavior == "fail_then_pass":
                # Fail on first QA run (revision 0/1), pass on subsequent runs
                if self.execution_count <= 2:
                    return ExecutionResult(success=False, output="QA audit failed: missing test coverage.", error="Criteria not met", execution_reference=f"qa-ref-{self.execution_count}")
                else:
                    return ExecutionResult(success=True, output="QA tests passed after revision.", evidence=["Criteria met"], execution_reference=f"qa-ref-{self.execution_count}")
            elif self.qa_behavior == "always_fail":
                return ExecutionResult(success=False, output="QA audit failed permanently.", error="Permanent failure", execution_reference=f"qa-ref-{self.execution_count}")
            else:
                return ExecutionResult(success=False, output="QA blocked.", error="Blocked", is_transient=True)
        else:
            # Software Engineer execution worker
            return ExecutionResult(success=True, output="Implementation completed.", evidence=["Code written"], execution_reference=f"impl-ref-{self.execution_count}")


class TestMVP4IndependentQA(unittest.TestCase):

    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.repo = OEWRepository(db_path=self.db_path)

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_independent_qa_execution_and_pass(self):
        adapter = StatefulMockAdapter(qa_behavior="pass")
        manager = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-1")
        
        manager.intake_request("Implement feature Y", [], "Feature Y working")
        contracts = manager.decompose_and_plan([
            {
                "title": "Task Y",
                "owner_role": "Software Engineer",
                "objective": "Build Y",
                "scope": ["y.py"],
                "acceptance_criteria": ["Y works"]
            }
        ])
        task_id = contracts[0].task_id
        manager.execute_task(task_id)
        res = manager.verify_task(task_id)
        
        self.assertTrue(res)
        self.assertEqual(manager.tasks[task_id].state, TaskState.COMPLETED)
        self.assertGreater(len(manager.tasks[task_id].qa_findings), 0)
        self.assertEqual(manager.tasks[task_id].qa_findings[0].status, "PASS")

    def test_qa_fail_followed_by_successful_revision(self):
        adapter = StatefulMockAdapter(qa_behavior="fail_then_pass")
        manager = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-2")
        
        manager.intake_request("Implement feature Z", [], "Feature Z working")
        contracts = manager.decompose_and_plan([
            {
                "title": "Task Z",
                "owner_role": "Software Engineer",
                "objective": "Build Z",
                "scope": ["z.py"],
                "acceptance_criteria": ["Z works"]
            }
        ])
        task_id = contracts[0].task_id
        manager.execute_task(task_id)
        manager.verify_task(task_id)

        self.assertEqual(manager.tasks[task_id].state, TaskState.COMPLETED)
        self.assertGreaterEqual(manager.tasks[task_id].qa_revision_count, 1)
        self.assertGreaterEqual(len(manager.tasks[task_id].qa_findings), 2)
        self.assertEqual(manager.tasks[task_id].qa_findings[0].status, "FAIL")
        self.assertEqual(manager.tasks[task_id].qa_findings[-1].status, "PASS")

    def test_max_revision_exceeded_leads_to_blocked(self):
        adapter = StatefulMockAdapter(qa_behavior="always_fail")
        manager = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-3")
        
        manager.intake_request("Faulty task", [], "Never works")
        contracts = manager.decompose_and_plan([
            {
                "title": "Task Bad",
                "owner_role": "Software Engineer",
                "objective": "Fail always",
                "scope": ["bad.py"],
                "acceptance_criteria": ["Impossible criteria"]
            }
        ])
        contracts[0].max_qa_revisions = 1
        task_id = contracts[0].task_id
        manager.execute_task(task_id)
        manager.verify_task(task_id)

        self.assertEqual(manager.tasks[task_id].state, TaskState.BLOCKED)
        self.assertIn("exceeded", manager.tasks[task_id].error_message)

    def test_qa_cannot_review_own_implementation(self):
        manager = EngineeringManager(repository=self.repo, project_id="qa-proj-4")
        contracts = manager.decompose_and_plan([
            {
                "title": "Self review task",
                "owner_role": "QA Engineer",
                "objective": "QA doing dev work",
                "scope": ["qa.py"],
                "acceptance_criteria": ["Criteria"]
            }
        ])
        task_id = contracts[0].task_id
        contract = manager.tasks[task_id]
        contract.state = TaskState.REVIEW
        
        finding = manager.qa_inspect_task(task_id)
        self.assertEqual(finding.status, "FAIL")
        self.assertIn("Conflict of interest", finding.explanation)

    def test_qa_findings_survive_manager_recreation(self):
        adapter = StatefulMockAdapter(qa_behavior="pass")
        manager1 = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-5")
        manager1.intake_request("Persistent QA", [], "Survives")
        contracts = manager1.decompose_and_plan([
            {
                "title": "Persist Task",
                "owner_role": "Software Engineer",
                "objective": "Durable QA",
                "scope": ["p.py"],
                "acceptance_criteria": ["Persists"]
            }
        ])
        task_id = contracts[0].task_id
        manager1.execute_task(task_id)
        manager1.verify_task(task_id)

        # Recreate manager using same repository / DB
        manager2 = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-5")
        self.assertIn(task_id, manager2.tasks)
        self.assertEqual(manager2.tasks[task_id].state, TaskState.COMPLETED)
        self.assertGreater(len(manager2.tasks[task_id].qa_findings), 0)
        self.assertEqual(manager2.tasks[task_id].qa_findings[0].status, "PASS")

    def test_invalid_state_transitions_rejected(self):
        manager = EngineeringManager(repository=self.repo, project_id="qa-proj-6")
        contracts = manager.decompose_and_plan([
            {
                "title": "Transition Task",
                "owner_role": "Software Engineer",
                "objective": "Test transitions",
                "scope": ["t.py"],
                "acceptance_criteria": ["Criteria"]
            }
        ])
        task_id = contracts[0].task_id
        success = manager.transition_task(task_id, TaskState.COMPLETED)
        self.assertFalse(success)
        self.assertEqual(manager.tasks[task_id].state, TaskState.PLANNED)

    def test_duplicate_execution_prevention(self):
        adapter = StatefulMockAdapter(qa_behavior="pass")
        manager = EngineeringManager(runtime_adapter=adapter, repository=self.repo, project_id="qa-proj-7")
        contracts = manager.decompose_and_plan([
            {
                "title": "Dedupe Task",
                "owner_role": "Software Engineer",
                "objective": "Run once",
                "scope": ["d.py"],
                "acceptance_criteria": ["Criteria"]
            }
        ])
        task_id = contracts[0].task_id
        res1 = manager.execute_task(task_id)
        self.assertTrue(res1.success)
        manager.verify_task(task_id)
        
        exec_count_after_first = adapter.execution_count

        # Execute again
        res2 = manager.execute_task(task_id)
        self.assertTrue(res2.success)
        self.assertEqual(adapter.execution_count, exec_count_after_first)

if __name__ == "__main__":
    unittest.main()
