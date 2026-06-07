from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_child_question_prerequisite_completion import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
    ObjectiveAgentChildQuestionPrerequisiteCompletionResult,
    complete_child_question_prerequisites_from_consumed_answers,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.5
# CHILD QUESTION PREREQUISITE COMPLETION RUNTIME HANDLER ADAPTER
# ============================================================
#
# What this module does:
# - Wraps the existing V5.24.5 child-question prerequisite completion backend.
# - Provides an executor-compatible runtime handler.
# - Reads workflow and child_answer_consumption_result from a runtime holder.
# - Calls complete_child_question_prerequisites_from_consumed_answers(...).
# - Stores child_question_prerequisite_completion_result back into the holder.
# - Stores updated_workflow back into the holder for the next scanner step.
#
# Boundary:
# - Adapter/handler only.
# - Does not replace objective_agent_child_question_prerequisite_completion.py.
# - Does not redefine the V5.24.5 backend completion runtime.
# - Does not route child questions.
# - Does not answer child questions.
# - Does not build child answer packets.
# - Does not consume child answers at the asking node.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build or consume uphill answers.
# - Does not execute live providers/models.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION = (
    "v5_27_5_child_question_prerequisite_completion_runtime_handler"
)

OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_KIND = (
    "objective_agent_child_question_prerequisite_completion_runtime_handler"
)

OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_STATUS_READY = (
    "child_question_prerequisite_completion_runtime_handler_ready"
)
OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_STATUS_BLOCKED = (
    "child_question_prerequisite_completion_runtime_handler_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentChildQuestionPrerequisiteCompletionRuntimeHandlerReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    wrapped_backend_version: str = ""

    handler_id: str = ""
    expected_step_type: str = ""

    workflow_key: str = ""
    child_answer_consumption_result_key: str = ""
    child_question_prerequisite_completion_result_key: str = ""
    updated_workflow_key: str = ""

    result_id: str = ""

    # Intended adapter behavior.
    wraps_existing_backend: bool = True
    exports_executor_handler: bool = True
    stores_result_in_holder: bool = True
    stores_updated_workflow_in_holder: bool = True

    # Protected boundaries.
    replaces_existing_backend: bool = False
    routes_child_questions: bool = False
    answers_child_questions: bool = False
    builds_child_answer_packets: bool = False
    consumes_child_answers_at_asking_node: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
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


def validate_child_question_prerequisite_completion_runtime_adapter_backend_result(
    result: Optional[ObjectiveAgentChildQuestionPrerequisiteCompletionResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_child_question_prerequisite_completion_result"]

    if result.version != OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION:
        blockers.append(
            "invalid_wrapped_child_question_prerequisite_completion_version"
        )

    if not _clean_text(result.result_id):
        blockers.append("missing_child_question_prerequisite_completion_result_id")

    if result.completed and result.completed_prerequisite_count <= 0:
        blockers.append("completed_child_question_prerequisite_result_has_no_completions")

    if (
        result.completed
        and result.completed_prerequisite_count
        != result.child_question_prerequisite_count
    ):
        blockers.append("not_all_child_question_prerequisites_completed")

    if result.routes_child_questions:
        blockers.append("v5_27_5_adapter_may_not_route_child_questions")

    if result.answers_child_questions:
        blockers.append("v5_27_5_adapter_may_not_answer_child_questions")

    if result.builds_child_answer_packets:
        blockers.append("v5_27_5_adapter_may_not_build_child_answer_packets")

    if result.consumes_child_answers_at_asking_node:
        blockers.append("v5_27_5_adapter_may_not_consume_child_answers")

    if result.creates_leaf_tasks:
        blockers.append("v5_27_5_adapter_may_not_create_leaf_tasks")

    if result.executes_leaf_tasks:
        blockers.append("v5_27_5_adapter_may_not_execute_leaf_tasks")

    if result.consumes_leaf_results:
        blockers.append("v5_27_5_adapter_may_not_consume_leaf_results")

    if result.builds_original_parent_uphill_answer:
        blockers.append("v5_27_5_adapter_may_not_build_uphill_answer")

    if result.consumes_original_parent_uphill_answer:
        blockers.append("v5_27_5_adapter_may_not_consume_uphill_answer")

    if result.creates_runtime_tasks:
        blockers.append("v5_27_5_adapter_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_27_5_adapter_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_27_5_adapter_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_27_5_adapter_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_27_5_adapter_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_27_5_adapter_may_not_route_or_control_judgment")

    blockers.extend(result.blocking_flags)

    return blockers


def build_child_question_prerequisite_completion_runtime_handler_report(
    *,
    report_id: str = "v5_27_5_child_question_prerequisite_completion_runtime_handler_report",
    handler_id: str = "v5_27_5_child_question_prerequisite_completion_runtime_handler",
    workflow_key: str = "workflow",
    child_answer_consumption_result_key: str = "child_answer_consumption_result",
    child_question_prerequisite_completion_result_key: str = (
        "child_question_prerequisite_completion_result"
    ),
    updated_workflow_key: str = "workflow",
    result_id: str = "child_question_prerequisite_completion_result",
) -> ObjectiveAgentChildQuestionPrerequisiteCompletionRuntimeHandlerReport:
    cleaned_report_id = (
        _clean_text(report_id)
        or "v5_27_5_child_question_prerequisite_completion_runtime_handler_report"
    )

    return ObjectiveAgentChildQuestionPrerequisiteCompletionRuntimeHandlerReport(
        version=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
        built=True,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_KIND,
        status=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_STATUS_READY,
        wrapped_backend_version=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION,
        handler_id=_clean_text(handler_id)
        or "v5_27_5_child_question_prerequisite_completion_runtime_handler",
        expected_step_type=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
        ),
        workflow_key=_clean_text(workflow_key) or "workflow",
        child_answer_consumption_result_key=(
            _clean_text(child_answer_consumption_result_key)
            or "child_answer_consumption_result"
        ),
        child_question_prerequisite_completion_result_key=(
            _clean_text(child_question_prerequisite_completion_result_key)
            or "child_question_prerequisite_completion_result"
        ),
        updated_workflow_key=_clean_text(updated_workflow_key) or "workflow",
        result_id=(
            _clean_text(result_id)
            or "child_question_prerequisite_completion_result"
        ),
        wraps_existing_backend=True,
        exports_executor_handler=True,
        stores_result_in_holder=True,
        stores_updated_workflow_in_holder=True,
        replaces_existing_backend=False,
        routes_child_questions=False,
        answers_child_questions=False,
        builds_child_answer_packets=False,
        consumes_child_answers_at_asking_node=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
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
            "Child-question prerequisite completion runtime handler adapter is ready."
        ),
    )


def validate_child_question_prerequisite_completion_runtime_handler_report(
    report: Optional[
        ObjectiveAgentChildQuestionPrerequisiteCompletionRuntimeHandlerReport
    ],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_child_question_prerequisite_completion_runtime_handler_report"]

    if (
        report.version
        != OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION
    ):
        blockers.append(
            "invalid_child_question_prerequisite_completion_runtime_handler_version"
        )

    if not _clean_text(report.report_id):
        blockers.append(
            "missing_child_question_prerequisite_completion_runtime_handler_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_KIND
    ):
        blockers.append(
            "invalid_child_question_prerequisite_completion_runtime_handler_kind"
        )

    if not report.wraps_existing_backend:
        blockers.append(
            "child_question_prerequisite_completion_handler_must_wrap_existing_backend"
        )

    if report.replaces_existing_backend:
        blockers.append("v5_27_5_handler_may_not_replace_existing_backend")

    if not report.exports_executor_handler:
        blockers.append(
            "child_question_prerequisite_completion_handler_must_export_executor_handler"
        )

    if not report.stores_result_in_holder:
        blockers.append(
            "child_question_prerequisite_completion_handler_must_store_result_in_holder"
        )

    if not report.stores_updated_workflow_in_holder:
        blockers.append(
            "child_question_prerequisite_completion_handler_must_store_updated_workflow"
        )

    if (
        report.wrapped_backend_version
        != OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
    ):
        blockers.append("wrapped_backend_version_mismatch")

    if (
        report.expected_step_type
        != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
    ):
        blockers.append(
            "unexpected_runtime_step_type_for_child_question_prerequisite_completion_handler"
        )

    if report.routes_child_questions:
        blockers.append("v5_27_5_handler_may_not_route_child_questions")

    if report.answers_child_questions:
        blockers.append("v5_27_5_handler_may_not_answer_child_questions")

    if report.builds_child_answer_packets:
        blockers.append("v5_27_5_handler_may_not_build_child_answer_packets")

    if report.consumes_child_answers_at_asking_node:
        blockers.append("v5_27_5_handler_may_not_consume_child_answers")

    if report.creates_leaf_tasks:
        blockers.append("v5_27_5_handler_may_not_create_leaf_tasks")

    if report.executes_leaf_tasks:
        blockers.append("v5_27_5_handler_may_not_execute_leaf_tasks")

    if report.consumes_leaf_results:
        blockers.append("v5_27_5_handler_may_not_consume_leaf_results")

    if report.builds_uphill_answers:
        blockers.append("v5_27_5_handler_may_not_build_uphill_answers")

    if report.consumes_uphill_answers:
        blockers.append("v5_27_5_handler_may_not_consume_uphill_answers")

    if report.creates_runtime_tasks:
        blockers.append("v5_27_5_handler_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_27_5_handler_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_27_5_handler_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_27_5_handler_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_27_5_handler_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_27_5_handler_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_27_5_handler_may_not_enable_organic_growth")

    blockers.extend(report.blocking_flags)

    return blockers


def make_child_question_prerequisite_completion_runtime_handler(
    *,
    registry_holder: dict[str, Any],
    workflow_key: str = "workflow",
    child_answer_consumption_result_key: str = "child_answer_consumption_result",
    child_question_prerequisite_completion_result_key: str = (
        "child_question_prerequisite_completion_result"
    ),
    updated_workflow_key: str = "workflow",
    result_id: str = "child_question_prerequisite_completion_result",
) -> ObjectiveAgentRuntimeStepHandler:
    """
    Build an executor-compatible adapter around the existing V5.24.5
    child-question prerequisite completion backend.
    """

    def _handler(step: Any):
        workflow = registry_holder.get(workflow_key)
        child_answer_consumption_result = registry_holder.get(
            child_answer_consumption_result_key
        )

        result = complete_child_question_prerequisites_from_consumed_answers(
            workflow=workflow,
            child_answer_consumption_result=child_answer_consumption_result,
            result_id=result_id,
        )

        registry_holder[child_question_prerequisite_completion_result_key] = result
        registry_holder["latest_result"] = result

        if result.updated_workflow is not None:
            registry_holder[updated_workflow_key] = result.updated_workflow

        validation_blockers = (
            validate_child_question_prerequisite_completion_runtime_adapter_backend_result(
                result
            )
        )

        return make_runtime_step_handler_result(
            handler_id="v5_27_5_child_question_prerequisite_completion_runtime_handler",
            succeeded=bool(result.completed and not validation_blockers),
            result_ref=result.result_id,
            result_summary=(
                f"Completed {result.completed_prerequisite_count} child-question "
                "prerequisite(s) from consumed child answers."
            ),
            mutated_workflow=bool(result.marks_child_question_prerequisites_complete),
            mutated_node_metadata=False,
            warning_flags=list(result.warning_flags),
            blocking_flags=[
                *list(result.blocking_flags),
                *[
                    f"child_question_prerequisite_completion_runtime_adapter:{flag}"
                    for flag in validation_blockers
                    if flag not in result.blocking_flags
                ],
            ],
            metadata={
                "runtime_step_id": _clean_text(getattr(step, "step_id", "")),
                "runtime_step_type": _clean_text(getattr(step, "step_type", "")),
                "expected_step_type": (
                    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
                ),
                "wrapped_backend_version": (
                    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_VERSION
                ),
                "child_question_prerequisite_completion_result_id": result.result_id,
                "child_answer_consumption_result_id": (
                    result.child_answer_consumption_result_id
                ),
                "completed_prerequisite_count": result.completed_prerequisite_count,
                "completed_prerequisite_ids": list(result.completed_prerequisite_ids),
                "workflow_id": result.workflow_id,
                "workflow_status_after": result.workflow_status_after,
                "ready_to_answer_uphill_after": result.ready_to_answer_uphill_after,
            },
        )

    return _handler


def format_child_question_prerequisite_completion_runtime_handler_report(
    report: ObjectiveAgentChildQuestionPrerequisiteCompletionRuntimeHandlerReport,
) -> str:
    validation_blockers = (
        validate_child_question_prerequisite_completion_runtime_handler_report(report)
    )

    lines = [
        "OBJECTIVE AGENT CHILD QUESTION PREREQUISITE COMPLETION RUNTIME HANDLER",
        "=====================================================================",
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
        f"- Child answer consumption result key: {report.child_answer_consumption_result_key}",
        f"- Completion result key: {report.child_question_prerequisite_completion_result_key}",
        f"- Updated workflow key: {report.updated_workflow_key}",
        "",
        "Adapter behavior:",
        f"- Wraps existing backend: {report.wraps_existing_backend}",
        f"- Exports executor handler: {report.exports_executor_handler}",
        f"- Stores result in holder: {report.stores_result_in_holder}",
        f"- Stores updated workflow in holder: {report.stores_updated_workflow_in_holder}",
        f"- Replaces existing backend: {report.replaces_existing_backend}",
        "",
        "Protected boundaries:",
        f"- Routes child questions: {report.routes_child_questions}",
        f"- Answers child questions: {report.answers_child_questions}",
        f"- Builds child answer packets: {report.builds_child_answer_packets}",
        f"- Consumes child answers at asking node: {report.consumes_child_answers_at_asking_node}",
        f"- Creates leaf tasks: {report.creates_leaf_tasks}",
        f"- Executes leaf tasks: {report.executes_leaf_tasks}",
        f"- Consumes leaf results: {report.consumes_leaf_results}",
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


def objective_agent_child_question_prerequisite_completion_runtime_handler_boundary_summary() -> list[str]:
    return [
        "V5.27.5 creates an executor-compatible adapter for the existing child-question prerequisite completion backend.",
        "It wraps objective_agent_child_question_prerequisite_completion.py instead of replacing it.",
        "It calls complete_child_question_prerequisites_from_consumed_answers from the V5.24.5 backend.",
        "It stores child_question_prerequisite_completion_result in a runtime registry holder.",
        "It stores updated_workflow in the runtime holder for the next scanner step.",
        "It marks child-question prerequisites complete through the existing backend.",
        "It rebuilds workflow readiness through the existing backend.",
        "It does not route child questions.",
        "It does not answer child questions.",
        "It does not build child answer packets.",
        "It does not consume child answers at the asking node.",
        "It does not create leaf tasks.",
        "It does not execute leaf tasks.",
        "It does not consume leaf results.",
        "It does not build or consume uphill answers.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]