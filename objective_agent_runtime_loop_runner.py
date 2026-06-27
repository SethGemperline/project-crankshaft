from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from objective_agent_runtime_executor import ObjectiveAgentRuntimeStepHandler
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    ObjectiveAgentRuntimeLoopConfig,
    ObjectiveAgentRuntimeLoopResult,
    ObjectiveAgentRuntimeLoopStepRecord,
    make_runtime_loop_result,
    validate_runtime_loop_config,
    validate_runtime_loop_result,
)
from objective_agent_runtime_loop_stop import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
    ObjectiveAgentRuntimeLoopStopEvaluation,
    evaluate_runtime_loop_stop_conditions,
    loop_status_from_stop_evaluation,
    validate_runtime_loop_stop_evaluation,
)
from objective_agent_runtime_one_step import (
    ObjectiveAgentRuntimeOneStepResult,
    run_objective_agent_runtime_one_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.3
# RUNTIME BOUNDED LOOP RUNNER
# ============================================================
#
# What this module does:
# - Runs a bounded deterministic runtime loop.
# - Repeatedly calls the V5.25 one-step driver.
# - After each one-step result, calls the V5.26.2 stop evaluator.
# - Stops on budget, pause, blocked result, missing handler, no eligible step,
#   missing owner, human input needed, ready for review, completed chain, etc.
# - Returns loop result plus stop evaluations for inspection.
#
# Boundary:
# - Bounded loop runner only.
# - Uses the V5.25 one-step driver.
# - Uses the V5.26.2 stop evaluator.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION = (
    "v5_26_3_runtime_bounded_loop_runner"
)

OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND = "objective_agent_runtime_bounded_loop_run"

OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_COMPLETED = "runtime_bounded_loop_completed"
OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_STOPPED = "runtime_bounded_loop_stopped"
OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED = "runtime_bounded_loop_blocked"
OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_FAILED = "runtime_bounded_loop_failed"


RuntimeLoopStepInputProvider = Callable[
    [int, list[ObjectiveAgentRuntimeLoopStepRecord]],
    dict[str, Any],
]


@dataclass(frozen=True)
class ObjectiveAgentRuntimeLoopRunReport:
    version: str
    ran: bool

    run_id: str
    run_kind: str
    status: str

    loop_id: str = ""
    loop_result: Optional[ObjectiveAgentRuntimeLoopResult] = None

    one_step_results: list[ObjectiveAgentRuntimeOneStepResult] = field(default_factory=list)
    stop_evaluations: list[ObjectiveAgentRuntimeLoopStopEvaluation] = field(
        default_factory=list
    )

    final_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    # V5.26.3 intended behavior.
    runs_bounded_loop: bool = True
    uses_v5_25_one_step_driver: bool = True
    uses_v5_26_stop_evaluator: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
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

        if self.loop_result is not None:
            payload["loop_result"] = self.loop_result.to_dict()

        payload["one_step_results"] = [
            result.to_dict()
            for result in self.one_step_results
        ]

        payload["stop_evaluations"] = [
            evaluation.to_dict()
            for evaluation in self.stop_evaluations
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _default_step_input_provider(
    step_index: int,
    prior_records: list[ObjectiveAgentRuntimeLoopStepRecord],
) -> dict[str, Any]:
    return {}


def _blocked_loop_result(
    *,
    config: Optional[ObjectiveAgentRuntimeLoopConfig],
    stop_reason: str,
    message: str,
    blocking_flags: list[str],
    step_records: Optional[list[ObjectiveAgentRuntimeLoopStepRecord]] = None,
) -> ObjectiveAgentRuntimeLoopResult:
    loop_id = _clean_text(getattr(config, "loop_id", "")) or "runtime_loop_blocked"
    max_steps = int(getattr(getattr(config, "budget", None), "max_steps", 0) or 0)

    return make_runtime_loop_result(
        loop_id=loop_id,
        completed=False,
        status=OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED,
        stop_reason=stop_reason,
        configured_max_steps=max_steps,
        step_records=list(step_records or []),
        used_v5_25_one_step_driver=False,
        ran_bounded_loop=False,
        message=message,
        blocking_flags=blocking_flags,
    )


def _run_status_from_loop_result(
    loop_result: ObjectiveAgentRuntimeLoopResult,
) -> str:
    if loop_result.blocking_flags:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED

    if loop_result.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_COMPLETED

    if loop_result.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_STOPPED:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_STOPPED

    if loop_result.status == OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED:
        return OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED

    return OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_FAILED


def validate_runtime_loop_run_report(
    report: Optional[ObjectiveAgentRuntimeLoopRunReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_runtime_loop_run_report"]

    if report.version != OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION:
        blockers.append("invalid_runtime_loop_runner_version")

    if not _clean_text(report.run_id):
        blockers.append("missing_runtime_loop_run_id")

    if report.run_kind != OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND:
        blockers.append("invalid_runtime_loop_run_kind")

    if report.loop_result is None:
        blockers.append("missing_runtime_loop_result")
    else:
        blockers.extend(
            f"loop_result:{flag}"
            for flag in validate_runtime_loop_result(report.loop_result)
        )

    if report.attempted_step_count != len(report.one_step_results):
        blockers.append("runtime_loop_run_one_step_count_mismatch")

    if report.attempted_step_count != len(report.stop_evaluations):
        blockers.append("runtime_loop_run_stop_evaluation_count_mismatch")

    for evaluation in report.stop_evaluations:
        blockers.extend(
            f"stop_evaluation:{flag}"
            for flag in validate_runtime_loop_stop_evaluation(evaluation)
        )

    if report.creates_runtime_tasks:
        blockers.append("v5_26_3_loop_runner_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blockers.append("v5_26_3_loop_runner_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blockers.append("v5_26_3_loop_runner_may_not_mutate_objective_tree_structure")

    if report.recursive_execution_started:
        blockers.append("v5_26_3_loop_runner_may_not_start_recursive_execution")

    if report.calls_live_provider:
        blockers.append("v5_26_3_loop_runner_may_not_call_live_provider")

    if report.judgment_control_enabled:
        blockers.append("v5_26_3_loop_runner_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blockers.append("v5_26_3_loop_runner_may_not_enable_organic_growth")

    return blockers


def run_objective_agent_runtime_bounded_loop(
    *,
    config: Optional[ObjectiveAgentRuntimeLoopConfig],
    run_id: str = "runtime_bounded_loop",
    step_handlers: Optional[dict[str, ObjectiveAgentRuntimeStepHandler]] = None,
    step_input_provider: Optional[RuntimeLoopStepInputProvider] = None,
    target_chain_complete_after_step: Optional[int] = None,
    ready_for_review_after_step: Optional[int] = None,
    human_input_needed_after_step: Optional[int] = None,
    provider_needed_after_step: Optional[int] = None,
    judgment_required_after_step: Optional[int] = None,
) -> ObjectiveAgentRuntimeLoopRunReport:
    """
    Run a deterministic bounded runtime loop.

    Each loop iteration:
        1. asks the input provider for V5.25 one-step inputs
        2. calls the V5.25 one-step driver
        3. evaluates stop conditions with V5.26.2
        4. continues only if the evaluator says it may continue

    This function does not contain backend business logic. Concrete execution
    remains handler-driven.
    """

    cleaned_run_id = _clean_text(run_id) or "runtime_bounded_loop"

    config_blockers = validate_runtime_loop_config(config)

    if config is None:
        loop_result = _blocked_loop_result(
            config=None,
            stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            message="Cannot run bounded loop: loop config is missing.",
            blocking_flags=["missing_runtime_loop_config"],
        )

        return ObjectiveAgentRuntimeLoopRunReport(
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
            ran=False,
            run_id=cleaned_run_id,
            run_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED,
            loop_id="",
            loop_result=loop_result,
            final_stop_reason=loop_result.stop_reason,
            message=loop_result.message,
            blocking_flags=list(loop_result.blocking_flags),
        )

    if config_blockers:
        loop_result = _blocked_loop_result(
            config=config,
            stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            message="Cannot run bounded loop: loop config is invalid.",
            blocking_flags=config_blockers,
        )

        return ObjectiveAgentRuntimeLoopRunReport(
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
            ran=False,
            run_id=cleaned_run_id,
            run_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_BLOCKED,
            loop_id=config.loop_id,
            loop_result=loop_result,
            final_stop_reason=loop_result.stop_reason,
            message=loop_result.message,
            blocking_flags=list(loop_result.blocking_flags),
        )

    provider = step_input_provider or _default_step_input_provider

    one_step_results: list[ObjectiveAgentRuntimeOneStepResult] = []
    stop_evaluations: list[ObjectiveAgentRuntimeLoopStopEvaluation] = []
    step_records: list[ObjectiveAgentRuntimeLoopStepRecord] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for zero_index in range(config.budget.max_steps):
        step_index = zero_index + 1

        try:
            step_inputs = dict(provider(step_index, step_records) or {})
        except Exception as exc:
            blocking_flags.append(f"step_input_provider_exception:{exc.__class__.__name__}")

            loop_result = make_runtime_loop_result(
                loop_id=config.loop_id,
                completed=False,
                status=OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_BLOCKED,
                stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
                configured_max_steps=config.budget.max_steps,
                step_records=step_records,
                used_v5_25_one_step_driver=True,
                ran_bounded_loop=True,
                message=f"Step input provider raised {exc.__class__.__name__}: {exc}",
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )

            return ObjectiveAgentRuntimeLoopRunReport(
                version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
                ran=True,
                run_id=cleaned_run_id,
                run_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND,
                status=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_STATUS_FAILED,
                loop_id=config.loop_id,
                loop_result=loop_result,
                one_step_results=one_step_results,
                stop_evaluations=stop_evaluations,
                final_stop_reason=loop_result.stop_reason,
                attempted_step_count=len(one_step_results),
                completed_step_count=loop_result.completed_step_count,
                failed_step_count=loop_result.failed_step_count,
                pause_step_count=loop_result.pause_step_count,
                message=loop_result.message,
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )

        # Strip Crankshaft-layer keys from the **spread, but pass live
        # candidate material explicitly into the one-step scanner seam.
        backbone_step_inputs = {
            key: value
            for key, value in step_inputs.items()
            if key not in {
                "live_candidate_material_by_decision_point",
                "child_contribution_index",
            }
        }

        one_step_result = run_objective_agent_runtime_one_step(
            run_id=f"{cleaned_run_id}_step_{step_index}",
            scan_id=f"{cleaned_run_id}_step_{step_index}_scan",
            plan_id=f"{cleaned_run_id}_step_{step_index}_plan",
            execution_id=f"{cleaned_run_id}_step_{step_index}_execution",
            trace_id=f"{cleaned_run_id}_step_{step_index}_trace",
            step_handlers=dict(step_handlers or {}),
            live_candidate_material_by_decision_point=step_inputs.get(
                "live_candidate_material_by_decision_point"
            ),
            child_contribution_index=list(
                step_inputs.get("child_contribution_index", []) or []
            ),
            **backbone_step_inputs,
        )

        one_step_results.append(one_step_result)
        warning_flags.extend(one_step_result.warning_flags)
        blocking_flags.extend(one_step_result.blocking_flags)

        target_chain_complete = (
            target_chain_complete_after_step is not None
            and step_index >= target_chain_complete_after_step
        )
        ready_for_review = (
            ready_for_review_after_step is not None
            and step_index >= ready_for_review_after_step
        )
        human_input_needed = (
            human_input_needed_after_step is not None
            and step_index >= human_input_needed_after_step
        )
        provider_needed = (
            provider_needed_after_step is not None
            and step_index >= provider_needed_after_step
        )
        judgment_required = (
            judgment_required_after_step is not None
            and step_index >= judgment_required_after_step
        )

        evaluation = evaluate_runtime_loop_stop_conditions(
            config=config,
            prior_step_records=step_records,
            latest_result=one_step_result,
            evaluation_id=f"{cleaned_run_id}_step_{step_index}_stop_evaluation",
            target_chain_complete=target_chain_complete,
            ready_for_review=ready_for_review,
            human_input_needed=human_input_needed,
            provider_needed=provider_needed,
            judgment_required=judgment_required,
        )

        stop_evaluations.append(evaluation)
        warning_flags.extend(evaluation.warning_flags)
        blocking_flags.extend(evaluation.blocking_flags)

        step_records = list(evaluation.updated_step_records)

        if not evaluation.should_continue:
            loop_status = loop_status_from_stop_evaluation(evaluation)

            loop_result = make_runtime_loop_result(
                loop_id=config.loop_id,
                completed=not bool(evaluation.blocking_flags),
                status=loop_status,
                stop_reason=evaluation.stop_reason,
                configured_max_steps=config.budget.max_steps,
                step_records=step_records,
                used_v5_25_one_step_driver=True,
                ran_bounded_loop=True,
                message=f"Bounded runtime loop stopped with reason: {evaluation.stop_reason}.",
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )

            return ObjectiveAgentRuntimeLoopRunReport(
                version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
                ran=True,
                run_id=cleaned_run_id,
                run_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND,
                status=_run_status_from_loop_result(loop_result),
                loop_id=config.loop_id,
                loop_result=loop_result,
                one_step_results=one_step_results,
                stop_evaluations=stop_evaluations,
                final_stop_reason=evaluation.stop_reason,
                attempted_step_count=loop_result.attempted_step_count,
                completed_step_count=loop_result.completed_step_count,
                failed_step_count=loop_result.failed_step_count,
                pause_step_count=loop_result.pause_step_count,
                runs_bounded_loop=True,
                uses_v5_25_one_step_driver=True,
                uses_v5_26_stop_evaluator=True,
                deterministic_control_only=True,
                creates_runtime_tasks=False,
                mutates_runtime_topology=False,
                mutates_objective_tree_structure=False,
                recursive_execution_started=False,
                calls_live_provider=False,
                judgment_control_enabled=False,
                organic_growth_enabled=False,
                message=loop_result.message,
                warning_flags=warning_flags,
                blocking_flags=blocking_flags,
            )

    loop_result = make_runtime_loop_result(
        loop_id=config.loop_id,
        completed=True,
        status=OBJECTIVE_AGENT_RUNTIME_LOOP_STATUS_COMPLETED,
        stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
        configured_max_steps=config.budget.max_steps,
        step_records=step_records,
        used_v5_25_one_step_driver=True,
        ran_bounded_loop=True,
        message="Bounded runtime loop stopped because max steps were reached.",
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return ObjectiveAgentRuntimeLoopRunReport(
        version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
        ran=True,
        run_id=cleaned_run_id,
        run_kind=OBJECTIVE_AGENT_RUNTIME_LOOP_RUN_KIND,
        status=_run_status_from_loop_result(loop_result),
        loop_id=config.loop_id,
        loop_result=loop_result,
        one_step_results=one_step_results,
        stop_evaluations=stop_evaluations,
        final_stop_reason=loop_result.stop_reason,
        attempted_step_count=loop_result.attempted_step_count,
        completed_step_count=loop_result.completed_step_count,
        failed_step_count=loop_result.failed_step_count,
        pause_step_count=loop_result.pause_step_count,
        message=loop_result.message,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_runtime_loop_run_report(
    report: ObjectiveAgentRuntimeLoopRunReport,
) -> str:
    validation_blockers = validate_runtime_loop_run_report(report)

    lines = [
        "OBJECTIVE AGENT RUNTIME BOUNDED LOOP RUN",
        "========================================",
        f"Version: {report.version}",
        f"Ran: {report.ran}",
        f"Status: {report.status}",
        f"Run id: {report.run_id}",
        f"Loop id: {report.loop_id}",
        f"Final stop reason: {report.final_stop_reason}",
        f"Attempted steps: {report.attempted_step_count}",
        f"Completed steps: {report.completed_step_count}",
        f"Failed steps: {report.failed_step_count}",
        f"Pause steps: {report.pause_step_count}",
        "",
        "Step results:",
    ]

    if report.one_step_results:
        for index, result in enumerate(report.one_step_results, start=1):
            lines.append(
                f"- Step {index}: {result.selected_step_type} "
                f"status={result.status} executed={result.executed}"
            )
            lines.append(f"  Result: {result.result_ref}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "Loop behavior:",
            f"- Runs bounded loop: {report.runs_bounded_loop}",
            f"- Uses V5.25 one-step driver: {report.uses_v5_25_one_step_driver}",
            f"- Uses V5.26 stop evaluator: {report.uses_v5_26_stop_evaluator}",
            f"- Deterministic control only: {report.deterministic_control_only}",
            "",
            "Protected boundaries:",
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


def objective_agent_runtime_loop_runner_boundary_summary() -> list[str]:
    return [
        "V5.26.3 runs a deterministic bounded runtime loop.",
        "It repeatedly calls the V5.25 one-step driver under an explicit V5.26.1 loop budget.",
        "It evaluates stop conditions after each one-step result using the V5.26.2 stop evaluator.",
        "It records one-step results, stop evaluations, and final loop result.",
        "It stops on max steps, pause report, blocked result, missing handler, missing owner, human input needed, ready for review, completed target chain, provider disabled, or Judgment required.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        "No organic growth.",
    ]