from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_ready_uphill_answer import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
    ObjectiveAgentReadyUphillAnswerResult,
    build_ready_workflow_uphill_answer_packet,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.1
# READY UPHILL ANSWER RUNTIME HANDLER ADAPTER
# ============================================================
#
# What this module does:
# - Wraps the existing V5.23.10 ready workflow uphill answer backend.
# - Provides an executor-compatible runtime handler.
# - Reads workflow/readiness_result from a runtime holder.
# - Calls build_ready_workflow_uphill_answer_packet(...).
# - Stores ready_answer_result back into the runtime holder.
#
# Boundary:
# - Adapter/handler only.
# - Does not replace objective_agent_ready_uphill_answer.py.
# - Does not redefine the V5.23.10 backend answer runtime.
# - Builds the ready uphill answer packet only.
# - Does not consume the uphill answer at the parent.
# - Does not route child questions.
# - Does not answer descendant child questions.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build parent/higher packets.
# - Does not execute live providers/models.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION = (
    "v5_28_1_ready_uphill_answer_runtime_handler"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_KIND = (
    "objective_agent_ready_uphill_answer_runtime_handler"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_STATUS_READY = (
    "ready_uphill_answer_runtime_handler_ready"
)
OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_STATUS_BLOCKED = (
    "ready_uphill_answer_runtime_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentReadyUphillAnswerRuntimeHandlerReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    wrapped_backend_version: str = ""

    handler_id: str = ""
    expected_step_type: str = ""

    workflow_key: str = ""
    readiness_result_key: str = ""
    ready_answer_result_key: str = ""

    answer_id: str = ""
    answer_packet_id: str = ""

    # Intended adapter behavior.
    wraps_existing_backend: bool = True
    exports_executor_handler: bool = True
    stores_result_in_holder: bool = True

    # Protected boundaries.
    replaces_existing_backend: bool = False
    consumes_uphill_answer_at_parent: bool = False
    routes_child_questions: bool = False
    answers_descendant_child_questions: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_parent_or_higher_packets: bool = False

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


def validate_ready_uphill_answer_runtime_adapter_backend_result(
    result: Optional[ObjectiveAgentReadyUphillAnswerResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_ready_uphill_answer_result"]

    if result.version != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION:
        blockers.append("invalid_wrapped_ready_uphill_answer_version")

    if not _clean_text(result.answer_id):
        blockers.append("missing_ready_uphill_answer_id")

    if result.built and not _clean_text(result.answer_packet_id):
        blockers.append("built_ready_uphill_answer_missing_packet_id")

    if result.built and not result.builds_uphill_answer:
        blockers.append("built_ready_uphill_answer_flag_false")

    if result.built and not result.mutates_answering_agent_state:
        blockers.append("built_ready_uphill_answer_did_not_mutate_answering_agent")

    if result.consumes_uphill_answer_at_parent:
        blockers.append("v5_28_1_adapter_may_not_consume_uphill_answer_at_parent")

    if result.routes_child_questions:
        blockers.append("v5_28_1_adapter_may_not_route_child_questions")

    if result.answers_descendant_child_questions:
        blockers.append("v5_28_1_adapter_may_not_answer_descendant_child_questions")

    if result.realizes_leaf_tasks:
        blockers.append("v5_28_1_adapter_may_not_create_leaf_tasks")

    if result.executes_leaf_tasks:
        blockers.append("v5_28_1_adapter_may_not_execute_leaf_tasks")

    if result.consumes_leaf_results:
        blockers.append("v5_28_1_adapter_may_not_consume_leaf_results")

    if result.builds_parent_or_higher_packets:
        blockers.append("v5_28_1_adapter_may_not_build_parent_or_higher_packets")

    if result.creates_runtime_tasks:
        blockers.append("v5_28_1_adapter_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_28_1_adapter_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_28_1_adapter_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_28_1_adapter_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_28_1_adapter_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_28_1_adapter_may_not_route_or_control_judgment")

    blockers.extend(result.blocking_flags)

    return blockers


def build_ready_uphill_answer_runtime_handler_report(
    *,
    report_id: str = "v5_28_1_ready_uphill_answer_runtime_handler_report",
    handler_id: str = "v5_28_1_ready_uphill_answer_runtime_handler",
    workflow_key: str = "workflow",
    readiness_result_key: str = "readiness_result",
    ready_answer_result_key: str = "ready_answer_result",
    answer_id: str = "ready_uphill_answer_result",
    answer_packet_id: str = "ready_uphill_answer_packet",
) -> ObjectiveAgentReadyUphillAnswerRuntimeHandlerReport:
    cleaned_report_id = (
        _clean_text(report_id)
        or "v5_28_1_ready_uphill_answer_runtime_handler_report"
    )

    return ObjectiveAgentReadyUphillAnswerRuntimeHandlerReport(
        version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION,
        built=True,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_KIND,
        status=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_STATUS_READY,
        wrapped_backend_version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
        handler_id=(
            _clean_text(handler_id)
            or "v5_28_1_ready_uphill_answer_runtime_handler"
        ),
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        workflow_key=_clean_text(workflow_key) or "workflow",
        readiness_result_key=_clean_text(readiness_result_key) or "readiness_result",
        ready_answer_result_key=(
            _clean_text(ready_answer_result_key)
            or "ready_answer_result"
        ),
        answer_id=_clean_text(answer_id) or "ready_uphill_answer_result",
        answer_packet_id=_clean_text(answer_packet_id) or "ready_uphill_answer_packet",
        wraps_existing_backend=True,
        exports_executor_handler=True,
        stores_result_in_holder=True,
        replaces_existing_backend=False,
        consumes_uphill_answer_at_parent=False,
        routes_child_questions=False,
        answers_descendant_child_questions=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_parent_or_higher_packets=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message="Ready uphill answer runtime handler adapter is ready.",
    )


def validate_ready_uphill_answer_runtime_handler_report(
    report: Optional[ObjectiveAgentReadyUphillAnswerRuntimeHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_ready_uphill_answer_runtime_handler_report"]

    if report.version != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION:
        blockers.append("invalid_ready_uphill_answer_runtime_handler_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_ready_uphill_answer_runtime_handler_report_id")

    if report.report_kind != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_KIND:
        blockers.append("invalid_ready_uphill_answer_runtime_handler_kind")

    if not report.wraps_existing_backend:
        blockers.append("ready_uphill_answer_handler_must_wrap_existing_backend")

    if report.replaces_existing_backend:
        blockers.append("v5_28_1_handler_may_not_replace_existing_backend")

    if not report.exports_executor_handler:
        blockers.append("ready_uphill_answer_handler_must_export_executor_handler")

    if not report.stores_result_in_holder:
        blockers.append("ready_uphill_answer_handler_must_store_result_in_holder")

    if report.wrapped_backend_version != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION:
        blockers.append("wrapped_backend_version_mismatch")

    if report.expected_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL:
        blockers.append("unexpected_runtime_step_type_for_ready_uphill_answer_handler")

    if report.consumes_uphill_answer_at_parent:
        blockers.append("v5_28_1_handler_may_not_consume_uphill_answer_at_parent")

    if report.routes_child_questions:
        blockers.append("v5_28_1_handler_may_not_route_child_questions")

    if report.answers_descendant_child_questions:
        blockers.append("v5_28_1_handler_may_not_answer_descendant_child_questions")

    if report.creates_leaf_tasks:
        blockers.append("v5_28_1_handler_may_not_create_leaf_tasks")

    if report.executes_leaf_tasks:
        blockers.append("v5_28_1_handler_may_not_execute_leaf_tasks")

    if report.consumes_leaf_results:
        blockers.append("v5_28_1_handler_may_not_consume_leaf_results")

    if report.builds_parent_or_higher_packets:
        blockers.append("v5_28_1_handler_may_not_build_parent_or_higher_packets")

    if report.creates_runtime_tasks:
        blockers.append("v5_28_1_handler_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_28_1_handler_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_28_1_handler_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_28_1_handler_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_28_1_handler_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_28_1_handler_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_28_1_handler_may_not_enable_organic_growth")

    blockers.extend(report.blocking_flags)

    return blockers


def make_ready_uphill_answer_runtime_handler(
    *,
    tree: Any,
    registry_holder: dict[str, Any],
    workflow_key: str = "workflow",
    readiness_result_key: str = "readiness_result",
    ready_answer_result_key: str = "ready_answer_result",
    answer_id: str = "ready_uphill_answer_result",
    answer_packet_id: str = "ready_uphill_answer_packet",
    built_at: Optional[str] = None,
    answered_at: Optional[str] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible adapter around the existing V5.23.10 ready
    workflow uphill answer backend.
    """

    def _handler(step: Any):
        current_registry: Optional[ObjectiveAgentRegistry] = registry_holder.get(
            "registry"
        )
        workflow = registry_holder.get(workflow_key)
        readiness_result = registry_holder.get(readiness_result_key)

        updated_registry, result = build_ready_workflow_uphill_answer_packet(
            tree=tree,
            registry=current_registry,
            workflow=workflow,
            readiness_result=readiness_result,
            answer_id=answer_id,
            answer_packet_id=answer_packet_id,
            built_at=built_at,
            answered_at=answered_at,
        )

        registry_holder["registry"] = updated_registry
        registry_holder[ready_answer_result_key] = result
        registry_holder["latest_result"] = result

        validation_blockers = validate_ready_uphill_answer_runtime_adapter_backend_result(
            result
        )

        return make_runtime_step_handler_result(
            handler_id="v5_28_1_ready_uphill_answer_runtime_handler",
            succeeded=bool(result.built and not validation_blockers),
            result_ref=result.answer_id,
            result_summary=(
                f"Built ready uphill answer packet {result.answer_packet_id} "
                f"from {result.source_node_label} to {result.parent_source_node_label}."
            ),
            mutated_agent_registry=bool(result.mutates_answering_agent_state),
            mutated_node_metadata=bool(result.mutates_answering_agent_state),
            warning_flags=list(result.warning_flags),
            blocking_flags=[
                *list(result.blocking_flags),
                *[
                    f"ready_uphill_answer_runtime_adapter:{flag}"
                    for flag in validation_blockers
                    if flag not in result.blocking_flags
                ],
            ],
            metadata={
                "runtime_step_id": _clean_text(getattr(step, "step_id", "")),
                "runtime_step_type": _clean_text(getattr(step, "step_type", "")),
                "expected_step_type": OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
                "wrapped_backend_version": OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
                "ready_answer_id": result.answer_id,
                "answer_packet_id": result.answer_packet_id,
                "workflow_id": result.workflow_id,
                "source_node_id": result.source_node_id,
                "source_node_label": result.source_node_label,
                "parent_source_node_id": result.parent_source_node_id,
                "parent_source_node_label": result.parent_source_node_label,
            },
        )

    return _handler


def format_ready_uphill_answer_runtime_handler_report(
    report: ObjectiveAgentReadyUphillAnswerRuntimeHandlerReport,
) -> str:
    validation_blockers = validate_ready_uphill_answer_runtime_handler_report(report)

    lines = [
        "OBJECTIVE AGENT READY UPHILL ANSWER RUNTIME HANDLER",
        "==================================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        f"Handler id: {report.handler_id}",
        f"Expected step type: {report.expected_step_type}",
        f"Wrapped backend version: {report.wrapped_backend_version}",
        "",
        "Runtime holder keys:",
        f"- Workflow key: {report.workflow_key}",
        f"- Readiness result key: {report.readiness_result_key}",
        f"- Ready answer result key: {report.ready_answer_result_key}",
        "",
        "Adapter behavior:",
        f"- Wraps existing backend: {report.wraps_existing_backend}",
        f"- Exports executor handler: {report.exports_executor_handler}",
        f"- Stores result in holder: {report.stores_result_in_holder}",
        f"- Replaces existing backend: {report.replaces_existing_backend}",
        "",
        "Protected boundaries:",
        f"- Consumes uphill answer at parent: {report.consumes_uphill_answer_at_parent}",
        f"- Routes child questions: {report.routes_child_questions}",
        f"- Answers descendant child questions: {report.answers_descendant_child_questions}",
        f"- Creates leaf tasks: {report.creates_leaf_tasks}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
        f"- Builds parent/higher packets: {report.builds_parent_or_higher_packets}",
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


def objective_agent_ready_uphill_answer_runtime_handler_boundary_summary() -> list[str]:
    return [
        "V5.28.1 creates an executor-compatible adapter for the existing ready uphill answer backend.",
        "It wraps objective_agent_ready_uphill_answer.py instead of replacing it.",
        "It calls build_ready_workflow_uphill_answer_packet from the V5.23.10 backend.",
        "It stores ready_answer_result in a runtime registry holder for the next scanner step.",
        "It builds the ready uphill answer packet.",
        "It marks the original parent downhill question answered on the answering agent through the existing backend.",
        "It stores the uphill answer packet on the answering agent state through the existing backend.",
        "It does not consume the uphill answer at the parent.",
        "It does not route child questions.",
        "It does not answer descendant child questions.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build parent/higher packets.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]