from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, Optional
from agent_runtime import ObjectiveField

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    ChildResultSummary,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    attach_runtime_task_ref_to_child_assignment,
    record_child_result_summary,
    require_child_assignment,
    transition_child_assignment_status,
)

from parent_context_carryforward import (
    build_family_scoped_child_context_packet,
    format_family_scoped_child_context_packet,
    get_family_scoped_context_summary_refs,
)

from runtime_execution_bridge import (
    RuntimeExecutionBridgeResult,
    execute_runtime_task_with_microcycle,
)

from runtime_task import (
    RuntimeTask,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_IDLE,
    create_runtime_task,
    validate_runtime_task,
)

from parent_canon import (
    build_parent_canon_context_block,
)

from parent_dependency import (
    ensure_child_assignment_dependencies_satisfied,
)

# ============================================================
# PROJECT CRANKSHAFT V4.10.3
# PARENT ORCHESTRATION -> RUNTIME TASK -> LIVE TRIAD BRIDGE
# ============================================================
#
# Purpose:
# - Convert one ParentOrchestration child assignment into a V4.9 RuntimeTask.
# - Execute that RuntimeTask through the existing live single-triad Microcycle.
# - Move the child assignment to review_pending after output capture.
# - Complete the child assignment only after the RuntimeTask is operator-approved.
# - Record a compact ChildResultSummary for parent rollup.
#
# Boundary:
# - This only executes the current live Microcycle triad.
# - This does NOT run multiple triads.
# - This does NOT spawn triads.
# - This does NOT route work autonomously.
# - This does NOT mutate RuntimeTopology.
# - This does NOT mutate ObjectiveTree.
# - This does NOT approve output automatically.
# - This does NOT save output by itself.
# - This does NOT redraw the center map.
#
# V4.10.3 question:
#   Can a parent child assignment run through the current live triad and return
#   accepted output back upward into the parent orchestration layer?


PARENT_ORCHESTRATION_BRIDGE_VERSION = "v4_10_3_child_assignment_live_triad_bridge"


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


@dataclass
class ChildAssignmentRuntimeExecutionResult:
    """
    Diagnostic result for running one child assignment through the live triad.
    """

    parent_unit_ref: str
    assignment_ref: str
    runtime_task_ref: str

    assignment_status_before: str
    assignment_status_after: str
    runtime_task_state_after: str

    runtime_target_ref: str
    objective_ref: str

    runtime_attempt_ref: Optional[str] = None
    runtime_checkpoint_ref: Optional[str] = None
    completed_cycle_id: Optional[str] = None

    reports_created: int = 0
    packets_created: int = 0
    validations_created: int = 0
    completion_decisions_created: int = 0

    report_refs: list[str] = field(default_factory=list)
    packet_refs: list[str] = field(default_factory=list)
    completion_decision_refs: list[str] = field(default_factory=list)
    judgment_observation_refs: list[str] = field(default_factory=list)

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

def _build_scoped_runtime_override_text(
    *,
    runtime_task: RuntimeTask,
    operator_note: str = "",
) -> str:
    note = _clean_text(operator_note)

    parts = [
        "ACTIVE SCOPED RUNTIME TASK OVERRIDE",
        "===================================",
        "",
        "This execution attempt is controlled by the RuntimeTask below.",
        "The live triad must treat this RuntimeTask as the active objective for this pass.",
        "Older artifacts, old concept-brief work, and retained project context are background only.",
        "Do not continue an older artifact unless it directly helps this RuntimeTask.",
        "",
        f"RuntimeTask ID: {runtime_task.task_id}",
        f"RuntimeTask Label: {runtime_task.label}",
        f"Runtime Target Ref: {runtime_task.runtime_target_ref}",
        f"Objective Ref: {runtime_task.objective_ref}",
        "",
        "RuntimeTask Instructions:",
        runtime_task.instructions or "none",
        "",
        "RuntimeTask Scope Notes:",
        runtime_task.scope_notes or "none",
    ]

    if note:
        parts.extend(
            [
                "",
                "Operator Note For This Attempt:",
                note,
            ]
        )

    parts.extend(
        [
            "",
            "Node behavior requirement:",
            "- Agent A plans this scoped task.",
            "- Agent B produces this scoped task artifact.",
            "- Agent C reviews this scoped task artifact.",
            "- The triad must not drift back to the older default Project Crankshaft concept brief unless that is the scoped task.",
        ]
    )

    return "\n".join(parts)


def _apply_scoped_runtime_context_override(
    *,
    cycle: Any,
    runtime_task: RuntimeTask,
    operator_note: str = "",
) -> dict[str, Any]:
    """
    Temporarily make RuntimeTask the controlling job context for live triad execution.

    This does not mutate ObjectiveTree or RuntimeTopology.
    The original cycle.job fields are restored after execution.
    """

    job = getattr(cycle, "job", None)

    if job is None:
        raise ValueError("Cannot apply scoped runtime context override without cycle.job.")

    original_state = {
        "root_objective_field": job.root_objective_field,
        "local_objective_field": job.local_objective_field,
        "shared_context": job.shared_context,
        "last_operator_guidance": job.last_operator_guidance,
    }

    override_text = _build_scoped_runtime_override_text(
        runtime_task=runtime_task,
        operator_note=operator_note,
    )

    scoped_root_field = ObjectiveField(
        field_id=f"field_root_scoped_{runtime_task.task_id}",
        label=f"Scoped Runtime Task: {runtime_task.label}",
        formulations=[
            f"Execute scoped runtime task: {runtime_task.label}",
            runtime_task.instructions or "Use the scoped runtime task instructions.",
            "Keep this run bounded to the active RuntimeTask.",
        ],
        description=(
            "Temporary root objective for one scoped RuntimeTask execution attempt. "
            "This field exists only to keep the live triad aligned during the run."
        ),
        success_notes=(
            "Agent A plans the scoped task, Agent B produces the scoped task artifact, "
            "and Agent C reviews the scoped task artifact."
        ),
    )

    scoped_local_field = ObjectiveField(
        field_id=runtime_task.objective_ref or f"field_local_scoped_{runtime_task.task_id}",
        label=runtime_task.label,
        formulations=[
            runtime_task.label,
            runtime_task.instructions or "Produce the requested scoped task output.",
            runtime_task.scope_notes or "Keep the scoped task bounded and reviewable.",
        ],
        description=override_text,
        success_notes=(
            "The accepted output should directly satisfy the RuntimeTask instructions. "
            "Do not satisfy an older carried-over objective instead."
        ),
        parent_field_id=scoped_root_field.field_id,
    )

    original_shared_context = _clean_text(job.shared_context)

    job.root_objective_field = scoped_root_field
    job.local_objective_field = scoped_local_field
    job.shared_context = (
        f"{override_text}\n\n"
        "ORIGINAL BACKGROUND CONTEXT BELOW — DO NOT LET IT OVERRIDE THE ACTIVE SCOPED TASK\n"
        "--------------------------------------------------------------------------\n"
        f"{original_shared_context or 'No original background context.'}"
    )
    job.last_operator_guidance = override_text

    return original_state


def _restore_scoped_runtime_context_override(
    *,
    cycle: Any,
    original_state: dict[str, Any],
) -> None:
    job = getattr(cycle, "job", None)

    if job is None:
        return

    job.root_objective_field = original_state["root_objective_field"]
    job.local_objective_field = original_state["local_objective_field"]
    job.shared_context = original_state["shared_context"]
    job.last_operator_guidance = original_state["last_operator_guidance"]

def _assignment_can_build_runtime_task(assignment: ChildWorkAssignment) -> bool:
    """
    V4.10.2/V4.10.3 allows task creation from proposed/ready assignments only.

    Active/review/complete/blocked assignments are already in a lifecycle branch
    and should not silently create a new task in this first bridge pass.
    """

    return assignment.status in {
        CHILD_ASSIGNMENT_STATUS_PROPOSED,
        CHILD_ASSIGNMENT_STATUS_READY,
    }


def _build_child_assignment_task_instructions(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
) -> tuple[str, list[str]]:
    context_packet = build_family_scoped_child_context_packet(
        parent_unit=parent_unit,
        target_assignment_id=assignment.assignment_id,
    )

    context_summary_refs = get_family_scoped_context_summary_refs(context_packet)

    parts = [
        "PARENT ORCHESTRATION CHILD ASSIGNMENT",
        f"Parent Unit ID: {parent_unit.parent_unit_id}",
        f"Parent Label: {parent_unit.label}",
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
            format_family_scoped_child_context_packet(context_packet),
            "",
            "FAMILY-SCOPED PARENT CANON CONTEXT",
            "-----------------------------------",
            build_parent_canon_context_block(parent_unit=parent_unit),
            "",
            "Boundary:",
            (
                "Execute this as one scoped child assignment. Do not expand into "
                "broad autonomous orchestration. Operator checkpoint review remains required."
            ),
            "",
            "Context Carryforward Rule:",
            (
                "Use the accepted sibling summaries above as relevant family context. "
                "Do not assume unrelated branches. Do not treat missing context as permission "
                "to invent incompatible canon."
            ),
        ]
    )

    return "\n".join(parts), context_summary_refs


def _latest_operator_decision_ref(task: RuntimeTask) -> Optional[str]:
    if not task.review_decisions:
        return None

    return task.review_decisions[-1].decision_id


def _derive_child_result_summary_text(
    *,
    assignment: ChildWorkAssignment,
    task: RuntimeTask,
    limit: int = 700,
) -> str:
    if task.accepted_output:
        return (
            f"Accepted output for child assignment '{assignment.label}': "
            f"{_preview(task.accepted_output, limit=limit)}"
        )

    return f"Child assignment '{assignment.label}' completed without accepted output preview."


# ============================================================
# PUBLIC BRIDGE HELPERS: CONSTRUCTION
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

    This is a construction bridge:
    - creates RuntimeTask
    - validates RuntimeTask if RuntimeTopology is provided
    - attaches runtime_task_ref back to child assignment
    - optionally promotes proposed child assignment to ready
    - does not run the task
    """

    assignment = require_child_assignment(parent_unit, assignment_id)
    status_before = assignment.status

    ensure_child_assignment_dependencies_satisfied(
        parent_unit=parent_unit,
        assignment_id=assignment.assignment_id,
    )

    if not _assignment_can_build_runtime_task(assignment):
        raise ValueError(
            "RuntimeTask can only be built from proposed or ready child assignments "
            f"in V4.10.3. Current child status: {assignment.status}"
        )

    instructions, family_context_summary_refs = _build_child_assignment_task_instructions(
        parent_unit=parent_unit,
        assignment=assignment,
    )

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
            "family_scoped_context_summary_refs": family_context_summary_refs,
            "family_scoped_context_summary_count": len(family_context_summary_refs),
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
    Prepare a child assignment for runtime execution.

    This only moves ready -> active.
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


# ============================================================
# PUBLIC BRIDGE HELPERS: LIVE TRIAD EXECUTION
# ============================================================

def execute_child_assignment_with_microcycle(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    cycle: Any,
    runtime_topology: Any = None,
    runtime_task: Optional[RuntimeTask] = None,
    operator_note: str = "",
    create_checkpoint: bool = True,
) -> tuple[RuntimeTask, ChildAssignmentRuntimeExecutionResult]:
    """
    Execute one parent child assignment through the existing live Microcycle.

    This is V4.10.3's first parent/child/live-triad bridge:
    - build RuntimeTask if one is not provided
    - mark child assignment active
    - execute RuntimeTask through current live triad
    - mark child assignment review_pending after checkpoint capture
    - do not approve automatically
    - do not save output automatically
    """

    assignment = require_child_assignment(parent_unit, assignment_id)
    status_before = assignment.status

    if runtime_task is None:
        if assignment.runtime_task_ref:
            raise ValueError(
                "Child assignment already has runtime_task_ref but no RuntimeTask object "
                "was provided. Pass runtime_task explicitly to avoid mismatched task state."
            )

        runtime_task, _build_result = build_runtime_task_from_child_assignment(
            parent_unit=parent_unit,
            assignment_id=assignment.assignment_id,
            runtime_topology=runtime_topology,
            mark_assignment_ready=True,
        )
        assignment = require_child_assignment(parent_unit, assignment_id)

    else:
        if assignment.runtime_task_ref and assignment.runtime_task_ref != runtime_task.task_id:
            raise ValueError(
                "Provided RuntimeTask does not match child assignment runtime_task_ref. "
                f"assignment.runtime_task_ref={assignment.runtime_task_ref}, "
                f"runtime_task.task_id={runtime_task.task_id}"
            )

        if not assignment.runtime_task_ref:
            attach_runtime_task_ref_to_child_assignment(
                parent_unit,
                assignment.assignment_id,
                runtime_task_ref=runtime_task.task_id,
            )

        if runtime_topology is not None:
            validation = validate_runtime_task(
                runtime_task,
                runtime_topology=runtime_topology,
            )
            if not validation.is_valid:
                raise ValueError(
                    "Provided RuntimeTask failed validation before child execution: "
                    f"{validation.warning_flags}"
                )

    assignment = require_child_assignment(parent_unit, assignment_id)

    if assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED:
        transition_child_assignment_status(
            parent_unit,
            assignment.assignment_id,
            CHILD_ASSIGNMENT_STATUS_READY,
            reason="Child assignment promoted to ready for runtime execution.",
        )
        assignment = require_child_assignment(parent_unit, assignment_id)

    if assignment.status == CHILD_ASSIGNMENT_STATUS_READY:
        mark_child_assignment_active_for_runtime_task(
            parent_unit=parent_unit,
            assignment_id=assignment.assignment_id,
        )
        assignment = require_child_assignment(parent_unit, assignment_id)

    if assignment.status != CHILD_ASSIGNMENT_STATUS_ACTIVE:
        raise ValueError(
            "Child assignment must be ready or active before live triad execution. "
            f"Current status: {assignment.status}"
        )

    scoped_context_state = _apply_scoped_runtime_context_override(
        cycle=cycle,
        runtime_task=runtime_task,
        operator_note=operator_note,
    )

    try:
        runtime_bridge_result: RuntimeExecutionBridgeResult = execute_runtime_task_with_microcycle(
            task=runtime_task,
            cycle=cycle,
            runtime_topology=runtime_topology,
            operator_note=operator_note,
            create_checkpoint=create_checkpoint,
        )
    finally:
        _restore_scoped_runtime_context_override(
            cycle=cycle,
            original_state=scoped_context_state,
        )

    mark_child_assignment_review_pending_from_runtime_task(
        parent_unit=parent_unit,
        assignment_id=assignment.assignment_id,
    )
    assignment = require_child_assignment(parent_unit, assignment_id)

    result = ChildAssignmentRuntimeExecutionResult(
        parent_unit_ref=parent_unit.parent_unit_id,
        assignment_ref=assignment.assignment_id,
        runtime_task_ref=runtime_task.task_id,
        assignment_status_before=status_before,
        assignment_status_after=assignment.status,
        runtime_task_state_after=runtime_task.state,
        runtime_target_ref=runtime_task.runtime_target_ref,
        objective_ref=runtime_task.objective_ref,
        runtime_attempt_ref=runtime_bridge_result.attempt_ref,
        runtime_checkpoint_ref=runtime_bridge_result.checkpoint_ref,
        completed_cycle_id=runtime_bridge_result.completed_cycle_id,
        reports_created=runtime_bridge_result.reports_created,
        packets_created=runtime_bridge_result.packets_created,
        validations_created=runtime_bridge_result.validations_created,
        completion_decisions_created=runtime_bridge_result.completion_decisions_created,
        report_refs=runtime_bridge_result.report_refs,
        packet_refs=runtime_bridge_result.packet_refs,
        completion_decision_refs=runtime_bridge_result.completion_decision_refs,
        judgment_observation_refs=runtime_bridge_result.judgment_observation_refs,
        metadata={
            "operator_note": operator_note,
            "runtime_bridge_version": runtime_bridge_result.bridge_version,
        },
    )

    return runtime_task, result


def complete_child_assignment_from_approved_runtime_task(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment_id: str,
    runtime_task: RuntimeTask,
    artifact_path: str = "",
    summary_text: str = "",
    operator_decision_ref: Optional[str] = None,
    metadata: Optional[Dict[str, Any]] = None,
) -> ChildResultSummary:
    """
    Complete one child assignment from an already-approved RuntimeTask.

    This function does not approve the task.
    It only checks that the RuntimeTask is already complete, then records the
    accepted result upward into the parent orchestration layer.
    """

    assignment = require_child_assignment(parent_unit, assignment_id)

    if runtime_task.state != RUNTIME_TASK_STATE_COMPLETE:
        raise ValueError(
            "Child assignment can only be completed from an approved/complete RuntimeTask. "
            f"Current RuntimeTask state: {runtime_task.state}"
        )

    if not runtime_task.accepted_output:
        raise ValueError(
            "Child assignment cannot complete from RuntimeTask without accepted_output."
        )

    if assignment.runtime_task_ref and assignment.runtime_task_ref != runtime_task.task_id:
        raise ValueError(
            "RuntimeTask does not match child assignment runtime_task_ref. "
            f"assignment.runtime_task_ref={assignment.runtime_task_ref}, "
            f"runtime_task.task_id={runtime_task.task_id}"
        )

    if not assignment.runtime_task_ref:
        attach_runtime_task_ref_to_child_assignment(
            parent_unit,
            assignment.assignment_id,
            runtime_task_ref=runtime_task.task_id,
        )

    if assignment.status != CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING:
        raise ValueError(
            "Child assignment must be review_pending before completion from approved task. "
            f"Current child status: {assignment.status}"
        )

    artifact_path = _clean_text(artifact_path)
    summary_text = _clean_text(summary_text) or _derive_child_result_summary_text(
        assignment=assignment,
        task=runtime_task,
    )
    operator_decision_ref = _clean_text(operator_decision_ref) or _latest_operator_decision_ref(
        runtime_task
    )

    transition_child_assignment_status(
        parent_unit,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="RuntimeTask accepted output approved by operator.",
    )

    return record_child_result_summary(
        parent_unit,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=artifact_path,
        runtime_task_ref=runtime_task.task_id,
        operator_decision_ref=operator_decision_ref,
        metadata={
            "source": PARENT_ORCHESTRATION_BRIDGE_VERSION,
            **(metadata or {}),
        },
    )


# ============================================================
# FORMATTERS
# ============================================================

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


def format_child_assignment_runtime_execution_result(
    result: ChildAssignmentRuntimeExecutionResult,
) -> str:
    lines = [
        "CHILD ASSIGNMENT LIVE TRIAD EXECUTION RESULT",
        "============================================",
        f"Parent Unit Ref: {result.parent_unit_ref}",
        f"Assignment Ref: {result.assignment_ref}",
        f"Runtime Task Ref: {result.runtime_task_ref}",
        f"Assignment Status Before: {result.assignment_status_before}",
        f"Assignment Status After: {result.assignment_status_after}",
        f"Runtime Task State After: {result.runtime_task_state_after}",
        f"Runtime Target Ref: {result.runtime_target_ref}",
        f"Objective Ref: {result.objective_ref}",
        f"Runtime Attempt Ref: {result.runtime_attempt_ref or 'none'}",
        f"Runtime Checkpoint Ref: {result.runtime_checkpoint_ref or 'none'}",
        f"Completed Cycle ID: {result.completed_cycle_id or 'none'}",
        "",
        "CREATED COUNTS",
        "--------------",
        f"Reports Created: {result.reports_created}",
        f"Packets Created: {result.packets_created}",
        f"Validations Created: {result.validations_created}",
        f"Completion Decisions Created: {result.completion_decisions_created}",
        "",
        "REFS",
        "----",
        f"Report Refs: {', '.join(result.report_refs) if result.report_refs else 'none'}",
        f"Packet Refs: {', '.join(result.packet_refs) if result.packet_refs else 'none'}",
        (
            "Completion Decision Refs: "
            f"{', '.join(result.completion_decision_refs) if result.completion_decision_refs else 'none'}"
        ),
        (
            "Judgment Observation Refs: "
            f"{', '.join(result.judgment_observation_refs) if result.judgment_observation_refs else 'none'}"
        ),
        f"Bridge Version: {result.bridge_version}",
        f"Created At: {result.created_at}",
    ]

    return "\n".join(lines)