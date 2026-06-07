from __future__ import annotations

import inspect

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_v5_28_full_down_up_breath_proof import (
    OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_VERSION,
    format_objective_agent_v5_28_full_down_up_breath_proof_report,
    objective_agent_v5_28_full_down_up_breath_proof_boundary_summary,
    run_objective_agent_v5_28_full_down_up_breath_proof,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.4
# FULL DOWN/UP RUNTIME BREATH PROOF TESTS
# ============================================================
#
# What this test proves:
# - Runtime can complete one full fixed-tree deterministic breath.
# - The loop runs:
#     answer_child_question
#     consume_child_answer
#     complete_child_question_prerequisite
#     answer_uphill
#     consume_uphill_answer
#
# Boundary:
# - No organic child-node creation.
# - No leaf work.
# - No parent/higher packet build beyond parent consumption.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_v5_28_full_down_up_breath_proof_contract_exists() -> None:
    import objective_agent_v5_28_full_down_up_breath_proof

    source = inspect.getsource(objective_agent_v5_28_full_down_up_breath_proof)

    assert (
        OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_VERSION
        == "v5_28_4_full_down_up_breath_proof"
    )
    assert "class ObjectiveAgentV528FullDownUpBreathProofReport" in source
    assert "def run_objective_agent_v5_28_full_down_up_breath_proof" in source
    assert "def format_objective_agent_v5_28_full_down_up_breath_proof_report" in source
    assert "def objective_agent_v5_28_full_down_up_breath_proof_boundary_summary" in source

    print("PASS: v5_28_full_down_up_breath_proof_contract_exists")
    print()


def test_v5_28_full_down_up_breath_proof_boundary_summary_states_breath_rules() -> None:
    summary = objective_agent_v5_28_full_down_up_breath_proof_boundary_summary()
    text = "\n".join(summary)

    assert "full fixed-tree down/up runtime breath" in text
    assert "child-answer side and uphill-answer side in one bounded loop" in text
    assert "Story Outline asking Character System" in text
    assert "answer_child_question, consume_child_answer, complete_child_question_prerequisite, answer_uphill, and consume_uphill_answer" in text
    assert "child answer packets are built" in text
    assert "child answers are consumed" in text
    assert "child-question prerequisites become complete" in text
    assert "ready_to_answer_uphill" in text
    assert "source agent builds an uphill answer packet" in text
    assert "parent/source node consumes that uphill answer packet" in text
    assert "runtime history for the full breath" in text
    assert "does not create organic child nodes" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build parent/higher packets beyond parent consumption" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_28_full_down_up_breath_proof_boundary_summary_states_breath_rules")
    print()


def test_v5_28_full_down_up_breath_runs_five_step_fixed_tree_loop() -> None:
    tree, registry, loop_report, history_report, proof = (
        run_objective_agent_v5_28_full_down_up_breath_proof(
            report_id="v5_28_4_full_down_up_breath_proof_report",
            parent_node_label="Story Outline",
            source_node_label="Character System",
        )
    )

    assert proof.passed is True
    assert proof.version == OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_VERSION
    assert proof.status == OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_STATUS_PASSED
    assert proof.report_id == "v5_28_4_full_down_up_breath_proof_report"

    assert proof.parent_node_label == "Story Outline"
    assert proof.source_node_label == "Character System"

    assert proof.loop_ran is True
    assert proof.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
    assert proof.attempted_step_count == 5
    assert proof.completed_step_count == 5
    assert proof.failed_step_count == 0
    assert proof.pause_step_count == 0

    assert proof.history_built is True
    assert proof.history_record_count == 5
    assert proof.history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    ]

    assert proof.routed_child_question_count == 3
    assert proof.answer_context_count == 3
    assert proof.built_child_answer_count == 3
    assert proof.consumed_child_answer_count == 3
    assert proof.completed_child_question_prerequisite_count == 3

    assert proof.workflow_id == "v5_28_4_character_system_workflow"
    assert proof.workflow_ready_to_answer_uphill is True
    assert proof.workflow_complete_prerequisite_count == 3
    assert proof.workflow_pending_prerequisite_count == 0

    assert proof.ready_answer_built is True
    assert proof.ready_answer_packet_id == "v5_28_4_character_system_uphill_answer_packet"
    assert proof.ready_answer_consumed is True
    assert proof.ready_answer_consumption_id == "v5_28_4_ready_uphill_answer_consumption_result"
    assert proof.consumed_uphill_answer_count == 1

    assert proof.child_nodes_with_answers == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert loop_report.ran is True
    assert loop_report.attempted_step_count == 5
    assert loop_report.completed_step_count == 5
    assert loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN

    assert history_report.built is True
    assert history_report.total_history_records == 5

    assert proof.runs_bounded_loop is True
    assert proof.uses_handler_registry is True
    assert proof.completes_downward_child_answer_side is True
    assert proof.completes_upward_answer_side is True
    assert proof.builds_runtime_history is True
    assert proof.deterministic_control_only is True

    assert proof.creates_organic_child_nodes is False
    assert proof.creates_leaf_tasks is False
    assert proof.executes_leaf_tasks is False
    assert proof.consumes_leaf_results is False
    assert proof.builds_parent_or_higher_packets is False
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

    print("PASS: v5_28_full_down_up_breath_runs_five_step_fixed_tree_loop")
    print(format_objective_agent_v5_28_full_down_up_breath_proof_report(proof))
    print()


if __name__ == "__main__":
    test_v5_28_full_down_up_breath_proof_contract_exists()
    test_v5_28_full_down_up_breath_proof_boundary_summary_states_breath_rules()
    test_v5_28_full_down_up_breath_runs_five_step_fixed_tree_loop()