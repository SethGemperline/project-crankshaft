from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_runtime_scanner import (
    OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION,
    OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_CANDIDATES_FOUND,
    OBJECTIVE_AGENT_RUNTIME_SCAN_STATUS_NO_ELIGIBLE_STEPS,
    ObjectiveAgentRuntimeEligibilityScanReport,
    validate_runtime_eligibility_scan_report,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_SKIPPED,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
    ObjectiveAgentRuntimeStep,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_expected_mutation,
    validate_objective_agent_runtime_step,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.3
# RUNTIME STEP PLANNER
# ============================================================
#
# What this module does:
# - Reads a V5.25.2 runtime eligibility scan report.
# - Selects exactly one next RuntimeStep candidate.
# - Explains why the chosen step was selected.
# - Records skipped candidate steps and why they were skipped.
# - Preserves V5.25 one-step/pause semantics.
#
# Boundary:
# - Planner/report only.
# - Does not scan runtime state.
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


OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION = "v5_25_3_runtime_step_planner"

OBJECTIVE_AGENT_RUNTIME_PLAN_KIND = "objective_agent_runtime_step_plan"

OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED = "runtime_step_planned"
OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PAUSED = "runtime_step_pause_planned"
OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED = "runtime_step_plan_blocked"


@dataclass(frozen=True)
class ObjectiveAgentRuntimeSkippedStepRecord:
    step_id: str
    step_type: str
    title: str
    priority: int
    skipped_reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeStepPlan:
    version: str
    planned: bool

    plan_id: str
    plan_kind: str
    status: str

    scan_id: str = ""
    scanner_version: str = ""

    selected_step: Optional[ObjectiveAgentRuntimeStep] = None
    selected_step_id: str = ""
    selected_step_type: str = ""
    selected_step_priority: int = 0

    candidate_step_count: int = 0
    eligible_step_count: int = 0
    skipped_step_count: int = 0

    skipped_steps: list[ObjectiveAgentRuntimeSkippedStepRecord] = field(default_factory=list)

    planner_strategy: str = "highest_priority_then_step_id"
    selection_rationale: str = ""
    pause_reason: str = ""

    # V5.25.3 boundary: planner/report only.
    scans_runtime_state: bool = False
    chooses_next_step: bool = True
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

        if self.selected_step is not None:
            payload["selected_step"] = self.selected_step.to_dict()

        payload["skipped_steps"] = [
            record.to_dict()
            for record in self.skipped_steps
        ]

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _step_sort_key(step: ObjectiveAgentRuntimeStep) -> tuple[int, str, str]:
    # Highest priority wins; step_id provides deterministic tie-break.
    return (-int(step.priority), step.step_type, step.step_id)


def _make_skipped_record(
    *,
    step: ObjectiveAgentRuntimeStep,
    selected_step: Optional[ObjectiveAgentRuntimeStep],
) -> ObjectiveAgentRuntimeSkippedStepRecord:
    if selected_step is None:
        reason = "No selected step was available."
    elif step.step_id == selected_step.step_id:
        reason = "Selected step."
    elif step.priority < selected_step.priority:
        reason = (
            f"Skipped because selected step {selected_step.step_id} has higher "
            f"priority {selected_step.priority}."
        )
    elif step.priority == selected_step.priority:
        reason = (
            f"Skipped by deterministic tie-break after selected step "
            f"{selected_step.step_id}."
        )
    else:
        reason = "Skipped by planner ordering."

    return ObjectiveAgentRuntimeSkippedStepRecord(
        step_id=step.step_id,
        step_type=step.step_type,
        title=step.title,
        priority=step.priority,
        skipped_reason=reason,
    )


def _clone_step_as_planned(
    *,
    step: ObjectiveAgentRuntimeStep,
    plan_id: str,
) -> ObjectiveAgentRuntimeStep:
    return make_objective_agent_runtime_step(
        step_id=step.step_id,
        step_type=step.step_type,
        title=step.title,
        rationale=step.rationale,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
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
        planner_id=plan_id,
        executor_id=step.executor_id,
        created_at=step.created_at,
        warning_flags=step.warning_flags,
        blocking_flags=step.blocking_flags,
        metadata={
            **dict(step.metadata),
            "planned_by": OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            "plan_id": plan_id,
        },
    )


def _make_planner_pause_step(
    *,
    plan_id: str,
    scan_report: Optional[ObjectiveAgentRuntimeEligibilityScanReport],
    pause_reason: str,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRuntimeStep:
    scan_id = _clean_text(getattr(scan_report, "scan_id", "")) or "missing_scan"

    return make_objective_agent_runtime_step(
        step_id=f"{plan_id}_pause_report",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
        title="Pause runtime",
        rationale=pause_reason,
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PLANNED,
        expected_mutation=make_runtime_step_expected_mutation(
            mutation_kind="none",
            mutation_summary="Planner selected pause report; no mutation.",
        ),
        boundary=make_runtime_step_boundary(),
        eligible=False,
        eligibility_reason=pause_reason,
        priority=0,
        pause_after_step=True,
        scanner_id=scan_id,
        planner_id=plan_id,
        blocking_flags=list(blocking_flags or []),
        metadata={
            "planned_by": OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            "plan_id": plan_id,
            "pause_only": True,
        },
    )


def validate_runtime_step_plan(
    plan: Optional[ObjectiveAgentRuntimeStepPlan],
) -> list[str]:
    blockers: list[str] = []

    if plan is None:
        return ["missing_runtime_step_plan"]

    if plan.version != OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION:
        blockers.append("invalid_runtime_planner_version")

    if not _clean_text(plan.plan_id):
        blockers.append("missing_plan_id")

    if plan.plan_kind != OBJECTIVE_AGENT_RUNTIME_PLAN_KIND:
        blockers.append("invalid_runtime_plan_kind")

    if plan.planned and plan.selected_step is None:
        blockers.append("planned_runtime_plan_missing_selected_step")

    if plan.selected_step is not None:
        step_validation = validate_objective_agent_runtime_step(plan.selected_step)

        if not step_validation.is_valid:
            blockers.extend(
                [
                    f"invalid_selected_step:{flag}"
                    for flag in step_validation.blocking_flags
                ]
            )

        if plan.selected_step.version != OBJECTIVE_AGENT_RUNTIME_STEP_VERSION:
            blockers.append("selected_step_invalid_version")

        if plan.selected_step_id != plan.selected_step.step_id:
            blockers.append("selected_step_id_mismatch")

        if plan.selected_step_type != plan.selected_step.step_type:
            blockers.append("selected_step_type_mismatch")

    if plan.executes_step:
        blockers.append("v5_25_3_planner_may_not_execute_step")

    if plan.runs_loop:
        blockers.append("v5_25_3_planner_may_not_run_loop")

    if plan.creates_runtime_tasks:
        blockers.append("v5_25_3_planner_may_not_create_runtime_tasks")

    if plan.mutates_runtime_topology:
        blockers.append("v5_25_3_planner_may_not_mutate_runtime_topology")

    if plan.mutates_objective_tree_structure:
        blockers.append("v5_25_3_planner_may_not_mutate_objective_tree_structure")

    if plan.recursive_execution_started:
        blockers.append("v5_25_3_planner_may_not_start_recursive_execution")

    if plan.calls_live_provider:
        blockers.append("v5_25_3_planner_may_not_call_live_provider")

    if plan.judgment_control_enabled:
        blockers.append("v5_25_3_planner_may_not_route_or_control_judgment")

    return blockers


def plan_next_runtime_step(
    *,
    scan_report: Optional[ObjectiveAgentRuntimeEligibilityScanReport],
    plan_id: str = "",
) -> ObjectiveAgentRuntimeStepPlan:
    cleaned_plan_id = _clean_text(plan_id) or "runtime_step_plan"

    scan_blockers = validate_runtime_eligibility_scan_report(scan_report)

    if scan_report is None:
        pause_reason = "Cannot plan next runtime step: scan report is missing."
        pause_step = _make_planner_pause_step(
            plan_id=cleaned_plan_id,
            scan_report=None,
            pause_reason=pause_reason,
            blocking_flags=["missing_runtime_eligibility_scan_report"],
        )

        return ObjectiveAgentRuntimeStepPlan(
            version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            planned=False,
            plan_id=cleaned_plan_id,
            plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED,
            selected_step=pause_step,
            selected_step_id=pause_step.step_id,
            selected_step_type=pause_step.step_type,
            selected_step_priority=pause_step.priority,
            pause_reason=pause_reason,
            message=pause_reason,
            blocking_flags=["missing_runtime_eligibility_scan_report"],
        )

    if scan_blockers:
        pause_reason = "Cannot plan next runtime step: scan report is invalid."
        pause_step = _make_planner_pause_step(
            plan_id=cleaned_plan_id,
            scan_report=scan_report,
            pause_reason=pause_reason,
            blocking_flags=scan_blockers,
        )

        return ObjectiveAgentRuntimeStepPlan(
            version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            planned=False,
            plan_id=cleaned_plan_id,
            plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_BLOCKED,
            scan_id=scan_report.scan_id,
            scanner_version=scan_report.version,
            selected_step=pause_step,
            selected_step_id=pause_step.step_id,
            selected_step_type=pause_step.step_type,
            selected_step_priority=pause_step.priority,
            candidate_step_count=scan_report.candidate_step_count,
            eligible_step_count=scan_report.eligible_step_count,
            pause_reason=pause_reason,
            message=pause_reason,
            warning_flags=list(scan_report.warning_flags),
            blocking_flags=scan_blockers,
        )

    eligible_candidates = [
        step
        for step in list(scan_report.eligible_steps or [])
        if step.eligible
        and step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE
        and step.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
        and not step.blocking_flags
    ]

    if not eligible_candidates:
        pause_reason = (
            "No eligible non-pause runtime step was available; planner selected "
            "a safe pause report."
        )

        pause_step = _make_planner_pause_step(
            plan_id=cleaned_plan_id,
            scan_report=scan_report,
            pause_reason=pause_reason,
            blocking_flags=["no_eligible_runtime_step"],
        )

        return ObjectiveAgentRuntimeStepPlan(
            version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            planned=True,
            plan_id=cleaned_plan_id,
            plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
            status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PAUSED,
            scan_id=scan_report.scan_id,
            scanner_version=scan_report.version,
            selected_step=pause_step,
            selected_step_id=pause_step.step_id,
            selected_step_type=pause_step.step_type,
            selected_step_priority=pause_step.priority,
            candidate_step_count=scan_report.candidate_step_count,
            eligible_step_count=0,
            skipped_step_count=len(scan_report.eligible_steps),
            skipped_steps=[
                _make_skipped_record(
                    step=step,
                    selected_step=None,
                )
                for step in list(scan_report.eligible_steps or [])
                if step.step_id != pause_step.step_id
            ],
            pause_reason=pause_reason,
            selection_rationale=pause_reason,
            message=pause_reason,
            warning_flags=list(scan_report.warning_flags),
            blocking_flags=[],
        )

    selected_source_step = sorted(eligible_candidates, key=_step_sort_key)[0]
    selected_step = _clone_step_as_planned(
        step=selected_source_step,
        plan_id=cleaned_plan_id,
    )

    skipped_source_steps = [
        step
        for step in list(scan_report.eligible_steps or [])
        if step.step_id != selected_source_step.step_id
    ]

    skipped_steps = [
        _make_skipped_record(
            step=step,
            selected_step=selected_source_step,
        )
        for step in skipped_source_steps
    ]

    selection_rationale = (
        f"Selected {selected_source_step.step_type} because it had planner "
        f"priority {selected_source_step.priority}; ties are resolved by "
        "step type and step id for deterministic planning."
    )

    return ObjectiveAgentRuntimeStepPlan(
        version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
        planned=True,
        plan_id=cleaned_plan_id,
        plan_kind=OBJECTIVE_AGENT_RUNTIME_PLAN_KIND,
        status=OBJECTIVE_AGENT_RUNTIME_PLAN_STATUS_PLANNED,
        scan_id=scan_report.scan_id,
        scanner_version=scan_report.version,
        selected_step=selected_step,
        selected_step_id=selected_step.step_id,
        selected_step_type=selected_step.step_type,
        selected_step_priority=selected_step.priority,
        candidate_step_count=scan_report.candidate_step_count,
        eligible_step_count=len(eligible_candidates),
        skipped_step_count=len(skipped_steps),
        skipped_steps=skipped_steps,
        planner_strategy="highest_priority_then_step_type_then_step_id",
        selection_rationale=selection_rationale,
        scans_runtime_state=False,
        chooses_next_step=True,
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
            f"Planned next runtime step {selected_step.step_id} "
            f"({selected_step.step_type})."
        ),
        warning_flags=list(scan_report.warning_flags),
        blocking_flags=[],
    )


def format_runtime_step_plan(
    plan: ObjectiveAgentRuntimeStepPlan,
) -> str:
    validation_blockers = validate_runtime_step_plan(plan)

    lines = [
        "OBJECTIVE AGENT RUNTIME STEP PLAN",
        "=================================",
        f"Version: {plan.version}",
        f"Planned: {plan.planned}",
        f"Status: {plan.status}",
        f"Plan id: {plan.plan_id}",
        f"Scan id: {plan.scan_id}",
        f"Strategy: {plan.planner_strategy}",
        f"Candidate steps: {plan.candidate_step_count}",
        f"Eligible steps: {plan.eligible_step_count}",
        f"Skipped steps: {plan.skipped_step_count}",
        "",
        "Selected step:",
    ]

    if plan.selected_step is None:
        lines.append("- None")
    else:
        lines.extend(
            [
                f"- Step id: {plan.selected_step.step_id}",
                f"- Type: {plan.selected_step.step_type}",
                f"- Status: {plan.selected_step.status}",
                f"- Priority: {plan.selected_step.priority}",
                f"- Title: {plan.selected_step.title}",
                f"- Rationale: {plan.selected_step.rationale}",
                f"- Stop behavior: {plan.selected_step.stop_behavior}",
                f"- Pause after step: {plan.selected_step.pause_after_step}",
            ]
        )

    if plan.skipped_steps:
        lines.extend(["", "Skipped steps:"])

        for skipped in plan.skipped_steps:
            lines.append(
                f"- [{skipped.step_type}] {skipped.step_id} "
                f"(priority={skipped.priority})"
            )
            lines.append(f"  Reason: {skipped.skipped_reason}")

    lines.extend(
        [
            "",
            "Execution boundary:",
            f"- Scans runtime state: {plan.scans_runtime_state}",
            f"- Chooses next step: {plan.chooses_next_step}",
            f"- Executes step: {plan.executes_step}",
            f"- Runs loop: {plan.runs_loop}",
            f"- Routes child questions: {plan.routes_child_questions}",
            f"- Answers child questions: {plan.answers_child_questions}",
            f"- Consumes child answers: {plan.consumes_child_answers}",
            f"- Completes child-question prerequisites: {plan.completes_child_question_prerequisites}",
            f"- Realizes leaf needs: {plan.realizes_leaf_needs}",
            f"- Executes leaf tasks: {plan.executes_leaf_tasks}",
            f"- Consumes leaf results: {plan.consumes_leaf_results}",
            f"- Rolls prerequisite readiness: {plan.rolls_prerequisite_readiness}",
            f"- Builds uphill answers: {plan.builds_uphill_answers}",
            f"- Consumes uphill answers: {plan.consumes_uphill_answers}",
            f"- Creates RuntimeTasks: {plan.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {plan.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {plan.mutates_objective_tree_structure}",
            f"- Recursive execution started: {plan.recursive_execution_started}",
        ]
    )

    if plan.selection_rationale:
        lines.extend(["", "Selection rationale:", plan.selection_rationale])

    if plan.pause_reason:
        lines.extend(["", "Pause reason:", plan.pause_reason])

    if plan.message:
        lines.extend(["", "Message:", plan.message])

    if validation_blockers:
        lines.extend(["", "Validation blockers:"])
        lines.extend(f"- {flag}" for flag in validation_blockers)

    if plan.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in plan.blocking_flags)

    if plan.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in plan.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_runtime_planner_boundary_summary() -> list[str]:
    return [
        "V5.25.3 plans the next runtime step from a V5.25.2 eligibility scan.",
        "It chooses exactly one next step from eligible RuntimeStep candidates.",
        "It uses deterministic priority ordering with stable tie-breaks.",
        "It records skipped candidates and explains why they were skipped.",
        "It can choose a pause report when no non-pause runtime step is eligible.",
        "It does not scan runtime state.",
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
    ]