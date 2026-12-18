"""
OEW Core Data Models with MVP 4 Independent QA Support
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict, Any, Optional

class TaskState(str, Enum):
    PLANNED = "Planned"
    QUEUED = "Queued"
    IN_PROGRESS = "In Progress"
    REVIEW = "Review"
    QA_REVIEW = "QA Review"
    VERIFIED = "Verified"
    COMPLETED = "Completed"
    BLOCKED = "Blocked"
    REVISION_REQUIRED = "Revision Required"
    AWAITING_APPROVAL = "Awaiting Approval"
    CANCELLED = "Cancelled"

@dataclass
class QAFinding:
    finding_id: str
    task_id: str
    reviewer_role: str = "QA Engineer"
    status: str = "PASS"  # "PASS", "FAIL", "BLOCKED"
    explanation: str = ""
    test_results: List[str] = field(default_factory=list)
    criteria_checklist: Dict[str, bool] = field(default_factory=dict)
    evidence: List[str] = field(default_factory=list)
    implementation_reference: str = ""
    timestamp: str = ""

@dataclass
class TaskContract:
    task_id: str
    title: str
    owner_role: str
    objective: str
    scope: List[str]
    inputs: List[str]
    outputs: List[str]
    acceptance_criteria: List[str]
    state: TaskState = TaskState.PLANNED
    evidence: List[str] = field(default_factory=list)
    retry_count: int = 0
    max_retries: int = 2
    assigned_worker: Optional[str] = None
    error_message: Optional[str] = None
    qa_revision_count: int = 0
    max_qa_revisions: int = 2
    qa_findings: List[QAFinding] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)

@dataclass
class ApprovalRequest:
    request_id: str
    action: str
    reason: str
    scope: List[str]
    risks: str
    alternatives: List[str]
    cost_impact: str
    approved: Optional[bool] = None

@dataclass
class ExecutionResult:
    success: bool
    output: str
    evidence: List[str] = field(default_factory=list)
    error: Optional[str] = None
    is_transient: bool = False
    execution_reference: Optional[str] = None
