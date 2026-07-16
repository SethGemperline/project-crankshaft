from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    ObjectiveAgentRuntimeStepExecutionResult,
    execute_planned_runtime_step,
    validate_runtime_step_execution_result,
)
from objective_agent_runtime_planner import (
    ObjectiveAgentRuntimeStepPlan,
    plan_next_runtime_step,
    validate_runtime_step_plan,
)
from objective_agent_runtime_scanner import (
    ObjectiveAgentRuntimeEligibilityScanReport,
    scan_runtime_eligible_steps,
    validate_runtime_eligibility_scan_report,
)
from objective_agent_runtime_trace import (
    ObjectiveAgentRuntimeStepTraceReport,
    build_runtime_step_trace_report,
    validate_runtime_step_trace_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.6
# RUNTIME ONE-STEP DRIVER
# ============================================================
#
# What this module does:
# - Runs one deterministic runtime step cycle:
#     scan -> plan -> execute -> trace -> pause
# - Uses V5.25.2 scanner, V5.25.3 planner, V5.25.4 executor,
#   and V5.25.5 trace report.
# - Executes at most one selected planned step.
# - Returns all artifacts for inspection.
#
# Boundary:
# - One-step driver only.
# - Does not run a loop.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
#
# Note:
# - Actual execution is still handler-driven.
# - The one-step driver does not contain backend business logic. It coordinates
#   scan, plan, execute, and trace once.


OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION = "v5_25_6_runtime_one_step_driver"

OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND = "objective_agent_runtime_one_step"

OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED = "runtime_one_step_completed"
OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED = "runtime_one_step_paused"
OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED = "runtime_one_step_blocked"
OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_FAILED = "runtime_one_step_failed"


@dataclass(frozen=True)
class ObjectiveAgentRuntimeOneStepResult:
    version: str
    completed: bool

    run_id: str
    run_kind: str
    status: str

    scan_id: str = ""
    plan_id: str = ""
    execution_id: str = ""
    trace_id: str = ""

    selected_step_id: str = ""
    selected_step_type: str = ""
    selected_step_priority: int = 0

    candidate_step_count: int = 0
    eligible_step_count: int = 0
    skipped_step_count: int = 0

    executed: bool = False
    execution_status: str = ""
    traced: bool = False
    trace_status: str = ""

    result_ref: str = ""
    result_summary: str = ""

    pause_after_step: bool = True
    pause_only: bool = False
    stop_reason: str = ""

    scan_report: Optional[ObjectiveAgentRuntimeEligibilityScanReport] = None
    plan: Optional[ObjectiveAgentRuntimeStepPlan] = None
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult] = None
    trace_report: Optional[ObjectiveAgentRuntimeStepTraceReport] = None

    # Reported mutation flags from executor/trace.
    mutated_agent_registry: bool = False
    mutated_leaf_registry: bool = False
    mutated_workflow: bool = False
    mutated_node_metadata: bool = False

    # V5.25.6 intended behavior.
    scans_runtime_state: bool = True
    chooses_next_step: bool = True
    executes_one_step: bool = True
    records_trace: bool = True
    pauses_after_step: bool = True

    # Protected boundaries.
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

        if self.scan_report is not None:
            payload["scan_report"] = self.scan_report.to_dict()

        if self.plan is not None:
            payload["plan"] = self.plan.to_dict()

        if self.execution_result is not None:
            payload["execution_result"] = self.execution_result.to_dict()

        if self.trace_report is not None:
            payload["trace_report"] = self.trace_report.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _status_from_artifacts(
    *,
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
    trace_report: Optional[ObjectiveAgentRuntimeStepTraceReport],
    blocking_flags: list[str],
) -> str:
    if blocking_flags:
        return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED

    if execution_result is None or trace_report is None:
        return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED

    if execution_result.pause_only:
        return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED

    if execution_result.executed and trace_report.recorded:
        return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED

    if not execution_result.executed:
        return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_FAILED

    return OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_BLOCKED


def validate_runtime_one_step_result(
    result: Optional[ObjectiveAgentRuntimeOneStepResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_runtime_one_step_result"]

    if result.version != OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION:
        blockers.append("invalid_runtime_one_step_version")

    if not _clean_text(result.run_id):
        blockers.append("missing_run_id")

    if result.run_kind != OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND:
        blockers.append("invalid_runtime_one_step_kind")

    if result.scan_report is None:
        blockers.append("missing_scan_report")
    else:
        blockers.extend(
            f"scan:{flag}"
            for flag in validate_runtime_eligibility_scan_report(result.scan_report)
        )

    if result.plan is None:
        blockers.append("missing_runtime_step_plan")
    else:
        blockers.extend(
            f"plan:{flag}"
            for flag in validate_runtime_step_plan(result.plan)
        )

    if result.execution_result is None:
        blockers.append("missing_runtime_step_execution_result")
    else:
        blockers.extend(
            f"execution:{flag}"
            for flag in validate_runtime_step_execution_result(result.execution_result)
        )

    if result.trace_report is None:
        blockers.append("missing_runtime_step_trace_report")
    else:
        blockers.extend(
            f"trace:{flag}"
            for flag in validate_runtime_step_trace_report(result.trace_report)
        )

    if result.runs_loop:
        blockers.append("v5_25_6_one_step_may_not_run_loop")

    if result.creates_runtime_tasks:
        blockers.append("v5_25_6_one_step_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blockers.append("v5_25_6_one_step_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blockers.append("v5_25_6_one_step_may_not_mutate_objective_tree_structure")

    if result.recursive_execution_started:
        blockers.append("v5_25_6_one_step_may_not_start_recursive_execution")

    if result.calls_live_provider:
        blockers.append("v5_25_6_one_step_may_not_call_live_provider")

    if result.judgment_control_enabled:
        blockers.append("v5_25_6_one_step_may_not_route_or_control_judgment")

    return blockers


def run_objective_agent_runtime_one_step(
    *,
    run_id: str = "runtime_one_step",
    scan_id: str = "",
    plan_id: str = "",
    execution_id: str = "",
    trace_id: str = "",
    current_global_step_count: Any = -1,
    step_handlers: Optional[dict[str, ObjectiveAgentRuntimeStepHandler]] = None,
    workflow: Any = None,
    child_question_plan: Any = None,
    child_route_execution_result: Any = None,
    leaf_need_plan: Any = None,
    leaf_realization_result: Any = None,
    pending_leaf_task_ids: Optional[list[str]] = None,
    leaf_execution_result: Any = None,
    completed_leaf_task_ids: Optional[list[str]] = None,
    leaf_consumption_result: Any = None,
    spread_routing_mode: str = "",
    spread_target_children: Optional[list[str]] = None,
    spread_completed_children: Optional[list[str]] = None,
    spread_compound_artifact: str = "",
    spread_cycle_complete: bool = False,
    latest_child_result_text: str = "",
    compound_artifact_result: Any = None,
    compound_artifact_consumption_result: Any = None,
    parallel_pending_children: Optional[list[str]] = None,
    parallel_completed_children: Optional[list[str]] = None,
    parallel_results_by_child: Optional[dict[str, str]] = None,
    parallel_cycle_complete: bool = False,
    coherence_review_result: Any = None,
    coherence_review_consumption_result: Any = None,
    answer_context_report: Any = None,
    child_answer_result: Any = None,
    child_answer_consumption_result: Any = None,
    child_question_completion_result: Any = None,
    readiness_result: Any = None,
    ready_answer_result: Any = None,
    ready_answer_consumption_result: Any = None,
    missing_owner_records: Optional[list[Any]] = None,
    live_candidate_material_by_decision_point: Optional[dict[str, Any]] = None,
    child_contribution_index: Optional[list[Any]] = None,
    objective_tree: Any = None,
) -> ObjectiveAgentRuntimeOneStepResult:
    """
    Run exactly one runtime step cycle.

    This is the V5.25 one-step driver:
        scan -> plan -> execute -> trace -> pause

    It does not loop and it does not know backend business logic. Concrete
    execution is provided through explicit step handlers.
    """

    cleaned_run_id = _clean_text(run_id) or "runtime_one_step"
    cleaned_scan_id = _clean_text(scan_id) or f"{cleaned_run_id}_scan"
    cleaned_plan_id = _clean_text(plan_id) or f"{cleaned_run_id}_plan"
    cleaned_execution_id = _clean_text(execution_id) or f"{cleaned_run_id}_execution"
    cleaned_trace_id = _clean_text(trace_id) or f"{cleaned_run_id}_trace"

    scan_report = scan_runtime_eligible_steps(
        scan_id=cleaned_scan_id,
        current_global_step_count=current_global_step_count,
        workflow=workflow,
        child_question_plan=child_question_plan,
        child_route_execution_result=child_route_execution_result,
        leaf_need_plan=leaf_need_plan,
        leaf_realization_result=leaf_realization_result,
        pending_leaf_task_ids=list(pending_leaf_task_ids or []),
        leaf_execution_result=leaf_execution_result,
        completed_leaf_task_ids=list(completed_leaf_task_ids or []),
        leaf_consumption_result=leaf_consumption_result,
        spread_routing_mode=spread_routing_mode,
        spread_target_children=list(spread_target_children or []),
        spread_completed_children=list(spread_completed_children or []),
        spread_compound_artifact=spread_compound_artifact,
        spread_cycle_complete=bool(spread_cycle_complete),
        latest_child_result_text=latest_child_result_text,
        compound_artifact_result=compound_artifact_result,
        compound_artifact_consumption_result=compound_artifact_consumption_result,
        parallel_pending_children=list(parallel_pending_children or []),
        parallel_completed_children=list(parallel_completed_children or []),
        parallel_results_by_child=dict(parallel_results_by_child or {}),
        parallel_cycle_complete=bool(parallel_cycle_complete),
        coherence_review_result=coherence_review_result,
        coherence_review_consumption_result=coherence_review_consumption_result,
        answer_context_report=answer_context_report,
        child_answer_result=child_answer_result,
        child_answer_consumption_result=child_answer_consumption_result,
        child_question_completion_result=child_question_completion_result,
        readiness_result=readiness_result,
        ready_answer_result=ready_answer_result,
        ready_answer_consumption_result=ready_answer_consumption_result,
        missing_owner_records=list(missing_owner_records or []),
        live_candidate_material_by_decision_point=live_candidate_material_by_decision_point,
        child_contribution_index=list(child_contribution_index or []),
        objective_tree=objective_tree,
    )
    
    plan = plan_next_runtime_step(
        scan_report=scan_report,
        plan_id=cleaned_plan_id,
    )

    execution_result = execute_planned_runtime_step(
        plan=plan,
        step_handlers=dict(step_handlers or {}),
        execution_id=cleaned_execution_id,
    )

    trace_report = build_runtime_step_trace_report(
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_id=cleaned_trace_id,
    )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    warning_flags.extend(scan_report.warning_flags)
    warning_flags.extend(plan.warning_flags)
    warning_flags.extend(execution_result.warning_flags)
    warning_flags.extend(trace_report.warning_flags)

    blocking_flags.extend(scan_report.blocking_flags)
    blocking_flags.extend(plan.blocking_flags)
    blocking_flags.extend(execution_result.blocking_flags)
    blocking_flags.extend(trace_report.blocking_flags)

    status = _status_from_artifacts(
        execution_result=execution_result,
        trace_report=trace_report,
        blocking_flags=blocking_flags,
    )

    completed = bool(
        status in [
            OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_COMPLETED,
            OBJECTIVE_AGENT_RUNTIME_ONE_STEP_STATUS_PAUSED,
        ]
        and not blocking_flags
    )

    return ObjectiveAgentRuntimeOneStepResult(
        version=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
        completed=completed,
        run_id=cleaned_run_id,
        run_kind=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND,
        status=status,
        scan_id=scan_report.scan_id,
        plan_id=plan.plan_id,
        execution_id=execution_result.execution_id,
        trace_id=trace_report.trace_id,
        selected_step_id=execution_result.selected_step_id,
        selected_step_type=execution_result.selected_step_type,
        selected_step_priority=execution_result.selected_step_priority,
        candidate_step_count=scan_report.candidate_step_count,
        eligible_step_count=scan_report.eligible_step_count,
        skipped_step_count=plan.skipped_step_count,
        executed=execution_result.executed,
        execution_status=execution_result.status,
        traced=trace_report.recorded,
        trace_status=trace_report.status,
        result_ref=execution_result.result_ref,
        result_summary=execution_result.result_summary,
        pause_after_step=execution_result.pause_after_step,
        pause_only=execution_result.pause_only,
        stop_reason=trace_report.stop_reason,
        scan_report=scan_report,
        plan=plan,
        execution_result=execution_result,
        trace_report=trace_report,
        mutated_agent_registry=trace_report.mutated_agent_registry,
        mutated_leaf_registry=trace_report.mutated_leaf_registry,
        mutated_workflow=trace_report.mutated_workflow,
        mutated_node_metadata=trace_report.mutated_node_metadata,
        scans_runtime_state=True,
        chooses_next_step=True,
        executes_one_step=True,
        records_trace=True,
        pauses_after_step=True,
        runs_loop=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Completed one runtime step cycle for {execution_result.selected_step_type}."
            if completed
            else "Runtime one-step cycle stopped blocked or failed."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_runtime_one_step_result(
    result: ObjectiveAgentRuntimeOneStepResult,
) -> str:
    validation_blockers = validate_runtime_one_step_result(result)

    lines = [
        "OBJECTIVE AGENT RUNTIME ONE-STEP RESULT",
        "=======================================",
        f"Version: {result.version}",
        f"Completed: {result.completed}",
        f"Status: {result.status}",
        f"Run id: {result.run_id}",
        f"Scan id: {result.scan_id}",
        f"Plan id: {result.plan_id}",
        f"Execution id: {result.execution_id}",
        f"Trace id: {result.trace_id}",
        f"Selected step: {result.selected_step_id}",
        f"Selected type: {result.selected_step_type}",
        f"Selected priority: {result.selected_step_priority}",
        "",
        "Counts:",
        f"- Candidate steps: {result.candidate_step_count}",
        f"- Eligible steps: {result.eligible_step_count}",
        f"- Skipped steps: {result.skipped_step_count}",
        "",
        "Execution:",
        f"- Executed: {result.executed}",
        f"- Execution status: {result.execution_status}",
        f"- Traced: {result.traced}",
        f"- Trace status: {result.trace_status}",
        f"- Result ref: {result.result_ref}",
        f"- Pause after step: {result.pause_after_step}",
        f"- Pause only: {result.pause_only}",
        f"- Stop reason: {result.stop_reason}",
        "",
        "Mutation summary:",
        f"- Mutated agent registry: {result.mutated_agent_registry}",
        f"- Mutated leaf registry: {result.mutated_leaf_registry}",
        f"- Mutated workflow: {result.mutated_workflow}",
        f"- Mutated node metadata: {result.mutated_node_metadata}",
        "",
        "Runtime boundary:",
        f"- Scans runtime state: {result.scans_runtime_state}",
        f"- Chooses next step: {result.chooses_next_step}",
        f"- Executes one step: {result.executes_one_step}",
        f"- Records trace: {result.records_trace}",
        f"- Pauses after step: {result.pauses_after_step}",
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


def objective_agent_runtime_one_step_boundary_summary() -> list[str]:
    return [
        "V5.25.6 runs one deterministic runtime step cycle.",
        "It coordinates V5.25.2 scan, V5.25.3 plan, V5.25.4 execute, and V5.25.5 trace exactly once.",
        "It executes at most one selected planned runtime step.",
        "It records all generated runtime artifacts for inspection.",
        "It pauses after the selected step or pause report.",
        "It does not run a loop.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
    ]