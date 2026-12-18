"""
Unit Tests for MVP 5 Phase 2: Task Dependency Graph, DAG Validation, and Wavefront Scheduling
"""

import unittest
import tempfile
import os
from oew.models import TaskContract, TaskState
from oew.dag import TaskDAG
from oew.manager import EngineeringManager
from oew.persistence import OEWRepository
from oew.adapter import MockOpenHandsAdapter


def make_task(task_id, title="Task", dependencies=None, state=TaskState.PLANNED):
    return TaskContract(
        task_id=task_id,
        title=title,
        owner_role="Software Engineer",
        objective=f"Objective for {task_id}",
        scope=[],
        inputs=[],
        outputs=[],
        acceptance_criteria=[],
        state=state,
        dependencies=dependencies or [],
    )


class TestTaskDAGValidation(unittest.TestCase):
    def setUp(self):
        self.dag = TaskDAG()

    def test_duplicate_task_id_rejection(self):
        t1 = make_task("t1")
        t2 = make_task("t1")  # Same ID
        self.dag.add_task(t1)
        with self.assertRaises(ValueError) as cm:
            self.dag.add_task(t2)
        self.assertIn("Duplicate task ID", str(cm.exception))

    def test_unknown_dependency_rejection(self):
        t1 = make_task("t1")
        t2 = make_task("t2", dependencies=["unknown"])
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        with self.assertRaises(ValueError) as cm:
            self.dag.validate()
        self.assertIn("depends on unknown task ID", str(cm.exception))

    def test_self_dependency_rejection(self):
        t1 = make_task("t1", dependencies=["t1"])
        self.dag.add_task(t1)
        with self.assertRaises(ValueError) as cm:
            self.dag.validate()
        self.assertIn("cannot depend on itself", str(cm.exception))

    def test_circular_dependency_detection(self):
        t1 = make_task("t1", dependencies=["t2"])
        t2 = make_task("t2", dependencies=["t1"])
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        with self.assertRaises(ValueError) as cm:
            self.dag.validate()
        self.assertIn("Circular dependency", str(cm.exception))

    def test_linear_dependency_graph_ready_tasks(self):
        t1 = make_task("t1")
        t2 = make_task("t2", dependencies=["t1"])
        t3 = make_task("t3", dependencies=["t2"])
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        self.dag.add_task(t3)

        # Initially only t1 is ready
        ready = self.dag.get_ready_tasks()
        self.assertEqual(len(ready), 1)
        self.assertEqual(ready[0].task_id, "t1")

        # Complete t1 -> t2 becomes ready
        t1.state = TaskState.COMPLETED
        ready = self.dag.get_ready_tasks()
        self.assertEqual(len(ready), 1)
        self.assertEqual(ready[0].task_id, "t2")

        # Complete t2 -> t3 becomes ready
        t2.state = TaskState.COMPLETED
        ready = self.dag.get_ready_tasks()
        self.assertEqual(len(ready), 1)
        self.assertEqual(ready[0].task_id, "t3")

    def test_independent_tasks_ready_immediately(self):
        t1 = make_task("t1")
        t2 = make_task("t2")
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        ready = self.dag.get_ready_tasks()
        self.assertEqual(set(r.task_id for r in ready), {"t1", "t2"})

    def test_multiple_prerequisites(self):
        t1 = make_task("t1")
        t2 = make_task("t2")
        t3 = make_task("t3", dependencies=["t1", "t2"])
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        self.dag.add_task(t3)

        # Initially t1 and t2 are ready (no deps)
        ready = self.dag.get_ready_tasks()
        self.assertEqual(set(r.task_id for r in ready), {"t1", "t2"})

        # Complete t1 and t2 -> t3 becomes ready
        t1.state = TaskState.COMPLETED
        t2.state = TaskState.COMPLETED
        ready = self.dag.get_ready_tasks()
        self.assertEqual(len(ready), 1)
        self.assertEqual(ready[0].task_id, "t3")

    def test_wavefront_scheduling_diamond(self):
        # t1 -> t2, t1 -> t3, t2 -> t4, t3 -> t4
        t1 = make_task("t1")
        t2 = make_task("t2", dependencies=["t1"])
        t3 = make_task("t3", dependencies=["t1"])
        t4 = make_task("t4", dependencies=["t2", "t3"])

        self.dag.add_task(t1)
        self.dag.add_task(t2)
        self.dag.add_task(t3)
        self.dag.add_task(t4)

        # Wavefront 1: only t1
        wavefront1 = self.dag.get_wavefront()
        self.assertEqual(set(w.task_id for w in wavefront1), {"t1"})

        # Mark t1 as completed
        t1.state = TaskState.COMPLETED

        # Wavefront 2: t2 and t3
        wavefront2 = self.dag.get_wavefront()
        self.assertEqual(set(w.task_id for w in wavefront2), {"t2", "t3"})

        # Mark t2 and t3 as completed
        t2.state = TaskState.COMPLETED
        t3.state = TaskState.COMPLETED

        # Wavefront 3: t4
        wavefront3 = self.dag.get_wavefront()
        self.assertEqual(set(w.task_id for w in wavefront3), {"t4"})

    def test_empty_dependency_graph(self):
        empty_dag = TaskDAG()
        # No tasks added, should be valid
        self.dag.add_task(make_task("t1"))
        # t1 has no deps so it is ready
        self.assertEqual(self.dag.get_ready_task_ids(), ["t1"])

    def test_persistence_across_repository_recreation(self):
        db_fd, db_path = tempfile.mkstemp(suffix=".db")
        try:
            repo1 = OEWRepository(db_path=db_path)
            t1 = make_task("t1")
            t2 = make_task("t2", dependencies=["t1"])
            repo1.save_task("proj", t1)
            repo1.save_task("proj", t2)

            # Recreate repo instance
            repo2 = OEWRepository(db_path=db_path)
            loaded = repo2.load_tasks("proj")
            self.assertEqual(loaded["t1"].dependencies, [])
            self.assertEqual(loaded["t2"].dependencies, ["t1"])
        finally:
            os.close(db_fd)
            os.remove(db_path)

    def test_backward_compatibility_without_dependencies(self):
        t1 = make_task("t1", dependencies=[])
        t2 = make_task("t2", dependencies=[])
        self.dag.add_task(t1)
        self.dag.add_task(t2)
        # Should not raise any errors
        self.assertEqual(len(self.dag.get_ready_tasks()), 2)

    def test_manager_get_ready_and_wavefront(self):
        # Use temporary database to avoid conflicts with default state
        db_fd, db_path = tempfile.mkstemp(suffix=".db")
        try:
            manager = EngineeringManager(repository=OEWRepository(db_path=db_path))
            manager.decompose_and_plan([
                {"task_id": "t1", "title": "T1", "dependencies": []},
                {"task_id": "t2", "title": "T2", "dependencies": ["t1"]},
                {"task_id": "t3", "title": "T3", "dependencies": ["t1"]},
            ])
            ready_ids = manager.get_ready_task_ids()
            self.assertEqual(set(ready_ids), {"t1"})
            wavefront = manager.get_wavefront()
            self.assertEqual(set(wavefront), {"t1"})

            # Mark t1 as completed
            manager.tasks["t1"].state = TaskState.COMPLETED
            manager.propagate_failures()
            ready_ids = manager.get_ready_task_ids()
            wavefront = manager.get_wavefront()
            self.assertEqual(set(ready_ids), {"t2", "t3"})
            self.assertEqual(set(wavefront), {"t2", "t3"})
        finally:
            os.close(db_fd)
            os.remove(db_path)

    def test_manager_execution_blocked_by_incomplete_prerequisite(self):
        # Use temporary database
        db_fd, db_path = tempfile.mkstemp(suffix=".db")
        try:
            adapter = MockOpenHandsAdapter(simulated_success=True)
            manager = EngineeringManager(repository=OEWRepository(db_path=db_path))
            manager.decompose_and_plan([
                {"task_id": "t1", "title": "Build", "owner_role": "Software Engineer", "objective": "build", "scope": [], "inputs": [], "outputs": [], "acceptance_criteria": []},
                {"task_id": "t2", "title": "Test", "owner_role": "Software Engineer", "objective": "test", "scope": [], "inputs": [], "outputs": [], "acceptance_criteria": [], "dependencies": ["t1"]},
            ])
            # t2 cannot run before t1 completes
            res = manager.execute_task("t2")
            self.assertFalse(res.success)
            self.assertIn("prerequisite", res.error.lower())
            # t1 executes fine
            res1 = manager.execute_task("t1")
            self.assertTrue(res1.success)
        finally:
            os.close(db_fd)
            os.remove(db_path)


class TestManagerIntegration(unittest.TestCase):
    def setUp(self):
        db_fd, db_path = tempfile.mkstemp(suffix=".db")
        self.db_fd = db_fd
        self.db_path = db_path
        self.manager = EngineeringManager(repository=OEWRepository(db_path=db_path))

    def tearDown(self):
        os.close(self.db_fd)
        os.remove(self.db_path)

    def test_manager_propagates_blocked_prerequisite(self):
        self.manager.decompose_and_plan([
            {"task_id": "t1", "title": "T1", "owner_role": "Software Engineer", "objective": "build", "scope": [], "dependencies": []},
            {"task_id": "t2", "title": "T2", "owner_role": "Software Engineer", "objective": "test", "scope": [], "dependencies": ["t1"]},
        ])
        # Block t1
        self.manager.transition_task("t1", TaskState.BLOCKED)
        self.manager.propagate_failures()
        self.assertEqual(self.manager.tasks["t2"].state, TaskState.BLOCKED)
        self.assertIsNotNone(self.manager.tasks["t2"].error_message)

    def test_manager_cancelled_dependency_propagation(self):
        self.manager.decompose_and_plan([
            {"task_id": "t1", "title": "T1", "owner_role": "Software Engineer", "objective": "build", "scope": [], "dependencies": []},
            {"task_id": "t2", "title": "T2", "owner_role": "Software Engineer", "objective": "test", "scope": [], "dependencies": ["t1"]},
        ])
        self.manager.transition_task("t1", TaskState.CANCELLED)
        self.manager.propagate_failures()
        self.assertEqual(self.manager.tasks["t2"].state, TaskState.BLOCKED)
        self.assertIsNotNone(self.manager.tasks["t2"].error_message)

    def test_decompose_and_plan_with_dependencies(self):
        self.manager.decompose_and_plan([
            {"task_id": "t1", "title": "T1", "dependencies": []},
            {"task_id": "t2", "title": "T2", "dependencies": ["t1"]},
            {"task_id": "t3", "title": "T3", "dependencies": ["t1", "t2"]},
        ])
        self.assertEqual(self.manager.tasks["t1"].dependencies, [])
        self.assertEqual(self.manager.tasks["t2"].dependencies, ["t1"])
        self.assertEqual(self.manager.tasks["t3"].dependencies, ["t1", "t2"])


if __name__ == "__main__":
    unittest.main()