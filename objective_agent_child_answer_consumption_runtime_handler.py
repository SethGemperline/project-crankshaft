from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_answer_consumption_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
    ObjectiveAgentChildAnswerConsumptionRuntimeResult,
    consume_child_answer_packets_at_asking_node,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.4
# CHILD ANSWER CONSUMPTION RUNTIME HANDLER ADAPTER
# ============================================================
#
# What this module does:
# - Wraps the existing V5.24.4 child answer consumption runtime backend.
# - Provides an executor-compatible runtime handler.
# - Reads child_answer_result from a runtime holder.
# - Calls consume_child_answer_packets_at_asking_node(...).
# - Stores child_answer_consumption_result back into the runtime holder.
#
# Boundary:
# - Adapter/handler only.
# - Does not replace objective_agent_child_answer_consumption_runtime.py.
# - Does not redefine the V5.24.4 backend consumption runtime.
# - Does not build child answer packets.
# - Does not answer child questions.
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


OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION = (
    "v5_27_4_child_answer_consumption_runtime_handler"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND = (
    "objective_agent_child_answer_consumption_runtime_handler"
)

OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_READY = (
    "child_answer_consumption_runtime_handler_ready"
)
OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_BLOCKED = (
    "child_answer_consumption_runtime_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentChildAnswerConsumptionRuntimeHandlerReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    wrapped_backend_version: str = ""

    handler_id: str = ""
    expected_step_type: str = ""

    child_answer_result_key: str = ""
    child_answer_consumption_result_key: str = ""

    result_id: str = ""

    # Intended adapter behavior.
    wraps_existing_backend: bool = True
    exports_executor_handler: bool = True
    stores_result_in_holder: bool = True

    # Protected boundaries.
    replaces_existing_backend: bool = False
    builds_child_answer_packets: bool = False
    answers_child_questions: bool = False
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
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def validate_child_answer_consumption_runtime_adapter_backend_result(
    result: Optional[ObjectiveAgentChildAnswerConsumptionRuntimeResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_child_answer_consumption_runtime_result"]

    if result.version != OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION:
        blockers.append("invalid_wrapped_child_answer_consumption_runtime_version")

    if not _clean_text(result.result_id):
        blockers.append("missing_child_answer_consumption_runtime_result_id")

    if result.consumed and result.consumed_answer_count <= 0:
        blockers.append("consumed_child_answer_runtime_has_no_consumed_answers")

    if result.consumed and result.consumed_answer_count != result.child_answer_record_count:
        blockers.append("not_all_child_answers_consumed")

    if result.answers_child_questions:
        blockers.append("v5_27_4_adapter_may_not_answer_child_questions")

    if result.builds_child_answer_packets:
        blockers.append("v5_27_4_adapter_may_not_build_child_answer_packets")

    if result.marks_prerequisites_complete:
        blockers.append("v5_27_4_adapter_may_not_complete_prerequisites")

    if result.rolls_up_workflow_readiness:
        blockers.append("v5_27_4_adapter_may_not_roll_readiness")

    if result.builds_original_parent_uphill_answer:
        blockers.append("v5_27_4_adapter_may_not_build_uphill_answer")

    if result.creates_leaf_tasks:
        blockers.append("v5_27_4_adapter_may_not_create_leaf_tasks")

    if result.executes_leaf_tasks:
        blockers.append("v5_27_4_adapter_may_not_execute_leaf_tasks")

    if result.consumes_leaf_results:
        blockers.append("v5_27_4_adapter_may_not_consume_leaf_results")

    if result.creates_runtime_tasks:
        blockers.append("v5_27_4_adapter_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_27_4_adapter_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_27_4_adapter_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_27_4_adapter_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_27_4_adapter_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_27_4_adapter_may_not_route_or_control_judgment")

    blockers.extend(result.blocking_flags)

    return blockers


def build_child_answer_consumption_runtime_handler_report(
    *,
    report_id: str = "v5_27_4_child_answer_consumption_runtime_handler_report",
    handler_id: str = "v5_27_4_child_answer_consumption_runtime_handler",
    child_answer_result_key: str = "child_answer_result",
    child_answer_consumption_result_key: str = "child_answer_consumption_result",
    result_id: str = "child_answer_consumption_runtime_result",
) -> ObjectiveAgentChildAnswerConsumptionRuntimeHandlerReport:
    cleaned_report_id = (
        _clean_text(report_id)
        or "v5_27_4_child_answer_consumption_runtime_handler_report"
    )

    return ObjectiveAgentChildAnswerConsumptionRuntimeHandlerReport(
        version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
        built=True,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND,
        status=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_READY,
        wrapped_backend_version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
        handler_id=_clean_text(handler_id)
        or "v5_27_4_child_answer_consumption_runtime_handler",
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        child_answer_result_key=_clean_text(child_answer_result_key)
        or "child_answer_result",
        child_answer_consumption_result_key=_clean_text(
            child_answer_consumption_result_key
        )
        or "child_answer_consumption_result",
        result_id=_clean_text(result_id)
        or "child_answer_consumption_runtime_result",
        wraps_existing_backend=True,
        exports_executor_handler=True,
        stores_result_in_holder=True,
        replaces_existing_backend=False,
        builds_child_answer_packets=False,
        answers_child_questions=False,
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
        message="Child answer consumption runtime handler adapter is ready.",
    )


def validate_child_answer_consumption_runtime_handler_report(
    report: Optional[ObjectiveAgentChildAnswerConsumptionRuntimeHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_child_answer_consumption_runtime_handler_report"]

    if report.version != OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION:
        blockers.append("invalid_child_answer_consumption_runtime_handler_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_child_answer_consumption_runtime_handler_report_id")

    if report.report_kind != OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND:
        blockers.append("invalid_child_answer_consumption_runtime_handler_kind")

    if not report.wraps_existing_backend:
        blockers.append("child_answer_consumption_handler_must_wrap_existing_backend")

    if report.replaces_existing_backend:
        blockers.append("v5_27_4_handler_may_not_replace_existing_backend")

    if not report.exports_executor_handler:
        blockers.append("child_answer_consumption_handler_must_export_executor_handler")

    if not report.stores_result_in_holder:
        blockers.append("child_answer_consumption_handler_must_store_result_in_holder")

    if report.wrapped_backend_version != OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION:
        blockers.append("wrapped_backend_version_mismatch")

    if report.expected_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER:
        blockers.append("unexpected_runtime_step_type_for_child_answer_consumption_handler")

    if report.builds_child_answer_packets:
        blockers.append("v5_27_4_handler_may_not_build_child_answer_packets")

    if report.answers_child_questions:
        blockers.append("v5_27_4_handler_may_not_answer_child_questions")

    if report.completes_child_question_prerequisites:
        blockers.append("v5_27_4_handler_may_not_complete_child_question_prerequisites")

    if report.rolls_prerequisite_readiness:
        blockers.append("v5_27_4_handler_may_not_roll_prerequisite_readiness")

    if report.builds_uphill_answers:
        blockers.append("v5_27_4_handler_may_not_build_uphill_answers")

    if report.consumes_uphill_answers:
        blockers.append("v5_27_4_handler_may_not_consume_uphill_answers")

    if report.creates_runtime_tasks:
        blockers.append("v5_27_4_handler_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_27_4_handler_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_27_4_handler_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_27_4_handler_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_27_4_handler_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_27_4_handler_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_27_4_handler_may_not_enable_organic_growth")

    blockers.extend(report.blocking_flags)

    return blockers


def make_child_answer_consumption_runtime_handler(
    *,
    tree: Any,
    registry_holder: dict[str, Any],
    child_answer_result_key: str = "child_answer_result",
    child_answer_consumption_result_key: str = "child_answer_consumption_result",
    result_id: str = "child_answer_consumption_runtime_result",
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible adapter around the existing V5.24.4 child
    answer consumption runtime backend.
    """

    def _handler(step: Any):
        current_registry: Optional[ObjectiveAgentRegistry] = registry_holder.get(
            "registry"
        )
        child_answer_result = registry_holder.get(child_answer_result_key)

        updated_registry, result = consume_child_answer_packets_at_asking_node(
            tree=tree,
            registry=current_registry,
            child_answer_result=child_answer_result,
            result_id=result_id,
        )

        registry_holder["registry"] = updated_registry
        registry_holder[child_answer_consumption_result_key] = result
        registry_holder["latest_result"] = result

        validation_blockers = validate_child_answer_consumption_runtime_adapter_backend_result(
            result
        )

        return make_runtime_step_handler_result(
            handler_id="v5_27_4_child_answer_consumption_runtime_handler",
            succeeded=bool(result.consumed and not validation_blockers),
            result_ref=result.result_id,
            result_summary=(
                f"Consumed {result.consumed_answer_count} child answer packet(s) "
                "at the asking node."
            ),
            mutated_agent_registry=bool(result.mutates_asking_node_state),
            mutated_node_metadata=bool(result.mutates_asking_node_state),
            warning_flags=list(result.warning_flags),
            blocking_flags=[
                *list(result.blocking_flags),
                *[
                    f"child_answer_consumption_runtime_adapter:{flag}"
                    for flag in validation_blockers
                    if flag not in result.blocking_flags
                ],
            ],
            metadata={
                "runtime_step_id": _clean_text(getattr(step, "step_id", "")),
                "runtime_step_type": _clean_text(getattr(step, "step_type", "")),
                "expected_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
                "wrapped_backend_version": OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_VERSION,
                "child_answer_consumption_result_id": result.result_id,
                "child_answer_runtime_result_id": result.child_answer_runtime_result_id,
                "consumed_answer_count": result.consumed_answer_count,
                "consumed_answer_packet_ids": list(result.consumed_answer_packet_ids),
                "prerequisite_ids_ready_for_completion": list(
                    result.prerequisite_ids_ready_for_completion
                ),
                "asking_node_id": result.asking_node_id,
                "asking_node_label": result.asking_node_label,
            },
        )

    return _handler


def format_child_answer_consumption_runtime_handler_report(
    report: ObjectiveAgentChildAnswerConsumptionRuntimeHandlerReport,
) -> str:
    validation_blockers = validate_child_answer_consumption_runtime_handler_report(
        report
    )

    lines = [
        "OBJECTIVE AGENT CHILD ANSWER CONSUMPTION RUNTIME HANDLER",
        "=======================================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        f"Handler id: {report.handler_id}",
        f"Expected step type: {report.expected_step_type}",
        f"Wrapped backend version: {report.wrapped_backend_version}",
        "",
        "Runtime holder keys:",
        f"- Child answer result key: {report.child_answer_result_key}",
        f"- Child answer consumption result key: {report.child_answer_consumption_result_key}",
        "",
        "Adapter behavior:",
        f"- Wraps existing backend: {report.wraps_existing_backend}",
        f"- Exports executor handler: {report.exports_executor_handler}",
        f"- Stores result in holder: {report.stores_result_in_holder}",
        f"- Replaces existing backend: {report.replaces_existing_backend}",
        "",
        "Protected boundaries:",
        f"- Builds child answer packets: {report.builds_child_answer_packets}",
        f"- Answers child questions: {report.answers_child_questions}",
        f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
        f"- Builds uphill answers: {report.builds_uphill_answers}",
        f"- Consumes uphill answers: {report.consumes_uphill_answers}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Recursive execution started: {report.recursive_execution_started}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Judgment control enabled: {report.judgment_control_enabled}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_child_answer_consumption_runtime_handler_boundary_summary() -> list[str]:
    return [
        "V5.27.4 creates an executor-compatible adapter for the existing child answer consumption runtime.",
        "It wraps objective_agent_child_answer_consumption_runtime.py instead of replacing it.",
        "It calls consume_child_answer_packets_at_asking_node from the V5.24.4 backend.",
        "It stores child_answer_consumption_result in a runtime registry holder for the next scanner step.",
        "It does not build child answer packets.",
        "It does not answer child questions.",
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