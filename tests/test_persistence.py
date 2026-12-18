"""
Unit Tests for OEW SQLite Persistence and Recovery (MVP 3)
"""

import unittest
import tempfile
import os
from oew.persistence import OEWRepository
from oew.manager import EngineeringManager
from oew.models import TaskState, TaskContract

class TestOEWPersistenceAndRecovery(unittest.TestCase):

    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.repo = OEWRepository(db_path=self.db_path)

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_project_persistence_across_instances(self):
        manager1 = EngineeringManager(repository=self.repo, project_id="proj-1")
        manager1.intake_request(
            objective="Build persistence layer",
            constraints=["Must use SQLite"],
            expected_outcome="Durable project state"
        )

        # Start a new manager instance with the same repo/database
        manager2 = EngineeringManager(repository=self.repo, project_id="proj-1")
        self.assertEqual(manager2.project_context["objective"], "Build persistence layer")
        self.assertEqual(manager2.project_context["constraints"], ["Must use SQLite"])

    def test_task_persistence_and_evidence(self):
        manager1 = EngineeringManager(repository=self.repo, project_id="proj-2")
        manager1.intake_request("Task Test", [], "Outcome")
        contracts = manager1.decompose_and_plan([
            {
                "title": "Persistent Task",
                "owner_role": "Software Engineer",
                "objective": "Write DB module",
                "scope": ["oew/persistence.py"],
                "inputs": [],
                "outputs": ["oew/persistence.py"],
                "acceptance_criteria": ["Tests pass"]
            }
        ])
        task_id = contracts[0].task_id
        manager1.execute_task(task_id)
        manager1.verify_task(task_id)

        # New manager instance loads tasks and evidence
        manager2 = EngineeringManager(repository=self.repo, project_id="proj-2")
        self.assertIn(task_id, manager2.tasks)
        self.assertEqual(manager2.tasks[task_id].state, TaskState.COMPLETED)
        self.assertGreater(len(manager2.tasks[task_id].evidence), 0)

    def test_approval_persistence(self):
        manager1 = EngineeringManager(repository=self.repo, project_id="proj-3")
        appr = manager1.request_approval(
            action="Deploy to Prod",
            reason="Ready",
            scope=["all"],
            risks="Low",
            alternatives=[],
            cost_impact="0"
        )
        manager1.resolve_approval(appr.request_id, approved=True)

        manager2 = EngineeringManager(repository=self.repo, project_id="proj-3")
        self.assertIn(appr.request_id, manager2.approval_requests)
        self.assertTrue(manager2.approval_requests[appr.request_id].approved)

    def test_execution_history_and_decision_logs(self):
        manager1 = EngineeringManager(repository=self.repo, project_id="proj-4")
        manager1.intake_request("Log Test", [], "Logs saved")
        
        manager2 = EngineeringManager(repository=self.repo, project_id="proj-4")
        self.assertGreater(len(manager2.decision_log), 0)
        self.assertIn("Intake request accepted", manager2.decision_log[0])

    def test_recovery_of_interrupted_tasks(self):
        # Manually insert a task in 'In Progress' state simulating an abrupt crash/restart
        contract = TaskContract(
            task_id="task-interrupted",
            title="Interrupted Task",
            owner_role="Software Engineer",
            objective="Long running task",
            scope=[],
            inputs=[],
            outputs=[],
            acceptance_criteria=[]
        )
        contract.state = TaskState.IN_PROGRESS
        self.repo.save_task("proj-5", contract)

        # Initialize manager which triggers recovery
        manager = EngineeringManager(repository=self.repo, project_id="proj-5")
        
        # Verify task is marked blocked / reconciliation required, preventing blind re-execution
        self.assertEqual(manager.tasks["task-interrupted"].state, TaskState.BLOCKED)
        self.assertIn("reconciliation required", manager.tasks["task-interrupted"].error_message.lower())

    def test_database_transaction_safety(self):
        # Test valid operation committing cleanly
        self.repo.save_project("proj-txn", {"objective": "Safe txn"})
        proj = self.repo.load_project("proj-txn")
        self.assertEqual(proj["objective"], "Safe txn")

if __name__ == "__main__":
    unittest.main()
