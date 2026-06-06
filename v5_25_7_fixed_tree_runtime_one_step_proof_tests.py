from __future__ import annotations

import inspect

from objective_agent_downhill_question_router import (
    get_pending_downhill_questions_from_state,
)
from objective_agent_registry import get_objective_agent_state_for_node
from objective_agent_runtime_fixed_tree_one_step import (
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED,
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION,
    format_runtime_fixed_tree_one_step_proof_report,
    objective_agent_runtime_fixed_tree_one_step_boundary_summary,
    run_objective_agent_runtime_fixed_tree_one_step_proof,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.25.7
# FIXED-TREE RUNTIME ONE-STEP PROOF TESTS
# ============================================================
#
# What this test proves:
# - The V5.25 one-step runtime can execute a real backend action.
# - Scanner/planner/executor/trace select route_child_question.
# - The executor dispatches to real V5.23.4 child-question route execution.
# - The system pauses after one step.
#
# Boundary:
# - No loop.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No child answer generation/consumption.
# - No leaf work.
# - No uphill answer build/consumption.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def test_fixed_tree_runtime_one_step_contract_exists() -> None:
    import objective_agent_runtime_fixed_tree_one_step

    source = inspect.getsource(objective_agent_runtime_fixed_tree_one_step)

    assert (
        OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION
        == "v5_25_7_fixed_tree_runtime_one_step_proof"
    )
    assert "class ObjectiveAgentRuntimeFixedTreeOneStepProofReport" in source
    assert "def run_objective_agent_runtime_fixed_tree_one_step_proof" in source
    assert "def format_runtime_fixed_tree_one_step_proof_report" in source
    assert "def objective_agent_runtime_fixed_tree_one_step_boundary_summary" in source

    print("PASS: fixed_tree_runtime_one_step_contract_exists")
    print()


def test_fixed_tree_runtime_one_step_boundary_summary_states_proof_rules() -> None:
    summary = objective_agent_runtime_fixed_tree_one_step_boundary_summary()
    text = "\n".join(summary)

    assert "fixed ObjectiveTree" in text
    assert "real child-question route plan" in text
    assert "scanner detect route_child_question" in text
    assert "planner select exactly one" in text
    assert "executor call the real V5.23.4" in text
    assert "pauses after one step" in text
    assert "does not run a loop" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build or consume uphill answers" in text

    print("PASS: fixed_tree_runtime_one_step_boundary_summary_states_proof_rules")
    print()


def test_fixed_tree_runtime_one_step_routes_real_child_questions_and_pauses() -> None:
    tree, registry, runtime_result, report = (
        run_objective_agent_runtime_fixed_tree_one_step_proof(
            report_id="v5_25_7_fixed_tree_runtime_one_step_proof_report",
            parent_node_label="Story Outline",
            target_node_label="Character System",
        )
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_VERSION
    assert report.status == OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_ONE_STEP_STATUS_PASSED
    assert report.report_id == "v5_25_7_fixed_tree_runtime_one_step_proof_report"
    assert report.parent_node_label == "Story Outline"
    assert report.target_node_label == "Character System"

    assert report.runtime_completed is True
    assert report.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert report.route_execution_id == "v5_25_7_runtime_route_child_question_execution"
    assert report.route_executed is True
    assert report.routed_child_question_count == 3
    assert report.child_pending_question_count == 3
    assert len(report.child_nodes_with_pending_questions) == 3

    assert "Protagonist" in report.child_nodes_with_pending_questions
    assert "Antagonist / Opposition" in report.child_nodes_with_pending_questions
    assert "Supporting Cast" in report.child_nodes_with_pending_questions

    character_system = find_node_by_label(tree, "Character System")
    child_nodes = [
        tree.get_node(child_id)
        for child_id in character_system.child_objective_node_ids
    ]

    for child in child_nodes:
        child_state = get_objective_agent_state_for_node(
            registry,
            child.objective_node_id,
        )

        assert child_state is not None

        pending_questions = get_pending_downhill_questions_from_state(child_state)

        assert len(pending_questions) == 1
        assert pending_questions[0]["question_id"].startswith("planned_downhill_question_")

    assert runtime_result.completed is True
    assert runtime_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert runtime_result.executed is True
    assert runtime_result.traced is True
    assert runtime_result.pause_after_step is True
    assert runtime_result.pause_only is False
    assert runtime_result.runs_loop is False
    assert runtime_result.creates_runtime_tasks is False
    assert runtime_result.mutates_runtime_topology is False
    assert runtime_result.mutates_objective_tree_structure is False
    assert runtime_result.recursive_execution_started is False
    assert runtime_result.calls_live_provider is False
    assert runtime_result.judgment_control_enabled is False

    assert report.tree_structure_unchanged is True
    assert report.registry_state_count_after >= report.registry_state_count_before

    assert report.scans_runtime_state is True
    assert report.chooses_next_step is True
    assert report.executes_one_step is True
    assert report.records_trace is True
    assert report.pauses_after_step is True

    assert report.runs_loop is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False

    assert report.answers_child_questions is False
    assert report.consumes_child_answers is False
    assert report.completes_prerequisites is False
    assert report.creates_leaf_tasks is False
    assert report.executes_leaf_tasks is False
    assert report.consumes_leaf_results is False
    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False

    assert report.blocking_flags == []

    print("PASS: fixed_tree_runtime_one_step_routes_real_child_questions_and_pauses")
    print(format_runtime_fixed_tree_one_step_proof_report(report))
    print()


if __name__ == "__main__":
    test_fixed_tree_runtime_one_step_contract_exists()
    test_fixed_tree_runtime_one_step_boundary_summary_states_proof_rules()
    test_fixed_tree_runtime_one_step_routes_real_child_questions_and_pauses()