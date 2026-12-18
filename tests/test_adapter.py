"""
Unit Tests for OpenHands API Adapter & Task Execution
"""

import unittest
from unittest.mock import patch, MagicMock
import urllib.error
import json
from pathlib import Path
from oew.adapter import OpenHandsAPIAdapter, MockOpenHandsAdapter, validate_and_normalize_workspace
from oew.models import TaskContract

class TestOpenHandsAPIAdapter(unittest.TestCase):

    def test_mock_adapter_success_and_failure(self):
        mock_adapter = MockOpenHandsAdapter(simulated_success=True)
        contract = TaskContract(
            task_id="t-1",
            title="Test Task",
            owner_role="Software Engineer",
            objective="Do something",
            scope=["file.py"],
            inputs=[],
            outputs=[],
            acceptance_criteria=["Works"]
        )
        res = mock_adapter.execute_task("Software Engineer", contract)
        self.assertTrue(res.success)
        self.assertGreater(len(res.evidence), 0)

        mock_fail = MockOpenHandsAdapter(simulated_success=False)
        res_fail = mock_fail.execute_task("Software Engineer", contract)
        self.assertFalse(res_fail.success)
        self.assertTrue(res_fail.is_transient)

    @patch("urllib.request.urlopen")
    def test_api_adapter_task_execution_success(self, mock_urlopen):
        # Mock responses for:
        # 1. POST /api/conversations (returns conversation id)
        # 2. POST /api/conversations/{id}/run (returns success)
        # 3. GET /api/conversations/{id}/agent_final_response (returns final response)
        
        resp_create = MagicMock()
        resp_create.getcode.return_value = 201
        resp_create.read.return_value = b'{"id": "conv-12345"}'

        resp_run = MagicMock()
        resp_run.getcode.return_value = 200
        resp_run.read.return_value = b'{"status": "running"}'

        resp_final = MagicMock()
        resp_final.getcode.return_value = 200
        resp_final.read.return_value = b'{"response": "Task completed successfully with all tests passing."}'

        mock_urlopen.side_effect = [
            MagicMock(__enter__=MagicMock(return_value=resp_create)),
            MagicMock(__enter__=MagicMock(return_value=resp_run)),
            MagicMock(__enter__=MagicMock(return_value=resp_final))
        ]

        adapter = OpenHandsAPIAdapter(base_url="http://localhost:18000", api_key="test-key")
        contract = TaskContract(
            task_id="t-2",
            title="API Execution Task",
            owner_role="Software Engineer",
            objective="Implement feature X",
            scope=["feature.py"],
            inputs=["spec.md"],
            outputs=["feature.py"],
            acceptance_criteria=["Feature X passes all tests"]
        )
        res = adapter.execute_task("Software Engineer", contract)
        self.assertTrue(res.success)
        self.assertIn("conv-12345", res.evidence[0])
        self.assertIn("Task completed successfully", res.evidence[3])
        self.assertIn("feature.py", contract.scope) # scope preservation check

    @patch("urllib.request.urlopen")
    def test_api_adapter_connection_error(self, mock_urlopen):
        mock_urlopen.side_effect = urllib.error.URLError("Connection refused")

        adapter = OpenHandsAPIAdapter(base_url="http://invalid-url:9999")
        contract = TaskContract(
            task_id="t-3",
            title="Fail Task",
            owner_role="Software Engineer",
            objective="Test connection failure",
            scope=[],
            inputs=[],
            outputs=[],
            acceptance_criteria=[]
        )
        res = adapter.execute_task("Software Engineer", contract)
        self.assertFalse(res.success)
        self.assertTrue(res.is_transient)
        self.assertIn("Connection error", res.error)

    @patch("urllib.request.urlopen")
    def test_api_adapter_timeout(self, mock_urlopen):
        mock_urlopen.side_effect = TimeoutError("Request timed out")

        adapter = OpenHandsAPIAdapter(base_url="http://localhost:18000", timeout=1)
        contract = TaskContract(
            task_id="t-4",
            title="Timeout Task",
            owner_role="Software Engineer",
            objective="Test timeout",
            scope=[],
            inputs=[],
            outputs=[],
            acceptance_criteria=[]
        )
        res = adapter.execute_task("Software Engineer", contract)
        self.assertFalse(res.success)
        self.assertTrue(res.is_transient)
        self.assertEqual(res.error, "Connection timeout")

    def test_valid_matching_workspace_paths(self):
        ws = "/tmp/test-workspace"
        res = validate_and_normalize_workspace(ws, ws)
        self.assertEqual(res, str(Path(ws).resolve()))

    def test_workspace_directory_mismatch(self):
        ws1 = "/tmp/workspace-one"
        ws2 = "/tmp/workspace-two"
        with self.assertRaises(ValueError) as ctx:
            validate_and_normalize_workspace(ws1, ws2)
        self.assertIn("workspace_dir must be inside the conversation workspace", str(ctx.exception))

    def test_path_traversal_attempts(self):
        ws = "/tmp/test-workspace"
        # Absolute traversal attempt
        with self.assertRaises(ValueError) as ctx:
            validate_and_normalize_workspace(ws, "/etc/passwd")
        self.assertIn("workspace_dir must be inside the conversation workspace", str(ctx.exception))

        # Relative traversal attempt escaping workspace
        with self.assertRaises(ValueError) as ctx:
            validate_and_normalize_workspace(ws, "../outside")
        self.assertIn("workspace_dir must be inside the conversation workspace", str(ctx.exception))

    def test_relative_versus_absolute_normalization(self):
        ws = "/tmp/test-workspace"
        # Relative path inside workspace
        res_rel = validate_and_normalize_workspace(ws, "sub/dir")
        self.assertEqual(res_rel, str(Path(ws).resolve()))

        # Absolute path inside workspace
        abs_inside = str(Path(ws).resolve() / "nested")
        res_abs = validate_and_normalize_workspace(ws, abs_inside)
        self.assertEqual(res_abs, str(Path(ws).resolve()))

if __name__ == "__main__":
    unittest.main()
