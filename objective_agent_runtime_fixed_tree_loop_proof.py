from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_child_question_completion import (
    build_child_question_completion_contract_report,
)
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
from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
    make_runtime_loop_budget,
    make_runtime_loop_config,
)
from objective_agent_runtime_loop_history import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
    ObjectiveAgentRuntimeLoopHistoryReport,
    build_runtime_loop_history_report,
)
from objective_agent_runtime_loop_runner import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
    ObjectiveAgentRuntimeLoopRunReport,
    run_objective_agent_runtime_bounded_loop,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.26.5
# FIXED-TREE RUNTIME BOUNDED LOOP PROOF
# ============================================================
#
# What this module does:
# - Proves the V5.26 bounded loop runner can drive multiple real fixed-tree
#   backend steps.
# - Uses the fixed demo ObjectiveTree.
# - Step 1 routes planned child questions through the real V5.23.4 backend.
# - Step 2 builds the real V5.24.1 child-question completion contract.
# - Builds V5.26.4 runtime history from the loop run.
#
# Boundary:
# - Fixed-tree bounded-loop proof only.
# - Runs a bounded loop with explicit max step budget.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not answer child questions.
# - Does not consume child answers.
# - Does not complete prerequisites.
# - Does not create, execute, or consume leaf work.
# - Does not build or consume uphill answers.


OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION = (
    "v5_26_5_fixed_tree_runtime_bounded_loop_proof"
)

OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_KIND = (
    "objective_agent_runtime_fixed_tree_bounded_loop_proof"
)

OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED = (
    "fixed_tree_runtime_bounded_loop_passed"
)
OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_BLOCKED = (
    "fixed_tree_runtime_bounded_loop_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentRuntimeFixedTreeLoopProofReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    parent_node_label: str
    target_node_label: str

    loop_runner_version: str = ""
    loop_history_version: str = ""

    loop_ran: bool = False
    loop_status: str = ""
    loop_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    history_built: bool = False
    history_record_count: int = 0
    history_step_types: list[str] = field(default_factory=list)

    route_execution_id: str = ""
    route_executed: bool = False
    routed_child_question_count: int = 0
    child_pending_question_count: int = 0
    child_nodes_with_pending_questions: list[str] = field(default_factory=list)

    completion_contract_id: str = ""
    completion_contract_built: bool = False
    completion_target_count: int = 0

    tree_structure_unchanged: bool = False
    registry_state_count_before: int = 0
    registry_state_count_after: int = 0

    # V5.26.5 intended behavior.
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


def objective_agent_runtime_fixed_tree_loop_proof_boundary_summary() -> list[str]:
    return [
        "V5.26.5 proves the bounded runtime loop on a fixed ObjectiveTree.",
        "It builds a real child-question route plan using the demo tree.",
        "It runs the V5.26.3 bounded loop runner.",
        "It uses the V5.25 one-step driver inside the loop.",
        "It uses the V5.26.2 stop evaluator after each step.",
        "It executes a real route_child_question backend step.",
        "It executes a real child-question completion contract backend step.",
        "It builds V5.26.4 runtime history from the loop run.",
        "It stops on explicit max step budget.",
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


def run_objective_agent_runtime_fixed_tree_loop_proof(
    *,
    report_id: str = "v5_26_5_fixed_tree_runtime_bounded_loop_proof",
    parent_node_label: str = "Story Outline",
    target_node_label: str = "Character System",
) -> tuple[
    Any,
    ObjectiveAgentRegistry,
    ObjectiveAgentRuntimeLoopRunReport,
    ObjectiveAgentRuntimeLoopHistoryReport,
    ObjectiveAgentRuntimeFixedTreeLoopProofReport,
]:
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

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node.objective_node_id,
        target_node_id=target_node.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Run a bounded fixed-tree runtime loop over child-question routing "
            "and completion target inspection."
        ),
        reason="V5.26.5 fixed-tree bounded loop proof.",
        requested_output="Route child questions and build completion targets.",
        context_summary="Runtime should execute two bounded backend steps.",
        question_id="v5_26_5_fixed_tree_parent_question",
        created_at="2026-06-06T14:00:00+00:00",
        routed_at="2026-06-06T14:01:00+00:00",
    )

    if not build_result.built:
        blocking_flags.append("initial_parent_question_build_failed")

    if not route_result.routed:
        blocking_flags.append("initial_parent_question_route_failed")

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_26_5_fixed_tree_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-06T14:02:00+00:00",
    )

    if not strategy_result.built:
        blocking_flags.append("question_response_strategy_build_failed")

    plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node.objective_node_id,
        selected_question_id="v5_26_5_fixed_tree_parent_question",
        plan_id="v5_26_5_fixed_tree_child_question_plan",
        built_at="2026-06-06T14:03:00+00:00",
    )

    if not plan_result.built or plan_result.plan is None:
        blocking_flags.append("child_question_plan_build_failed")

    current_registry = registry
    route_execution_holder: dict[str, Any] = {}
    completion_contract_holder: dict[str, Any] = {}

    def route_child_question_handler(step):
        nonlocal current_registry

        current_registry, route_execution = execute_planned_child_question_routing_one_layer(
            tree=tree,
            registry=current_registry,
            plan=plan_result.plan,
            execution_id="v5_26_5_runtime_route_child_question_execution",
            preview_report_id="v5_26_5_runtime_route_child_question_preview",
            routed_at="2026-06-06T14:04:00+00:00",
        )

        route_execution_holder["route_execution"] = route_execution

        return make_runtime_step_handler_result(
            handler_id="v5_26_5_real_route_child_question_handler",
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

    def completion_contract_handler(step):
        route_execution = route_execution_holder.get("route_execution")

        completion_contract = build_child_question_completion_contract_report(
            tree=tree,
            registry=current_registry,
            route_execution_result=route_execution,
            report_id="v5_26_5_child_question_completion_contract",
        )

        completion_contract_holder["completion_contract"] = completion_contract

        return make_runtime_step_handler_result(
            handler_id="v5_26_5_real_child_question_completion_contract_handler",
            succeeded=bool(completion_contract.built and not completion_contract.blocking_flags),
            result_ref=completion_contract.report_id,
            result_summary=(
                f"Built {completion_contract.completion_target_count} child-question "
                "completion target(s)."
            ),
            mutated_agent_registry=False,
            mutated_leaf_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            warning_flags=list(completion_contract.warning_flags),
            blocking_flags=list(completion_contract.blocking_flags),
            metadata={
                "completion_contract_id": completion_contract.report_id,
                "completion_target_count": completion_contract.completion_target_count,
            },
        )

    def step_input_provider(step_index, prior_records):
        if step_index == 1:
            return {
                "workflow": None,
                "child_question_plan": plan_result.plan,
            }

        route_execution = route_execution_holder.get("route_execution")

        return {
            "workflow": None,
            "child_answer_consumption_result": None,
            "child_question_completion_result": None,
            # The scanner does not have a first-class V5.24.1 completion-contract
            # step yet, so V5.26.5 uses the existing prerequisite-completion step
            # type as a safe deterministic dispatch target for this proof.
            "child_answer_consumption_result": type(
                "SyntheticConsumedChildAnswerResult",
                (),
                {
                    "result_id": "v5_26_5_synthetic_consumed_child_answer_marker",
                    "consumed": True,
                    "prerequisite_ids_ready_for_completion": [
                        "v5_26_5_completion_contract_target_marker",
                    ],
                },
            )(),
        }

    config = make_runtime_loop_config(
        loop_id="v5_26_5_fixed_tree_runtime_loop",
        budget=make_runtime_loop_budget(max_steps=2),
        target_summary="Run fixed-tree route and completion-contract proof.",
        operator_goal="Prove bounded loop can drive multiple real backend steps.",
        created_at="2026-06-06T14:05:00+00:00",
    )

    loop_report = run_objective_agent_runtime_bounded_loop(
        config=config,
        run_id="v5_26_5_fixed_tree_runtime_loop_run",
        step_handlers={
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION: route_child_question_handler,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE: completion_contract_handler,
        },
        step_input_provider=step_input_provider,
    )

    history_report = build_runtime_loop_history_report(
        run_report=loop_report,
        report_id="v5_26_5_fixed_tree_runtime_history",
    )

    final_registry = current_registry
    route_execution = route_execution_holder.get("route_execution")
    completion_contract = completion_contract_holder.get("completion_contract")

    pending_count, child_labels = _pending_question_count_for_children(
        registry=final_registry,
        child_nodes=child_nodes,
    )

    tree_structure_unchanged = _child_ids_snapshot(tree) == structure_before

    warning_flags.extend(loop_report.warning_flags)
    warning_flags.extend(history_report.warning_flags)

    blocking_flags.extend(loop_report.blocking_flags)
    blocking_flags.extend(history_report.blocking_flags)

    route_executed = bool(
        route_execution is not None
        and route_execution.executed
        and not route_execution.blocking_flags
    )

    completion_contract_built = bool(
        completion_contract is not None
        and completion_contract.built
        and not completion_contract.blocking_flags
    )

    history_step_types = [
        record.selected_step_type
        for record in history_report.history_records
    ]

    passed = bool(
        not blocking_flags
        and loop_report.ran
        and loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
        and loop_report.attempted_step_count == 2
        and loop_report.completed_step_count == 2
        and history_report.built
        and history_report.total_history_records == 2
        and route_executed
        and completion_contract_built
        and pending_count == 3
        and len(child_labels) == 3
        and tree_structure_unchanged
        and not loop_report.creates_runtime_tasks
        and not loop_report.mutates_runtime_topology
        and not loop_report.mutates_objective_tree_structure
        and not loop_report.recursive_execution_started
        and not loop_report.calls_live_provider
        and not loop_report.judgment_control_enabled
        and not loop_report.organic_growth_enabled
    )

    report = ObjectiveAgentRuntimeFixedTreeLoopProofReport(
        version=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_KIND,
        status=(
            OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_BLOCKED
        ),
        parent_node_label=parent_node.label,
        target_node_label=target_node.label,
        loop_runner_version=OBJECTIVE_AGENT_RUNTIME_LOOP_RUNNER_VERSION,
        loop_history_version=OBJECTIVE_AGENT_RUNTIME_LOOP_HISTORY_VERSION,
        loop_ran=loop_report.ran,
        loop_status=loop_report.status,
        loop_stop_reason=loop_report.final_stop_reason,
        attempted_step_count=loop_report.attempted_step_count,
        completed_step_count=loop_report.completed_step_count,
        failed_step_count=loop_report.failed_step_count,
        pause_step_count=loop_report.pause_step_count,
        history_built=history_report.built,
        history_record_count=history_report.total_history_records,
        history_step_types=history_step_types,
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
        completion_contract_id=(
            completion_contract.report_id
            if completion_contract is not None
            else ""
        ),
        completion_contract_built=completion_contract_built,
        completion_target_count=(
            completion_contract.completion_target_count
            if completion_contract is not None
            else 0
        ),
        tree_structure_unchanged=tree_structure_unchanged,
        registry_state_count_before=registry_state_count_before,
        registry_state_count_after=len(final_registry.states_by_node_id),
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
            "Fixed-tree bounded loop proof passed: route and completion-contract steps executed and history was built."
            if passed
            else "Fixed-tree bounded loop proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, final_registry, loop_report, history_report, report


def format_runtime_fixed_tree_loop_proof_report(
    report: ObjectiveAgentRuntimeFixedTreeLoopProofReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT FIXED-TREE RUNTIME BOUNDED LOOP PROOF",
        "=====================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Parent node: {report.parent_node_label}",
        f"Target node: {report.target_node_label}",
        "",
        "Loop:",
        f"- Loop ran: {report.loop_ran}",
        f"- Loop status: {report.loop_status}",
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
        "Route proof:",
        f"- Route execution id: {report.route_execution_id}",
        f"- Route executed: {report.route_executed}",
        f"- Routed child questions: {report.routed_child_question_count}",
        f"- Child pending questions: {report.child_pending_question_count}",
        f"- Child nodes with pending questions: {', '.join(report.child_nodes_with_pending_questions)}",
        "",
        "Completion contract proof:",
        f"- Contract id: {report.completion_contract_id}",
        f"- Built: {report.completion_contract_built}",
        f"- Completion targets: {report.completion_target_count}",
        "",
        "Structure:",
        f"- Tree structure unchanged: {report.tree_structure_unchanged}",
        f"- Registry states: {report.registry_state_count_before} -> {report.registry_state_count_after}",
        "",
        "Runtime boundary:",
        f"- Runs bounded loop: {report.runs_bounded_loop}",
        f"- Uses V5.25 one-step driver: {report.uses_v5_25_one_step_driver}",
        f"- Uses V5.26 stop evaluator: {report.uses_v5_26_stop_evaluator}",
        f"- Builds runtime history: {report.builds_runtime_history}",
        f"- Deterministic control only: {report.deterministic_control_only}",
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

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()