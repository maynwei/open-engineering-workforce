"""
OEW Modular Persistence Layer using SQLite with MVP 4 QA Support
"""

import sqlite3
import json
import datetime
from typing import List, Dict, Any, Optional
from oew.models import TaskContract, TaskState, ApprovalRequest, ExecutionResult, QAFinding
from oew.registry import AgentProfile, WorkerInstance
from oew.models_registry import ModelConfig

class OEWRepository:
    """SQLite repository for durable OEW state persistence, QA findings, and recovery."""

    def __init__(self, db_path: str = "oew_state.db"):
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initialize SQLite database tables and migrations with transactions."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    project_id TEXT PRIMARY KEY,
                    context_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    project_id TEXT,
                    title TEXT,
                    owner_role TEXT,
                    objective TEXT,
                    scope_json TEXT,
                    inputs_json TEXT,
                    outputs_json TEXT,
                    acceptance_criteria_json TEXT,
                    state TEXT,
                    evidence_json TEXT,
                    retry_count INTEGER,
                    max_retries INTEGER,
                    assigned_worker TEXT,
                    error_message TEXT,
                    qa_revision_count INTEGER DEFAULT 0,
                    max_qa_revisions INTEGER DEFAULT 2,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Migration check for existing tasks table without qa columns
            try:
                cursor.execute("ALTER TABLE tasks ADD COLUMN qa_revision_count INTEGER DEFAULT 0")
            except Exception:
                pass
            try:
                cursor.execute("ALTER TABLE tasks ADD COLUMN max_qa_revisions INTEGER DEFAULT 2")
            except Exception:
                pass

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS qa_findings (
                    finding_id TEXT PRIMARY KEY,
                    task_id TEXT,
                    reviewer_role TEXT,
                    status TEXT,
                    explanation TEXT,
                    test_results_json TEXT,
                    criteria_checklist_json TEXT,
                    evidence_json TEXT,
                    implementation_reference TEXT,
                    timestamp TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (task_id) REFERENCES tasks (task_id)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS approvals (
                    request_id TEXT PRIMARY KEY,
                    action TEXT,
                    reason TEXT,
                    scope_json TEXT,
                    risks TEXT,
                    alternatives_json TEXT,
                    cost_impact TEXT,
                    approved INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS decision_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    message TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS checkpoints (
                    checkpoint_id TEXT PRIMARY KEY,
                    task_id TEXT,
                    state TEXT,
                    metadata_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS agent_profiles (
                    profile_id TEXT PRIMARY KEY,
                    role TEXT,
                    required_skills_json TEXT,
                    tool_permissions_json TEXT,
                    runtime_compatibility_json TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS worker_instances (
                    worker_id TEXT PRIMARY KEY,
                    profile_id TEXT,
                    assigned_model TEXT,
                    availability_status TEXT,
                    runtime_reference TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (profile_id) REFERENCES agent_profiles (profile_id)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS model_profiles (
                    model_id TEXT PRIMARY KEY,
                    provider TEXT,
                    context_length INTEGER,
                    reasoning_tier INTEGER,
                    supports_tool_calling INTEGER,
                    cost_tier TEXT,
                    supported_runtimes_json TEXT,
                    availability_status TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS task_dependencies (
                    task_id TEXT,
                    prerequisite_id TEXT,
                    PRIMARY KEY (task_id, prerequisite_id),
                    FOREIGN KEY (task_id) REFERENCES tasks (task_id),
                    FOREIGN KEY (prerequisite_id) REFERENCES tasks (task_id)
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def save_project(self, project_id: str, context: Dict[str, Any]):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO projects (project_id, context_json) VALUES (?, ?)",
                (project_id, json.dumps(context))
            )
            conn.commit()
        finally:
            conn.close()

    def load_project(self, project_id: str = "default-project") -> Dict[str, Any]:
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT context_json FROM projects WHERE project_id = ?", (project_id,))
            row = cursor.fetchone()
            if row and row["context_json"]:
                return json.loads(row["context_json"])
        finally:
            conn.close()
        return {}

    def save_agent_profile(self, profile: AgentProfile):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO agent_profiles (
                    profile_id, role, required_skills_json, tool_permissions_json, runtime_compatibility_json
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                profile.profile_id,
                profile.role,
                json.dumps(profile.required_skills),
                json.dumps(profile.tool_permissions),
                json.dumps(profile.runtime_compatibility)
            ))
            conn.commit()
        finally:
            conn.close()

    def load_agent_profiles(self) -> Dict[str, AgentProfile]:
        profiles = {}
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM agent_profiles")
            rows = cursor.fetchall()
            for row in rows:
                profile = AgentProfile(
                    profile_id=row["profile_id"],
                    role=row["role"],
                    required_skills=json.loads(row["required_skills_json"]),
                    tool_permissions=json.loads(row["tool_permissions_json"]),
                    runtime_compatibility=json.loads(row["runtime_compatibility_json"])
                )
                profiles[profile.profile_id] = profile
        finally:
            conn.close()
        return profiles

    def save_worker_instance(self, worker: WorkerInstance):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO worker_instances (
                    worker_id, profile_id, assigned_model, availability_status, runtime_reference
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                worker.worker_id,
                worker.profile_id,
                worker.assigned_model,
                worker.availability_status,
                worker.runtime_reference
            ))
            conn.commit()
        finally:
            conn.close()

    def load_worker_instances(self) -> Dict[str, WorkerInstance]:
        workers = {}
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM worker_instances")
            rows = cursor.fetchall()
            for row in rows:
                worker = WorkerInstance(
                    worker_id=row["worker_id"],
                    profile_id=row["profile_id"],
                    assigned_model=row["assigned_model"],
                    availability_status=row["availability_status"],
                    runtime_reference=row["runtime_reference"]
                )
                workers[worker.worker_id] = worker
        finally:
            conn.close()
        return workers

    def save_model_config(self, config: ModelConfig):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO model_profiles (
                    model_id, provider, context_length, reasoning_tier,
                    supports_tool_calling, cost_tier, supported_runtimes_json, availability_status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                config.model_id,
                config.provider,
                config.context_length,
                config.reasoning_tier,
                1 if config.supports_tool_calling else 0,
                config.cost_tier,
                json.dumps(config.supported_runtimes),
                config.availability_status
            ))
            conn.commit()
        finally:
            conn.close()

    def load_model_configs(self) -> Dict[str, ModelConfig]:
        models = {}
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM model_profiles")
            rows = cursor.fetchall()
            for row in rows:
                config = ModelConfig(
                    model_id=row["model_id"],
                    provider=row["provider"],
                    context_length=row["context_length"],
                    reasoning_tier=row["reasoning_tier"],
                    supports_tool_calling=bool(row["supports_tool_calling"]),
                    cost_tier=row["cost_tier"],
                    supported_runtimes=json.loads(row["supported_runtimes_json"]),
                    availability_status=row["availability_status"]
                )
                models[config.model_id] = config
        finally:
            conn.close()
        return models

    def save_qa_finding(self, finding: QAFinding):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO qa_findings (
                    finding_id, task_id, reviewer_role, status, explanation,
                    test_results_json, criteria_checklist_json, evidence_json,
                    implementation_reference, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                finding.finding_id,
                finding.task_id,
                finding.reviewer_role,
                finding.status,
                finding.explanation,
                json.dumps(finding.test_results),
                json.dumps(finding.criteria_checklist),
                json.dumps(finding.evidence),
                finding.implementation_reference,
                finding.timestamp
            ))
            conn.commit()
        finally:
            conn.close()

    def load_qa_findings(self, task_id: str) -> List[QAFinding]:
        findings = []
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM qa_findings WHERE task_id = ? ORDER BY created_at ASC", (task_id,))
            rows = cursor.fetchall()
            for row in rows:
                finding = QAFinding(
                    finding_id=row["finding_id"],
                    task_id=row["task_id"],
                    reviewer_role=row["reviewer_role"],
                    status=row["status"],
                    explanation=row["explanation"],
                    test_results=json.loads(row["test_results_json"]),
                    criteria_checklist=json.loads(row["criteria_checklist_json"]),
                    evidence=json.loads(row["evidence_json"]),
                    implementation_reference=row["implementation_reference"] or "",
                    timestamp=row["timestamp"] or ""
                )
                findings.append(finding)
        finally:
            conn.close()
        return findings

    def save_task(self, project_id: str, contract: TaskContract):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO tasks (
                    task_id, project_id, title, owner_role, objective,
                    scope_json, inputs_json, outputs_json, acceptance_criteria_json,
                    state, evidence_json, retry_count, max_retries, assigned_worker, error_message,
                    qa_revision_count, max_qa_revisions, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (
                contract.task_id,
                project_id,
                contract.title,
                contract.owner_role,
                contract.objective,
                json.dumps(contract.scope),
                json.dumps(contract.inputs),
                json.dumps(contract.outputs),
                json.dumps(contract.acceptance_criteria),
                contract.state.value,
                json.dumps(contract.evidence),
                contract.retry_count,
                contract.max_retries,
                contract.assigned_worker,
                contract.error_message,
                contract.qa_revision_count,
                contract.max_qa_revisions
            ))
            
            # Save associated QA findings
            for finding in contract.qa_findings:
                cursor.execute("""
                    INSERT OR REPLACE INTO qa_findings (
                        finding_id, task_id, reviewer_role, status, explanation,
                        test_results_json, criteria_checklist_json, evidence_json,
                        implementation_reference, timestamp
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    finding.finding_id,
                    contract.task_id,
                    finding.reviewer_role,
                    finding.status,
                    finding.explanation,
                    json.dumps(finding.test_results),
                    json.dumps(finding.criteria_checklist),
                    json.dumps(finding.evidence),
                    finding.implementation_reference,
                    finding.timestamp
                ))

            # Save task dependencies
            cursor.execute("DELETE FROM task_dependencies WHERE task_id = ?", (contract.task_id,))
            for prereq_id in contract.dependencies:
                cursor.execute("""
                    INSERT OR IGNORE INTO task_dependencies (task_id, prerequisite_id)
                    VALUES (?, ?)
                """, (contract.task_id, prereq_id))

            conn.commit()
        finally:
            conn.close()

    def load_tasks(self, project_id: str = "default-project") -> Dict[str, TaskContract]:
        tasks = {}
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM tasks WHERE project_id = ?", (project_id,))
            rows = cursor.fetchall()
            for row in rows:
                task_id = row["task_id"]
                qa_findings = self.load_qa_findings(task_id)
                cursor.execute("SELECT prerequisite_id FROM task_dependencies WHERE task_id = ?", (task_id,))
                dep_rows = cursor.fetchall()
                dependencies = [r["prerequisite_id"] for r in dep_rows]
                
                contract = TaskContract(
                    task_id=task_id,
                    title=row["title"],
                    owner_role=row["owner_role"],
                    objective=row["objective"],
                    scope=json.loads(row["scope_json"]),
                    inputs=json.loads(row["inputs_json"]),
                    outputs=json.loads(row["outputs_json"]),
                    acceptance_criteria=json.loads(row["acceptance_criteria_json"]),
                    state=TaskState(row["state"]),
                    evidence=json.loads(row["evidence_json"]),
                    retry_count=row["retry_count"],
                    max_retries=row["max_retries"],
                    assigned_worker=row["assigned_worker"],
                    error_message=row["error_message"],
                    qa_revision_count=row["qa_revision_count"] if "qa_revision_count" in row.keys() else 0,
                    max_qa_revisions=row["max_qa_revisions"] if "max_qa_revisions" in row.keys() else 2,
                    qa_findings=qa_findings,
                    dependencies=dependencies
                )
                tasks[task_id] = contract
        finally:
            conn.close()
        return tasks

    def save_approval(self, request: ApprovalRequest):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            appr_val = 1 if request.approved is True else (0 if request.approved is False else None)
            cursor.execute("""
                INSERT OR REPLACE INTO approvals (
                    request_id, action, reason, scope_json, risks, alternatives_json, cost_impact, approved
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                request.request_id,
                request.action,
                request.reason,
                json.dumps(request.scope),
                request.risks,
                json.dumps(request.alternatives),
                request.cost_impact,
                appr_val
            ))
            conn.commit()
        finally:
            conn.close()

    def load_approvals(self) -> Dict[str, ApprovalRequest]:
        approvals = {}
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM approvals")
            rows = cursor.fetchall()
            for row in rows:
                appr_val = row["approved"]
                approved = True if appr_val == 1 else (False if appr_val == 0 else None)
                req = ApprovalRequest(
                    request_id=row["request_id"],
                    action=row["action"],
                    reason=row["reason"],
                    scope=json.loads(row["scope_json"]),
                    risks=row["risks"],
                    alternatives=json.loads(row["alternatives_json"]),
                    cost_impact=row["cost_impact"],
                    approved=approved
                )
                approvals[req.request_id] = req
        finally:
            conn.close()
        return approvals

    def add_decision_log(self, message: str):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO decision_logs (message) VALUES (?)", (message,))
            conn.commit()
        finally:
            conn.close()

    def load_decision_logs(self) -> List[str]:
        logs = []
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT message FROM decision_logs ORDER BY id ASC")
            rows = cursor.fetchall()
            for row in rows:
                logs.append(row["message"])
        finally:
            conn.close()
        return logs

    def save_checkpoint(self, checkpoint_id: str, task_id: str, state: str, metadata: Dict[str, Any]):
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO checkpoints (checkpoint_id, task_id, state, metadata_json)
                VALUES (?, ?, ?, ?)
            """, (checkpoint_id, task_id, state, json.dumps(metadata)))
            conn.commit()
        finally:
            conn.close()

    def recover_interrupted_tasks(self) -> List[str]:
        """
        Recovery: Detect tasks left in 'In Progress' or 'QA Review' when application restarts.
        Mark uncertain tasks as requiring reconciliation.
        """
        recovered_task_ids = []
        conn = self._get_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT task_id FROM tasks WHERE state IN (?, ?)", (TaskState.IN_PROGRESS.value, TaskState.QA_REVIEW.value))
            rows = cursor.fetchall()
            for row in rows:
                task_id = row["task_id"]
                cursor.execute("""
                    UPDATE tasks SET state = ?, error_message = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = ?
                """, (TaskState.BLOCKED.value, "Interrupted by process restart during execution/QA; reconciliation required.", task_id))
                recovered_task_ids.append(task_id)
            conn.commit()
        finally:
            conn.close()
        return recovered_task_ids
