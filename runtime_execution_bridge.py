from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional

from runtime_task import (
    RuntimeCheckpoint,
    RuntimeExecutionAttempt,
    RuntimeTask,
    RUNTIME_TASK_STATE_ACTIVE,
    RUNTIME_TASK_STATE_IDLE,
    create_runtime_checkpoint,
    record_runtime_execution_attempt,
    start_runtime_task,
    validate_runtime_task,
)


# ============================================================
# PROJECT CRANKSHAFT V4.9
# SCOPED RUNTIME EXECUTION BRIDGE
# ============================================================
#
# Purpose:
# - Bridge one RuntimeTask into the existing live single-triad Microcycle path.
# - Capture live cycle output as a RuntimeExecutionAttempt.
# - Create an operator checkpoint after output capture.
#
# Boundary:
# - This does NOT run multiple triads.
# - This does NOT spawn agents.
# - This does NOT route work.
# - This does NOT make topology-only agents live workers.
# - This does NOT replace Completion.
# - This does NOT give Judgment control authority.
# - This does NOT approve output automatically.
#
# V4.9 bridge rule:
# - Only the current live Microcycle triad can execute.
# - RuntimeTopology remains structure/validation context only.
# - Operator review remains required after captured output.


RUNTIME_EXECUTION_BRIDGE_VERSION = "v4_9_scoped_runtime_execution_bridge"


@dataclass
class RuntimeExecutionBridgeResult:
    """
    Summary of one RuntimeTask -> Microcycle execution bridge pass.

    This object is diagnostic/inspectable only.
    The RuntimeTask holds the actual attempt/checkpoint records.
    """

    task_ref: str
    runtime_target_ref: str

    cycle_id_before: Optional[str]
    cycle_id_after: Optional[str]
    completed_cycle_id: Optional[str]

    logs: List[str] = field(default_factory=list)

    attempt_ref: Optional[str] = None
    checkpoint_ref: Optional[str] = None

    reports_created: int = 0
    packets_created: int = 0
    validations_created: int = 0
    completion_decisions_created: int = 0

    report_refs: List[str] = field(default_factory=list)
    packet_refs: List[str] = field(default_factory=list)
    validation_refs: List[str] = field(default_factory=list)
    completion_decision_refs: List[str] = field(default_factory=list)
    judgment_observation_refs: List[str] = field(default_factory=list)

    bridge_version: str = RUNTIME_EXECUTION_BRIDGE_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


# ============================================================
# SMALL HELPERS
# ============================================================

def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_attr(obj: Any, attr_name: str, fallback: Any = None) -> Any:
    return getattr(obj, attr_name, fallback)


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 320) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _refs(items: List[Any], attr_name: str) -> List[str]:
    refs: List[str] = []

    for item in items:
        value = _clean_text(_safe_attr(item, attr_name, ""))
        if value:
            refs.append(value)

    return refs


def _count_judgment_observations(cycle: Any) -> Dict[str, int]:
    history = _safe_attr(cycle, "judgment_history", None)

    if history is None:
        return {
            "pairwise": 0,
            "local": 0,
            "temporal": 0,
        }

    return {
        "pairwise": len(_safe_attr(history, "pairwise_observations", [])),
        "local": len(_safe_attr(history, "local_structure_observations", [])),
        "temporal": len(
            _safe_attr(history, "discrete_packet_temporal_observations", [])
        ),
    }


def _new_judgment_observation_refs(
    cycle: Any,
    before_counts: Dict[str, int],
) -> List[str]:
    history = _safe_attr(cycle, "judgment_history", None)

    if history is None:
        return []

    pairwise = _safe_attr(history, "pairwise_observations", [])
    local = _safe_attr(history, "local_structure_observations", [])
    temporal = _safe_attr(history, "discrete_packet_temporal_observations", [])

    new_observations = (
        pairwise[before_counts["pairwise"] :]
        + local[before_counts["local"] :]
        + temporal[before_counts["temporal"] :]
    )

    return _refs(new_observations, "observation_id")


def _build_scoped_task_guidance(
    task: RuntimeTask,
    *,
    operator_note: str = "",
) -> str:
    parts = [
        "SCOPED RUNTIME TASK",
        f"Task ID: {task.task_id}",
        f"Task Label: {task.label}",
        f"Runtime Target: {task.runtime_target_ref}",
        f"Objective Ref: {task.objective_ref}",
        "",
        "Task Instructions:",
        task.instructions,
    ]

    if task.scope_notes:
        parts.extend(
            [
                "",
                "Scope Notes:",
                task.scope_notes,
            ]
        )

    if operator_note:
        parts.extend(
            [
                "",
                "Operator Note:",
                operator_note,
            ]
        )

    parts.extend(
        [
            "",
            "Bridge Boundary:",
            "Run this as one bounded scoped task. Do not expand into broad autonomous orchestration.",
        ]
    )

    return "\n".join(parts)


def _apply_task_guidance_to_cycle(
    cycle: Any,
    task: RuntimeTask,
    *,
    operator_note: str = "",
) -> str:
    guidance = _build_scoped_task_guidance(
        task,
        operator_note=operator_note,
    )

    if hasattr(cycle, "add_operator_guidance"):
        cycle.add_operator_guidance(guidance)
        return guidance

    job = _safe_attr(cycle, "job", None)

    if job is not None and hasattr(job, "last_operator_guidance"):
        job.last_operator_guidance = guidance
        return guidance

    raise ValueError("Cycle does not support operator guidance injection.")


def _choose_completed_cycle_id(
    *,
    new_reports: List[Any],
    new_packets: List[Any],
    new_completion_decisions: List[Any],
    fallback_cycle_id: Optional[str],
) -> Optional[str]:
    if new_completion_decisions:
        cycle_id = _clean_text(_safe_attr(new_completion_decisions[-1], "cycle_id", ""))
        if cycle_id:
            return cycle_id

    if new_reports:
        cycle_id = _clean_text(_safe_attr(new_reports[-1], "cycle_id", ""))
        if cycle_id:
            return cycle_id

    if new_packets:
        cycle_id = _clean_text(_safe_attr(new_packets[-1], "cycle_id", ""))
        if cycle_id:
            return cycle_id

    return fallback_cycle_id


def _build_attempt_output_text(
    *,
    task: RuntimeTask,
    logs: List[str],
    new_reports: List[Any],
    new_packets: List[Any],
    new_validations: List[Any],
    new_completion_decisions: List[Any],
    judgment_observation_refs: List[str],
) -> str:
    lines = [
        "SCOPED RUNTIME EXECUTION CAPTURE",
        "================================",
        f"Task ID: {task.task_id}",
        f"Task Label: {task.label}",
        f"Runtime Target Ref: {task.runtime_target_ref}",
        f"Objective Ref: {task.objective_ref}",
        "",
        "TASK INSTRUCTIONS",
        "-----------------",
        task.instructions or "none",
        "",
        "RUNTIME LOGS",
        "------------",
    ]

    if logs:
        lines.extend([f"- {log}" for log in logs])
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "NEW REPORTS",
            "-----------",
        ]
    )

    if not new_reports:
        lines.append("none")
    else:
        for report in new_reports:
            lines.extend(
                [
                    f"Report ID: {_safe_attr(report, 'report_id', 'unknown_report')}",
                    f"Node: {_safe_attr(report, 'node_ref', 'unknown_node')}",
                    f"Role: {_safe_attr(report, 'role_name', 'unknown_role')}",
                    f"Readiness: {_safe_attr(report, 'readiness_vote', 'unknown')}",
                    f"Contribution: {_preview(_safe_attr(report, 'turn_contribution', ''), limit=500)}",
                    f"Handoff: {_preview(_safe_attr(report, 'handoff_to_next_node', ''), limit=300)}",
                    "",
                ]
            )

    lines.extend(
        [
            "NEW PACKETS",
            "-----------",
        ]
    )

    if not new_packets:
        lines.append("none")
    else:
        for packet in new_packets:
            lines.append(
                f"- {_safe_attr(packet, 'packet_id', 'unknown_packet')} "
                f"| node={_safe_attr(packet, 'node_ref', 'unknown_node')} "
                f"| status={_safe_attr(packet, 'status', 'unknown')}"
            )

    lines.extend(
        [
            "",
            "NEW VALIDATIONS",
            "---------------",
        ]
    )

    if not new_validations:
        lines.append("none")
    else:
        for validation in new_validations:
            health = _safe_attr(validation, "health_state", "unknown")
            health_value = _safe_attr(health, "value", health)
            lines.append(
                f"- {_safe_attr(validation, 'validation_id', 'unknown_validation')} "
                f"| health={health_value} "
                f"| action={_safe_attr(validation, 'recommended_action', 'unknown')}"
            )

    lines.extend(
        [
            "",
            "NEW COMPLETION DECISIONS",
            "------------------------",
        ]
    )

    if not new_completion_decisions:
        lines.append("none")
    else:
        for decision in new_completion_decisions:
            lines.append(
                f"- {_safe_attr(decision, 'decision_id', 'unknown_completion')} "
                f"| state={_safe_attr(decision, 'completion_state', 'unknown')} "
                f"| action={_safe_attr(decision, 'recommended_action', 'unknown')} "
                f"| complete={_safe_attr(decision, 'is_complete', False)}"
            )

    lines.extend(
        [
            "",
            "NEW JUDGMENT OBSERVATIONS",
            "-------------------------",
            ", ".join(judgment_observation_refs) if judgment_observation_refs else "none",
            "",
            "BRIDGE NOTE",
            "-----------",
            (
                "This output was captured from the existing Microcycle execution path. "
                "It still requires operator checkpoint review before task completion."
            ),
        ]
    )

    return "\n".join(lines)


def _build_attempt_summary(
    *,
    new_reports: List[Any],
    new_packets: List[Any],
    new_completion_decisions: List[Any],
) -> str:
    completion_text = "no completion decision"

    if new_completion_decisions:
        latest = new_completion_decisions[-1]
        completion_text = (
            f"completion={_safe_attr(latest, 'completion_state', 'unknown')}, "
            f"action={_safe_attr(latest, 'recommended_action', 'unknown')}"
        )

    return (
        f"Captured {len(new_reports)} report(s), {len(new_packets)} packet(s), "
        f"{len(new_completion_decisions)} completion decision(s); {completion_text}."
    )


# ============================================================
# PUBLIC BRIDGE ENTRYPOINT
# ============================================================

def execute_runtime_task_with_microcycle(
    *,
    task: RuntimeTask,
    cycle: Any,
    runtime_topology: Any = None,
    operator_note: str = "",
    create_checkpoint: bool = True,
) -> RuntimeExecutionBridgeResult:
    """
    Execute one scoped RuntimeTask through the current live Microcycle.

    This is intentionally narrow:
    - only task.runtime_target_ref == cycle.triad.triad_id is allowed
    - topology-only nodes/triads are rejected as live targets
    - output is captured into RuntimeExecutionAttempt
    - operator checkpoint remains required
    """

    triad = _safe_attr(cycle, "triad", None)

    if triad is None:
        raise ValueError("Cycle does not expose a live triad.")

    live_triad_ref = _clean_text(_safe_attr(triad, "triad_id", ""))

    if not live_triad_ref:
        raise ValueError("Cycle live triad has no triad_id.")

    if task.runtime_target_ref != live_triad_ref:
        raise ValueError(
            "V4.9 bridge can only execute the current live Microcycle triad. "
            f"task.runtime_target_ref={task.runtime_target_ref}, "
            f"live_triad_ref={live_triad_ref}"
        )

    if runtime_topology is not None:
        task_validation = validate_runtime_task(
            task,
            runtime_topology=runtime_topology,
        )

        if not task_validation.is_valid:
            raise ValueError(
                "Runtime task failed validation before bridge execution: "
                f"{task_validation.warning_flags}"
            )

    if task.state == RUNTIME_TASK_STATE_IDLE:
        start_runtime_task(
            task,
            operator_note="Runtime execution bridge started the scoped task.",
        )
    elif task.state != RUNTIME_TASK_STATE_ACTIVE:
        raise ValueError(
            "Runtime execution bridge requires task state idle or active. "
            f"Current state: {task.state}"
        )

    _apply_task_guidance_to_cycle(
        cycle,
        task,
        operator_note=operator_note,
    )

    cycle_state = _safe_attr(cycle, "cycle_state", None)
    cycle_id_before = _safe_attr(cycle_state, "cycle_id", None)

    report_count_before = len(_safe_attr(cycle, "reports", []))
    packet_count_before = len(_safe_attr(cycle, "packets", []))
    validation_count_before = len(_safe_attr(cycle, "validations", []))
    completion_count_before = len(_safe_attr(cycle, "completion_decisions", []))
    judgment_counts_before = _count_judgment_observations(cycle)

    logs = cycle.run_until_pause_or_complete()

    cycle_state_after = _safe_attr(cycle, "cycle_state", None)
    cycle_id_after = _safe_attr(cycle_state_after, "cycle_id", None)

    new_reports = _safe_attr(cycle, "reports", [])[report_count_before:]
    new_packets = _safe_attr(cycle, "packets", [])[packet_count_before:]
    new_validations = _safe_attr(cycle, "validations", [])[validation_count_before:]
    new_completion_decisions = _safe_attr(cycle, "completion_decisions", [])[
        completion_count_before:
    ]

    judgment_observation_refs = _new_judgment_observation_refs(
        cycle,
        judgment_counts_before,
    )

    completed_cycle_id = _choose_completed_cycle_id(
        new_reports=new_reports,
        new_packets=new_packets,
        new_completion_decisions=new_completion_decisions,
        fallback_cycle_id=cycle_id_before,
    )

    report_refs = _refs(new_reports, "report_id")
    packet_refs = _refs(new_packets, "packet_id")
    validation_refs = _refs(new_validations, "validation_id")
    completion_decision_refs = _refs(new_completion_decisions, "decision_id")

    output_text = _build_attempt_output_text(
        task=task,
        logs=logs,
        new_reports=new_reports,
        new_packets=new_packets,
        new_validations=new_validations,
        new_completion_decisions=new_completion_decisions,
        judgment_observation_refs=judgment_observation_refs,
    )

    output_summary = _build_attempt_summary(
        new_reports=new_reports,
        new_packets=new_packets,
        new_completion_decisions=new_completion_decisions,
    )

    latest_completion_ref = (
        completion_decision_refs[-1]
        if completion_decision_refs
        else None
    )

    attempt: RuntimeExecutionAttempt = record_runtime_execution_attempt(
        task,
        output_text=output_text,
        output_summary=output_summary,
        source_runtime_ref=live_triad_ref,
        cycle_id=completed_cycle_id,
        report_refs=report_refs,
        packet_refs=packet_refs,
        completion_decision_ref=latest_completion_ref,
        judgment_observation_refs=judgment_observation_refs,
        operator_notes=operator_note,
        metadata={
            "bridge_version": RUNTIME_EXECUTION_BRIDGE_VERSION,
            "cycle_id_before": cycle_id_before,
            "cycle_id_after": cycle_id_after,
            "validation_refs": validation_refs,
        },
    )

    checkpoint: Optional[RuntimeCheckpoint] = None

    if create_checkpoint:
        checkpoint = create_runtime_checkpoint(
            task,
            attempt_ref=attempt.attempt_id,
            prompt_to_operator=(
                "Review this captured Microcycle output before approving, "
                "revising, blocking, or creating follow-up work."
            ),
            metadata={
                "bridge_version": RUNTIME_EXECUTION_BRIDGE_VERSION,
                "completed_cycle_id": completed_cycle_id,
            },
        )

    return RuntimeExecutionBridgeResult(
        task_ref=task.task_id,
        runtime_target_ref=task.runtime_target_ref,
        cycle_id_before=cycle_id_before,
        cycle_id_after=cycle_id_after,
        completed_cycle_id=completed_cycle_id,
        logs=logs,
        attempt_ref=attempt.attempt_id,
        checkpoint_ref=checkpoint.checkpoint_id if checkpoint is not None else None,
        reports_created=len(new_reports),
        packets_created=len(new_packets),
        validations_created=len(new_validations),
        completion_decisions_created=len(new_completion_decisions),
        report_refs=report_refs,
        packet_refs=packet_refs,
        validation_refs=validation_refs,
        completion_decision_refs=completion_decision_refs,
        judgment_observation_refs=judgment_observation_refs,
    )


def format_runtime_execution_bridge_result(
    result: RuntimeExecutionBridgeResult,
) -> str:
    lines = [
        "RUNTIME EXECUTION BRIDGE RESULT",
        "===============================",
        f"Task Ref: {result.task_ref}",
        f"Runtime Target Ref: {result.runtime_target_ref}",
        f"Cycle Before: {result.cycle_id_before or 'none'}",
        f"Cycle After: {result.cycle_id_after or 'none'}",
        f"Completed Cycle: {result.completed_cycle_id or 'none'}",
        f"Attempt Ref: {result.attempt_ref or 'none'}",
        f"Checkpoint Ref: {result.checkpoint_ref or 'none'}",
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
        f"Validation Refs: {', '.join(result.validation_refs) if result.validation_refs else 'none'}",
        (
            "Completion Decision Refs: "
            f"{', '.join(result.completion_decision_refs) if result.completion_decision_refs else 'none'}"
        ),
        (
            "Judgment Observation Refs: "
            f"{', '.join(result.judgment_observation_refs) if result.judgment_observation_refs else 'none'}"
        ),
        "",
        "LOGS",
        "----",
    ]

    if result.logs:
        lines.extend([f"- {log}" for log in result.logs])
    else:
        lines.append("none")

    return "\n".join(lines)