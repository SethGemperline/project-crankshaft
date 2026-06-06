from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_JUDGMENT_REQUIRED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW,
    ObjectiveAgentRuntimeLoopConfig,
    ObjectiveAgentRuntimeLoopStepRecord,
    make_runtime_loop_step_record,
    validate_runtime_loop_config,
)
from objective_agent_runtime_one_step import (
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND,
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
    ObjectiveAgentRuntimeOneStepResult,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.2
# RUNTIME LOOP STOP EVALUATOR
# ============================================================
#
# What this module does:
# - Reads a V5.26.1 loop config.
# - Reads prior loop step records.
# - Reads the latest V5.25 one-step result.
# - Appends a normalized loop step record.
# - Determines whether a future bounded loop should continue or stop.
# - Standardizes stop reasons before the actual loop runner exists.
#
# Boundary:
# - Stop evaluation/report only.
# - Does not run a loop.
# - Does not call the V5.25 one-step driver.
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


OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION = (
    "v5_26_2_runtime_loop_stop_evaluator"
)

OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_KIND = (
    "objective_agent_runtime_loop_stop_evaluation"
)

OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_CONTINUE = (
    "runtime_loop_should_continue"
)
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_STOP = (
    "runtime_loop_should_stop"
)
OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_BLOCKED = (
    "runtime_loop_stop_evaluation_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopStopEvaluation:
    version: str
    evaluated: bool

    evaluation_id: str
    evaluation_kind: str
    status: str

    loop_id: str = ""
    stop_reason: str = ""
    should_continue: bool = False

    configured_max_steps: int = 0
    prior_step_count: int = 0
    updated_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    latest_step_record: Optional[ObjectiveAgentRuntimeLoopStepRecord] = None
    updated_step_records: list[ObjectiveAgentRuntimeLoopStepRecord] = field(
        default_factory=list
    )

    latest_run_id: str = ""
    latest_selected_step_type: str = ""
    latest_status: str = ""
    latest_executed: bool = False
    latest_traced: bool = False
    latest_pause_only: bool = False

    # V5.26.2 intended behavior.
    evaluates_stop_conditions: bool = True
    appends_step_record: bool = True
    uses_loop_budget: bool = True
    normalizes_stop_reason: bool = True

    # Protected boundaries.
    runs_loop: bool = False
    calls_one_step_driver: bool = False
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

        if self.latest_step_record is not None:
            payload["latest_step_record"] = self.latest_step_record.to_dict()

        payload["updated_step_records"] = [
            record.to_dict()
            for record in self.updated_step_records
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()

def _validate_one_step_summary_for_stop_evaluation(
    latest_result: Optional[ObjectiveAgentRuntimeOneStepResult],
) -> list[str]:
    blockers: list[str] = []

    if latest_result is None:
        return ["missing_runtime_one_step_result"]

    if latest_result.version != OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION:
        blockers.append("invalid_runtime_one_step_version")

    if latest_result.run_kind != OBJECTIVE_AGENT_RUNTIME_ONE_STEP_KIND:
        blockers.append("invalid_runtime_one_step_kind")

    if not _clean_text(latest_result.run_id):
        blockers.append("missing_runtime_one_step_run_id")

    if not _clean_text(latest_result.selected_step_type):
        blockers.append("missing_runtime_one_step_selected_step_type")

    return blockers

def _count_completed(records: list[ObjectiveAgentRuntimeLoopStepRecord]) -> int:
    return len(
        [
            record
            for record in records
            if record.executed and not record.blocking_flags
        ]
    )


def _count_failed(records: list[ObjectiveAgentRuntimeLoopStepRecord]) -> int:
    return len(
        [
            record
            for record in records
            if record.blocking_flags or not record.executed
        ]
    )


def _count_pause(records: list[ObjectiveAgentRuntimeLoopStepRecord]) -> int:
    return len(
        [
            record
            for record in records
            if record.pause_only
        ]
    )


def make_loop_step_record_from_one_step_result(
    *,
    step_index: int,
    one_step_result: ObjectiveAgentRuntimeOneStepResult,
) -> ObjectiveAgentRuntimeLoopStepRecord:
    return make_runtime_loop_step_record(
        step_index=step_index,
        run_id=one_step_result.run_id,
        selected_step_id=one_step_result.selected_step_id,
        selected_step_type=one_step_result.selected_step_type,
        status=one_step_result.status,
        executed=one_step_result.executed,
        traced=one_step_result.traced,
        pause_after_step=one_step_result.pause_after_step,
        pause_only=one_step_result.pause_only,
        result_ref=one_step_result.result_ref,
        result_summary=one_step_result.result_summary,
        stop_reason=one_step_result.stop_reason,
        warning_flags=list(one_step_result.warning_flags),
        blocking_flags=list(one_step_result.blocking_flags),
    )


def infer_runtime_loop_stop_reason(
    *,
    config: ObjectiveAgentRuntimeLoopConfig,
    updated_step_records: list[ObjectiveAgentRuntimeLoopStepRecord],
    latest_result: ObjectiveAgentRuntimeOneStepResult,
    target_chain_complete: bool = False,
    ready_for_review: bool = False,
    human_input_needed: bool = False,
    provider_needed: bool = False,
    judgment_required: bool = False,
) -> str:
    """
    Convert latest one-step state and loop budget into a standard V5.26 stop reason.

    This does not execute anything. It only interprets the current loop state.
    """

    latest_flags = set(latest_result.blocking_flags or [])

    if target_chain_complete:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN

    if ready_for_review and config.budget.allow_ready_for_review_stop:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW

    if human_input_needed and config.budget.allow_human_input_stop:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_HUMAN_INPUT_NEEDED

    if judgment_required:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_JUDGMENT_REQUIRED

    if provider_needed and not config.budget.provider_calls_allowed:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED

    if latest_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SURFACE_MISSING_OWNER:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_OWNER

    if any(flag.startswith("missing_step_handler:") for flag in latest_flags):
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MISSING_HANDLER

    if latest_result.pause_only:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT

    if latest_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP

    if latest_result.blocking_flags:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED

    if not latest_result.executed:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR

    if (
        latest_result.selected_step_type
        == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER
    ):
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN

    if len(updated_step_records) >= config.budget.max_steps:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED

    return ""


def should_continue_after_stop_reason(
    *,
    stop_reason: str,
) -> bool:
    return _clean_text(stop_reason) == ""


def validate_runtime_loop_stop_evaluation(
    evaluation: Optional[ObjectiveAgentRuntimeLoopStopEvaluation],
) -> list[str]:
    blockers: list[str] = []

    if evaluation is None:
        return ["missing_runtime_loop_stop_evaluation"]

    if evaluation.version != OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION:
        blockers.append("invalid_runtime_loop_stop_evaluator_version")

    if not _clean_text(evaluation.evaluation_id):
        blockers.append("missing_runtime_loop_stop_evaluation_id")

    if evaluation.evaluation_kind != OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_KIND:
        blockers.append("invalid_runtime_loop_stop_evaluation_kind")

    if evaluation.updated_step_count != len(evaluation.updated_step_records):
        blockers.append("runtime_loop_stop_evaluation_step_count_mismatch")

    if evaluation.updated_step_count > evaluation.configured_max_steps > 0:
        blockers.append("runtime_loop_stop_evaluation_exceeds_configured_max_steps")

    if evaluation.should_continue and evaluation.stop_reason:
        blockers.append("runtime_loop_should_continue_with_stop_reason")

    if not evaluation.should_continue and not evaluation.stop_reason:
        blockers.append("runtime_loop_should_stop_without_stop_reason")

    if evaluation.runs_loop:
        blockers.append("v5_26_2_stop_evaluator_may_not_run_loop")

    if evaluation.calls_one_step_driver:
        blockers.append("v5_26_2_stop_evaluator_may_not_call_one_step_driver")

    if evaluation.scans_runtime_state:
        blockers.append("v5_26_2_stop_evaluator_may_not_scan_runtime_state")

    if evaluation.plans_step:
        blockers.append("v5_26_2_stop_evaluator_may_not_plan_step")

    if evaluation.executes_step:
        blockers.append("v5_26_2_stop_evaluator_may_not_execute_step")

    if evaluation.traces_step:
        blockers.append("v5_26_2_stop_evaluator_may_not_trace_step")

    if evaluation.creates_runtime_tasks:
        blockers.append("v5_26_2_stop_evaluator_may_not_create_runtime_tasks")

    if evaluation.mutates_runtime_topology:
        blockers.append("v5_26_2_stop_evaluator_may_not_mutate_runtime_topology")

    if evaluation.mutates_objective_tree_structure:
        blockers.append("v5_26_2_stop_evaluator_may_not_mutate_objective_tree_structure")

    if evaluation.recursive_execution_started:
        blockers.append("v5_26_2_stop_evaluator_may_not_start_recursive_execution")

    if evaluation.calls_live_provider:
        blockers.append("v5_26_2_stop_evaluator_may_not_call_live_provider")

    if evaluation.judgment_control_enabled:
        blockers.append("v5_26_2_stop_evaluator_may_not_route_or_control_judgment")

    if evaluation.organic_growth_enabled:
        blockers.append("v5_26_2_stop_evaluator_may_not_enable_organic_growth")

    return blockers


def evaluate_runtime_loop_stop_conditions(
    *,
    config: Optional[ObjectiveAgentRuntimeLoopConfig],
    prior_step_records: Optional[list[ObjectiveAgentRuntimeLoopStepRecord]],
    latest_result: Optional[ObjectiveAgentRuntimeOneStepResult],
    evaluation_id: str = "",
    target_chain_complete: bool = False,
    ready_for_review: bool = False,
    human_input_needed: bool = False,
    provider_needed: bool = False,
    judgment_required: bool = False,
) -> ObjectiveAgentRuntimeLoopStopEvaluation:
    cleaned_evaluation_id = (
        _clean_text(evaluation_id)
        or "runtime_loop_stop_evaluation"
    )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    config_blockers = validate_runtime_loop_config(config)

    if config is None:
        return ObjectiveAgentRuntimeLoopStopEvaluation(
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
            evaluated=False,
            evaluation_id=cleaned_evaluation_id,
            evaluation_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            should_continue=False,
            message="Cannot evaluate loop stop conditions: loop config is missing.",
            blocking_flags=["missing_runtime_loop_config"],
        )

    if latest_result is None:
        return ObjectiveAgentRuntimeLoopStopEvaluation(
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
            evaluated=False,
            evaluation_id=cleaned_evaluation_id,
            evaluation_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_BLOCKED,
            loop_id=config.loop_id,
            stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            should_continue=False,
            configured_max_steps=config.budget.max_steps,
            prior_step_count=len(list(prior_step_records or [])),
            message="Cannot evaluate loop stop conditions: latest one-step result is missing.",
            blocking_flags=["missing_runtime_one_step_result"],
        )

    one_step_blockers = _validate_one_step_summary_for_stop_evaluation(latest_result)

    prior_records = list(prior_step_records or [])

    latest_record = make_loop_step_record_from_one_step_result(
        step_index=len(prior_records) + 1,
        one_step_result=latest_result,
    )

    updated_records = [
        *prior_records,
        latest_record,
    ]

    warning_flags.extend(config.warning_flags)
    warning_flags.extend(latest_result.warning_flags)

    blocking_flags.extend(config_blockers)
    blocking_flags.extend(one_step_blockers)

    stop_reason = infer_runtime_loop_stop_reason(
        config=config,
        updated_step_records=updated_records,
        latest_result=latest_result,
        target_chain_complete=target_chain_complete,
        ready_for_review=ready_for_review,
        human_input_needed=human_input_needed,
        provider_needed=provider_needed,
        judgment_required=judgment_required,
    )

    should_continue = bool(
        not blocking_flags
        and should_continue_after_stop_reason(stop_reason=stop_reason)
    )

    if blocking_flags and not stop_reason:
        stop_reason = OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED

    status = (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_CONTINUE
        if should_continue
        else OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_STOP
    )

    if blocking_flags:
        status = OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_STATUS_BLOCKED

    return ObjectiveAgentRuntimeLoopStopEvaluation(
        version=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
        evaluated=not bool(config_blockers),
        evaluation_id=cleaned_evaluation_id,
        evaluation_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATION_KIND,
        status=status,
        loop_id=config.loop_id,
        stop_reason=stop_reason,
        should_continue=should_continue,
        configured_max_steps=config.budget.max_steps,
        prior_step_count=len(prior_records),
        updated_step_count=len(updated_records),
        completed_step_count=_count_completed(updated_records),
        failed_step_count=_count_failed(updated_records),
        pause_step_count=_count_pause(updated_records),
        latest_step_record=latest_record,
        updated_step_records=updated_records,
        latest_run_id=latest_result.run_id,
        latest_selected_step_type=latest_result.selected_step_type,
        latest_status=latest_result.status,
        latest_executed=latest_result.executed,
        latest_traced=latest_result.traced,
        latest_pause_only=latest_result.pause_only,
        evaluates_stop_conditions=True,
        appends_step_record=True,
        uses_loop_budget=True,
        normalizes_stop_reason=True,
        runs_loop=False,
        calls_one_step_driver=False,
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
            "Loop stop evaluator says bounded loop may continue."
            if should_continue
            else f"Loop stop evaluator stopped with reason: {stop_reason}."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def loop_status_from_stop_evaluation(
    evaluation: ObjectiveAgentRuntimeLoopStopEvaluation,
) -> str:
    if evaluation.blocking_flags:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED

    if evaluation.should_continue:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED

    if evaluation.stop_reason in [
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_NO_ELIGIBLE_STEP,
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PAUSE_REPORT,
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_READY_FOR_REVIEW,
    ]:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED

    return OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED


def format_runtime_loop_stop_evaluation(
    evaluation: ObjectiveAgentRuntimeLoopStopEvaluation,
) -> str:
    validation_blockers = validate_runtime_loop_stop_evaluation(evaluation)

    lines = [
        "OBJECTIVE AGENT RUNTIME LOOP STOP EVALUATION",
        "============================================",
        f"Version: {evaluation.version}",
        f"Evaluated: {evaluation.evaluated}",
        f"Status: {evaluation.status}",
        f"Evaluation id: {evaluation.evaluation_id}",
        f"Loop id: {evaluation.loop_id}",
        f"Should continue: {evaluation.should_continue}",
        f"Stop reason: {evaluation.stop_reason}",
        f"Configured max steps: {evaluation.configured_max_steps}",
        f"Prior steps: {evaluation.prior_step_count}",
        f"Updated steps: {evaluation.updated_step_count}",
        f"Completed steps: {evaluation.completed_step_count}",
        f"Failed steps: {evaluation.failed_step_count}",
        f"Pause steps: {evaluation.pause_step_count}",
        "",
        "Latest step:",
        f"- Run id: {evaluation.latest_run_id}",
        f"- Selected type: {evaluation.latest_selected_step_type}",
        f"- Status: {evaluation.latest_status}",
        f"- Executed: {evaluation.latest_executed}",
        f"- Traced: {evaluation.latest_traced}",
        f"- Pause only: {evaluation.latest_pause_only}",
        "",
        "Evaluator behavior:",
        f"- Evaluates stop conditions: {evaluation.evaluates_stop_conditions}",
        f"- Appends step record: {evaluation.appends_step_record}",
        f"- Uses loop budget: {evaluation.uses_loop_budget}",
        f"- Normalizes stop reason: {evaluation.normalizes_stop_reason}",
        "",
        "Protected boundaries:",
        f"- Runs loop: {evaluation.runs_loop}",
        f"- Calls one-step driver: {evaluation.calls_one_step_driver}",
        f"- Scans runtime state: {evaluation.scans_runtime_state}",
        f"- Plans step: {evaluation.plans_step}",
        f"- Executes step: {evaluation.executes_step}",
        f"- Traces step: {evaluation.traces_step}",
        f"- Creates RuntimeTasks: {evaluation.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {evaluation.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {evaluation.mutates_objective_tree_structure}",
        f"- Recursive execution started: {evaluation.recursive_execution_started}",
        f"- Calls live provider: {evaluation.calls_live_provider}",
        f"- Judgment control enabled: {evaluation.judgment_control_enabled}",
        f"- Organic growth enabled: {evaluation.organic_growth_enabled}",
    ]

    if evaluation.message:
        lines.extend(["", "Message:", evaluation.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if evaluation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in evaluation.blocking_flags)

    if evaluation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in evaluation.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_loop_stop_boundary_summary() -> list[str]:
    return [
        "V5.26.2 evaluates whether a bounded runtime loop should continue or stop.",
        "It reads a V5.26.1 loop config and budget.",
        "It reads prior loop step records.",
        "It reads the latest V5.25 one-step result.",
        "It appends a normalized loop step record.",
        "It maps latest state to standard V5.26 stop reasons.",
        "It can stop on max steps, no eligible step, pause report, blocked execution, error, missing handler, missing owner, human input needed, ready for review, completed target chain, provider disabled, or Judgment required.",
        "It does not run a loop.",
        "It does not call the V5.25 one-step driver.",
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