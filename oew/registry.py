"""
OEW Workforce Registry: Logical Agent Profiles and Physical Worker Instances
"""

import json
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class AgentProfile:
    profile_id: str
    role: str
    required_skills: List[str] = field(default_factory=list)
    tool_permissions: List[str] = field(default_factory=list)
    runtime_compatibility: List[str] = field(default_factory=list)

@dataclass
class WorkerInstance:
    worker_id: str
    profile_id: str
    assigned_model: Optional[str] = None
    availability_status: str = "available"  # "available", "busy", "offline"
    runtime_reference: Optional[str] = None

class WorkforceRegistry:
    """
    Manages logical AgentProfiles and physical WorkerInstances, enforcing profile
    validity, duplicate rejection, and capability constraints.
    """

    def __init__(self):
        self.profiles: Dict[str, AgentProfile] = {}
        self.workers: Dict[str, WorkerInstance] = {}

    def register_profile(self, profile: AgentProfile):
        if profile.profile_id in self.profiles:
            raise ValueError(f"AgentProfile with ID '{profile.profile_id}' already registered.")
        self.profiles[profile.profile_id] = profile

    def register_worker(self, worker: WorkerInstance):
        if worker.worker_id in self.workers:
            raise ValueError(f"WorkerInstance with ID '{worker.worker_id}' already registered.")
        if worker.profile_id not in self.profiles:
            raise ValueError(f"Cannot register worker '{worker.worker_id}': Profile ID '{worker.profile_id}' does not exist.")
        self.workers[worker.worker_id] = worker

    def get_profile(self, profile_id: str) -> Optional[AgentProfile]:
        return self.profiles.get(profile_id)

    def get_worker(self, worker_id: str) -> Optional[WorkerInstance]:
        return self.workers.get(worker_id)

    def find_available_workers(self, role: Optional[str] = None, required_skills: Optional[List[str]] = None) -> List[WorkerInstance]:
        available = []
        for worker in self.workers.values():
            if worker.availability_status != "available":
                continue
            profile = self.get_profile(worker.profile_id)
            if not profile:
                continue
            if role and profile.role.lower() != role.lower():
                continue
            if required_skills:
                # Check if worker's profile contains all required skills
                if not all(skill.lower() in [s.lower() for s in profile.required_skills] for skill in required_skills):
                    continue
            available.append(worker)
        return available

    def update_worker_status(self, worker_id: str, status: str):
        if worker_id not in self.workers:
            raise ValueError(f"Worker instance '{worker_id}' not found.")
        if status not in ("available", "busy", "offline"):
            raise ValueError(f"Invalid availability status: '{status}'.")
        self.workers[worker_id].availability_status = status

    def validate_tool_permissions(self, worker_id: str, requested_tools: List[str]) -> bool:
        """
        Ensure a worker never exceeds its profile's tool permissions.
        Raises ValueError if any requested tool is not permitted.
        """
        worker = self.get_worker(worker_id)
        if not worker:
            raise ValueError(f"Worker '{worker_id}' not found.")
        profile = self.get_profile(worker.profile_id)
        if not profile:
            raise ValueError(f"Profile '{worker.profile_id}' not found for worker '{worker_id}'.")
        allowed = set(t.lower() for t in profile.tool_permissions)
        for tool in requested_tools:
            if tool.lower() not in allowed:
                raise ValueError(f"Worker '{worker_id}' (profile '{profile.profile_id}') lacks permission for tool '{tool}'.")
        return True
