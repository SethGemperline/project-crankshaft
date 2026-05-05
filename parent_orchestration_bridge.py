from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, Optional

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    attach_runtime_task_ref_to_child_assignment,
    require_child_assignment,
    transition_child_assignment_status,
)

from runtime_task import (
    RuntimeTask,
    RUNTIME_TASK_STATE_IDLE,
    create_runtime_task,
    validate_runtime_task,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.2
# PARENT ORCHESTRATION -> RUNTIME TASK BRIDGE
# ============================================================
#
# Purpose:
# - Convert one ParentOrchestration child assignment into a V4.9 RuntimeTask.
# - Attach the RuntimeTask reference back to the child assignment.
# - Keep execution separate; this file does not run the task.
#
# Boundary:
# - This does NOT run Microcycle.
# - This does NOT call execute_runtime_task_with_microcycle.
# - This does NOT approve/checkpoint/save task output.
# - This does NOT spawn triads.
# - This does NOT route work autonomously.
# - This does NOT mutate RuntimeTopology.
# - This does NOT mutate ObjectiveTree.
# - This does NOT redraw the center map.
#
# V4.10.2 question:
#   Can a parent child assignment become a concrete scoped RuntimeTask while
#   preserving the parent/child relationship and operator authority?


PARENT_ORCHESTRATION_BRIDGE_VERSION = "v4_10_2_child_assignment_to_runtime_task_bridge"


@dataclass
class ChildAssignmentRuntimeTaskBridgeResult:
    """
    Diagnostic result for converting one child assignment into one RuntimeTask.
    """

    parent_unit_ref: str
    assignment_ref: str
    runtime_task_ref: str

    assignment_status_before: str
    assignment_status_after: str
    runtime_task_state: str

    runtime_target_ref: str
    objective_ref: str

    task_validation_valid: bool = True
    task_validation_warnings: list[str] = field(default_factory=list)

    bridge_version: str = PARENT_ORCHESTRATION_BRIDGE_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# SMALL HELPERS
# ============================================================

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _preview(value: Any, limit: int = 260) -> str:
    text = " ".join(_clean_text(value).split())

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _assignment_can_build_runtime_task(assignment: ChildWorkAssignment) -> bool:
    """
    V4.10.2 allows task creation from proposed/ready assignments only.

    Active/review/complete/blocked assignments are already in a lifecycle branch
    and should not silently create a new task in this first bridge pass.
    """

    return assignment.status in {
        "proposed",
        "ready",
    }


def _build_child_assignment_task_instructions(
    assignment: ChildWorkAssignment,
) -> str:
    parts = [
        "PARENT ORCHESTRATION CHILD ASSIGNMENT",
        f"Child Assignment ID: {assignment.assignment_id}",
        f"Child Assignment Label: {assignment.label}",
        f"Objective Ref: {assignment.objective_ref}",
        f"Runtime Target Ref: {assignment.runtime_target_ref}",
        "",
        "Assignment Instructions:",
        assignment.instructions,
    ]

    if assignment.scope_notes:
        parts.extend(
            [
                "",
                "Scope Notes:",
                assignment.scope_notes,
            ]
        )

    parts.extend(
        [
            "",
            "Boundary:",
            (
                "Execute this as one scoped child assignment. Do not expand into "
                "broad autonomous orchestration. Operator checkpoint review remains required."
            ),
        ]
    )

    return "\n".join(parts)


# ============================================================
# PUBLIC BRIDGE HELPERS
# ============================================================

def build_runtime_task_from_child_assignment(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    runtime_topology: Any = None,
    mark_assignment_ready: bool = True,
    created_by: str = "parent_orchestration_bridge",
    metadata: Optional[Dict[str, Any]] = None,
) -> tuple[RuntimeTask, ChildAssignmentRuntimeTaskBridgeResult]:
    """
    Create one RuntimeTask from one ChildWorkAssignment.

    This is a construction bridge only:
    - creates RuntimeTask
    - validates RuntimeTask if RuntimeTopology is provided
    - attaches runtime_task_ref back to child assignment
    - optionally promotes proposed child assignment to ready
    - does not run the task
    """

    assignment = require_child_assignment(parent_unit, assignment_id)
    status_before = assignment.status

    if not _assignment_can_build_runtime_task(assignment):
        raise ValueError(
            "RuntimeTask can only be built from proposed or ready child assignments "
            f"in V4.10.2. Current child status: {assignment.status}"
        )

    instructions = _build_child_assignment_task_instructions(assignment)

    task = create_runtime_task(
        label=assignment.label,
        runtime_target_ref=assignment.runtime_target_ref,
        objective_ref=assignment.objective_ref,
        instructions=instructions,
        scope_notes=assignment.scope_notes,
        created_by=created_by,
        metadata={
            "source": PARENT_ORCHESTRATION_BRIDGE_VERSION,
            "parent_unit_ref": parent_unit.parent_unit_id,
            "child_assignment_ref": assignment.assignment_id,
            **(metadata or {}),
        },
    )

    task_validation_valid = True
    task_validation_warnings: list[str] = []

    if runtime_topology is not None:
        validation = validate_runtime_task(
            task,
            runtime_topology=runtime_topology,
        )
        task_validation_valid = validation.is_valid
        task_validation_warnings = validation.warning_flags

        if not validation.is_valid:
            raise ValueError(
                "RuntimeTask generated from child assignment failed validation: "
                f"{validation.warning_flags}"
            )

    attach_runtime_task_ref_to_child_assignment(
        parent_unit,
        assignment.assignment_id,
        runtime_task_ref=task.task_id,
    )

    if (
        mark_assignment_ready
        and assignment.status != CHILD_ASSIGNMENT_STATUS_READY
    ):
        transition_child_assignment_status(
            parent_unit,
            assignment.assignment_id,
            CHILD_ASSIGNMENT_STATUS_READY,
            reason="RuntimeTask created from child assignment.",
        )

    result = ChildAssignmentRuntimeTaskBridgeResult(
        parent_unit_ref=parent_unit.parent_unit_id,
        assignment_ref=assignment.assignment_id,
        runtime_task_ref=task.task_id,
        assignment_status_before=status_before,
        assignment_status_after=assignment.status,
        runtime_task_state=task.state,
        runtime_target_ref=task.runtime_target_ref,
        objective_ref=task.objective_ref,
        task_validation_valid=task_validation_valid,
        task_validation_warnings=task_validation_warnings,
        metadata={
            "task_label": task.label,
            "task_instruction_preview": _preview(task.instructions),
        },
    )

    return task, result


def mark_child_assignment_active_for_runtime_task(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> ChildWorkAssignment:
    """
    Prepare a child assignment for future runtime execution.

    This is still not execution. It only moves ready -> active.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)

    if assignment.status != CHILD_ASSIGNMENT_STATUS_READY:
        raise ValueError(
            "Only ready child assignments can be marked active for runtime task execution. "
            f"Current status: {assignment.status}"
        )

    if not assignment.runtime_task_ref:
        raise ValueError(
            "Child assignment must have runtime_task_ref before being marked active."
        )

    return transition_child_assignment_status(
        parent_unit,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Child assignment marked active for runtime task execution.",
    )


def mark_child_assignment_review_pending_from_runtime_task(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
) -> ChildWorkAssignment:
    """
    Mark that a child assignment's RuntimeTask has produced checkpoint output.

    This is used by the later execution bridge.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)

    if assignment.status != CHILD_ASSIGNMENT_STATUS_ACTIVE:
        raise ValueError(
            "Only active child assignments can move to review_pending from runtime task. "
            f"Current status: {assignment.status}"
        )

    return transition_child_assignment_status(
        parent_unit,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="RuntimeTask output is waiting for operator checkpoint review.",
    )


def format_child_assignment_runtime_task_bridge_result(
    result: ChildAssignmentRuntimeTaskBridgeResult,
) -> str:
    lines = [
        "CHILD ASSIGNMENT -> RUNTIME TASK BRIDGE RESULT",
        "================================================",
        f"Parent Unit Ref: {result.parent_unit_ref}",
        f"Assignment Ref: {result.assignment_ref}",
        f"Runtime Task Ref: {result.runtime_task_ref}",
        f"Assignment Status Before: {result.assignment_status_before}",
        f"Assignment Status After: {result.assignment_status_after}",
        f"Runtime Task State: {result.runtime_task_state}",
        f"Runtime Target Ref: {result.runtime_target_ref}",
        f"Objective Ref: {result.objective_ref}",
        f"Task Validation Valid: {result.task_validation_valid}",
        (
            "Task Validation Warnings: "
            f"{', '.join(result.task_validation_warnings) if result.task_validation_warnings else 'none'}"
        ),
        f"Bridge Version: {result.bridge_version}",
        f"Created At: {result.created_at}",
    ]

    return "\n".join(lines)