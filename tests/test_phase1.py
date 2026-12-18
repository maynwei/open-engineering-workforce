"""
Unit Tests for MVP 5 Phase 1: Workforce Registry and Model Registry
"""

import unittest
import tempfile
import os
from oew.registry import AgentProfile, WorkerInstance, WorkforceRegistry
from oew.models_registry import ModelConfig, ModelRegistry
from oew.persistence import OEWRepository

class TestPhase1Registries(unittest.TestCase):

    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.repo = OEWRepository(db_path=self.db_path)

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_profile_registration_and_retrieval(self):
        registry = WorkforceRegistry()
        profile = AgentProfile(
            profile_id="profile-se",
            role="Software Engineer",
            required_skills=["python", "sqlite"],
            tool_permissions=["file_read", "file_write"],
            runtime_compatibility=["openhands"]
        )
        registry.register_profile(profile)
        fetched = registry.get_profile("profile-se")
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.role, "Software Engineer")

        # Duplicate profile rejection
        with self.assertRaises(ValueError):
            registry.register_profile(profile)

    def test_worker_registration_and_validation(self):
        registry = WorkforceRegistry()
        profile = AgentProfile(
            profile_id="profile-qa",
            role="QA Engineer",
            required_skills=["testing"],
            tool_permissions=["file_read"],
            runtime_compatibility=["mock"]
        )
        registry.register_profile(profile)

        worker = WorkerInstance(
            worker_id="worker-qa-1",
            profile_id="profile-qa",
            assigned_model="gpt-oss-120b",
            availability_status="available"
        )
        registry.register_worker(worker)
        self.assertEqual(registry.get_worker("worker-qa-1").assigned_model, "gpt-oss-120b")

        # Unregistered profile validation error
        bad_worker = WorkerInstance(worker_id="worker-bad", profile_id="non-existent")
        with self.assertRaises(ValueError):
            registry.register_worker(bad_worker)

        # Duplicate worker rejection
        with self.assertRaises(ValueError):
            registry.register_worker(worker)

    def test_worker_availability_and_matching(self):
        registry = WorkforceRegistry()
        p1 = AgentProfile(profile_id="p1", role="Software Engineer", required_skills=["python"])
        p2 = AgentProfile(profile_id="p2", role="Software Engineer", required_skills=["python", "react"])
        registry.register_profile(p1)
        registry.register_profile(p2)

        w1 = WorkerInstance(worker_id="w1", profile_id="p1", availability_status="available")
        w2 = WorkerInstance(worker_id="w2", profile_id="p2", availability_status="busy")
        registry.register_worker(w1)
        registry.register_worker(w2)

        available_se = registry.find_available_workers(role="Software Engineer", required_skills=["python"])
        self.assertEqual(len(available_se), 1)
        self.assertEqual(available_se[0].worker_id, "w1")

        # Update status
        registry.update_worker_status("w1", "offline")
        self.assertEqual(len(registry.find_available_workers(role="Software Engineer")), 0)

    def test_model_registry_and_manual_assignment(self):
        m_reg = ModelRegistry()
        cfg = ModelConfig(
            model_id="gpt-oss-120b",
            provider="groq",
            context_length=128000,
            reasoning_tier=3,
            supports_tool_calling=True,
            cost_tier="standard"
        )
        m_reg.register_model(cfg)
        self.assertEqual(m_reg.get_model("gpt-oss-120b").provider, "groq")

        # Duplicate model rejection
        with self.assertRaises(ValueError):
            m_reg.register_model(cfg)

    def test_automatic_model_selection_and_fallback(self):
        m_reg = ModelRegistry()
        m_reg.register_model(ModelConfig(
            model_id="model-cheap",
            provider="p1",
            context_length=8192,
            reasoning_tier=1,
            cost_tier="economy"
        ))
        m_reg.register_model(ModelConfig(
            model_id="model-advanced",
            provider="p2",
            context_length=65536,
            reasoning_tier=3,
            cost_tier="standard"
        ))

        # Automatic selection matching advanced criteria
        selected = m_reg.select_model_automatically(min_context=16384, min_reasoning_tier=3)
        self.assertEqual(selected, "model-advanced")

        # Explicit fallback behavior
        fallback = m_reg.get_fallback_model("model-advanced", min_context=4096, min_reasoning_tier=1)
        self.assertEqual(fallback, "model-cheap")

    def test_persistence_across_repository_recreation(self):
        profile = AgentProfile(profile_id="p-persist", role="DevOps", required_skills=["docker"])
        worker = WorkerInstance(worker_id="w-persist", profile_id="p-persist", assigned_model="model-cheap")
        model_cfg = ModelConfig(model_id="model-cheap", provider="p1", context_length=8192, reasoning_tier=1)

        self.repo.save_agent_profile(profile)
        self.repo.save_worker_instance(worker)
        self.repo.save_model_config(model_cfg)

        # Recreate repo instance from same db file
        repo2 = OEWRepository(db_path=self.db_path)
        loaded_profiles = repo2.load_agent_profiles()
        loaded_workers = repo2.load_worker_instances()
        loaded_models = repo2.load_model_configs()

        self.assertIn("p-persist", loaded_profiles)
        self.assertIn("w-persist", loaded_workers)
        self.assertIn("model-cheap", loaded_models)
        self.assertEqual(loaded_workers["w-persist"].assigned_model, "model-cheap")

    def test_tool_permissions_validation(self):
        registry = WorkforceRegistry()
        profile = AgentProfile(
            profile_id="p-restricted",
            role="Developer",
            tool_permissions=["file_read"]
        )
        registry.register_profile(profile)
        worker = WorkerInstance(worker_id="w-restricted", profile_id="p-restricted")
        registry.register_worker(worker)

        # Allowed tool
        self.assertTrue(registry.validate_tool_permissions("w-restricted", ["file_read"]))

        # Disallowed tool should raise ValueError
        with self.assertRaises(ValueError):
            registry.validate_tool_permissions("w-restricted", ["file_write", "terminal_exec"])

if __name__ == "__main__":
    unittest.main()
