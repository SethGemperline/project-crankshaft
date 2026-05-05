from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


# ============================================================
# PROJECT CRANKSHAFT V4.10
# PARENT ORCHESTRATION SKELETON + ROLLUP
# ============================================================
#
# Purpose:
# - Represent a parent orchestration unit above the current live worker triad.
# - Represent child work assignments under that parent.
# - Track simple parent/child assignment states.
# - Record accepted child result summaries.
# - Produce compact parent-facing rollups.
#
# Boundary:
# - This does NOT create live multi-triad execution.
# - This does NOT spawn child triads.
# - This does NOT route work autonomously.
# - This does NOT mutate ObjectiveTree.
# - This does NOT mutate RuntimeTopology.
# - This does NOT run Microcycle.
# - This does NOT replace Completion.
# - This does NOT give Judgment control authority.
# - This does NOT redraw the center map.
#
# V4.10 question:
#   Can Project Crankshaft represent a parent objective with child work
#   assignments and compact upward rollups before those assignments become
#   executable through multiple live triads?


PARENT_ORCHESTRATION_VERSION = "v4_10_parent_orchestration_skeleton"


# ============================================================
# PARENT STATES
# ============================================================

PARENT_ORCHESTRATION_STATUS_DRAFT = "draft"
PARENT_ORCHESTRATION_STATUS_ACTIVE = "active"
PARENT_ORCHESTRATION_STATUS_REVIEW_NEEDED = "review_needed"
PARENT_ORCHESTRATION_STATUS_COMPLETE = "complete"
PARENT_ORCHESTRATION_STATUS_BLOCKED = "blocked"

_ALLOWED_PARENT_STATUSES = {
    PARENT_ORCHESTRATION_STATUS_DRAFT,
    PARENT_ORCHESTRATION_STATUS_ACTIVE,
    PARENT_ORCHESTRATION_STATUS_REVIEW_NEEDED,
    PARENT_ORCHESTRATION_STATUS_COMPLETE,
    PARENT_ORCHESTRATION_STATUS_BLOCKED,
}

_ALLOWED_PARENT_TRANSITIONS = {
    PARENT_ORCHESTRATION_STATUS_DRAFT: {
        PARENT_ORCHESTRATION_STATUS_ACTIVE,
        PARENT_ORCHESTRATION_STATUS_BLOCKED,
    },
    PARENT_ORCHESTRATION_STATUS_ACTIVE: {
        PARENT_ORCHESTRATION_STATUS_REVIEW_NEEDED,
        PARENT_ORCHESTRATION_STATUS_COMPLETE,
        PARENT_ORCHESTRATION_STATUS_BLOCKED,
    },
    PARENT_ORCHESTRATION_STATUS_REVIEW_NEEDED: {
        PARENT_ORCHESTRATION_STATUS_ACTIVE,
        PARENT_ORCHESTRATION_STATUS_COMPLETE,
        PARENT_ORCHESTRATION_STATUS_BLOCKED,
    },
    PARENT_ORCHESTRATION_STATUS_COMPLETE: set(),
    PARENT_ORCHESTRATION_STATUS_BLOCKED: {
        PARENT_ORCHESTRATION_STATUS_DRAFT,
        PARENT_ORCHESTRATION_STATUS_ACTIVE,
    },
}


# ============================================================
# CHILD ASSIGNMENT STATES
# ============================================================

CHILD_ASSIGNMENT_STATUS_PROPOSED = "proposed"
CHILD_ASSIGNMENT_STATUS_READY = "ready"
CHILD_ASSIGNMENT_STATUS_ACTIVE = "active"
CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING = "review_pending"
CHILD_ASSIGNMENT_STATUS_COMPLETE = "complete"
CHILD_ASSIGNMENT_STATUS_BLOCKED = "blocked"

_ALLOWED_CHILD_ASSIGNMENT_STATUSES = {
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
}

_ALLOWED_CHILD_ASSIGNMENT_TRANSITIONS = {
    CHILD_ASSIGNMENT_STATUS_PROPOSED: {
        CHILD_ASSIGNMENT_STATUS_READY,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        CHILD_ASSIGNMENT_STATUS_BLOCKED,
    },
    CHILD_ASSIGNMENT_STATUS_READY: {
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
        CHILD_ASSIGNMENT_STATUS_BLOCKED,
    },
    CHILD_ASSIGNMENT_STATUS_ACTIVE: {
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        CHILD_ASSIGNMENT_STATUS_BLOCKED,
    },
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING: {
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        CHILD_ASSIGNMENT_STATUS_BLOCKED,
    },
    CHILD_ASSIGNMENT_STATUS_COMPLETE: set(),
    CHILD_ASSIGNMENT_STATUS_BLOCKED: {
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
        CHILD_ASSIGNMENT_STATUS_READY,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
    },
}


# ============================================================
# CHILD RESULT SUMMARY STATES
# ============================================================

CHILD_RESULT_SUMMARY_STATUS_ACCEPTED = "accepted"

_ALLOWED_CHILD_RESULT_SUMMARY_STATUSES = {
    CHILD_RESULT_SUMMARY_STATUS_ACCEPTED,
}


# ============================================================
# ROLLUP RECOMMENDED ACTIONS
# ============================================================

PARENT_ROLLUP_ACTION_CREATE_CHILD_ASSIGNMENTS = "create_child_assignments"
PARENT_ROLLUP_ACTION_REVIEW_BLOCKED_CHILDREN = "review_blocked_child_assignments"
PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS = "review_pending_child_outputs"
PARENT_ROLLUP_ACTION_MONITOR_ACTIVE_CHILDREN = "monitor_active_child_assignments"
PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY = "parent_review_ready"
PARENT_ROLLUP_ACTION_START_READY_CHILD = "start_ready_child_assignment"
PARENT_ROLLUP_ACTION_PROMOTE_OR_START_NEXT_CHILD = "promote_or_start_next_child_assignment"
PARENT_ROLLUP_ACTION_REVIEW_PARENT_STATE = "review_parent_orchestration_state"


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class OrchestrationStateChange:
    from_state: str
    to_state: str
    reason: str = ""
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ChildWorkAssignment:
    """
    One child slice of a parent objective.

    In V4.10.0 this is structure only.
    Later V4.10 bridge layers can convert this into a RuntimeTask.
    """

    assignment_id: str
    parent_unit_ref: str

    label: str
    objective_ref: str
    runtime_target_ref: str

    instructions: str
    scope_notes: str = ""

    status: str = CHILD_ASSIGNMENT_STATUS_PROPOSED

    runtime_task_ref: Optional[str] = None
    accepted_output_artifact_path: str = ""
    result_summary_ref: Optional[str] = None

    blocked_reason: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    state_history: List[OrchestrationStateChange] = field(default_factory=list)

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ChildResultSummary:
    """
    Compact upward result from a completed child assignment.

    This is not a full report/packet dump.
    It is the parent-facing summary of accepted child work.
    """

    result_summary_id: str
    assignment_ref: str
    parent_unit_ref: str

    label: str
    summary_text: str

    runtime_task_ref: Optional[str] = None
    artifact_path: str = ""
    operator_decision_ref: Optional[str] = None

    status: str = CHILD_RESULT_SUMMARY_STATUS_ACCEPTED

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentOrchestrationUnit:
    """
    Parent coordination object above one or more child work assignments.

    This is deliberately not a normal Planner / Producer / Reviewer triad.
    It coordinates child work; it does not directly act as the worker triad.
    """

    parent_unit_id: str
    label: str
    parent_objective_ref: str

    status: str = PARENT_ORCHESTRATION_STATUS_DRAFT

    child_assignments: List[ChildWorkAssignment] = field(default_factory=list)
    child_result_summaries: List[ChildResultSummary] = field(default_factory=list)

    notes: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    state_history: List[OrchestrationStateChange] = field(default_factory=list)

    orchestration_version: str = PARENT_ORCHESTRATION_VERSION
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentRollupChildSummary:
    assignment_ref: str
    label: str
    status: str
    objective_ref: str
    runtime_target_ref: str

    runtime_task_ref: Optional[str] = None
    artifact_path: str = ""
    result_summary_ref: Optional[str] = None
    summary_text: str = ""
    blocked_reason: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentOrchestrationRollup:
    rollup_id: str
    parent_unit_ref: str
    parent_label: str
    parent_status: str

    total_child_count: int
    proposed_count: int
    ready_count: int
    active_count: int
    review_pending_count: int
    complete_count: int
    blocked_count: int

    child_summaries: List[ParentRollupChildSummary] = field(default_factory=list)

    recommended_next_operator_action: str = PARENT_ROLLUP_ACTION_REVIEW_PARENT_STATE
    rollup_summary: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentOrchestrationValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ParentOrchestrationValidationResult:
    is_valid: bool
    checks: List[ParentOrchestrationValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# ID / TEXT HELPERS
# ============================================================

def make_parent_unit_id() -> str:
    return f"parent_unit_{uuid.uuid4().hex[:8]}"


def make_child_assignment_id() -> str:
    return f"child_assignment_{uuid.uuid4().hex[:8]}"


def make_child_result_summary_id() -> str:
    return f"child_result_{uuid.uuid4().hex[:8]}"


def make_parent_rollup_id() -> str:
    return f"parent_rollup_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 220) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        if value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result


def _add_check(
    checks: List[ParentOrchestrationValidationCheck],
    *,
    check_name: str,
    passed: bool,
    notes: str = "",
) -> None:
    checks.append(
        ParentOrchestrationValidationCheck(
            check_name=check_name,
            passed=passed,
            notes=notes,
        )
    )


# ============================================================
# CREATION HELPERS
# ============================================================

def create_parent_orchestration_unit(
    *,
    label: str,
    parent_objective_ref: str,
    notes: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> ParentOrchestrationUnit:
    label = _clean_text(label)
    parent_objective_ref = _clean_text(parent_objective_ref)

    if not label:
        raise ValueError("ParentOrchestrationUnit label cannot be empty.")

    if not parent_objective_ref:
        raise ValueError(
            "ParentOrchestrationUnit parent_objective_ref cannot be empty."
        )

    return ParentOrchestrationUnit(
        parent_unit_id=make_parent_unit_id(),
        label=label,
        parent_objective_ref=parent_objective_ref,
        notes=_clean_text(notes),
        metadata=metadata or {},
    )


def add_child_work_assignment(
    parent_unit: ParentOrchestrationUnit,
    *,
    label: str,
    objective_ref: str,
    runtime_target_ref: str,
    instructions: str,
    scope_notes: str = "",
    status: str = CHILD_ASSIGNMENT_STATUS_PROPOSED,
    metadata: Optional[Dict[str, Any]] = None,
) -> ChildWorkAssignment:
    label = _clean_text(label)
    objective_ref = _clean_text(objective_ref)
    runtime_target_ref = _clean_text(runtime_target_ref)
    instructions = _clean_text(instructions)
    status = _ensure_allowed_child_assignment_status(status)

    if not label:
        raise ValueError("ChildWorkAssignment label cannot be empty.")

    if not objective_ref:
        raise ValueError("ChildWorkAssignment objective_ref cannot be empty.")

    if not runtime_target_ref:
        raise ValueError("ChildWorkAssignment runtime_target_ref cannot be empty.")

    if not instructions:
        raise ValueError("ChildWorkAssignment instructions cannot be empty.")

    assignment = ChildWorkAssignment(
        assignment_id=make_child_assignment_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref=runtime_target_ref,
        instructions=instructions,
        scope_notes=_clean_text(scope_notes),
        status=status,
        metadata=metadata or {},
    )

    parent_unit.child_assignments.append(assignment)
    parent_unit.updated_at = datetime.utcnow().isoformat()

    return assignment


# ============================================================
# LOOKUP HELPERS
# ============================================================

def get_child_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> Optional[ChildWorkAssignment]:
    assignment_id = _clean_text(assignment_id)

    for assignment in parent_unit.child_assignments:
        if assignment.assignment_id == assignment_id:
            return assignment

    return None


def require_child_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> ChildWorkAssignment:
    assignment = get_child_assignment(parent_unit, assignment_id)

    if assignment is None:
        raise KeyError(f"No child assignment found: {assignment_id}")

    return assignment


def get_child_assignments_by_status(
    parent_unit: ParentOrchestrationUnit,
    status: str,
) -> List[ChildWorkAssignment]:
    status = _ensure_allowed_child_assignment_status(status)

    return [
        assignment
        for assignment in parent_unit.child_assignments
        if assignment.status == status
    ]


def get_child_assignment_refs(
    parent_unit: ParentOrchestrationUnit,
) -> List[str]:
    return [
        assignment.assignment_id
        for assignment in parent_unit.child_assignments
    ]


def get_child_result_summary(
    parent_unit: ParentOrchestrationUnit,
    result_summary_id: str,
) -> Optional[ChildResultSummary]:
    result_summary_id = _clean_text(result_summary_id)

    for summary in parent_unit.child_result_summaries:
        if summary.result_summary_id == result_summary_id:
            return summary

    return None


def get_child_result_summaries_for_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> List[ChildResultSummary]:
    assignment_id = _clean_text(assignment_id)

    return [
        summary
        for summary in parent_unit.child_result_summaries
        if summary.assignment_ref == assignment_id
    ]


def get_latest_child_result_summary_for_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> Optional[ChildResultSummary]:
    summaries = get_child_result_summaries_for_assignment(
        parent_unit,
        assignment_id,
    )

    if not summaries:
        return None

    return summaries[-1]


# ============================================================
# STATE HELPERS
# ============================================================

def _ensure_allowed_parent_status(status: str) -> str:
    status = _clean_text(status)

    if status not in _ALLOWED_PARENT_STATUSES:
        raise ValueError(
            f"Unsupported parent orchestration status: {status}. "
            f"Allowed: {sorted(_ALLOWED_PARENT_STATUSES)}"
        )

    return status


def _ensure_allowed_child_assignment_status(status: str) -> str:
    status = _clean_text(status)

    if status not in _ALLOWED_CHILD_ASSIGNMENT_STATUSES:
        raise ValueError(
            f"Unsupported child assignment status: {status}. "
            f"Allowed: {sorted(_ALLOWED_CHILD_ASSIGNMENT_STATUSES)}"
        )

    return status


def _ensure_allowed_child_result_summary_status(status: str) -> str:
    status = _clean_text(status)

    if status not in _ALLOWED_CHILD_RESULT_SUMMARY_STATUSES:
        raise ValueError(
            f"Unsupported child result summary status: {status}. "
            f"Allowed: {sorted(_ALLOWED_CHILD_RESULT_SUMMARY_STATUSES)}"
        )

    return status


def transition_parent_orchestration_status(
    parent_unit: ParentOrchestrationUnit,
    new_status: str,
    *,
    reason: str = "",
) -> ParentOrchestrationUnit:
    new_status = _ensure_allowed_parent_status(new_status)

    old_status = parent_unit.status

    if old_status == new_status:
        return parent_unit

    allowed_next = _ALLOWED_PARENT_TRANSITIONS.get(old_status, set())

    if new_status not in allowed_next:
        raise ValueError(
            f"Invalid parent orchestration transition: {old_status} -> {new_status}"
        )

    parent_unit.status = new_status
    parent_unit.updated_at = datetime.utcnow().isoformat()
    parent_unit.state_history.append(
        OrchestrationStateChange(
            from_state=old_status,
            to_state=new_status,
            reason=_clean_text(reason),
        )
    )

    return parent_unit


def transition_child_assignment_status(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    new_status: str,
    *,
    reason: str = "",
) -> ChildWorkAssignment:
    assignment = require_child_assignment(parent_unit, assignment_id)
    new_status = _ensure_allowed_child_assignment_status(new_status)

    old_status = assignment.status

    if old_status == new_status:
        return assignment

    allowed_next = _ALLOWED_CHILD_ASSIGNMENT_TRANSITIONS.get(old_status, set())

    if new_status not in allowed_next:
        raise ValueError(
            f"Invalid child assignment transition: {old_status} -> {new_status}"
        )

    assignment.status = new_status
    assignment.updated_at = datetime.utcnow().isoformat()
    assignment.state_history.append(
        OrchestrationStateChange(
            from_state=old_status,
            to_state=new_status,
            reason=_clean_text(reason),
        )
    )

    parent_unit.updated_at = datetime.utcnow().isoformat()

    return assignment


def block_child_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    *,
    blocked_reason: str,
) -> ChildWorkAssignment:
    assignment = transition_child_assignment_status(
        parent_unit,
        assignment_id,
        CHILD_ASSIGNMENT_STATUS_BLOCKED,
        reason=_clean_text(blocked_reason) or "Child assignment blocked.",
    )

    assignment.blocked_reason = _clean_text(blocked_reason)
    assignment.updated_at = datetime.utcnow().isoformat()
    parent_unit.updated_at = datetime.utcnow().isoformat()

    return assignment


def attach_runtime_task_ref_to_child_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    *,
    runtime_task_ref: str,
) -> ChildWorkAssignment:
    """
    Attach a RuntimeTask reference to a child assignment.

    V4.10.0 does not create or run RuntimeTask objects yet.
    This is metadata plumbing for the later bridge layer.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)

    runtime_task_ref = _clean_text(runtime_task_ref)

    if not runtime_task_ref:
        raise ValueError("runtime_task_ref cannot be empty.")

    assignment.runtime_task_ref = runtime_task_ref
    assignment.updated_at = datetime.utcnow().isoformat()
    parent_unit.updated_at = datetime.utcnow().isoformat()

    return assignment


def attach_output_artifact_path_to_child_assignment(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    *,
    accepted_output_artifact_path: str,
) -> ChildWorkAssignment:
    """
    Attach an accepted output artifact path to a child assignment.

    V4.9.1 handles output saving.
    This helper only records the path after another layer creates it.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)

    accepted_output_artifact_path = _clean_text(accepted_output_artifact_path)

    if not accepted_output_artifact_path:
        raise ValueError("accepted_output_artifact_path cannot be empty.")

    assignment.accepted_output_artifact_path = accepted_output_artifact_path
    assignment.updated_at = datetime.utcnow().isoformat()
    parent_unit.updated_at = datetime.utcnow().isoformat()

    return assignment


# ============================================================
# RESULT SUMMARY / ROLLUP HELPERS
# ============================================================

def record_child_result_summary(
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    *,
    summary_text: str,
    artifact_path: str = "",
    runtime_task_ref: Optional[str] = None,
    operator_decision_ref: Optional[str] = None,
    status: str = CHILD_RESULT_SUMMARY_STATUS_ACCEPTED,
    metadata: Optional[Dict[str, Any]] = None,
) -> ChildResultSummary:
    """
    Record the compact parent-facing result for a completed child assignment.

    V4.10.1 rule:
    result summaries are for accepted/complete child work only.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)
    status = _ensure_allowed_child_result_summary_status(status)

    summary_text = _clean_text(summary_text)
    artifact_path = _clean_text(artifact_path)
    runtime_task_ref = _clean_text(runtime_task_ref) or assignment.runtime_task_ref
    operator_decision_ref = _clean_text(operator_decision_ref) or None

    if assignment.status != CHILD_ASSIGNMENT_STATUS_COMPLETE:
        raise ValueError(
            "Child result summary can only be recorded for complete child assignments. "
            f"Current assignment status: {assignment.status}"
        )

    if not summary_text:
        raise ValueError("Child result summary_text cannot be empty.")

    if runtime_task_ref:
        assignment.runtime_task_ref = runtime_task_ref

    if artifact_path:
        assignment.accepted_output_artifact_path = artifact_path

    summary = ChildResultSummary(
        result_summary_id=make_child_result_summary_id(),
        assignment_ref=assignment.assignment_id,
        parent_unit_ref=parent_unit.parent_unit_id,
        label=assignment.label,
        summary_text=summary_text,
        runtime_task_ref=runtime_task_ref or None,
        artifact_path=artifact_path,
        operator_decision_ref=operator_decision_ref,
        status=status,
        metadata=metadata or {},
    )

    parent_unit.child_result_summaries.append(summary)

    assignment.result_summary_ref = summary.result_summary_id
    assignment.updated_at = datetime.utcnow().isoformat()
    parent_unit.updated_at = datetime.utcnow().isoformat()

    return summary


def build_parent_orchestration_rollup(
    parent_unit: ParentOrchestrationUnit,
    *,
    metadata: Optional[Dict[str, Any]] = None,
) -> ParentOrchestrationRollup:
    counts = _build_child_status_counts(parent_unit)

    child_summaries = [
        _build_rollup_child_summary(parent_unit, assignment)
        for assignment in parent_unit.child_assignments
    ]

    recommended_action = _derive_parent_rollup_recommended_action(
        total_child_count=len(parent_unit.child_assignments),
        proposed_count=counts.get(CHILD_ASSIGNMENT_STATUS_PROPOSED, 0),
        ready_count=counts.get(CHILD_ASSIGNMENT_STATUS_READY, 0),
        active_count=counts.get(CHILD_ASSIGNMENT_STATUS_ACTIVE, 0),
        review_pending_count=counts.get(CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING, 0),
        complete_count=counts.get(CHILD_ASSIGNMENT_STATUS_COMPLETE, 0),
        blocked_count=counts.get(CHILD_ASSIGNMENT_STATUS_BLOCKED, 0),
    )

    rollup_summary = _build_parent_rollup_summary_text(
        parent_unit=parent_unit,
        counts=counts,
        recommended_action=recommended_action,
    )

    return ParentOrchestrationRollup(
        rollup_id=make_parent_rollup_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_label=parent_unit.label,
        parent_status=parent_unit.status,
        total_child_count=len(parent_unit.child_assignments),
        proposed_count=counts.get(CHILD_ASSIGNMENT_STATUS_PROPOSED, 0),
        ready_count=counts.get(CHILD_ASSIGNMENT_STATUS_READY, 0),
        active_count=counts.get(CHILD_ASSIGNMENT_STATUS_ACTIVE, 0),
        review_pending_count=counts.get(CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING, 0),
        complete_count=counts.get(CHILD_ASSIGNMENT_STATUS_COMPLETE, 0),
        blocked_count=counts.get(CHILD_ASSIGNMENT_STATUS_BLOCKED, 0),
        child_summaries=child_summaries,
        recommended_next_operator_action=recommended_action,
        rollup_summary=rollup_summary,
        metadata=metadata or {},
    )


def _build_rollup_child_summary(
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
) -> ParentRollupChildSummary:
    result_summary = get_latest_child_result_summary_for_assignment(
        parent_unit,
        assignment.assignment_id,
    )

    summary_text = ""

    if result_summary is not None:
        summary_text = result_summary.summary_text
    elif assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE:
        summary_text = "Complete child assignment has no recorded result summary yet."
    elif assignment.status == CHILD_ASSIGNMENT_STATUS_BLOCKED:
        summary_text = f"Blocked: {assignment.blocked_reason or 'no blocked reason recorded'}"
    elif assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING:
        summary_text = "Child output is waiting for operator review."
    elif assignment.status == CHILD_ASSIGNMENT_STATUS_ACTIVE:
        summary_text = "Child assignment is currently active."
    elif assignment.status == CHILD_ASSIGNMENT_STATUS_READY:
        summary_text = "Child assignment is ready to run."
    else:
        summary_text = "Child assignment is proposed but not started."

    return ParentRollupChildSummary(
        assignment_ref=assignment.assignment_id,
        label=assignment.label,
        status=assignment.status,
        objective_ref=assignment.objective_ref,
        runtime_target_ref=assignment.runtime_target_ref,
        runtime_task_ref=assignment.runtime_task_ref,
        artifact_path=(
            result_summary.artifact_path
            if result_summary is not None and result_summary.artifact_path
            else assignment.accepted_output_artifact_path
        ),
        result_summary_ref=(
            result_summary.result_summary_id
            if result_summary is not None
            else assignment.result_summary_ref
        ),
        summary_text=summary_text,
        blocked_reason=assignment.blocked_reason,
    )


def _derive_parent_rollup_recommended_action(
    *,
    total_child_count: int,
    proposed_count: int,
    ready_count: int,
    active_count: int,
    review_pending_count: int,
    complete_count: int,
    blocked_count: int,
) -> str:
    if total_child_count == 0:
        return PARENT_ROLLUP_ACTION_CREATE_CHILD_ASSIGNMENTS

    if blocked_count > 0:
        return PARENT_ROLLUP_ACTION_REVIEW_BLOCKED_CHILDREN

    if review_pending_count > 0:
        return PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS

    if active_count > 0:
        return PARENT_ROLLUP_ACTION_MONITOR_ACTIVE_CHILDREN

    if complete_count == total_child_count:
        return PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY

    if ready_count > 0:
        return PARENT_ROLLUP_ACTION_START_READY_CHILD

    if proposed_count > 0:
        return PARENT_ROLLUP_ACTION_PROMOTE_OR_START_NEXT_CHILD

    return PARENT_ROLLUP_ACTION_REVIEW_PARENT_STATE


def _build_parent_rollup_summary_text(
    *,
    parent_unit: ParentOrchestrationUnit,
    counts: Dict[str, int],
    recommended_action: str,
) -> str:
    return (
        f"{parent_unit.label}: {len(parent_unit.child_assignments)} child assignment(s); "
        f"complete={counts.get(CHILD_ASSIGNMENT_STATUS_COMPLETE, 0)}, "
        f"active={counts.get(CHILD_ASSIGNMENT_STATUS_ACTIVE, 0)}, "
        f"review_pending={counts.get(CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING, 0)}, "
        f"blocked={counts.get(CHILD_ASSIGNMENT_STATUS_BLOCKED, 0)}. "
        f"Recommended action: {recommended_action}."
    )


# ============================================================
# VALIDATION
# ============================================================

def validate_parent_orchestration_unit(
    parent_unit: ParentOrchestrationUnit,
) -> ParentOrchestrationValidationResult:
    checks: List[ParentOrchestrationValidationCheck] = []
    warning_flags: List[str] = []

    _add_check(
        checks,
        check_name="parent_unit_has_id",
        passed=bool(_clean_text(parent_unit.parent_unit_id)),
        notes=f"parent_unit_id={parent_unit.parent_unit_id}",
    )

    _add_check(
        checks,
        check_name="parent_unit_has_label",
        passed=bool(_clean_text(parent_unit.label)),
        notes=f"label={parent_unit.label}",
    )

    _add_check(
        checks,
        check_name="parent_unit_has_parent_objective_ref",
        passed=bool(_clean_text(parent_unit.parent_objective_ref)),
        notes=f"parent_objective_ref={parent_unit.parent_objective_ref}",
    )

    parent_status_supported = parent_unit.status in _ALLOWED_PARENT_STATUSES
    _add_check(
        checks,
        check_name="parent_unit_status_supported",
        passed=parent_status_supported,
        notes=f"status={parent_unit.status}",
    )

    if not parent_status_supported:
        warning_flags.append("unsupported_parent_status")

    assignment_ids = [
        assignment.assignment_id
        for assignment in parent_unit.child_assignments
    ]

    duplicate_assignment_ids = sorted(
        {
            assignment_id
            for assignment_id in assignment_ids
            if assignment_ids.count(assignment_id) > 1
        }
    )

    _add_check(
        checks,
        check_name="child_assignment_ids_unique",
        passed=not duplicate_assignment_ids,
        notes=f"duplicates={duplicate_assignment_ids if duplicate_assignment_ids else 'none'}",
    )

    if duplicate_assignment_ids:
        warning_flags.append("duplicate_child_assignment_ids")

    for assignment in parent_unit.child_assignments:
        _validate_child_assignment_against_parent(
            parent_unit,
            assignment,
            checks,
            warning_flags,
        )

    result_summary_ids = [
        summary.result_summary_id
        for summary in parent_unit.child_result_summaries
    ]

    duplicate_result_summary_ids = sorted(
        {
            summary_id
            for summary_id in result_summary_ids
            if result_summary_ids.count(summary_id) > 1
        }
    )

    _add_check(
        checks,
        check_name="child_result_summary_ids_unique",
        passed=not duplicate_result_summary_ids,
        notes=f"duplicates={duplicate_result_summary_ids if duplicate_result_summary_ids else 'none'}",
    )

    if duplicate_result_summary_ids:
        warning_flags.append("duplicate_child_result_summary_ids")

    for summary in parent_unit.child_result_summaries:
        _validate_child_result_summary_against_parent(
            parent_unit,
            summary,
            checks,
            warning_flags,
        )

    failed_checks = [check for check in checks if not check.passed]

    return ParentOrchestrationValidationResult(
        is_valid=not failed_checks,
        checks=checks,
        warning_flags=_unique_strings(warning_flags),
    )


def _validate_child_assignment_against_parent(
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
    checks: List[ParentOrchestrationValidationCheck],
    warning_flags: List[str],
) -> None:
    assignment_label = assignment.assignment_id or "unknown_assignment"

    _add_check(
        checks,
        check_name=f"child_has_id:{assignment_label}",
        passed=bool(_clean_text(assignment.assignment_id)),
        notes=f"assignment_id={assignment.assignment_id}",
    )

    _add_check(
        checks,
        check_name=f"child_parent_ref_matches:{assignment_label}",
        passed=assignment.parent_unit_ref == parent_unit.parent_unit_id,
        notes=(
            f"child.parent_unit_ref={assignment.parent_unit_ref}, "
            f"parent.parent_unit_id={parent_unit.parent_unit_id}"
        ),
    )

    if assignment.parent_unit_ref != parent_unit.parent_unit_id:
        warning_flags.append("child_parent_ref_mismatch")

    _add_check(
        checks,
        check_name=f"child_has_label:{assignment_label}",
        passed=bool(_clean_text(assignment.label)),
        notes=f"label={assignment.label}",
    )

    _add_check(
        checks,
        check_name=f"child_has_objective_ref:{assignment_label}",
        passed=bool(_clean_text(assignment.objective_ref)),
        notes=f"objective_ref={assignment.objective_ref}",
    )

    if not _clean_text(assignment.objective_ref):
        warning_flags.append("child_missing_objective_ref")

    _add_check(
        checks,
        check_name=f"child_has_runtime_target_ref:{assignment_label}",
        passed=bool(_clean_text(assignment.runtime_target_ref)),
        notes=f"runtime_target_ref={assignment.runtime_target_ref}",
    )

    if not _clean_text(assignment.runtime_target_ref):
        warning_flags.append("child_missing_runtime_target_ref")

    _add_check(
        checks,
        check_name=f"child_has_instructions:{assignment_label}",
        passed=bool(_clean_text(assignment.instructions)),
        notes=f"instructions_preview={_preview(assignment.instructions)}",
    )

    if not _clean_text(assignment.instructions):
        warning_flags.append("child_missing_instructions")

    child_status_supported = assignment.status in _ALLOWED_CHILD_ASSIGNMENT_STATUSES

    _add_check(
        checks,
        check_name=f"child_status_supported:{assignment_label}",
        passed=child_status_supported,
        notes=f"status={assignment.status}",
    )

    if not child_status_supported:
        warning_flags.append("unsupported_child_assignment_status")


def _validate_child_result_summary_against_parent(
    parent_unit: ParentOrchestrationUnit,
    summary: ChildResultSummary,
    checks: List[ParentOrchestrationValidationCheck],
    warning_flags: List[str],
) -> None:
    summary_label = summary.result_summary_id or "unknown_result_summary"

    assignment = get_child_assignment(
        parent_unit,
        summary.assignment_ref,
    )

    _add_check(
        checks,
        check_name=f"result_summary_has_id:{summary_label}",
        passed=bool(_clean_text(summary.result_summary_id)),
        notes=f"result_summary_id={summary.result_summary_id}",
    )

    _add_check(
        checks,
        check_name=f"result_summary_parent_ref_matches:{summary_label}",
        passed=summary.parent_unit_ref == parent_unit.parent_unit_id,
        notes=(
            f"summary.parent_unit_ref={summary.parent_unit_ref}, "
            f"parent.parent_unit_id={parent_unit.parent_unit_id}"
        ),
    )

    if summary.parent_unit_ref != parent_unit.parent_unit_id:
        warning_flags.append("child_result_parent_ref_mismatch")

    _add_check(
        checks,
        check_name=f"result_summary_assignment_exists:{summary_label}",
        passed=assignment is not None,
        notes=f"assignment_ref={summary.assignment_ref}",
    )

    if assignment is None:
        warning_flags.append("child_result_assignment_missing")

    _add_check(
        checks,
        check_name=f"result_summary_has_text:{summary_label}",
        passed=bool(_clean_text(summary.summary_text)),
        notes=f"summary_preview={_preview(summary.summary_text)}",
    )

    if not _clean_text(summary.summary_text):
        warning_flags.append("child_result_missing_summary_text")

    _add_check(
        checks,
        check_name=f"result_summary_has_artifact_path:{summary_label}",
        passed=bool(_clean_text(summary.artifact_path)),
        notes=f"artifact_path={summary.artifact_path}",
    )

    if not _clean_text(summary.artifact_path):
        warning_flags.append("child_result_missing_artifact_path")

    result_status_supported = summary.status in _ALLOWED_CHILD_RESULT_SUMMARY_STATUSES

    _add_check(
        checks,
        check_name=f"result_summary_status_supported:{summary_label}",
        passed=result_status_supported,
        notes=f"status={summary.status}",
    )

    if not result_status_supported:
        warning_flags.append("unsupported_child_result_summary_status")


# ============================================================
# FORMATTERS
# ============================================================

def format_child_work_assignment(
    assignment: ChildWorkAssignment,
) -> str:
    lines = [
        "CHILD WORK ASSIGNMENT",
        "=====================",
        f"Assignment ID: {assignment.assignment_id}",
        f"Parent Unit Ref: {assignment.parent_unit_ref}",
        f"Label: {assignment.label}",
        f"Status: {assignment.status}",
        f"Objective Ref: {assignment.objective_ref}",
        f"Runtime Target Ref: {assignment.runtime_target_ref}",
        f"Runtime Task Ref: {assignment.runtime_task_ref or 'none'}",
        f"Accepted Output Artifact: {assignment.accepted_output_artifact_path or 'none'}",
        f"Result Summary Ref: {assignment.result_summary_ref or 'none'}",
        f"Blocked Reason: {assignment.blocked_reason or 'none'}",
        "",
        "INSTRUCTIONS",
        "------------",
        assignment.instructions or "none",
        "",
        "SCOPE NOTES",
        "-----------",
        assignment.scope_notes or "none",
        "",
        "STATE HISTORY",
        "-------------",
    ]

    if not assignment.state_history:
        lines.append("none")
    else:
        for change in assignment.state_history:
            lines.append(
                f"- {change.from_state} -> {change.to_state}: "
                f"{change.reason or 'no reason'}"
            )

    return "\n".join(lines)


def format_child_result_summary(
    summary: ChildResultSummary,
) -> str:
    return "\n".join(
        [
            "CHILD RESULT SUMMARY",
            "====================",
            f"Result Summary ID: {summary.result_summary_id}",
            f"Parent Unit Ref: {summary.parent_unit_ref}",
            f"Assignment Ref: {summary.assignment_ref}",
            f"Label: {summary.label}",
            f"Status: {summary.status}",
            f"Runtime Task Ref: {summary.runtime_task_ref or 'none'}",
            f"Artifact Path: {summary.artifact_path or 'none'}",
            f"Operator Decision Ref: {summary.operator_decision_ref or 'none'}",
            "",
            "SUMMARY TEXT",
            "------------",
            summary.summary_text or "none",
        ]
    )


def format_parent_orchestration_unit(
    parent_unit: ParentOrchestrationUnit,
) -> str:
    status_counts = _build_child_status_counts(parent_unit)

    lines = [
        "PARENT ORCHESTRATION UNIT",
        "=========================",
        f"Parent Unit ID: {parent_unit.parent_unit_id}",
        f"Label: {parent_unit.label}",
        f"Status: {parent_unit.status}",
        f"Parent Objective Ref: {parent_unit.parent_objective_ref}",
        f"Version: {parent_unit.orchestration_version}",
        f"Created At: {parent_unit.created_at}",
        f"Updated At: {parent_unit.updated_at}",
        "",
        "NOTES",
        "-----",
        parent_unit.notes or "none",
        "",
        "CHILD ASSIGNMENT SUMMARY",
        "------------------------",
        f"Total Children: {len(parent_unit.child_assignments)}",
    ]

    for status in sorted(_ALLOWED_CHILD_ASSIGNMENT_STATUSES):
        lines.append(f"- {status}: {status_counts.get(status, 0)}")

    lines.extend(
        [
            "",
            "CHILD RESULT SUMMARIES",
            "----------------------",
            f"Total Result Summaries: {len(parent_unit.child_result_summaries)}",
            "",
            "CHILD ASSIGNMENTS",
            "-----------------",
        ]
    )

    if not parent_unit.child_assignments:
        lines.append("none")
    else:
        for assignment in parent_unit.child_assignments:
            lines.append(
                f"- {assignment.assignment_id} | {assignment.status} | "
                f"target={assignment.runtime_target_ref} | {assignment.label}"
            )

    lines.extend(
        [
            "",
            "PARENT STATE HISTORY",
            "--------------------",
        ]
    )

    if not parent_unit.state_history:
        lines.append("none")
    else:
        for change in parent_unit.state_history:
            lines.append(
                f"- {change.from_state} -> {change.to_state}: "
                f"{change.reason or 'no reason'}"
            )

    return "\n".join(lines)


def format_parent_orchestration_rollup(
    rollup: ParentOrchestrationRollup,
) -> str:
    lines = [
        "PARENT ORCHESTRATION ROLLUP",
        "===========================",
        f"Rollup ID: {rollup.rollup_id}",
        f"Parent Unit Ref: {rollup.parent_unit_ref}",
        f"Parent Label: {rollup.parent_label}",
        f"Parent Status: {rollup.parent_status}",
        f"Created At: {rollup.created_at}",
        "",
        "COUNTS",
        "------",
        f"Total Children: {rollup.total_child_count}",
        f"Proposed: {rollup.proposed_count}",
        f"Ready: {rollup.ready_count}",
        f"Active: {rollup.active_count}",
        f"Review Pending: {rollup.review_pending_count}",
        f"Complete: {rollup.complete_count}",
        f"Blocked: {rollup.blocked_count}",
        "",
        "RECOMMENDED NEXT OPERATOR ACTION",
        "--------------------------------",
        rollup.recommended_next_operator_action,
        "",
        "ROLLUP SUMMARY",
        "--------------",
        rollup.rollup_summary or "none",
        "",
        "CHILD SUMMARIES",
        "---------------",
    ]

    if not rollup.child_summaries:
        lines.append("none")
    else:
        for child in rollup.child_summaries:
            lines.extend(
                [
                    f"- {child.assignment_ref} | {child.status} | {child.label}",
                    f"  target={child.runtime_target_ref}",
                    f"  artifact={child.artifact_path or 'none'}",
                    f"  summary={child.summary_text or 'none'}",
                ]
            )

    return "\n".join(lines)


def format_parent_orchestration_validation_result(
    result: ParentOrchestrationValidationResult,
) -> str:
    failed_checks = [check for check in result.checks if not check.passed]

    lines = [
        "PARENT ORCHESTRATION VALIDATION",
        "===============================",
        f"Valid: {result.is_valid}",
        f"Warnings: {', '.join(result.warning_flags) if result.warning_flags else 'none'}",
        f"Checks Passed: {len(result.checks) - len(failed_checks)}",
        f"Checks Failed: {len(failed_checks)}",
    ]

    if failed_checks:
        lines.extend(
            [
                "",
                "FAILED CHECKS",
                "-------------",
            ]
        )

        for check in failed_checks:
            lines.append(f"- {check.check_name}")
            if check.notes:
                lines.append(f"  notes={check.notes}")

    return "\n".join(lines)


def _build_child_status_counts(
    parent_unit: ParentOrchestrationUnit,
) -> Dict[str, int]:
    counts = {
        status: 0
        for status in _ALLOWED_CHILD_ASSIGNMENT_STATUSES
    }

    for assignment in parent_unit.child_assignments:
        if assignment.status not in counts:
            counts[assignment.status] = 0

        counts[assignment.status] += 1

    return counts