from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import (
    build_and_route_downhill_question,
    get_pending_downhill_questions_from_state,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_agent_runtime_executor import (
    make_runtime_step_handler_result,
)
from objective_agent_runtime_one_step import (
    OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
    ObjectiveAgentRuntimeOneStepResult,
    run_objective_agent_runtime_one_step,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.25.7
# FIXED-TREE RUNTIME ONE-STEP PROOF
# ============================================================
#
# What this module does:
# - Proves the V5.25 runtime one-step driver can execute a real backend action.
# - Uses the fixed demo ObjectiveTree.
# - Builds a real child-question propagation plan.
# - Lets the runtime scanner/planner/executor/trace shell select and execute
#   exactly one route_child_question step.
# - Dispatches that selected step to the real V5.23.4 child-question route
#   execution backend.
#
# Boundary:
# - Fixed-tree one-step proof only.
# - Executes exactly one runtime-selected step.
# - Does not run a loop.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not complete prerequisites.
# - Does not create, execute, or consume leaf work.
# - Does not build or consume uphill answers.


OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION = (
    "v5_25_7_fixed_tree_runtime_one_step_proof"
)

OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_KIND = (
    "objective_agent_runtime_fixed_tree_one_step_proof"
)

OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED = (
    "fixed_tree_runtime_one_step_passed"
)
OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_BLOCKED = (
    "fixed_tree_runtime_one_step_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeFixedTreeOneStepProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    parent_node_label: str
    target_node_label: str

    runtime_version: str = ""
    selected_step_type: str = ""
    runtime_completed: bool = False
    runtime_status: str = ""

    route_execution_id: str = ""
    route_executed: bool = False
    routed_child_question_count: int = 0

    child_pending_question_count: int = 0
    child_nodes_with_pending_questions: list[str] = field(default_factory=list)

    tree_structure_unchanged: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.25.7 intended behavior.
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
        return asdict(self)


def _find_node_by_label(tree: Any, label: str) -> Any:
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    if not matches:
        raise AssertionError(f"Missing node label: {label}")

    return matches[0]


def _child_ids_snapshot(tree: Any) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def _pending_question_count_for_children(
    *,
    registry: ObjectiveAgentRegistry,
    child_nodes: list[Any],
) -> tuple[int, list[str]]:
    total = 0
    labels: list[str] = []

    for child in child_nodes:
        state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        if state is None:
            continue

        pending_questions = get_pending_downhill_questions_from_state(state)

        if pending_questions:
            labels.append(child.label)
            total += len(pending_questions)

    return total, labels


def objective_agent_runtime_fixed_tree_one_step_boundary_summary() -> list[str]:
    return [
        "V5.25.7 proves the runtime one-step driver on a fixed ObjectiveTree.",
        "It builds a real child-question route plan using the demo tree.",
        "It lets the V5.25 scanner detect route_child_question.",
        "It lets the V5.25 planner select exactly one route_child_question step.",
        "It lets the V5.25 executor call the real V5.23.4 route execution backend.",
        "It records a V5.25 trace and pauses after one step.",
        "It does not run a loop.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not answer child questions.",
        "It does not consume child answers.",
        "It does not complete prerequisites.",
        "It does not create, execute, or consume leaf work.",
        "It does not build or consume uphill answers.",
    ]


def run_objective_agent_runtime_fixed_tree_one_step_proof(
    *,
    report_id: str = "v5_25_7_fixed_tree_runtime_one_step_proof",
    parent_node_label: str = "Story Outline",
    target_node_label: str = "Character System",
) -> tuple[Any, ObjectiveAgentRegistry, ObjectiveAgentRuntimeOneStepResult, ObjectiveAgentRuntimeFixedTreeOneStepProofReport]:
    tree = build_default_novel_objective_tree_static()

    parent_node = _find_node_by_label(tree, parent_node_label)
    target_node = _find_node_by_label(tree, target_node_label)

    child_nodes = [
        tree.get_node(child_id)
        for child_id in target_node.child_objective_node_ids
    ]

    structure_before = _child_ids_snapshot(tree)

    registry = make_objective_agent_registry()
    registry_state_count_before = len(registry.states_by_node_id)

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node.objective_node_id,
        target_node_id=target_node.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Ask immediate child character nodes what they need before the "
            "Character System answers uphill."
        ),
        reason="V5.25.7 fixed-tree runtime one-step proof.",
        requested_output="Route planned child questions one layer down.",
        context_summary="Runtime should execute exactly one route_child_question step.",
        question_id="v5_25_7_fixed_tree_parent_question",
        created_at="2026-06-06T10:00:00+00:00",
        routed_at="2026-06-06T10:01:00+00:00",
    )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not build_result.built:
        blocking_flags.append("initial_parent_question_build_failed")

    if not route_result.routed:
        blocking_flags.append("initial_parent_question_route_failed")

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_25_7_fixed_tree_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-06T10:02:00+00:00",
    )

    if not strategy_result.built:
        blocking_flags.append("question_response_strategy_build_failed")

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_25_7_fixed_tree_parent_question",
        plan_id="v5_25_7_fixed_tree_child_question_plan",
        built_at="2026-06-06T10:03:00+00:00",
    )

    if not plan_result.built or plan_result.plan is None:
        blocking_flags.append("child_question_plan_build_failed")

    current_registry = registry
    route_execution_holder: dict[str, Any] = {}

    def route_child_question_handler(step):
        nonlocal current_registry

        current_registry, route_execution = execute_planned_child_question_routing_one_layer(
            tree=tree,
            registry=current_registry,
            plan=plan_result.plan,
            execution_id="v5_25_7_runtime_route_child_question_execution",
            preview_report_id="v5_25_7_runtime_route_child_question_preview",
            routed_at="2026-06-06T10:04:00+00:00",
        )

        route_execution_holder["route_execution"] = route_execution

        return make_runtime_step_handler_result(
            handler_id="v5_25_7_real_route_child_question_handler",
            succeeded=bool(route_execution.executed and not route_execution.blocking_flags),
            result_ref=route_execution.execution_id,
            result_summary=(
                f"Routed {route_execution.routed_route_count} planned child "
                "question(s) one layer down."
            ),
            mutated_agent_registry=True,
            mutated_node_metadata=True,
            warning_flags=list(route_execution.warning_flags),
            blocking_flags=list(route_execution.blocking_flags),
            metadata={
                "route_execution_id": route_execution.execution_id,
                "routed_route_count": route_execution.routed_route_count,
            },
        )

    runtime_result = run_objective_agent_runtime_one_step(
        run_id="v5_25_7_fixed_tree_runtime_one_step",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: route_child_question_handler,
        },
        workflow=None,
        child_question_plan=plan_result.plan,
    )

    final_registry = current_registry
    route_execution = route_execution_holder.get("route_execution")

    pending_count, child_labels = _pending_question_count_for_children(
        registry=final_registry,
        child_nodes=child_nodes,
    )

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    if runtime_result.blocking_flags:
        blocking_flags.extend(runtime_result.blocking_flags)

    warning_flags.extend(runtime_result.warning_flags)

    route_executed = bool(
        route_execution is not None
        and route_execution.executed
        and not route_execution.blocking_flags
    )

    passed = bool(
        not blocking_flags
        and runtime_result.completed
        and runtime_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        and route_executed
        and pending_count == 3
        and len(child_labels) == 3
        and tree_structure_unchanged
        and not runtime_result.runs_loop
        and not runtime_result.creates_runtime_tasks
        and not runtime_result.mutates_runtime_topology
        and not runtime_result.mutates_objective_tree_structure
        and not runtime_result.recursive_execution_started
        and not runtime_result.calls_live_provider
        and not runtime_result.judgment_control_enabled
    )

    report = ObjectiveAgentRuntimeFixedTreeOneStepProofReport(
        version=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_KIND,
        status=(
            OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_BLOCKED
        ),
        parent_node_label=parent_node.label,
        target_node_label=target_node.label,
        runtime_version=OBJECTIVE_AGENT_RUNTIME_ONE_STEP_VERSION,
        selected_step_type=runtime_result.selected_step_type,
        runtime_completed=runtime_result.completed,
        runtime_status=runtime_result.status,
        route_execution_id=(
            route_execution.execution_id
            if route_execution is not None
            else ""
        ),
        route_executed=route_executed,
        routed_child_question_count=(
            route_execution.routed_route_count
            if route_execution is not None
            else 0
        ),
        child_pending_question_count=pending_count,
        child_nodes_with_pending_questions=child_labels,
        tree_structure_unchanged=tree_structure_unchanged,
        registry_state_count_before=registry_state_count_before,
        registry_state_count_after=len(final_registry.states_by_node_id),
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
        answers_child_questions=False,
        consumes_child_answers=False,
        completes_prerequisites=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        message=(
            "Fixed-tree runtime one-step proof routed planned child questions "
            "and paused successfully."
            if passed
            else "Fixed-tree runtime one-step proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, final_registry, runtime_result, report


def format_runtime_fixed_tree_one_step_proof_report(
    report: ObjectiveAgentRuntimeFixedTreeOneStepProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT FIXED-TREE RUNTIME ONE-STEP PROOF",
        "=================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Parent node: {report.parent_node_label}",
        f"Target node: {report.target_node_label}",
        f"Runtime version: {report.runtime_version}",
        f"Runtime completed: {report.runtime_completed}",
        f"Runtime status: {report.runtime_status}",
        f"Selected step type: {report.selected_step_type}",
        "",
        "Route proof:",
        f"- Route execution id: {report.route_execution_id}",
        f"- Route executed: {report.route_executed}",
        f"- Routed child questions: {report.routed_child_question_count}",
        f"- Child pending questions: {report.child_pending_question_count}",
        f"- Child nodes with pending questions: {', '.join(report.child_nodes_with_pending_questions)}",
        "",
        "Structure:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- Registry states: {report.registry_state_count_before} -> {report.registry_state_count_after}",
        "",
        "Runtime boundary:",
        f"- Scans runtime state: {report.scans_runtime_state}",
        f"- Chooses next step: {report.chooses_next_step}",
        f"- Executes one step: {report.executes_one_step}",
        f"- Records trace: {report.records_trace}",
        f"- Pauses after step: {report.pauses_after_step}",
        f"- Runs loop: {report.runs_loop}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Recursive execution started: {report.recursive_execution_started}",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Judgment control enabled: {report.judgment_control_enabled}",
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

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()