from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_ready_uphill_answer_consumption import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
    ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult,
    consume_ready_uphill_answer_at_parent,
)
from objective_agent_registry import ObjectiveAgentRegistry
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.2
# READY UPHILL ANSWER CONSUMPTION RUNTIME HANDLER ADAPTER
# ============================================================
#
# What this module does:
# - Wraps the existing V5.23.11 ready uphill answer consumption backend.
# - Provides an executor-compatible runtime handler.
# - Reads workflow/ready_answer_result from a runtime holder.
# - Calls consume_ready_uphill_answer_at_parent(...).
# - Stores ready_answer_consumption_result back into the runtime holder.
#
# Boundary:
# - Adapter/handler only.
# - Does not replace objective_agent_ready_uphill_answer_consumption.py.
# - Does not redefine the V5.23.11 backend parent-consumption runtime.
# - Consumes an already-built uphill answer at the parent/source node only.
# - Does not generate a new answer.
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


OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION = (
    "v5_28_2_ready_uphill_answer_consumption_runtime_handler"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND = (
    "objective_agent_ready_uphill_answer_consumption_runtime_handler"
)

OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_READY = (
    "ready_uphill_answer_consumption_runtime_handler_ready"
)
OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_BLOCKED = (
    "ready_uphill_answer_consumption_runtime_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentReadyUphillAnswerConsumptionRuntimeHandlerReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    wrapped_backend_version: str = ""

    handler_id: str = ""
    expected_step_type: str = ""

    workflow_key: str = ""
    ready_answer_result_key: str = ""
    ready_answer_consumption_result_key: str = ""

    consumption_id: str = ""

    # Intended adapter behavior.
    wraps_existing_backend: bool = True
    exports_executor_handler: bool = True
    stores_result_in_holder: bool = True

    # Protected boundaries.
    replaces_existing_backend: bool = False
    generates_new_answer: bool = False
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


def validate_ready_uphill_answer_consumption_runtime_adapter_backend_result(
    result: Optional[ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_ready_uphill_answer_consumption_result"]

    if result.version != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION:
        blockers.append("invalid_wrapped_ready_uphill_answer_consumption_version")

    if not _clean_text(result.consumption_id):
        blockers.append("missing_ready_uphill_answer_consumption_id")

    if result.consumed and result.consumed_answer_count <= 0:
        blockers.append("consumed_ready_uphill_answer_result_has_no_consumed_answers")

    if result.consumed and not result.consumes_uphill_answer_at_parent:
        blockers.append("consumed_ready_uphill_answer_flag_false")

    if result.consumed and not result.mutates_parent_agent_state:
        blockers.append("consumed_ready_uphill_answer_did_not_mutate_parent_agent")

    if result.consumed and not result.marks_child_answer_packet_consumed:
        blockers.append("consumed_ready_uphill_answer_did_not_mark_child_packet_consumed")

    if result.generates_new_answer:
        blockers.append("v5_28_2_adapter_may_not_generate_new_answer")

    if result.routes_child_questions:
        blockers.append("v5_28_2_adapter_may_not_route_child_questions")

    if result.answers_descendant_child_questions:
        blockers.append("v5_28_2_adapter_may_not_answer_descendant_child_questions")

    if result.realizes_leaf_tasks:
        blockers.append("v5_28_2_adapter_may_not_create_leaf_tasks")

    if result.executes_leaf_tasks:
        blockers.append("v5_28_2_adapter_may_not_execute_leaf_tasks")

    if result.consumes_leaf_results:
        blockers.append("v5_28_2_adapter_may_not_consume_leaf_results")

    if result.builds_parent_or_higher_packets:
        blockers.append("v5_28_2_adapter_may_not_build_parent_or_higher_packets")

    if result.creates_runtime_tasks:
        blockers.append("v5_28_2_adapter_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_28_2_adapter_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_28_2_adapter_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_28_2_adapter_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_28_2_adapter_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_28_2_adapter_may_not_route_or_control_judgment")

    blockers.extend(result.blocking_flags)

    return blockers


def build_ready_uphill_answer_consumption_runtime_handler_report(
    *,
    report_id: str = "v5_28_2_ready_uphill_answer_consumption_runtime_handler_report",
    handler_id: str = "v5_28_2_ready_uphill_answer_consumption_runtime_handler",
    workflow_key: str = "workflow",
    ready_answer_result_key: str = "ready_answer_result",
    ready_answer_consumption_result_key: str = "ready_answer_consumption_result",
    consumption_id: str = "ready_uphill_answer_consumption_result",
) -> ObjectiveAgentReadyUphillAnswerConsumptionRuntimeHandlerReport:
    cleaned_report_id = (
        _clean_text(report_id)
        or "v5_28_2_ready_uphill_answer_consumption_runtime_handler_report"
    )

    return ObjectiveAgentReadyUphillAnswerConsumptionRuntimeHandlerReport(
        version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
        built=True,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND,
        status=(
            OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_STATUS_READY
        ),
        wrapped_backend_version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
        handler_id=(
            _clean_text(handler_id)
            or "v5_28_2_ready_uphill_answer_consumption_runtime_handler"
        ),
        expected_step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        workflow_key=_clean_text(workflow_key) or "workflow",
        ready_answer_result_key=(
            _clean_text(ready_answer_result_key)
            or "ready_answer_result"
        ),
        ready_answer_consumption_result_key=(
            _clean_text(ready_answer_consumption_result_key)
            or "ready_answer_consumption_result"
        ),
        consumption_id=(
            _clean_text(consumption_id)
            or "ready_uphill_answer_consumption_result"
        ),
        wraps_existing_backend=True,
        exports_executor_handler=True,
        stores_result_in_holder=True,
        replaces_existing_backend=False,
        generates_new_answer=False,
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
        message="Ready uphill answer consumption runtime handler adapter is ready.",
    )


def validate_ready_uphill_answer_consumption_runtime_handler_report(
    report: Optional[ObjectiveAgentReadyUphillAnswerConsumptionRuntimeHandlerReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_ready_uphill_answer_consumption_runtime_handler_report"]

    if (
        report.version
        != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION
    ):
        blockers.append(
            "invalid_ready_uphill_answer_consumption_runtime_handler_version"
        )

    if not _clean_text(report.report_id):
        blockers.append(
            "missing_ready_uphill_answer_consumption_runtime_handler_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_KIND
    ):
        blockers.append(
            "invalid_ready_uphill_answer_consumption_runtime_handler_kind"
        )

    if not report.wraps_existing_backend:
        blockers.append(
            "ready_uphill_answer_consumption_handler_must_wrap_existing_backend"
        )

    if report.replaces_existing_backend:
        blockers.append("v5_28_2_handler_may_not_replace_existing_backend")

    if not report.exports_executor_handler:
        blockers.append(
            "ready_uphill_answer_consumption_handler_must_export_executor_handler"
        )

    if not report.stores_result_in_holder:
        blockers.append(
            "ready_uphill_answer_consumption_handler_must_store_result_in_holder"
        )

    if (
        report.wrapped_backend_version
        != OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
    ):
        blockers.append("wrapped_backend_version_mismatch")

    if report.expected_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER:
        blockers.append(
            "unexpected_runtime_step_type_for_ready_uphill_answer_consumption_handler"
        )

    if report.generates_new_answer:
        blockers.append("v5_28_2_handler_may_not_generate_new_answer")

    if report.routes_child_questions:
        blockers.append("v5_28_2_handler_may_not_route_child_questions")

    if report.answers_descendant_child_questions:
        blockers.append("v5_28_2_handler_may_not_answer_descendant_child_questions")

    if report.creates_leaf_tasks:
        blockers.append("v5_28_2_handler_may_not_create_leaf_tasks")

    if report.executes_leaf_tasks:
        blockers.append("v5_28_2_handler_may_not_execute_leaf_tasks")

    if report.consumes_leaf_results:
        blockers.append("v5_28_2_handler_may_not_consume_leaf_results")

    if report.builds_parent_or_higher_packets:
        blockers.append("v5_28_2_handler_may_not_build_parent_or_higher_packets")

    if report.creates_runtime_tasks:
        blockers.append("v5_28_2_handler_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_28_2_handler_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_28_2_handler_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_28_2_handler_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_28_2_handler_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_28_2_handler_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_28_2_handler_may_not_enable_organic_growth")

    blockers.extend(report.blocking_flags)

    return blockers


def make_ready_uphill_answer_consumption_runtime_handler(
    *,
    tree: Any,
    registry_holder: dict[str, Any],
    workflow_key: str = "workflow",
    ready_answer_result_key: str = "ready_answer_result",
    ready_answer_consumption_result_key: str = "ready_answer_consumption_result",
    consumption_id: str = "ready_uphill_answer_consumption_result",
    consumed_at: Optional[str] = None,
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible adapter around the existing V5.23.11 parent
    consumes ready uphill answer backend.
    """

    def _handler(step: Any):
        current_registry: Optional[ObjectiveAgentRegistry] = registry_holder.get(
            "registry"
        )
        workflow = registry_holder.get(workflow_key)
        ready_answer_result = registry_holder.get(ready_answer_result_key)

        updated_registry, result = consume_ready_uphill_answer_at_parent(
            tree=tree,
            registry=current_registry,
            workflow=workflow,
            ready_answer_result=ready_answer_result,
            consumption_id=consumption_id,
            consumed_at=consumed_at,
        )

        registry_holder["registry"] = updated_registry
        registry_holder[ready_answer_consumption_result_key] = result
        registry_holder["latest_result"] = result

        validation_blockers = (
            validate_ready_uphill_answer_consumption_runtime_adapter_backend_result(
                result
            )
        )

        return make_runtime_step_handler_result(
            handler_id="v5_28_2_ready_uphill_answer_consumption_runtime_handler",
            succeeded=bool(result.consumed and not validation_blockers),
            result_ref=result.consumption_id,
            result_summary=(
                f"{result.parent_node_label} consumed ready uphill answer "
                f"{result.answer_packet_id} from {result.child_node_label}."
            ),
            mutated_agent_registry=bool(
                result.parent_state_updated or result.child_state_updated
            ),
            mutated_node_metadata=bool(
                result.parent_node_metadata_refreshed
                or result.child_node_metadata_refreshed
            ),
            warning_flags=list(result.warning_flags),
            blocking_flags=[
                *list(result.blocking_flags),
                *[
                    f"ready_uphill_answer_consumption_runtime_adapter:{flag}"
                    for flag in validation_blockers
                    if flag not in result.blocking_flags
                ],
            ],
            metadata={
                "runtime_step_id": _clean_text(getattr(step, "step_id", "")),
                "runtime_step_type": _clean_text(getattr(step, "step_type", "")),
                "expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
                ),
                "wrapped_backend_version": (
                    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
                ),
                "ready_answer_consumption_id": result.consumption_id,
                "ready_answer_id": result.ready_answer_id,
                "answer_packet_id": result.answer_packet_id,
                "workflow_id": result.workflow_id,
                "parent_node_id": result.parent_node_id,
                "parent_node_label": result.parent_node_label,
                "child_node_id": result.child_node_id,
                "child_node_label": result.child_node_label,
                "consumed_answer_count": result.consumed_answer_count,
            },
        )

    return _handler


def format_ready_uphill_answer_consumption_runtime_handler_report(
    report: ObjectiveAgentReadyUphillAnswerConsumptionRuntimeHandlerReport,
) -> str:
    validation_blockers = (
        validate_ready_uphill_answer_consumption_runtime_handler_report(report)
    )

    lines = [
        "OBJECTIVE AGENT READY UPHILL ANSWER CONSUMPTION RUNTIME HANDLER",
        "================================================================",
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
        f"- Ready answer result key: {report.ready_answer_result_key}",
        f"- Ready answer consumption result key: {report.ready_answer_consumption_result_key}",
        "",
        "Adapter behavior:",
        f"- Wraps existing backend: {report.wraps_existing_backend}",
        f"- Exports executor handler: {report.exports_executor_handler}",
        f"- Stores result in holder: {report.stores_result_in_holder}",
        f"- Replaces existing backend: {report.replaces_existing_backend}",
        "",
        "Protected boundaries:",
        f"- Generates new answer: {report.generates_new_answer}",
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


def objective_agent_ready_uphill_answer_consumption_runtime_handler_boundary_summary() -> list[str]:
    return [
        "V5.28.2 creates an executor-compatible adapter for the existing ready uphill answer consumption backend.",
        "It wraps objective_agent_ready_uphill_answer_consumption.py instead of replacing it.",
        "It calls consume_ready_uphill_answer_at_parent from the V5.23.11 backend.",
        "It stores ready_answer_consumption_result in a runtime registry holder.",
        "It consumes an already-built uphill answer at the parent/source node.",
        "It mutates parent and child/workstream agent state through the existing backend.",
        "It marks the child/workstream answer packet consumed through the existing backend.",
        "It does not generate a new answer.",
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