from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_runtime_executor import OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION
from objective_agent_runtime_fixed_tree_one_step import (
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED,
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION,
    run_objective_agent_runtime_fixed_tree_one_step_proof,
)
from objective_agent_runtime_one_step import OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION
from objective_agent_runtime_planner import OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION
from objective_agent_runtime_scanner import OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION
from objective_agent_runtime_step import OBJECTIVE_AGENT_RUNTIME_STEP_VERSION
from objective_agent_runtime_trace import OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION


# ============================================================
# PROJECT CRANKSHAFT V5.25.8
# RUNTIME ONE-STEP FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.25 deterministic one-step runtime conductor shell.
# - Proves the runtime has:
#     step contract
#     scanner
#     planner
#     executor
#     trace
#     one-step driver
#     fixed-tree real backend proof
#
# Boundary:
# - Freeze/report validation only.
# - Does not introduce a loop.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not introduce organic tree growth.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not complete prerequisites.
# - Does not create, execute, or consume leaf work.
# - Does not build or consume uphill answers.


OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_VERSION = (
    "v5_25_8_runtime_one_step_freeze"
)

OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_PASSED = (
    "v5_25_runtime_one_step_freeze_passed"
)
OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_BLOCKED = (
    "v5_25_runtime_one_step_freeze_blocked"
)

OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_KIND = (
    "objective_agent_v5_25_runtime_one_step_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV525RuntimeFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV525RuntimeFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV525RuntimeFreezeModuleRecord] = field(
        default_factory=list
    )

    fixed_tree_proof_passed: bool = False
    fixed_tree_proof_status: str = ""
    fixed_tree_selected_step_type: str = ""
    fixed_tree_runtime_completed: bool = False
    fixed_tree_route_executed: bool = False
    fixed_tree_routed_child_question_count: int = 0
    fixed_tree_child_pending_question_count: int = 0

    # V5.25 intended runtime behavior.
    has_runtime_step_contract: bool = False
    has_runtime_scanner: bool = False
    has_runtime_planner: bool = False
    has_runtime_executor: bool = False
    has_runtime_trace: bool = False
    has_runtime_one_step_driver: bool = False
    has_fixed_tree_one_step_proof: bool = False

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


def build_objective_agent_v5_25_runtime_module_inventory() -> list[
    ObjectiveAgentV525RuntimeFreezeModuleRecord
]:
    return [
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.1",
            module_name="objective_agent_runtime_step.py",
            version=OBJECTIVE_AGENT_RUNTIME_STEP_VERSION,
            purpose="Defines the deterministic RuntimeStep contract.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.2",
            module_name="objective_agent_runtime_scanner.py",
            version=OBJECTIVE_AGENT_RUNTIME_SCANNER_VERSION,
            purpose="Scans known artifacts and returns eligible RuntimeStep candidates.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.3",
            module_name="objective_agent_runtime_planner.py",
            version=OBJECTIVE_AGENT_RUNTIME_PLANNER_VERSION,
            purpose="Selects exactly one next RuntimeStep from scanner candidates.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.4",
            module_name="objective_agent_runtime_executor.py",
            version=OBJECTIVE_AGENT_RUNTIME_EXECUTOR_VERSION,
            purpose="Executes exactly one planned RuntimeStep through a handler.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.5",
            module_name="objective_agent_runtime_trace.py",
            version=OBJECTIVE_AGENT_RUNTIME_TRACE_VERSION,
            purpose="Records one-step scan/plan/execute trace and pause reason.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.6",
            module_name="objective_agent_runtime_one_step.py",
            version=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
            purpose="Coordinates scan, plan, execute, trace once and pauses.",
        ),
        ObjectiveAgentV525RuntimeFreezeModuleRecord(
            slice_label="V5.25.7",
            module_name="objective_agent_runtime_fixed_tree_one_step.py",
            version=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION,
            purpose="Proves one real fixed-tree backend route step through runtime.",
        ),
    ]


def objective_agent_v5_25_runtime_freeze_boundary_summary() -> list[str]:
    return [
        "V5.25.8 freezes the deterministic one-step runtime conductor shell.",
        "It confirms the runtime step contract exists.",
        "It confirms the scanner can identify eligible runtime candidates.",
        "It confirms the planner can choose exactly one next step.",
        "It confirms the executor can execute exactly one planned step.",
        "It confirms the trace report can explain scan, plan, execution, result, and pause reason.",
        "It confirms the one-step driver coordinates scan, plan, execute, trace, and pause.",
        "It confirms a fixed-tree proof can execute real child-question routing through the runtime shell.",
        "It does not introduce a loop.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not answer child questions.",
        "It does not consume child answers.",
        "It does not complete prerequisites.",
        "It does not create, execute, or consume leaf work.",
        "It does not build or consume uphill answers.",
    ]


def run_objective_agent_v5_25_runtime_freeze_validation(
    *,
    report_id: str = "v5_25_8_runtime_one_step_freeze",
) -> tuple[object, object, object, ObjectiveAgentV525RuntimeFreezeReport]:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_25_runtime_module_inventory()

    tree, registry, runtime_result, fixed_tree_report = (
        run_objective_agent_runtime_fixed_tree_one_step_proof(
            report_id="v5_25_8_fixed_tree_runtime_one_step_proof",
            parent_node_label="Story Outline",
            target_node_label="Character System",
        )
    )

    warning_flags.extend(fixed_tree_report.warning_flags)
    blocking_flags.extend(fixed_tree_report.blocking_flags)

    expected_labels = [
        "V5.25.1",
        "V5.25.2",
        "V5.25.3",
        "V5.25.4",
        "V5.25.5",
        "V5.25.6",
        "V5.25.7",
    ]

    observed_labels = [
        record.slice_label
        for record in inventory
    ]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_25_runtime_module_inventory_order_mismatch")

    if fixed_tree_report.status != OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED:
        blocking_flags.append("fixed_tree_runtime_one_step_proof_not_passed")

    runtime_boundary_ok = all(
        [
            not runtime_result.runs_loop,
            not runtime_result.creates_runtime_tasks,
            not runtime_result.mutates_runtime_topology,
            not runtime_result.mutates_objective_tree_structure,
            not runtime_result.recursive_execution_started,
            not runtime_result.calls_live_provider,
            not runtime_result.judgment_control_enabled,
        ]
    )

    fixed_tree_boundary_ok = all(
        [
            not fixed_tree_report.runs_loop,
            not fixed_tree_report.creates_runtime_tasks,
            not fixed_tree_report.mutates_runtime_topology,
            not fixed_tree_report.mutates_objective_tree_structure,
            not fixed_tree_report.recursive_execution_started,
            not fixed_tree_report.calls_live_provider,
            not fixed_tree_report.judgment_control_enabled,
            not fixed_tree_report.answers_child_questions,
            not fixed_tree_report.consumes_child_answers,
            not fixed_tree_report.completes_prerequisites,
            not fixed_tree_report.creates_leaf_tasks,
            not fixed_tree_report.executes_leaf_tasks,
            not fixed_tree_report.consumes_leaf_results,
            not fixed_tree_report.builds_uphill_answers,
            not fixed_tree_report.consumes_uphill_answers,
        ]
    )

    if not runtime_boundary_ok:
        blocking_flags.append("runtime_one_step_boundary_check_failed")

    if not fixed_tree_boundary_ok:
        blocking_flags.append("fixed_tree_runtime_boundary_check_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 7
        and fixed_tree_report.passed
        and runtime_result.completed
        and fixed_tree_report.route_executed
        and fixed_tree_report.routed_child_question_count == 3
        and fixed_tree_report.child_pending_question_count == 3
        and runtime_boundary_ok
        and fixed_tree_boundary_ok
    )

    report = ObjectiveAgentV525RuntimeFreezeReport(
        version=OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_25_RUNTIME_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        fixed_tree_proof_passed=fixed_tree_report.passed,
        fixed_tree_proof_status=fixed_tree_report.status,
        fixed_tree_selected_step_type=fixed_tree_report.selected_step_type,
        fixed_tree_runtime_completed=fixed_tree_report.runtime_completed,
        fixed_tree_route_executed=fixed_tree_report.route_executed,
        fixed_tree_routed_child_question_count=fixed_tree_report.routed_child_question_count,
        fixed_tree_child_pending_question_count=fixed_tree_report.child_pending_question_count,
        has_runtime_step_contract=True,
        has_runtime_scanner=True,
        has_runtime_planner=True,
        has_runtime_executor=True,
        has_runtime_trace=True,
        has_runtime_one_step_driver=True,
        has_fixed_tree_one_step_proof=True,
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
            "V5.25 runtime one-step freeze passed: deterministic scan/plan/execute/trace/pause shell is frozen."
            if passed
            else "V5.25 runtime one-step freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, runtime_result, report


def format_objective_agent_v5_25_runtime_freeze_report(
    report: ObjectiveAgentV525RuntimeFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.25 RUNTIME ONE-STEP FREEZE",
        "=============================================",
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
            "Fixed-tree proof:",
            f"- Passed: {report.fixed_tree_proof_passed}",
            f"- Status: {report.fixed_tree_proof_status}",
            f"- Selected step type: {report.fixed_tree_selected_step_type}",
            f"- Runtime completed: {report.fixed_tree_runtime_completed}",
            f"- Route executed: {report.fixed_tree_route_executed}",
            f"- Routed child questions: {report.fixed_tree_routed_child_question_count}",
            f"- Child pending questions: {report.fixed_tree_child_pending_question_count}",
            "",
            "Runtime components:",
            f"- Step contract: {report.has_runtime_step_contract}",
            f"- Scanner: {report.has_runtime_scanner}",
            f"- Planner: {report.has_runtime_planner}",
            f"- Executor: {report.has_runtime_executor}",
            f"- Trace: {report.has_runtime_trace}",
            f"- One-step driver: {report.has_runtime_one_step_driver}",
            f"- Fixed-tree proof: {report.has_fixed_tree_one_step_proof}",
            "",
            "Runtime behavior:",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Chooses next step: {report.chooses_next_step}",
            f"- Executes one step: {report.executes_one_step}",
            f"- Records trace: {report.records_trace}",
            f"- Pauses after step: {report.pauses_after_step}",
            "",
            "Protected boundaries:",
            f"- Runs loop: {report.runs_loop}",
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