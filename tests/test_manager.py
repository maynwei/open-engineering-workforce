"""
Unit Tests for OEW AI Engineering Manager MVP
"""

import unittest
from oew.manager import EngineeringManager
from oew.models import TaskState
from oew.adapter import MockOpenHandsAdapter

class TestEngineeringManagerMVP(unittest.TestCase):

    def test_intake_valid_request(self):
        manager = EngineeringManager()
        res = manager.intake_request(
            objective="Implement user login feature",
            constraints=["Must use secure hashing", "No external paid auth APIs"],
            expected_outcome="Functional login endpoint with unit tests"
        )
        self.assertEqual(res["status"], "accepted")
        self.assertIn("objective", res["context"])

    def test_intake_invalid_request(self):
        manager = EngineeringManager()
        res = manager.intake_request(objective="", constraints=[], expected_outcome="")
        self.assertEqual(res["status"], "clarification_needed")

    def test_decomposition_and_task_contracts(self):
        manager = EngineeringManager()
        breakdown = [
            {
                "title": "Backend Login Endpoint",
                "owner_role": "Software Engineer",
                "objective": "Implement POST /api/login",
                "scope": ["auth.py", "tests/test_auth.py"],
                "inputs": ["User credentials schema"],
                "outputs": ["JWT token or error"],
                "acceptance_criteria": ["Password verified with bcrypt", "Returns 200 on success"]
            }
        ]
        contracts = manager.decompose_and_plan(breakdown)
        self.assertEqual(len(contracts), 1)
        self.assertEqual(contracts[0].title, "Backend Login Endpoint")
        self.assertEqual(contracts[0].state, TaskState.PLANNED)

    def test_task_execution_and_verification_success(self):
        adapter = MockOpenHandsAdapter(simulated_success=True, custom_evidence=["pytest passed: 5 tests OK"])
        manager = EngineeringManager(runtime_adapter=adapter)
        
        contracts = manager.decompose_and_plan([
            {
                "title": "Fix bug in parser",
                "owner_role": "Software Engineer",
                "objective": "Fix JSON parser edge case",
                "scope": ["parser.py"],
                "inputs": ["malformed json"],
                "outputs": ["correct dict"],
                "acceptance_criteria": ["Parser handles trailing commas"]
            }
        ])
        task_id = contracts[0].task_id
        
        # Execute
        exec_result = manager.execute_task(task_id)
        self.assertTrue(exec_result.success)
        self.assertEqual(manager.tasks[task_id].state, TaskState.REVIEW)
        
        # Verify (evidence-based)
        verified = manager.verify_task(task_id)
        self.assertTrue(verified)
        self.assertEqual(manager.tasks[task_id].state, TaskState.COMPLETED)

    def test_approval_gate_enforcement(self):
        manager = EngineeringManager()
        contracts = manager.decompose_and_plan([
            {
                "title": "Production Release",
                "owner_role": "DevOps Engineer",
                "objective": "Perform production release and server migration",
                "scope": ["deploy.sh"],
                "inputs": ["release v1.0"],
                "outputs": ["live deployment"],
                "acceptance_criteria": ["Service running in production"]
            }
        ])
        task_id = contracts[0].task_id
        
        # Attempt execution (should trigger approval gate due to "production release")
        exec_result = manager.execute_task(task_id)
        self.assertFalse(exec_result.success)
        self.assertEqual(manager.tasks[task_id].state, TaskState.AWAITING_APPROVAL)
        
        # Check pending approvals
        report = manager.generate_report()
        self.assertEqual(len(report["pending_approvals"]), 1)
        
        # Resolve approval: Denied (or Approved)
        req_id = report["pending_approvals"][0]
        manager.resolve_approval(req_id, approved=True)
        self.assertTrue(manager.approval_requests[req_id].approved)

    def test_failure_handling_and_retry_limit(self):
        adapter = MockOpenHandsAdapter(simulated_success=False)
        manager = EngineeringManager(runtime_adapter=adapter)
        
        contracts = manager.decompose_and_plan([
            {
                "title": "Flaky Network Test",
                "owner_role": "Software Engineer",
                "objective": "Fetch data from external server",
                "scope": ["client.py"],
                "inputs": ["URL"],
                "outputs": ["data"],
                "acceptance_criteria": ["Data fetched successfully"]
            }
        ])
        task_id = contracts[0].task_id
        
        exec_result = manager.execute_task(task_id)
        self.assertFalse(exec_result.success)
        self.assertEqual(manager.tasks[task_id].state, TaskState.BLOCKED)
        self.assertEqual(manager.tasks[task_id].retry_count, 2) # max retries reached

if __name__ == "__main__":
    unittest.main()
