from __future__ import annotations

import inspect

from objective_agent_runtime_fixed_tree_loop_proof import (
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION,
    format_runtime_fixed_tree_loop_proof_report,
    objective_agent_runtime_fixed_tree_loop_proof_boundary_summary,
    run_objective_agent_runtime_fixed_tree_loop_proof,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.26.5
# FIXED-TREE RUNTIME BOUNDED LOOP PROOF TESTS
# ============================================================
#
# What this test proves:
# - The V5.26 bounded loop can execute multiple real fixed-tree backend steps.
# - Step 1 routes planned child questions through real V5.23.4 backend.
# - Step 2 builds a real V5.24.1 child-question completion contract.
# - V5.26.4 history captures the runtime loop timeline.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.
# - No child answer generation/consumption.
# - No leaf work.
# - No uphill answer build/consumption.


def test_fixed_tree_runtime_loop_proof_contract_exists() -> None:
    import objective_agent_runtime_fixed_tree_loop_proof

    source = inspect.getsource(objective_agent_runtime_fixed_tree_loop_proof)

    assert (
        OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION
        == "v5_26_5_fixed_tree_runtime_bounded_loop_proof"
    )
    assert "class ObjectiveAgentRuntimeFixedTreeLoopProofReport" in source
    assert "def run_objective_agent_runtime_fixed_tree_loop_proof" in source
    assert "def format_runtime_fixed_tree_loop_proof_report" in source
    assert "def objective_agent_runtime_fixed_tree_loop_proof_boundary_summary" in source

    print("PASS: fixed_tree_runtime_loop_proof_contract_exists")
    print()


def test_fixed_tree_runtime_loop_proof_boundary_summary_states_proof_rules() -> None:
    summary = objective_agent_runtime_fixed_tree_loop_proof_boundary_summary()
    text = "\n".join(summary)

    assert "bounded runtime loop" in text
    assert "fixed ObjectiveTree" in text
    assert "real child-question route plan" in text
    assert "V5.26.3 bounded loop runner" in text
    assert "V5.25 one-step driver" in text
    assert "V5.26.2 stop evaluator" in text
    assert "real route_child_question backend step" in text
    assert "real child-question completion contract backend step" in text
    assert "V5.26.4 runtime history" in text
    assert "max step budget" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not answer child questions" in text
    assert "does not consume child answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build or consume uphill answers" in text

    print("PASS: fixed_tree_runtime_loop_proof_boundary_summary_states_proof_rules")
    print()


def test_fixed_tree_runtime_loop_runs_real_route_and_completion_contract_steps() -> None:
    tree, registry, loop_report, history_report, proof = (
        run_objective_agent_runtime_fixed_tree_loop_proof(
            report_id="v5_26_5_fixed_tree_runtime_bounded_loop_proof_report",
            parent_node_label="Story Outline",
            target_node_label="Character System",
        )
    )

    assert proof.passed is True
    assert proof.version == OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_VERSION
    assert proof.status == OBJECTIVE_AGENT_RUNTIME_FIXED_TREE_LOOP_PROOF_STATUS_PASSED
    assert proof.report_id == "v5_26_5_fixed_tree_runtime_bounded_loop_proof_report"

    assert proof.parent_node_label == "Story Outline"
    assert proof.target_node_label == "Character System"

    assert proof.loop_ran is True
    assert proof.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert proof.attempted_step_count == 2
    assert proof.completed_step_count == 2
    assert proof.failed_step_count == 0
    assert proof.pause_step_count == 0

    assert proof.history_built is True
    assert proof.history_record_count == 2
    assert proof.history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    ]

    assert proof.route_execution_id == "v5_26_5_runtime_route_child_question_execution"
    assert proof.route_executed is True
    assert proof.routed_child_question_count == 3
    assert proof.child_pending_question_count == 3
    assert len(proof.child_nodes_with_pending_questions) == 3

    assert "Protagonist" in proof.child_nodes_with_pending_questions
    assert "Antagonist / Opposition" in proof.child_nodes_with_pending_questions
    assert "Supporting Cast" in proof.child_nodes_with_pending_questions

    assert proof.completion_contract_id == "v5_26_5_child_question_completion_contract"
    assert proof.completion_contract_built is True
    assert proof.completion_target_count == 3

    assert loop_report.ran is True
    assert loop_report.attempted_step_count == 2
    assert loop_report.completed_step_count == 2
    assert loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED

    assert history_report.built is True
    assert history_report.total_history_records == 2
    assert history_report.history_records[0].selected_step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )
    assert history_report.history_records[1].selected_step_type == (
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE
    )

    assert proof.tree_structure_unchanged is True
    assert proof.registry_state_count_after >= proof.registry_state_count_before

    assert proof.runs_bounded_loop is True
    assert proof.uses_v5_25_one_step_driver is True
    assert proof.uses_v5_26_stop_evaluator is True
    assert proof.builds_runtime_history is True
    assert proof.deterministic_control_only is True

    assert proof.creates_runtime_tasks is False
    assert proof.mutates_runtime_topology is False
    assert proof.mutates_objective_tree_structure is False
    assert proof.recursive_execution_started is False
    assert proof.calls_live_provider is False
    assert proof.judgment_control_enabled is False
    assert proof.organic_growth_enabled is False

    assert proof.answers_child_questions is False
    assert proof.consumes_child_answers is False
    assert proof.completes_prerequisites is False
    assert proof.creates_leaf_tasks is False
    assert proof.executes_leaf_tasks is False
    assert proof.consumes_leaf_results is False
    assert proof.builds_uphill_answers is False
    assert proof.consumes_uphill_answers is False

    assert proof.blocking_flags == []

    print("PASS: fixed_tree_runtime_loop_runs_real_route_and_completion_contract_steps")
    print(format_runtime_fixed_tree_loop_proof_report(proof))
    print()


if __name__ == "__main__":
    test_fixed_tree_runtime_loop_proof_contract_exists()
    test_fixed_tree_runtime_loop_proof_boundary_summary_states_proof_rules()
    test_fixed_tree_runtime_loop_runs_real_route_and_completion_contract_steps()