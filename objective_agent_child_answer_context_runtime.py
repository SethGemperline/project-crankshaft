from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
    ObjectiveAgentDownhillAnswerCycleContext,
    ObjectiveAgentDownhillQuestionIntakeApplyResult,
    prepare_downhill_question_answer_context_for_target_agent,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.2
# CHILD ANSWER CONTEXT RUNTIME HANDLER
# ============================================================
#
# What this module does:
# - Builds child answer-cycle contexts from routed child downhill questions.
# - Applies answer-readiness metadata to each child state through the existing
#   V5.21.3 intake backend.
# - Produces a scanner-compatible answer_context_report for the V5.25 scanner.
# - Provides an executor-compatible handler factory for the V5.27 runtime chain.
#
# Boundary:
# - Child answer context readiness only.
# - Does not build child answer packets.
# - Does not consume child answers at the asking node.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not execute live providers/models.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION = (
    "v5_27_2_child_answer_context_runtime_handler"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_KIND = (
    "objective_agent_child_answer_context_runtime"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BUILT = (
    "child_answer_context_runtime_built"
)
OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BLOCKED = (
    "child_answer_context_runtime_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerContextRecord:
    target_node_id: str
    target_node_label: str

    selected_question_id: str = ""
    source_node_id: str = ""
    source_node_label: str = ""

    applied: bool = False
    answer_context_ready: bool = False
    target_state_updated: bool = False
    node_metadata_refreshed: bool = False

    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None
    intake_apply_result: Optional[ObjectiveAgentDownhillQuestionIntakeApplyResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_context is not None:
            payload["answer_context"] = self.answer_context.to_dict()

        if self.intake_apply_result is not None:
            payload["intake_apply_result"] = self.intake_apply_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerContextRuntimeResult:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    tree_id: str = ""

    asking_node_id: str = ""
    asking_node_label: str = ""

    answer_context_count: int = 0
    ready_answer_context_count: int = 0
    blocked_answer_context_count: int = 0

    target_node_ids: list[str] = field(default_factory=list)
    ready_target_node_ids: list[str] = field(default_factory=list)
    blocked_target_node_ids: list[str] = field(default_factory=list)

    context_records: list[ObjectiveAgentChildAnswerContextRecord] = field(
        default_factory=list
    )

    # V5.27.2 intended mutation.
    mutates_agent_registry: bool = True
    mutates_node_metadata: bool = True

    # Protected boundaries.
    builds_child_answer_packets: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["context_records"] = [
            record.to_dict()
            for record in self.context_records
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    return _clean_text(getattr(node, "label", "")) or node_id


def _source_from_records(
    records: list[ObjectiveAgentChildAnswerContextRecord],
) -> tuple[str, str]:
    for record in records:
        if record.source_node_id:
            return record.source_node_id, record.source_node_label

    return "", ""


def _blocked_result(
    *,
    report_id: str,
    tree: Any = None,
    asking_node_id: str = "",
    asking_node_label: str = "",
    target_node_ids: Optional[list[str]] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentChildAnswerContextRuntimeResult:
    return ObjectiveAgentChildAnswerContextRuntimeResult(
        version=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION,
        built=False,
        report_id=_clean_text(report_id) or "child_answer_context_runtime_blocked",
        report_kind=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_KIND,
        status=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BLOCKED,
        tree_id=_tree_id(tree),
        asking_node_id=_clean_text(asking_node_id),
        asking_node_label=_clean_text(asking_node_label),
        target_node_ids=list(target_node_ids or []),
        mutates_agent_registry=False,
        mutates_node_metadata=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_child_answer_context_runtime_result(
    result: Optional[ObjectiveAgentChildAnswerContextRuntimeResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_child_answer_context_runtime_result"]

    if result.version != OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION:
        blockers.append("invalid_child_answer_context_runtime_version")

    if not _clean_text(result.report_id):
        blockers.append("missing_child_answer_context_runtime_report_id")

    if result.report_kind != OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_KIND:
        blockers.append("invalid_child_answer_context_runtime_kind")

    if result.built and result.status != OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BUILT:
        blockers.append("built_child_answer_context_runtime_has_wrong_status")

    if result.built and result.answer_context_count <= 0:
        blockers.append("built_child_answer_context_runtime_has_no_contexts")

    if result.built and result.ready_answer_context_count != result.answer_context_count:
        blockers.append("built_child_answer_context_runtime_not_all_contexts_ready")

    if result.answer_context_count != len(result.context_records):
        blockers.append("child_answer_context_runtime_context_count_mismatch")

    if result.built and not _clean_text(result.asking_node_id):
        blockers.append("missing_asking_node_id")

    if result.built and not _clean_text(result.asking_node_label):
        blockers.append("missing_asking_node_label")

    if result.builds_child_answer_packets:
        blockers.append("v5_27_2_may_not_build_child_answer_packets")

    if result.consumes_child_answers:
        blockers.append("v5_27_2_may_not_consume_child_answers")

    if result.completes_child_question_prerequisites:
        blockers.append("v5_27_2_may_not_complete_child_question_prerequisites")

    if result.rolls_prerequisite_readiness:
        blockers.append("v5_27_2_may_not_roll_prerequisite_readiness")

    if result.builds_uphill_answers:
        blockers.append("v5_27_2_may_not_build_uphill_answers")

    if result.consumes_uphill_answers:
        blockers.append("v5_27_2_may_not_consume_uphill_answers")

    if result.creates_runtime_tasks:
        blockers.append("v5_27_2_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_27_2_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_27_2_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_27_2_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_27_2_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_27_2_may_not_route_or_control_judgment")

    if result.organic_growth_enabled:
        blockers.append("v5_27_2_may_not_enable_organic_growth")

    blockers.extend(result.blocking_flags)

    return blockers


def build_child_answer_context_runtime_report_for_targets(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_ids: list[str],
    report_id: str = "child_answer_context_runtime_report",
    built_at: str = "",
    applied_at: str = "",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChildAnswerContextRuntimeResult]:
    """
    Build answer-cycle contexts for multiple child nodes that already have routed
    pending downhill questions.

    This is the runtime bridge for the V5.27 child-answer chain. It prepares the
    report shape that the existing V5.25 scanner can use as answer_context_report.
    """

    if registry is None:
        return registry, _blocked_result(
            report_id=report_id,
            tree=tree,
            target_node_ids=list(target_node_ids or []),
            message="Cannot build child answer contexts: registry is missing.",
            blocking_flags=["missing_objective_agent_registry"],
        )

    cleaned_report_id = _clean_text(report_id) or "child_answer_context_runtime_report"
    cleaned_target_ids = [
        _clean_text(target_id)
        for target_id in list(target_node_ids or [])
        if _clean_text(target_id)
    ]

    if not cleaned_target_ids:
        return registry, _blocked_result(
            report_id=cleaned_report_id,
            tree=tree,
            target_node_ids=[],
            message="Cannot build child answer contexts: no target child nodes were provided.",
            blocking_flags=["missing_target_node_ids"],
        )

    current_registry = registry
    records: list[ObjectiveAgentChildAnswerContextRecord] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for target_node_id in cleaned_target_ids:
        current_registry, apply_result = prepare_downhill_question_answer_context_for_target_agent(
            tree=tree,
            registry=current_registry,
            target_node_id=target_node_id,
            built_at=built_at or None,
            applied_at=applied_at or None,
        )

        answer_context = apply_result.answer_context

        source_node_id = _clean_text(getattr(answer_context, "source_node_id", ""))
        source_node_label = _clean_text(getattr(answer_context, "source_node_label", ""))

        record = ObjectiveAgentChildAnswerContextRecord(
            target_node_id=apply_result.target_node_id,
            target_node_label=apply_result.target_node_label or _node_label(
                tree,
                target_node_id,
            ),
            selected_question_id=apply_result.selected_question_id,
            source_node_id=source_node_id,
            source_node_label=source_node_label,
            applied=apply_result.applied,
            answer_context_ready=apply_result.answer_context_ready,
            target_state_updated=apply_result.target_state_updated,
            node_metadata_refreshed=apply_result.node_metadata_refreshed,
            answer_context=answer_context,
            intake_apply_result=apply_result,
            warning_flags=list(apply_result.warning_flags),
            blocking_flags=list(apply_result.blocking_flags),
        )

        records.append(record)
        warning_flags.extend(apply_result.warning_flags)
        blocking_flags.extend(apply_result.blocking_flags)

        if not apply_result.applied:
            blocking_flags.append(
                f"child_answer_context_not_applied:{target_node_id}"
            )

    ready_records = [
        record
        for record in records
        if record.applied and record.answer_context_ready and not record.blocking_flags
    ]
    blocked_records = [
        record
        for record in records
        if record.blocking_flags or not record.applied
    ]

    asking_node_id, asking_node_label = _source_from_records(records)

    built = bool(
        records
        and len(ready_records) == len(records)
        and not blocking_flags
        and _clean_text(asking_node_id)
    )

    return current_registry, ObjectiveAgentChildAnswerContextRuntimeResult(
        version=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION,
        built=built,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_KIND,
        status=(
            OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_STATUS_BLOCKED
        ),
        tree_id=_tree_id(tree),
        asking_node_id=asking_node_id,
        asking_node_label=asking_node_label,
        answer_context_count=len(records),
        ready_answer_context_count=len(ready_records),
        blocked_answer_context_count=len(blocked_records),
        target_node_ids=cleaned_target_ids,
        ready_target_node_ids=[record.target_node_id for record in ready_records],
        blocked_target_node_ids=[record.target_node_id for record in blocked_records],
        context_records=records,
        mutates_agent_registry=True,
        mutates_node_metadata=True,
        builds_child_answer_packets=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            f"Prepared {len(ready_records)} child answer context(s) for {asking_node_label}."
            if built
            else "Child answer context runtime was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_child_answer_context_runtime_handler(
    *,
    tree: Any,
    registry_holder: dict[str, Any],
    target_node_ids: list[str],
    report_id: str = "child_answer_context_runtime_report",
    built_at: str = "",
    applied_at: str = "",
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible handler for V5.27.2.

    The handler receives a RuntimeStep, uses the supplied holder's current
    registry, builds answer contexts, and writes the updated registry/result
    back into the holder.
    """

    def _handler(step: Any):
        current_registry = registry_holder.get("registry")

        updated_registry, result = build_child_answer_context_runtime_report_for_targets(
            tree=tree,
            registry=current_registry,
            target_node_ids=target_node_ids,
            report_id=report_id,
            built_at=built_at,
            applied_at=applied_at,
        )

        registry_holder["registry"] = updated_registry
        registry_holder["answer_context_report"] = result
        registry_holder["latest_result"] = result

        validation_blockers = validate_child_answer_context_runtime_result(result)

        return make_runtime_step_handler_result(
            handler_id="v5_27_2_child_answer_context_runtime_handler",
            succeeded=bool(result.built and not validation_blockers),
            result_ref=result.report_id,
            result_summary=(
                f"Prepared {result.ready_answer_context_count} child answer "
                "context(s) for runtime answer packet build."
            ),
            mutated_agent_registry=result.mutates_agent_registry,
            mutated_node_metadata=result.mutates_node_metadata,
            warning_flags=list(result.warning_flags),
            blocking_flags=[
                *list(result.blocking_flags),
                *[
                    f"child_answer_context_runtime:{flag}"
                    for flag in validation_blockers
                    if flag not in result.blocking_flags
                ],
            ],
            metadata={
                "runtime_step_id": _clean_text(getattr(step, "step_id", "")),
                "runtime_step_type": _clean_text(getattr(step, "step_type", "")),
                "expected_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
                "answer_context_report_id": result.report_id,
                "answer_context_count": result.answer_context_count,
                "ready_answer_context_count": result.ready_answer_context_count,
                "asking_node_id": result.asking_node_id,
                "asking_node_label": result.asking_node_label,
                "intake_backend_version": OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
            },
        )

    return _handler


def format_child_answer_context_runtime_result(
    result: ObjectiveAgentChildAnswerContextRuntimeResult,
) -> str:
    validation_blockers = validate_child_answer_context_runtime_result(result)

    lines = [
        "OBJECTIVE AGENT CHILD ANSWER CONTEXT RUNTIME",
        "============================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Status: {result.status}",
        f"Report id: {result.report_id}",
        f"Asking node: {result.asking_node_label} [{result.asking_node_id}]",
        f"Answer contexts: {result.answer_context_count}",
        f"Ready contexts: {result.ready_answer_context_count}",
        f"Blocked contexts: {result.blocked_answer_context_count}",
        "",
        "Target children:",
    ]

    if result.context_records:
        for record in result.context_records:
            lines.append(
                f"- {record.target_node_label} [{record.target_node_id}] "
                f"ready={record.answer_context_ready} applied={record.applied} "
                f"question={record.selected_question_id}"
            )
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Mutation summary:",
            f"- Mutates agent registry: {result.mutates_agent_registry}",
            f"- Mutates node metadata: {result.mutates_node_metadata}",
            "",
            "Protected boundaries:",
            f"- Builds child answer packets: {result.builds_child_answer_packets}",
            f"- Consumes child answers: {result.consumes_child_answers}",
            f"- Completes child-question prerequisites: {result.completes_child_question_prerequisites}",
            f"- Rolls prerequisite readiness: {result.rolls_prerequisite_readiness}",
            f"- Builds uphill answers: {result.builds_uphill_answers}",
            f"- Consumes uphill answers: {result.consumes_uphill_answers}",
            f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
            f"- Recursive execution started: {result.recursive_execution_started}",
            f"- Calls live provider: {result.calls_live_provider}",
            f"- Judgment control enabled: {result.judgment_control_enabled}",
            f"- Organic growth enabled: {result.organic_growth_enabled}",
        ]
    )

    if result.message:
        lines.extend(["", "Message:", result.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_answer_context_runtime_boundary_summary() -> list[str]:
    return [
        "V5.27.2 builds child answer contexts from routed child downhill questions.",
        "It uses the existing V5.21.3 downhill question intake backend.",
        "It applies answer-readiness metadata to child agent states.",
        "It produces a scanner-compatible answer_context_report.",
        "It provides an executor-compatible runtime handler factory.",
        "It does not build child answer packets.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]