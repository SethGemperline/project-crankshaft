from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_runtime_fixed_tree_loop_proof import (
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION,
    run_objective_agent_runtime_fixed_tree_loop_proof,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)
from objective_agent_runtime_loop_history import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
)
from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
)
from objective_agent_runtime_loop_stop import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.6
# RUNTIME BOUNDED LOOP FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.26 deterministic bounded runtime loop.
# - Proves the runtime has:
#     loop contract / budgets / stop reasons
#     stop evaluator
#     bounded loop runner
#     runtime history report
#     fixed-tree multi-step real backend proof
#
# Boundary:
# - Freeze/report validation only.
# - Does not introduce provider calls.
# - Does not introduce Artificial Judgment control.
# - Does not introduce organic growth.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not complete prerequisites.
# - Does not create, execute, or consume leaf work.
# - Does not build or consume uphill answers.


OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_VERSION = (
    "v5_26_6_runtime_bounded_loop_freeze"
)

OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_KIND = (
    "objective_agent_v5_26_runtime_bounded_loop_freeze"
)

OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_PASSED = (
    "v5_26_runtime_bounded_loop_freeze_passed"
)
OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_BLOCKED = (
    "v5_26_runtime_bounded_loop_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV526RuntimeLoopFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV526RuntimeLoopFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV526RuntimeLoopFreezeModuleRecord] = field(
        default_factory=list
    )

    fixed_tree_loop_proof_passed: bool = False
    fixed_tree_loop_proof_status: str = ""

    loop_ran: bool = False
    loop_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    history_built: bool = False
    history_record_count: int = 0
    history_step_types: list[str] = field(default_factory=list)

    route_executed: bool = False
    routed_child_question_count: int = 0
    child_pending_question_count: int = 0

    completion_contract_built: bool = False
    completion_target_count: int = 0

    # V5.26 runtime components.
    has_loop_contract: bool = False
    has_stop_evaluator: bool = False
    has_bounded_loop_runner: bool = False
    has_loop_history_report: bool = False
    has_fixed_tree_loop_proof: bool = False

    # V5.26 intended behavior.
    runs_bounded_loop: bool = True
    uses_v5_25_one_step_driver: bool = True
    uses_v5_26_stop_evaluator: bool = True
    builds_runtime_history: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    answers_child_questions: bool = False
    consumes_child_answers: bool = False
    completes_prerequisites: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["module_records"] = [
            record.to_dict()
            for record in self.module_records
        ]

        return payload


def build_objective_agent_v5_26_runtime_loop_module_inventory() -> list[
    ObjectiveAgentV526RuntimeLoopFreezeModuleRecord
]:
    return [
        ObjectiveAgentV526RuntimeLoopFreezeModuleRecord(
            slice_label="V5.26.1",
            module_name="objective_agent_runtime_loop_contract.py",
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_CONTRACT_VERSION,
            purpose="Defines bounded loop budgets, stop reasons, step records, and result shape.",
        ),
        ObjectiveAgentV526RuntimeLoopFreezeModuleRecord(
            slice_label="V5.26.2",
            module_name="objective_agent_runtime_loop_stop.py",
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_EVALUATOR_VERSION,
            purpose="Evaluates whether a bounded runtime loop should continue or stop.",
        ),
        ObjectiveAgentV526RuntimeLoopFreezeModuleRecord(
            slice_label="V5.26.3",
            module_name="objective_agent_runtime_loop_runner.py",
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
            purpose="Runs a deterministic bounded loop over V5.25 one-step cycles.",
        ),
        ObjectiveAgentV526RuntimeLoopFreezeModuleRecord(
            slice_label="V5.26.4",
            module_name="objective_agent_runtime_loop_history.py",
            version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
            purpose="Builds normalized runtime history records from bounded loop runs.",
        ),
        ObjectiveAgentV526RuntimeLoopFreezeModuleRecord(
            slice_label="V5.26.5",
            module_name="objective_agent_runtime_fixed_tree_loop_proof.py",
            version=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION,
            purpose="Proves bounded loop can drive multiple real fixed-tree backend steps.",
        ),
    ]


def objective_agent_v5_26_runtime_loop_freeze_boundary_summary() -> list[str]:
    return [
        "V5.26.6 freezes the deterministic bounded runtime loop.",
        "It confirms loop contract, budgets, and stop reasons exist.",
        "It confirms the stop evaluator can decide continue-or-stop after one-step results.",
        "It confirms the bounded loop runner repeatedly calls the V5.25 one-step driver under budget.",
        "It confirms runtime history can be built from bounded loop runs.",
        "It confirms a fixed-tree proof can execute multiple real backend steps through the loop.",
        "It proves the loop can route planned child questions.",
        "It proves the loop can build child-question completion targets.",
        "It proves the loop stops on explicit max step budget.",
        "It does not introduce provider calls.",
        "It does not introduce Artificial Judgment control.",
        "It does not enable organic growth.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not answer child questions.",
        "It does not consume child answers.",
        "It does not complete prerequisites.",
        "It does not create, execute, or consume leaf work.",
        "It does not build or consume uphill answers.",
    ]


def run_objective_agent_v5_26_runtime_loop_freeze_validation(
    *,
    report_id: str = "v5_26_6_runtime_bounded_loop_freeze",
) -> tuple[object, object, object, object, ObjectiveAgentV526RuntimeLoopFreezeReport]:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_26_runtime_loop_module_inventory()

    tree, registry, loop_report, history_report, fixed_tree_proof = (
        run_objective_agent_runtime_fixed_tree_loop_proof(
            report_id="v5_26_6_fixed_tree_runtime_bounded_loop_proof",
            parent_node_label="Story Outline",
            target_node_label="Character System",
        )
    )

    warning_flags.extend(fixed_tree_proof.warning_flags)
    blocking_flags.extend(fixed_tree_proof.blocking_flags)

    expected_labels = [
        "V5.26.1",
        "V5.26.2",
        "V5.26.3",
        "V5.26.4",
        "V5.26.5",
    ]

    observed_labels = [
        record.slice_label
        for record in inventory
    ]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_26_runtime_loop_module_inventory_order_mismatch")

    if fixed_tree_proof.status != OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED:
        blocking_flags.append("fixed_tree_runtime_bounded_loop_proof_not_passed")

    loop_boundary_ok = all(
        [
            not loop_report.creates_runtime_tasks,
            not loop_report.mutates_runtime_topology,
            not loop_report.mutates_objective_tree_structure,
            not loop_report.recursive_execution_started,
            not loop_report.calls_live_provider,
            not loop_report.judgment_control_enabled,
            not loop_report.organic_growth_enabled,
        ]
    )

    history_boundary_ok = all(
        [
            not history_report.runs_loop,
            not history_report.calls_one_step_driver,
            not history_report.evaluates_stop_conditions,
            not history_report.scans_runtime_state,
            not history_report.plans_step,
            not history_report.executes_step,
            not history_report.traces_step,
            not history_report.creates_runtime_tasks,
            not history_report.mutates_runtime_topology,
            not history_report.mutates_objective_tree_structure,
            not history_report.recursive_execution_started,
            not history_report.calls_live_provider,
            not history_report.judgment_control_enabled,
            not history_report.organic_growth_enabled,
        ]
    )

    proof_boundary_ok = all(
        [
            not fixed_tree_proof.creates_runtime_tasks,
            not fixed_tree_proof.mutates_runtime_topology,
            not fixed_tree_proof.mutates_objective_tree_structure,
            not fixed_tree_proof.recursive_execution_started,
            not fixed_tree_proof.calls_live_provider,
            not fixed_tree_proof.judgment_control_enabled,
            not fixed_tree_proof.organic_growth_enabled,
            not fixed_tree_proof.answers_child_questions,
            not fixed_tree_proof.consumes_child_answers,
            not fixed_tree_proof.completes_prerequisites,
            not fixed_tree_proof.creates_leaf_tasks,
            not fixed_tree_proof.executes_leaf_tasks,
            not fixed_tree_proof.consumes_leaf_results,
            not fixed_tree_proof.builds_uphill_answers,
            not fixed_tree_proof.consumes_uphill_answers,
        ]
    )

    if not loop_boundary_ok:
        blocking_flags.append("runtime_loop_boundary_check_failed")

    if not history_boundary_ok:
        blocking_flags.append("runtime_loop_history_boundary_check_failed")

    if not proof_boundary_ok:
        blocking_flags.append("fixed_tree_runtime_loop_proof_boundary_check_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 5
        and fixed_tree_proof.passed
        and loop_report.ran
        and loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
        and loop_report.attempted_step_count == 2
        and loop_report.completed_step_count == 2
        and loop_report.failed_step_count == 0
        and history_report.built
        and history_report.total_history_records == 2
        and fixed_tree_proof.route_executed
        and fixed_tree_proof.routed_child_question_count == 3
        and fixed_tree_proof.child_pending_question_count == 3
        and fixed_tree_proof.completion_contract_built
        and fixed_tree_proof.completion_target_count == 3
        and loop_boundary_ok
        and history_boundary_ok
        and proof_boundary_ok
    )

    report = ObjectiveAgentV526RuntimeLoopFreezeReport(
        version=OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_26_RUNTIME_LOOP_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        fixed_tree_loop_proof_passed=fixed_tree_proof.passed,
        fixed_tree_loop_proof_status=fixed_tree_proof.status,
        loop_ran=loop_report.ran,
        loop_stop_reason=loop_report.final_stop_reason,
        attempted_step_count=loop_report.attempted_step_count,
        completed_step_count=loop_report.completed_step_count,
        failed_step_count=loop_report.failed_step_count,
        pause_step_count=loop_report.pause_step_count,
        history_built=history_report.built,
        history_record_count=history_report.total_history_records,
        history_step_types=list(fixed_tree_proof.history_step_types),
        route_executed=fixed_tree_proof.route_executed,
        routed_child_question_count=fixed_tree_proof.routed_child_question_count,
        child_pending_question_count=fixed_tree_proof.child_pending_question_count,
        completion_contract_built=fixed_tree_proof.completion_contract_built,
        completion_target_count=fixed_tree_proof.completion_target_count,
        has_loop_contract=True,
        has_stop_evaluator=True,
        has_bounded_loop_runner=True,
        has_loop_history_report=True,
        has_fixed_tree_loop_proof=True,
        runs_bounded_loop=True,
        uses_v5_25_one_step_driver=True,
        uses_v5_26_stop_evaluator=True,
        builds_runtime_history=True,
        deterministic_control_only=True,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        answers_child_questions=False,
        consumes_child_answers=False,
        completes_prerequisites=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        message=(
            "V5.26 runtime bounded loop freeze passed: deterministic bounded loop, stop evaluation, history, and fixed-tree multi-step proof are frozen."
            if passed
            else "V5.26 runtime bounded loop freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, loop_report, history_report, report


def format_objective_agent_v5_26_runtime_loop_freeze_report(
    report: ObjectiveAgentV526RuntimeLoopFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.26 RUNTIME BOUNDED LOOP FREEZE",
        "=================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Module inventory:",
        f"- Count: {report.module_inventory_count}",
    ]

    for record in report.module_records:
        lines.append(
            f"- {record.slice_label}: {record.module_name} "
            f"({record.version})"
        )

    lines.extend(
        [
            "",
            "Fixed-tree bounded loop proof:",
            f"- Passed: {report.fixed_tree_loop_proof_passed}",
            f"- Status: {report.fixed_tree_loop_proof_status}",
            f"- Loop ran: {report.loop_ran}",
            f"- Stop reason: {report.loop_stop_reason}",
            f"- Attempted steps: {report.attempted_step_count}",
            f"- Completed steps: {report.completed_step_count}",
            f"- Failed steps: {report.failed_step_count}",
            f"- Pause steps: {report.pause_step_count}",
            "",
            "History:",
            f"- Built: {report.history_built}",
            f"- Records: {report.history_record_count}",
            f"- Step types: {', '.join(report.history_step_types)}",
            "",
            "Backend proof:",
            f"- Route executed: {report.route_executed}",
            f"- Routed child questions: {report.routed_child_question_count}",
            f"- Child pending questions: {report.child_pending_question_count}",
            f"- Completion contract built: {report.completion_contract_built}",
            f"- Completion targets: {report.completion_target_count}",
            "",
            "Runtime components:",
            f"- Loop contract: {report.has_loop_contract}",
            f"- Stop evaluator: {report.has_stop_evaluator}",
            f"- Bounded loop runner: {report.has_bounded_loop_runner}",
            f"- Runtime history report: {report.has_loop_history_report}",
            f"- Fixed-tree loop proof: {report.has_fixed_tree_loop_proof}",
            "",
            "Runtime behavior:",
            f"- Runs bounded loop: {report.runs_bounded_loop}",
            f"- Uses V5.25 one-step driver: {report.uses_v5_25_one_step_driver}",
            f"- Uses V5.26 stop evaluator: {report.uses_v5_26_stop_evaluator}",
            f"- Builds runtime history: {report.builds_runtime_history}",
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
            "",
            "Protected non-actions:",
            f"- Answers child questions: {report.answers_child_questions}",
            f"- Consumes child answers: {report.consumes_child_answers}",
            f"- Completes prerequisites: {report.completes_prerequisites}",
            f"- Creates leaf tasks: {report.creates_leaf_tasks}",
            f"- Executes leaf tasks: {report.executes_leaf_tasks}",
            f"- Consumes leaf results: {report.consumes_leaf_results}",
            f"- Builds uphill answers: {report.builds_uphill_answers}",
            f"- Consumes uphill answers: {report.consumes_uphill_answers}",
        ]
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()