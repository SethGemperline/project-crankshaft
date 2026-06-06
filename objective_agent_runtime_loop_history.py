from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
    ObjectiveAgentRuntimeLoopRunReport,
    validate_runtime_loop_run_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.4
# RUNTIME LOOP HISTORY REPORT
# ============================================================
#
# What this module does:
# - Reads a V5.26.3 bounded loop run report.
# - Builds a normalized per-step runtime history log.
# - Preserves selected step type, result ref, execution status, trace status,
#   stop reason, and warnings/blockers.
# - Creates an operator-readable runtime history layer for future UI.
#
# Boundary:
# - History/report only.
# - Does not run a loop.
# - Does not call the V5.25 one-step driver.
# - Does not evaluate stop conditions.
# - Does not scan runtime state.
# - Does not plan a step.
# - Does not execute a step.
# - Does not trace a step.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION = (
    "v5_26_4_runtime_loop_history_report"
)

OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_KIND = "objective_agent_runtime_loop_history"

OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BUILT = "runtime_loop_history_built"
OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BLOCKED = "runtime_loop_history_blocked"


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopHistoryRecord:
    record_index: int
    run_id: str

    selected_step_id: str = ""
    selected_step_type: str = ""
    selected_step_priority: int = 0

    one_step_status: str = ""
    execution_status: str = ""
    trace_status: str = ""

    executed: bool = False
    traced: bool = False
    pause_after_step: bool = True
    pause_only: bool = False

    result_ref: str = ""
    result_summary: str = ""
    stop_reason: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopHistoryReport:
    version: str
    built: bool

    report_id: str
    report_kind: str
    status: str

    loop_run_id: str = ""
    loop_id: str = ""
    runner_version: str = ""

    total_history_records: int = 0
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    final_stop_reason: str = ""
    last_selected_step_type: str = ""
    last_result_ref: str = ""

    history_records: list[ObjectiveAgentRuntimeLoopHistoryRecord] = field(
        default_factory=list
    )

    timeline_summary: list[str] = field(default_factory=list)

    # V5.26.4 boundary: history/report only.
    builds_history_report: bool = True
    reads_loop_run_report: bool = True

    runs_loop: bool = False
    calls_one_step_driver: bool = False
    evaluates_stop_conditions: bool = False
    scans_runtime_state: bool = False
    plans_step: bool = False
    executes_step: bool = False
    traces_step: bool = False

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

        payload["history_records"] = [
            record.to_dict()
            for record in self.history_records
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _history_record_from_loop_run(
    *,
    record_index: int,
    run_report: ObjectiveAgentRuntimeLoopRunReport,
) -> ObjectiveAgentRuntimeLoopHistoryRecord:
    one_step_result = run_report.one_step_results[record_index - 1]
    stop_evaluation = run_report.stop_evaluations[record_index - 1]

    return ObjectiveAgentRuntimeLoopHistoryRecord(
        record_index=record_index,
        run_id=one_step_result.run_id,
        selected_step_id=one_step_result.selected_step_id,
        selected_step_type=one_step_result.selected_step_type,
        selected_step_priority=one_step_result.selected_step_priority,
        one_step_status=one_step_result.status,
        execution_status=one_step_result.execution_status,
        trace_status=one_step_result.trace_status,
        executed=one_step_result.executed,
        traced=one_step_result.traced,
        pause_after_step=one_step_result.pause_after_step,
        pause_only=one_step_result.pause_only,
        result_ref=one_step_result.result_ref,
        result_summary=one_step_result.result_summary,
        stop_reason=stop_evaluation.stop_reason,
        warning_flags=[
            *list(one_step_result.warning_flags),
            *list(stop_evaluation.warning_flags),
        ],
        blocking_flags=[
            *list(one_step_result.blocking_flags),
            *list(stop_evaluation.blocking_flags),
        ],
    )


def _timeline_line(record: ObjectiveAgentRuntimeLoopHistoryRecord) -> str:
    stop_text = record.stop_reason or "continue"

    return (
        f"Step {record.record_index}: {record.selected_step_type or 'none'} "
        f"executed={record.executed} traced={record.traced} "
        f"result={record.result_ref or 'none'} stop={stop_text}"
    )


def validate_runtime_loop_history_report(
    report: Optional[ObjectiveAgentRuntimeLoopHistoryReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_runtime_loop_history_report"]

    if report.version != OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION:
        blockers.append("invalid_runtime_loop_history_version")

    if not _clean_text(report.report_id):
        blockers.append("missing_runtime_loop_history_report_id")

    if report.report_kind != OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_KIND:
        blockers.append("invalid_runtime_loop_history_kind")

    if report.total_history_records != len(report.history_records):
        blockers.append("runtime_loop_history_record_count_mismatch")

    if report.total_history_records != len(report.timeline_summary):
        blockers.append("runtime_loop_history_timeline_count_mismatch")

    if report.runs_loop:
        blockers.append("v5_26_4_history_may_not_run_loop")

    if report.calls_one_step_driver:
        blockers.append("v5_26_4_history_may_not_call_one_step_driver")

    if report.evaluates_stop_conditions:
        blockers.append("v5_26_4_history_may_not_evaluate_stop_conditions")

    if report.scans_runtime_state:
        blockers.append("v5_26_4_history_may_not_scan_runtime_state")

    if report.plans_step:
        blockers.append("v5_26_4_history_may_not_plan_step")

    if report.executes_step:
        blockers.append("v5_26_4_history_may_not_execute_step")

    if report.traces_step:
        blockers.append("v5_26_4_history_may_not_trace_step")

    if report.creates_runtime_tasks:
        blockers.append("v5_26_4_history_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_26_4_history_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_26_4_history_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_26_4_history_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_26_4_history_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_26_4_history_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_26_4_history_may_not_enable_organic_growth")

    return blockers


def build_runtime_loop_history_report(
    *,
    run_report: Optional[ObjectiveAgentRuntimeLoopRunReport],
    report_id: str = "runtime_loop_history_report",
) -> ObjectiveAgentRuntimeLoopHistoryReport:
    cleaned_report_id = _clean_text(report_id) or "runtime_loop_history_report"

    if run_report is None:
        return ObjectiveAgentRuntimeLoopHistoryReport(
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
            built=False,
            report_id=cleaned_report_id,
            report_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BLOCKED,
            message="Cannot build runtime loop history: loop run report is missing.",
            blocking_flags=["missing_runtime_loop_run_report"],
        )

    run_blockers = validate_runtime_loop_run_report(run_report)

    warning_flags = list(run_report.warning_flags)
    blocking_flags = [
        *list(run_report.blocking_flags),
        *[
            f"loop_run:{flag}"
            for flag in run_blockers
        ],
    ]

    record_count = min(
        len(run_report.one_step_results),
        len(run_report.stop_evaluations),
    )

    history_records = [
        _history_record_from_loop_run(
            record_index=index,
            run_report=run_report,
        )
        for index in range(1, record_count + 1)
    ]

    timeline_summary = [
        _timeline_line(record)
        for record in history_records
    ]

    if len(run_report.one_step_results) != len(run_report.stop_evaluations):
        blocking_flags.append("runtime_loop_history_source_count_mismatch")

    last_record = history_records[-1] if history_records else None

    built = bool(not blocking_flags)

    return ObjectiveAgentRuntimeLoopHistoryReport(
        version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
        built=built,
        report_id=cleaned_report_id,
        report_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_KIND,
        status=(
            OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_STATUS_BLOCKED
        ),
        loop_run_id=run_report.run_id,
        loop_id=run_report.loop_id,
        runner_version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
        total_history_records=len(history_records),
        attempted_step_count=run_report.attempted_step_count,
        completed_step_count=run_report.completed_step_count,
        failed_step_count=run_report.failed_step_count,
        pause_step_count=run_report.pause_step_count,
        final_stop_reason=run_report.final_stop_reason,
        last_selected_step_type=(
            last_record.selected_step_type
            if last_record is not None
            else ""
        ),
        last_result_ref=(
            last_record.result_ref
            if last_record is not None
            else ""
        ),
        history_records=history_records,
        timeline_summary=timeline_summary,
        builds_history_report=True,
        reads_loop_run_report=True,
        runs_loop=False,
        calls_one_step_driver=False,
        evaluates_stop_conditions=False,
        scans_runtime_state=False,
        plans_step=False,
        executes_step=False,
        traces_step=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            f"Built runtime loop history with {len(history_records)} record(s)."
            if built
            else "Runtime loop history was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_runtime_loop_history_report(
    report: ObjectiveAgentRuntimeLoopHistoryReport,
) -> str:
    validation_blockers = validate_runtime_loop_history_report(report)

    lines = [
        "OBJECTIVE AGENT RUNTIME LOOP HISTORY",
        "====================================",
        f"Version: {report.version}",
        f"Built: {report.built}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        f"Loop run id: {report.loop_run_id}",
        f"Loop id: {report.loop_id}",
        f"Final stop reason: {report.final_stop_reason}",
        f"History records: {report.total_history_records}",
        "",
        "Counts:",
        f"- Attempted steps: {report.attempted_step_count}",
        f"- Completed steps: {report.completed_step_count}",
        f"- Failed steps: {report.failed_step_count}",
        f"- Pause steps: {report.pause_step_count}",
        "",
        "Timeline:",
    ]

    if report.timeline_summary:
        lines.extend(f"- {line}" for line in report.timeline_summary)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "History boundary:",
            f"- Builds history report: {report.builds_history_report}",
            f"- Reads loop run report: {report.reads_loop_run_report}",
            f"- Runs loop: {report.runs_loop}",
            f"- Calls one-step driver: {report.calls_one_step_driver}",
            f"- Evaluates stop conditions: {report.evaluates_stop_conditions}",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Plans step: {report.plans_step}",
            f"- Executes step: {report.executes_step}",
            f"- Traces step: {report.traces_step}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Judgment control enabled: {report.judgment_control_enabled}",
            f"- Organic growth enabled: {report.organic_growth_enabled}",
        ]
    )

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


def objective_agent_runtime_loop_history_boundary_summary() -> list[str]:
    return [
        "V5.26.4 builds a runtime loop history report from a V5.26.3 bounded loop run.",
        "It normalizes each one-step result and stop evaluation into a history record.",
        "It records selected step type, execution status, trace status, result ref, result summary, and stop reason.",
        "It creates a readable timeline suitable for future operator/UI history panels.",
        "It does not run a loop.",
        "It does not call the V5.25 one-step driver.",
        "It does not evaluate stop conditions.",
        "It does not scan runtime state.",
        "It does not plan a step.",
        "It does not execute a step.",
        "It does not trace a step.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]