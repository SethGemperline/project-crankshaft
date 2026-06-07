from __future__ import annotations

import inspect

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
)
from objective_agent_v5_27_child_answer_chain_runtime_proof import (
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION,
    format_objective_agent_v5_27_child_answer_chain_runtime_proof_report,
    objective_agent_v5_27_child_answer_chain_runtime_proof_boundary_summary,
    run_objective_agent_v5_27_child_answer_chain_runtime_proof,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.6
# CHILD-ANSWER RUNTIME CHAIN PROOF TESTS
# ============================================================
#
# What this test proves:
# - V5.27 can run the child-answer chain through the bounded runtime loop.
# - The loop runs:
#     answer_child_question
#     consume_child_answer
#     complete_child_question_prerequisite
# - The workflow becomes ready_to_answer_uphill.
#
# Boundary:
# - No uphill answer build.
# - No uphill answer consumption.
# - No leaf work.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_v5_27_child_answer_chain_runtime_proof_contract_exists() -> None:
    import objective_agent_v5_27_child_answer_chain_runtime_proof

    source = inspect.getsource(objective_agent_v5_27_child_answer_chain_runtime_proof)

    assert (
        OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION
        == "v5_27_6_child_answer_chain_runtime_proof"
    )
    assert "class ObjectiveAgentV527ChildAnswerChainRuntimeProofReport" in source
    assert "def run_objective_agent_v5_27_child_answer_chain_runtime_proof" in source
    assert "def format_objective_agent_v5_27_child_answer_chain_runtime_proof_report" in source
    assert "def objective_agent_v5_27_child_answer_chain_runtime_proof_boundary_summary" in source

    print("PASS: v5_27_child_answer_chain_runtime_proof_contract_exists")
    print()


def test_v5_27_child_answer_chain_runtime_proof_boundary_summary_states_chain_rules() -> None:
    summary = objective_agent_v5_27_child_answer_chain_runtime_proof_boundary_summary()
    text = "\n".join(summary)

    assert "child-answer chain" in text
    assert "bounded runtime loop" in text
    assert "fixed demo ObjectiveTree" in text
    assert "V5.27.1 handler registry" in text
    assert "V5.27.3 child answer packet runtime handler adapter" in text
    assert "V5.27.4 child answer consumption runtime handler adapter" in text
    assert "V5.27.5 child-question prerequisite completion runtime handler adapter" in text
    assert "answer_child_question, consume_child_answer, and complete_child_question_prerequisite" in text
    assert "workflow becomes ready_to_answer_uphill" in text
    assert "V5.26.4 runtime history" in text
    assert "does not build uphill answers" in text
    assert "does not consume uphill answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_27_child_answer_chain_runtime_proof_boundary_summary_states_chain_rules")
    print()


def test_v5_27_child_answer_chain_runtime_runs_three_step_fixed_tree_chain() -> None:
    tree, registry, loop_report, history_report, proof = (
        run_objective_agent_v5_27_child_answer_chain_runtime_proof(
            report_id="v5_27_6_child_answer_chain_runtime_proof_report",
            parent_node_label="Story Outline",
            asking_node_label="Character System",
        )
    )

    assert proof.passed is True
    assert proof.version == OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION
    assert proof.status == OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED
    assert proof.report_id == "v5_27_6_child_answer_chain_runtime_proof_report"

    assert proof.parent_node_label == "Story Outline"
    assert proof.asking_node_label == "Character System"

    assert proof.loop_ran is True
    assert proof.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert proof.attempted_step_count == 3
    assert proof.completed_step_count == 3
    assert proof.failed_step_count == 0
    assert proof.pause_step_count == 0

    assert proof.history_built is True
    assert proof.history_record_count == 3
    assert proof.history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    ]

    assert proof.routed_child_question_count == 3
    assert proof.answer_context_count == 3
    assert proof.built_child_answer_count == 3
    assert proof.consumed_child_answer_count == 3
    assert proof.completed_child_question_prerequisite_count == 3

    assert proof.workflow_id == "v5_27_6_character_system_workflow"
    assert proof.workflow_ready_to_answer_uphill is True
    assert proof.workflow_complete_prerequisite_count == 3
    assert proof.workflow_pending_prerequisite_count == 0

    assert proof.child_nodes_with_answers == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert loop_report.ran is True
    assert loop_report.attempted_step_count == 3
    assert loop_report.completed_step_count == 3
    assert loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED

    assert history_report.built is True
    assert history_report.total_history_records == 3

    assert proof.runs_bounded_loop is True
    assert proof.uses_handler_registry is True
    assert proof.uses_child_answer_packet_handler is True
    assert proof.uses_child_answer_consumption_handler is True
    assert proof.uses_child_question_prerequisite_completion_handler is True
    assert proof.builds_runtime_history is True
    assert proof.deterministic_control_only is True

    assert proof.builds_uphill_answers is False
    assert proof.consumes_uphill_answers is False
    assert proof.creates_leaf_tasks is False
    assert proof.executes_leaf_tasks is False
    assert proof.consumes_leaf_results is False
    assert proof.creates_runtime_tasks is False
    assert proof.mutates_runtime_topology is False
    assert proof.mutates_objective_tree_structure is False
    assert proof.recursive_execution_started is False
    assert proof.calls_live_provider is False
    assert proof.judgment_control_enabled is False
    assert proof.organic_growth_enabled is False

    assert proof.tree_structure_unchanged is True
    assert proof.registry_state_count_after >= proof.registry_state_count_before
    assert proof.blocking_flags == []

    print("PASS: v5_27_child_answer_chain_runtime_runs_three_step_fixed_tree_chain")
    print(format_objective_agent_v5_27_child_answer_chain_runtime_proof_report(proof))
    print()


if __name__ == "__main__":
    test_v5_27_child_answer_chain_runtime_proof_contract_exists()
    test_v5_27_child_answer_chain_runtime_proof_boundary_summary_states_chain_rules()
    test_v5_27_child_answer_chain_runtime_runs_three_step_fixed_tree_chain()