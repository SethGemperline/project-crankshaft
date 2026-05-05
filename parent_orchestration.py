from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


# ============================================================
# PROJECT CRANKSHAFT V4.10
# PARENT ORCHESTRATION SKELETON
# ============================================================
#
# Purpose:
# - Represent a parent orchestration unit above the current live worker triad.
# - Represent child work assignments under that parent.
# - Track simple parent/child assignment states.
# - Validate and format the structure before adding execution bridge behavior.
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
# V4.10.0 question:
#   Can Project Crankshaft represent a parent objective with child work
#   assignments before those assignments become executable?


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

    notes: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    state_history: List[OrchestrationStateChange] = field(default_factory=list)

    orchestration_version: str = PARENT_ORCHESTRATION_VERSION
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

    V4.10.0 does not create the artifact. V4.9.1 already handles output saving.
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