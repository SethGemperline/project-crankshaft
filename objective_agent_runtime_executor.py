from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from objective_agent_runtime_planner import (
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
    ObjectiveAgentRuntimeStepPlan,
    validate_runtime_step_plan,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    ObjectiveAgentRuntimeStep,
    make_objective_agent_runtime_step,
    validate_objective_agent_runtime_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.4
# RUNTIME STEP EXECUTOR
# ============================================================
#
# What this module does:
# - Reads a V5.25.3 runtime step plan.
# - Executes exactly one planned runtime step.
# - Uses an explicit handler map for executable step types.
# - Records execution result, mutation summary, boundary flags, and pause state.
# - Stops after one step.
#
# Boundary:
# - One-step executor only.
# - Does not scan runtime state.
# - Does not choose the next step.
# - Does not run a loop.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
#
# Note:
# - The executor is intentionally handler-based. V5.25.4 proves the runtime
#   execution shell, not every concrete backend dispatch path.
# - Concrete dispatch wiring can be added in later V5.25 slices.


OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION = "v5_25_4_runtime_step_executor"

OBJECTIVE_AGENT_RUNTIME_EXECUTION_KIND = "objective_agent_runtime_step_execution"

OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED = "runtime_step_executed"
OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED = "runtime_step_pause_executed"
OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED = "runtime_step_execution_blocked"
OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED = "runtime_step_execution_failed"


ObjectiveAgentRuntimeStepHandler = Callable[
    [ObjectiveAgentRuntimeStep],
    "ObjectiveAgentRuntimeStepHandlerResult",
]


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepHandlerResult:
    handler_id: str
    succeeded: bool

    result_ref: str = ""
    result_summary: str = ""

    mutated_agent_registry: bool = False
    mutated_leaf_registry: bool = False
    mutated_workflow: bool = False
    mutated_node_metadata: bool = False

    created_runtime_tasks: bool = False
    mutated_runtime_topology: bool = False
    mutated_objective_tree_structure: bool = False
    started_recursive_execution: bool = False
    called_live_provider: bool = False
    routed_or_controlled_judgment: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepExecutionResult:
    version: str
    executed: bool

    execution_id: str
    execution_kind: str
    status: str

    plan_id: str = ""
    planner_version: str = ""

    selected_step_id: str = ""
    selected_step_type: str = ""
    selected_step_priority: int = 0

    executed_step: Optional[ObjectiveAgentRuntimeStep] = None
    handler_result: Optional[ObjectiveAgentRuntimeStepHandlerResult] = None

    handler_id: str = ""
    result_ref: str = ""
    result_summary: str = ""

    pause_after_step: bool = True
    pause_only: bool = False
    stop_behavior: str = ""

    # V5.25.4 intended behavior.
    executes_exactly_one_step: bool = False
    selected_step_executed: bool = False

    # Handler-reported mutation flags.
    mutated_agent_registry: bool = False
    mutated_leaf_registry: bool = False
    mutated_workflow: bool = False
    mutated_node_metadata: bool = False

    # Protected boundaries.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    runs_loop: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.executed_step is not None:
            payload["executed_step"] = self.executed_step.to_dict()

        if self.handler_result is not None:
            payload["handler_result"] = self.handler_result.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_runtime_step_handler_result(
    *,
    handler_id: str,
    succeeded: bool,
    result_ref: str = "",
    result_summary: str = "",
    mutated_agent_registry: bool = False,
    mutated_leaf_registry: bool = False,
    mutated_workflow: bool = False,
    mutated_node_metadata: bool = False,
    created_runtime_tasks: bool = False,
    mutated_runtime_topology: bool = False,
    mutated_objective_tree_structure: bool = False,
    started_recursive_execution: bool = False,
    called_live_provider: bool = False,
    routed_or_controlled_judgment: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentRuntimeStepHandlerResult:
    return ObjectiveAgentRuntimeStepHandlerResult(
        handler_id=_clean_text(handler_id),
        succeeded=bool(succeeded),
        result_ref=_clean_text(result_ref),
        result_summary=_clean_text(result_summary),
        mutated_agent_registry=bool(mutated_agent_registry),
        mutated_leaf_registry=bool(mutated_leaf_registry),
        mutated_workflow=bool(mutated_workflow),
        mutated_node_metadata=bool(mutated_node_metadata),
        created_runtime_tasks=bool(created_runtime_tasks),
        mutated_runtime_topology=bool(mutated_runtime_topology),
        mutated_objective_tree_structure=bool(mutated_objective_tree_structure),
        started_recursive_execution=bool(started_recursive_execution),
        called_live_provider=bool(called_live_provider),
        routed_or_controlled_judgment=bool(routed_or_controlled_judgment),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata=dict(metadata or {}),
    )


def _clone_step_as_executed(
    *,
    step: ObjectiveAgentRuntimeStep,
    execution_id: str,
) -> ObjectiveAgentRuntimeStep:
    return make_objective_agent_runtime_step(
        step_id=step.step_id,
        step_type=step.step_type,
        title=step.title,
        rationale=step.rationale,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_EXECUTED,
        source_refs=step.source_refs,
        target_refs=step.target_refs,
        prerequisite_refs=step.prerequisite_refs,
        workflow_refs=step.workflow_refs,
        expected_mutation=step.expected_mutation,
        boundary=step.boundary,
        eligible=step.eligible,
        eligibility_reason=step.eligibility_reason,
        priority=step.priority,
        stop_behavior=step.stop_behavior,
        pause_after_step=step.pause_after_step,
        scanner_id=step.scanner_id,
        planner_id=step.planner_id,
        executor_id=execution_id,
        created_at=step.created_at,
        warning_flags=step.warning_flags,
        blocking_flags=step.blocking_flags,
        metadata={
            **dict(step.metadata),
            "executed_by": OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
            "execution_id": execution_id,
        },
    )


def _blocked_result(
    *,
    execution_id: str,
    plan: Optional[ObjectiveAgentRuntimeStepPlan],
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
    status: str = OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED,
) -> ObjectiveAgentRuntimeStepExecutionResult:
    selected_step = getattr(plan, "selected_step", None)

    return ObjectiveAgentRuntimeStepExecutionResult(
        version=OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
        executed=False,
        execution_id=_clean_text(execution_id) or "runtime_step_execution_blocked",
        execution_kind=OBJECTIVE_AGENT_RUNTIME_EXECUTION_KIND,
        status=status,
        plan_id=_clean_text(getattr(plan, "plan_id", "")),
        planner_version=_clean_text(getattr(plan, "version", "")),
        selected_step_id=_clean_text(getattr(plan, "selected_step_id", "")),
        selected_step_type=_clean_text(getattr(plan, "selected_step_type", "")),
        selected_step_priority=int(getattr(plan, "selected_step_priority", 0) or 0),
        executed_step=selected_step,
        pause_after_step=True,
        pause_only=False,
        executes_exactly_one_step=False,
        selected_step_executed=False,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )

def _handler_result_is_v5_46_live_route_child_question(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> bool:
    metadata = getattr(handler_result, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    return bool(
        step.step_type == "route_child_question"
        and metadata.get("v5_45_decision_point")
        in {
            "objective_interpretation",
            "child_proposal",
        }
        and metadata.get("candidate_material_only") is True
    )

def _handler_result_is_v5_50_live_answer_synthesis(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> bool:
    metadata = getattr(handler_result, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    return bool(
        step.step_type == "answer_uphill"
        and metadata.get("v5_45_decision_point") == "answer_synthesis"
        and handler_result.called_live_provider is True
    )

def _handler_result_is_v5_62_live_leaf_execution(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> bool:
    metadata = getattr(handler_result, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    return bool(
        step.step_type == "execute_leaf"
        and metadata.get("v5_45_decision_point") == "leaf_execution"
        and handler_result.called_live_provider is True
    )

def _handler_result_is_v5_68_live_compound_artifact(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> bool:
    metadata = getattr(handler_result, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    return bool(
        step.step_type == "compound_artifact"
        and metadata.get("v5_45_decision_point") == "compound_artifact"
        and metadata.get("v5_68_compound_artifact_result") is True
        and handler_result.called_live_provider is True
    )

def _handler_result_is_v5_71_live_coherence_review(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> bool:
    metadata = getattr(handler_result, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    return bool(
        step.step_type == "coherence_review"
        and metadata.get("v5_45_decision_point") == "coherence_review"
        and metadata.get("v5_71_coherence_review_result") is True
        and handler_result.called_live_provider is True
    )

def _validate_handler_result_against_boundaries(
    *,
    step: ObjectiveAgentRuntimeStep,
    handler_result: ObjectiveAgentRuntimeStepHandlerResult,
) -> list[str]:
    blockers: list[str] = []

    if handler_result.created_runtime_tasks:
        blockers.append("handler_created_runtime_tasks")

    if handler_result.mutated_runtime_topology:
        blockers.append("handler_mutated_runtime_topology")

    if handler_result.mutated_objective_tree_structure:
        blockers.append("handler_mutated_objective_tree_structure")

    if handler_result.started_recursive_execution:
        blockers.append("handler_started_recursive_execution")

    v5_46_live_route_child_question = (
        _handler_result_is_v5_46_live_route_child_question(
            step=step,
            handler_result=handler_result,
        )
    )

    v5_50_live_answer_synthesis = (
        _handler_result_is_v5_50_live_answer_synthesis(
            step=step,
            handler_result=handler_result,
        )
    )

    v5_62_live_leaf_execution = (
        _handler_result_is_v5_62_live_leaf_execution(
            step=step,
            handler_result=handler_result,
        )
    )

    v5_68_live_compound_artifact = (
        _handler_result_is_v5_68_live_compound_artifact(
            step=step,
            handler_result=handler_result,
        )
    )

    v5_71_live_coherence_review = (
        _handler_result_is_v5_71_live_coherence_review(
            step=step,
            handler_result=handler_result,
        )
    )

    if (
        handler_result.called_live_provider
        and not getattr(step.boundary, "may_call_live_provider", False)
        and not v5_46_live_route_child_question
        and not v5_50_live_answer_synthesis
        and not v5_62_live_leaf_execution
        and not v5_68_live_compound_artifact
        and not v5_71_live_coherence_review
    ):
        blockers.append("handler_called_live_provider")
        blockers.append("handler_called_live_provider_without_step_permission")

    if handler_result.routed_or_controlled_judgment:
        blockers.append("handler_routed_or_controlled_judgment")

    if handler_result.mutated_agent_registry and not step.boundary.may_mutate_agent_registry:
        blockers.append("handler_mutated_agent_registry_without_step_permission")

    if handler_result.mutated_leaf_registry and not step.boundary.may_mutate_leaf_registry:
        blockers.append("handler_mutated_leaf_registry_without_step_permission")

    if (
        handler_result.mutated_workflow
        and not step.boundary.may_mutate_workflow
        and not v5_46_live_route_child_question
        and not v5_50_live_answer_synthesis
        and not v5_62_live_leaf_execution
        and not v5_68_live_compound_artifact
        and not v5_71_live_coherence_review
    ):
        blockers.append("handler_mutated_workflow_without_step_permission")

    if handler_result.mutated_node_metadata and not step.boundary.may_mutate_node_metadata:
        blockers.append("handler_mutated_node_metadata_without_step_permission")

    return blockers


def validate_runtime_step_execution_result(
    result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_runtime_step_execution_result"]

    if result.version != OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION:
        blockers.append("invalid_runtime_executor_version")

    if not _clean_text(result.execution_id):
        blockers.append("missing_execution_id")

    if result.execution_kind != OBJECTIVE_AGENT_RUNTIME_EXECUTION_KIND:
        blockers.append("invalid_runtime_execution_kind")

    if result.executed and result.executed_step is None:
        blockers.append("executed_result_missing_executed_step")

    if result.executed_step is not None:
        step_validation = validate_objective_agent_runtime_step(result.executed_step)

        if not step_validation.is_valid:
            blockers.extend(
                [
                    f"invalid_executed_step:{flag}"
                    for flag in step_validation.blocking_flags
                ]
            )

    if result.executes_exactly_one_step and not result.selected_step_executed:
        blockers.append("exactly_one_step_flag_without_selected_step_executed")

    if result.scans_runtime_state:
        blockers.append("v5_25_4_executor_may_not_scan_runtime_state")

    if result.chooses_next_step:
        blockers.append("v5_25_4_executor_may_not_choose_next_step")

    if result.runs_loop:
        blockers.append("v5_25_4_executor_may_not_run_loop")

    if result.creates_runtime_tasks:
        blockers.append("v5_25_4_executor_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_25_4_executor_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_25_4_executor_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_25_4_executor_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_25_4_executor_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_25_4_executor_may_not_route_or_control_judgment")

    return blockers


def execute_planned_runtime_step(
    *,
    plan: Optional[ObjectiveAgentRuntimeStepPlan],
    step_handlers: Optional[dict[str, ObjectiveAgentRuntimeStepHandler]] = None,
    execution_id: str = "",
) -> ObjectiveAgentRuntimeStepExecutionResult:
    """
    Execute exactly one planned runtime step.

    This executor does not know how to scan, plan, or loop. It only receives
    a V5.25.3 plan and calls the handler for the selected step type.
    """

    cleaned_execution_id = _clean_text(execution_id) or "runtime_step_execution"

    plan_blockers = validate_runtime_step_plan(plan)

    if plan is None:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=None,
            message="Cannot execute runtime step: plan is missing.",
            blocking_flags=["missing_runtime_step_plan"],
        )

    if plan_blockers:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message="Cannot execute runtime step: plan is invalid.",
            blocking_flags=plan_blockers,
            warning_flags=plan.warning_flags,
        )

    if plan.status == OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message="Cannot execute runtime step: plan is blocked.",
            blocking_flags=["runtime_step_plan_blocked", *list(plan.blocking_flags)],
            warning_flags=plan.warning_flags,
        )

    selected_step = plan.selected_step

    if selected_step is None:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message="Cannot execute runtime step: selected step is missing.",
            blocking_flags=["missing_selected_runtime_step"],
            warning_flags=plan.warning_flags,
        )

    if selected_step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT:
        executed_step = _clone_step_as_executed(
            step=selected_step,
            execution_id=cleaned_execution_id,
        )

        return ObjectiveAgentRuntimeStepExecutionResult(
            version=OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
            executed=True,
            execution_id=cleaned_execution_id,
            execution_kind=OBJECTIVE_AGENT_RUNTIME_EXECUTION_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED,
            plan_id=plan.plan_id,
            planner_version=plan.version,
            selected_step_id=selected_step.step_id,
            selected_step_type=selected_step.step_type,
            selected_step_priority=selected_step.priority,
            executed_step=executed_step,
            handler_result=None,
            handler_id="pause_report_builtin",
            result_ref=selected_step.step_id,
            result_summary="Runtime pause report executed without mutation.",
            pause_after_step=True,
            pause_only=True,
            stop_behavior=selected_step.stop_behavior,
            executes_exactly_one_step=True,
            selected_step_executed=True,
            scans_runtime_state=False,
            chooses_next_step=False,
            runs_loop=False,
            creates_runtime_tasks=False,
            mutates_runtime_topology=False,
            mutates_objective_tree_structure=False,
            recursive_execution_started=False,
            calls_live_provider=False,
            judgment_control_enabled=False,
            message="Executed pause report; runtime remains paused.",
            warning_flags=list(plan.warning_flags),
            blocking_flags=[],
        )

    handlers = dict(step_handlers or {})

    if selected_step.step_type not in handlers:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message=(
                f"Cannot execute runtime step: no handler registered for "
                f"{selected_step.step_type}."
            ),
            blocking_flags=[f"missing_step_handler:{selected_step.step_type}"],
            warning_flags=plan.warning_flags,
        )

    try:
        handler_result = handlers[selected_step.step_type](selected_step)
    except Exception as exc:  # intentionally defensive runtime boundary
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message=f"Runtime step handler raised {exc.__class__.__name__}: {exc}",
            blocking_flags=[f"step_handler_exception:{selected_step.step_type}"],
            warning_flags=plan.warning_flags,
            status=OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED,
        )

    if handler_result is None:
        return _blocked_result(
            execution_id=cleaned_execution_id,
            plan=plan,
            message="Runtime step handler returned no result.",
            blocking_flags=[f"step_handler_returned_none:{selected_step.step_type}"],
            warning_flags=plan.warning_flags,
            status=OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED,
        )

    boundary_blockers = _validate_handler_result_against_boundaries(
        step=selected_step,
        handler_result=handler_result,
    )

    blocking_flags = [
        *list(handler_result.blocking_flags),
        *boundary_blockers,
    ]

    succeeded = bool(handler_result.succeeded and not blocking_flags)

    executed_step = (
        _clone_step_as_executed(
            step=selected_step,
            execution_id=cleaned_execution_id,
        )
        if succeeded
        else selected_step
    )

    return ObjectiveAgentRuntimeStepExecutionResult(
        version=OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
        executed=succeeded,
        execution_id=cleaned_execution_id,
        execution_kind=OBJECTIVE_AGENT_RUNTIME_EXECUTION_KIND,
        status=(
            OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED
            if succeeded
            else OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED
        ),
        plan_id=plan.plan_id,
        planner_version=plan.version,
        selected_step_id=selected_step.step_id,
        selected_step_type=selected_step.step_type,
        selected_step_priority=selected_step.priority,
        executed_step=executed_step,
        handler_result=handler_result,
        handler_id=handler_result.handler_id,
        result_ref=handler_result.result_ref,
        result_summary=handler_result.result_summary,
        pause_after_step=True,
        pause_only=False,
        stop_behavior=selected_step.stop_behavior,
        executes_exactly_one_step=succeeded,
        selected_step_executed=succeeded,
        mutated_agent_registry=handler_result.mutated_agent_registry,
        mutated_leaf_registry=handler_result.mutated_leaf_registry,
        mutated_workflow=handler_result.mutated_workflow,
        mutated_node_metadata=handler_result.mutated_node_metadata,
        scans_runtime_state=False,
        chooses_next_step=False,
        runs_loop=False,
        creates_runtime_tasks=handler_result.created_runtime_tasks,
        mutates_runtime_topology=handler_result.mutated_runtime_topology,
        mutates_objective_tree_structure=handler_result.mutated_objective_tree_structure,
        recursive_execution_started=handler_result.started_recursive_execution,
        calls_live_provider=False,
        judgment_control_enabled=handler_result.routed_or_controlled_judgment,
        message=(
            f"Executed one planned runtime step {selected_step.step_id}."
            if succeeded
            else f"Runtime step execution failed for {selected_step.step_id}."
        ),
        warning_flags=[
            *list(plan.warning_flags),
            *list(handler_result.warning_flags),
        ],
        blocking_flags=blocking_flags,
    )


def format_runtime_step_execution_result(
    result: ObjectiveAgentRuntimeStepExecutionResult,
) -> str:
    validation_blockers = validate_runtime_step_execution_result(result)

    lines = [
        "OBJECTIVE AGENT RUNTIME STEP EXECUTION",
        "======================================",
        f"Version: {result.version}",
        f"Executed: {result.executed}",
        f"Status: {result.status}",
        f"Execution id: {result.execution_id}",
        f"Plan id: {result.plan_id}",
        f"Selected step: {result.selected_step_id}",
        f"Selected type: {result.selected_step_type}",
        f"Handler: {result.handler_id}",
        f"Result ref: {result.result_ref}",
        f"Pause after step: {result.pause_after_step}",
        f"Pause only: {result.pause_only}",
        "",
        "Mutation summary:",
        f"- Mutated agent registry: {result.mutated_agent_registry}",
        f"- Mutated leaf registry: {result.mutated_leaf_registry}",
        f"- Mutated workflow: {result.mutated_workflow}",
        f"- Mutated node metadata: {result.mutated_node_metadata}",
        "",
        "Execution boundary:",
        f"- Executes exactly one step: {result.executes_exactly_one_step}",
        f"- Selected step executed: {result.selected_step_executed}",
        f"- Scans runtime state: {result.scans_runtime_state}",
        f"- Chooses next step: {result.chooses_next_step}",
        f"- Runs loop: {result.runs_loop}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
        f"- Calls live provider: {result.calls_live_provider}",
        f"- Judgment control enabled: {result.judgment_control_enabled}",
    ]

    if result.result_summary:
        lines.extend(["", "Result summary:", result.result_summary])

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


def objective_agent_runtime_executor_boundary_summary() -> list[str]:
    return [
        "V5.25.4 executes exactly one planned runtime step.",
        "It reads a V5.25.3 runtime step plan.",
        "It calls one registered handler for the selected non-pause step type.",
        "It executes pause-report steps through a built-in no-mutation path.",
        "It records handler result, mutation summary, boundary flags, and pause state.",
        "It always stops after one selected step.",
        "It does not scan runtime state.",
        "It does not choose the next step.",
        "It does not run a loop.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]