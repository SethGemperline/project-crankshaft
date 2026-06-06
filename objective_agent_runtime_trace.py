from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_executor import (
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED,
    OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
    ObjectiveAgentRuntimeStepExecutionResult,
    validate_runtime_step_execution_result,
)
from objective_agent_runtime_planner import (
    OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
    ObjectiveAgentRuntimeStepPlan,
    validate_runtime_step_plan,
)
from objective_agent_runtime_scanner import (
    OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION,
    ObjectiveAgentRuntimeEligibilityScanReport,
    validate_runtime_eligibility_scan_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.5
# RUNTIME STEP TRACE REPORT
# ============================================================
#
# What this module does:
# - Reads a V5.25.2 scan report, V5.25.3 plan, and V5.25.4 execution result.
# - Produces one deterministic trace record for the runtime step.
# - Explains what was scanned, what was selected, what was executed, and why
#   runtime should pause.
# - Preserves one-step runtime semantics.
#
# Boundary:
# - Trace/report only.
# - Does not scan runtime state.
# - Does not choose the next step.
# - Does not execute any step.
# - Does not run a loop.
# - Does not route child questions.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not complete prerequisites.
# - Does not create, execute, or consume leaf work.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION = "v5_25_5_runtime_step_trace_report"

OBJECTIVE_AGENT_RUNTIME_TRACE_KIND = "objective_agent_runtime_step_trace"

OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_RECORDED = "runtime_step_trace_recorded"
OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_PAUSED = "runtime_step_trace_paused"
OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED = "runtime_step_trace_blocked"
OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_FAILED = "runtime_step_trace_failed"


@dataclass(frozen=True)
class ObjectiveAgentRuntimeTraceStageRecord:
    stage_name: str
    artifact_id: str = ""
    artifact_version: str = ""
    status: str = ""
    summary: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepTraceReport:
    version: str
    recorded: bool

    trace_id: str
    trace_kind: str
    status: str

    scan_id: str = ""
    plan_id: str = ""
    execution_id: str = ""

    selected_step_id: str = ""
    selected_step_type: str = ""
    selected_step_priority: int = 0

    candidate_step_count: int = 0
    eligible_step_count: int = 0
    skipped_step_count: int = 0

    executed: bool = False
    execution_status: str = ""
    result_ref: str = ""
    result_summary: str = ""

    pause_after_step: bool = True
    pause_only: bool = False
    stop_behavior: str = ""
    stop_reason: str = ""

    stages: list[ObjectiveAgentRuntimeTraceStageRecord] = field(default_factory=list)

    # Reported mutation flags from executor.
    mutated_agent_registry: bool = False
    mutated_leaf_registry: bool = False
    mutated_workflow: bool = False
    mutated_node_metadata: bool = False

    # V5.25.5 boundary: trace/report only.
    scans_runtime_state: bool = False
    chooses_next_step: bool = False
    executes_step: bool = False
    runs_loop: bool = False

    routes_child_questions: bool = False
    answers_child_questions: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False

    realizes_leaf_needs: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False

    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False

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

        payload["stages"] = [
            stage.to_dict()
            for stage in self.stages
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _trace_status_from_execution(
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
) -> str:
    if execution_result is None:
        return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED

    if execution_result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_EXECUTED:
        return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_RECORDED

    if execution_result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_PAUSED:
        return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_PAUSED

    if execution_result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_FAILED:
        return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_FAILED

    if execution_result.status == OBJECTIVE_AGENT_RUNTIME_EXECUTION_STATUS_BLOCKED:
        return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED

    return OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED


def _stop_reason_from_execution(
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
) -> str:
    if execution_result is None:
        return "Runtime trace stopped because execution result is missing."

    if execution_result.pause_only:
        return "Runtime paused because the selected step was a pause report."

    if execution_result.executed:
        return "Runtime paused after executing exactly one selected step."

    if execution_result.blocking_flags:
        return "Runtime paused because execution was blocked or failed."

    return "Runtime paused after one-step execution boundary."


def _scan_stage(
    scan_report: Optional[ObjectiveAgentRuntimeEligibilityScanReport],
    blockers: list[str],
) -> ObjectiveAgentRuntimeTraceStageRecord:
    if scan_report is None:
        return ObjectiveAgentRuntimeTraceStageRecord(
            stage_name="scan",
            artifact_version="",
            status="missing",
            summary="No scan report was provided.",
            blocking_flags=["missing_runtime_eligibility_scan_report"],
        )

    return ObjectiveAgentRuntimeTraceStageRecord(
        stage_name="scan",
        artifact_id=scan_report.scan_id,
        artifact_version=scan_report.version,
        status=scan_report.status,
        summary=(
            f"Scan found {scan_report.eligible_step_count} eligible step(s) "
            f"from {scan_report.candidate_step_count} candidate(s)."
        ),
        warning_flags=list(scan_report.warning_flags),
        blocking_flags=[
            flag
            for flag in blockers
            if flag.startswith("scan:")
        ],
    )


def _plan_stage(
    plan: Optional[ObjectiveAgentRuntimeStepPlan],
    blockers: list[str],
) -> ObjectiveAgentRuntimeTraceStageRecord:
    if plan is None:
        return ObjectiveAgentRuntimeTraceStageRecord(
            stage_name="plan",
            artifact_version="",
            status="missing",
            summary="No runtime step plan was provided.",
            blocking_flags=["missing_runtime_step_plan"],
        )

    return ObjectiveAgentRuntimeTraceStageRecord(
        stage_name="plan",
        artifact_id=plan.plan_id,
        artifact_version=plan.version,
        status=plan.status,
        summary=(
            f"Planner selected {plan.selected_step_type or 'no step'} "
            f"from {plan.eligible_step_count} eligible step(s)."
        ),
        warning_flags=list(plan.warning_flags),
        blocking_flags=[
            flag
            for flag in blockers
            if flag.startswith("plan:")
        ],
    )


def _execution_stage(
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
    blockers: list[str],
) -> ObjectiveAgentRuntimeTraceStageRecord:
    if execution_result is None:
        return ObjectiveAgentRuntimeTraceStageRecord(
            stage_name="execute",
            artifact_version="",
            status="missing",
            summary="No runtime execution result was provided.",
            blocking_flags=["missing_runtime_step_execution_result"],
        )

    return ObjectiveAgentRuntimeTraceStageRecord(
        stage_name="execute",
        artifact_id=execution_result.execution_id,
        artifact_version=execution_result.version,
        status=execution_result.status,
        summary=execution_result.message or execution_result.result_summary,
        warning_flags=list(execution_result.warning_flags),
        blocking_flags=[
            flag
            for flag in blockers
            if flag.startswith("execution:")
        ],
    )


def validate_runtime_step_trace_report(
    report: Optional[ObjectiveAgentRuntimeStepTraceReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_runtime_step_trace_report"]

    if report.version != OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION:
        blockers.append("invalid_runtime_trace_version")

    if not _clean_text(report.trace_id):
        blockers.append("missing_trace_id")

    if report.trace_kind != OBJECTIVE_AGENT_RUNTIME_TRACE_KIND:
        blockers.append("invalid_runtime_trace_kind")

    if not report.stages:
        blockers.append("missing_trace_stages")

    if report.scans_runtime_state:
        blockers.append("v5_25_5_trace_may_not_scan_runtime_state")

    if report.chooses_next_step:
        blockers.append("v5_25_5_trace_may_not_choose_next_step")

    if report.executes_step:
        blockers.append("v5_25_5_trace_may_not_execute_step")

    if report.runs_loop:
        blockers.append("v5_25_5_trace_may_not_run_loop")

    if report.creates_runtime_tasks:
        blockers.append("v5_25_5_trace_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_25_5_trace_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_25_5_trace_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_25_5_trace_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_25_5_trace_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_25_5_trace_may_not_route_or_control_judgment")

    return blockers


def build_runtime_step_trace_report(
    *,
    scan_report: Optional[ObjectiveAgentRuntimeEligibilityScanReport],
    plan: Optional[ObjectiveAgentRuntimeStepPlan],
    execution_result: Optional[ObjectiveAgentRuntimeStepExecutionResult],
    trace_id: str = "",
) -> ObjectiveAgentRuntimeStepTraceReport:
    cleaned_trace_id = _clean_text(trace_id) or "runtime_step_trace_report"

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    scan_blockers = validate_runtime_eligibility_scan_report(scan_report)
    plan_blockers = validate_runtime_step_plan(plan)
    execution_blockers = validate_runtime_step_execution_result(execution_result)

    blocking_flags.extend(f"scan:{flag}" for flag in scan_blockers)
    blocking_flags.extend(f"plan:{flag}" for flag in plan_blockers)
    blocking_flags.extend(f"execution:{flag}" for flag in execution_blockers)

    if scan_report is not None:
        warning_flags.extend(scan_report.warning_flags)
        blocking_flags.extend(scan_report.blocking_flags)

    if plan is not None:
        warning_flags.extend(plan.warning_flags)
        blocking_flags.extend(plan.blocking_flags)

    if execution_result is not None:
        warning_flags.extend(execution_result.warning_flags)
        blocking_flags.extend(execution_result.blocking_flags)

    stages = [
        _scan_stage(scan_report, blocking_flags),
        _plan_stage(plan, blocking_flags),
        _execution_stage(execution_result, blocking_flags),
    ]

    trace_status = _trace_status_from_execution(execution_result)

    recorded = bool(
        execution_result is not None
        and execution_result.executed
        and not blocking_flags
        and not execution_blockers
    )

    if blocking_flags:
        trace_status = OBJECTIVE_AGENT_RUNTIME_TRACE_STATUS_BLOCKED

    stop_reason = _stop_reason_from_execution(execution_result)

    selected_step_id = _clean_text(getattr(execution_result, "selected_step_id", ""))
    selected_step_type = _clean_text(getattr(execution_result, "selected_step_type", ""))
    selected_step_priority = int(getattr(execution_result, "selected_step_priority", 0) or 0)

    return ObjectiveAgentRuntimeStepTraceReport(
        version=OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION,
        recorded=recorded,
        trace_id=cleaned_trace_id,
        trace_kind=OBJECTIVE_AGENT_RUNTIME_TRACE_KIND,
        status=trace_status,
        scan_id=_clean_text(getattr(scan_report, "scan_id", "")),
        plan_id=_clean_text(getattr(plan, "plan_id", "")),
        execution_id=_clean_text(getattr(execution_result, "execution_id", "")),
        selected_step_id=selected_step_id,
        selected_step_type=selected_step_type,
        selected_step_priority=selected_step_priority,
        candidate_step_count=int(getattr(scan_report, "candidate_step_count", 0) or 0),
        eligible_step_count=int(getattr(scan_report, "eligible_step_count", 0) or 0),
        skipped_step_count=int(getattr(plan, "skipped_step_count", 0) or 0),
        executed=bool(getattr(execution_result, "executed", False)),
        execution_status=_clean_text(getattr(execution_result, "status", "")),
        result_ref=_clean_text(getattr(execution_result, "result_ref", "")),
        result_summary=_clean_text(getattr(execution_result, "result_summary", "")),
        pause_after_step=bool(getattr(execution_result, "pause_after_step", True)),
        pause_only=bool(getattr(execution_result, "pause_only", False)),
        stop_behavior=_clean_text(getattr(execution_result, "stop_behavior", "")),
        stop_reason=stop_reason,
        stages=stages,
        mutated_agent_registry=bool(
            getattr(execution_result, "mutated_agent_registry", False)
        ),
        mutated_leaf_registry=bool(
            getattr(execution_result, "mutated_leaf_registry", False)
        ),
        mutated_workflow=bool(
            getattr(execution_result, "mutated_workflow", False)
        ),
        mutated_node_metadata=bool(
            getattr(execution_result, "mutated_node_metadata", False)
        ),
        scans_runtime_state=False,
        chooses_next_step=False,
        executes_step=False,
        runs_loop=False,
        routes_child_questions=False,
        answers_child_questions=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        realizes_leaf_needs=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Recorded one-step runtime trace for {selected_step_type}."
            if recorded
            else "Runtime trace recorded a blocked or failed one-step attempt."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_runtime_step_trace_report(
    report: ObjectiveAgentRuntimeStepTraceReport,
) -> str:
    validation_blockers = validate_runtime_step_trace_report(report)

    lines = [
        "OBJECTIVE AGENT RUNTIME STEP TRACE",
        "==================================",
        f"Version: {report.version}",
        f"Recorded: {report.recorded}",
        f"Status: {report.status}",
        f"Trace id: {report.trace_id}",
        f"Scan id: {report.scan_id}",
        f"Plan id: {report.plan_id}",
        f"Execution id: {report.execution_id}",
        f"Selected step: {report.selected_step_id}",
        f"Selected type: {report.selected_step_type}",
        f"Selected priority: {report.selected_step_priority}",
        "",
        "Counts:",
        f"- Candidate steps: {report.candidate_step_count}",
        f"- Eligible steps: {report.eligible_step_count}",
        f"- Skipped steps: {report.skipped_step_count}",
        "",
        "Execution:",
        f"- Executed: {report.executed}",
        f"- Execution status: {report.execution_status}",
        f"- Result ref: {report.result_ref}",
        f"- Pause after step: {report.pause_after_step}",
        f"- Pause only: {report.pause_only}",
        f"- Stop behavior: {report.stop_behavior}",
        f"- Stop reason: {report.stop_reason}",
        "",
        "Mutation summary:",
        f"- Mutated agent registry: {report.mutated_agent_registry}",
        f"- Mutated leaf registry: {report.mutated_leaf_registry}",
        f"- Mutated workflow: {report.mutated_workflow}",
        f"- Mutated node metadata: {report.mutated_node_metadata}",
        "",
        "Trace stages:",
    ]

    if report.stages:
        for stage in report.stages:
            lines.append(
                f"- {stage.stage_name}: {stage.status} [{stage.artifact_id}]"
            )
            lines.append(f"  Summary: {stage.summary}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Execution boundary:",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Chooses next step: {report.chooses_next_step}",
            f"- Executes step: {report.executes_step}",
            f"- Runs loop: {report.runs_loop}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Judgment control enabled: {report.judgment_control_enabled}",
        ]
    )

    if report.result_summary:
        lines.extend(["", "Result summary:", report.result_summary])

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


def objective_agent_runtime_trace_boundary_summary() -> list[str]:
    return [
        "V5.25.5 records a one-step runtime trace report.",
        "It reads a V5.25.2 scan report, V5.25.3 plan, and V5.25.4 execution result.",
        "It explains what was scanned, what was planned, what was executed, and why the runtime pauses.",
        "It records mutation summaries reported by the executor.",
        "It preserves one-step runtime semantics.",
        "It does not scan runtime state.",
        "It does not choose the next step.",
        "It does not execute any step.",
        "It does not run a loop.",
        "It does not route child questions.",
        "It does not answer child questions.",
        "It does not consume child answers.",
        "It does not complete prerequisites.",
        "It does not create, execute, or consume leaf work.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"Scanner version: {OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION}.",
        f"Planner version: {OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION}.",
        f"Executor version: {OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION}.",
    ]