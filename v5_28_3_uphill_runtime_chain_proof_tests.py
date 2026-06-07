from __future__ import annotations

import inspect

from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_v5_28_uphill_runtime_chain_proof import (
    OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION,
    format_objective_agent_v5_28_uphill_runtime_chain_proof_report,
    objective_agent_v5_28_uphill_runtime_chain_proof_boundary_summary,
    run_objective_agent_v5_28_uphill_runtime_chain_proof,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.3
# UPHILL RUNTIME CHAIN PROOF TESTS
# ============================================================
#
# What this test proves:
# - V5.28 can run the uphill chain through the bounded runtime loop.
# - The loop runs:
#     answer_uphill
#     consume_uphill_answer
# - The source agent builds an uphill answer packet.
# - The parent/source node consumes that uphill answer packet.
#
# Boundary:
# - No child question routing.
# - No descendant child answering.
# - No leaf work.
# - No parent/higher packet build.
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_v5_28_uphill_runtime_chain_proof_contract_exists() -> None:
    import objective_agent_v5_28_uphill_runtime_chain_proof

    source = inspect.getsource(objective_agent_v5_28_uphill_runtime_chain_proof)

    assert (
        OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION
        == "v5_28_3_uphill_runtime_chain_proof"
    )
    assert "class ObjectiveAgentV528UphillRuntimeChainProofReport" in source
    assert "def run_objective_agent_v5_28_uphill_runtime_chain_proof" in source
    assert "def format_objective_agent_v5_28_uphill_runtime_chain_proof_report" in source
    assert "def objective_agent_v5_28_uphill_runtime_chain_proof_boundary_summary" in source

    print("PASS: v5_28_uphill_runtime_chain_proof_contract_exists")
    print()


def test_v5_28_uphill_runtime_chain_proof_boundary_summary_states_chain_rules() -> None:
    summary = objective_agent_v5_28_uphill_runtime_chain_proof_boundary_summary()
    text = "\n".join(summary)

    assert "uphill runtime chain" in text
    assert "bounded runtime loop" in text
    assert "already-ready fixed-tree workflow" in text
    assert "V5.27.1 handler registry" in text
    assert "V5.28.1 ready uphill answer runtime handler adapter" in text
    assert "V5.28.2 ready uphill answer consumption runtime handler adapter" in text
    assert "answer_uphill and consume_uphill_answer" in text
    assert "source agent builds an uphill answer packet" in text
    assert "parent/source node consumes that uphill answer packet" in text
    assert "V5.26.4 runtime history" in text
    assert "does not route child questions" in text
    assert "does not answer descendant child questions" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build parent/higher packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_28_uphill_runtime_chain_proof_boundary_summary_states_chain_rules")
    print()


def test_v5_28_uphill_runtime_chain_runs_two_step_fixed_tree_chain() -> None:
    tree, registry, loop_report, history_report, proof = (
        run_objective_agent_v5_28_uphill_runtime_chain_proof(
            report_id="v5_28_3_uphill_runtime_chain_proof_report",
        )
    )

    assert proof.passed is True
    assert proof.version == OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION
    assert proof.status == OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED
    assert proof.report_id == "v5_28_3_uphill_runtime_chain_proof_report"

    assert proof.parent_node_label == "Story Outline"
    assert proof.source_node_label == "Character System"

    assert proof.loop_ran is True
    assert proof.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
    assert proof.attempted_step_count == 2
    assert proof.completed_step_count == 2
    assert proof.failed_step_count == 0
    assert proof.pause_step_count == 0

    assert proof.history_built is True
    assert proof.history_record_count == 2
    assert proof.history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    ]

    assert proof.workflow_ready_to_answer_uphill is True

    assert proof.ready_answer_built is True
    assert proof.ready_answer_id == "v5_28_3_ready_uphill_answer_result"
    assert proof.ready_answer_packet_id == (
        "v5_28_3_character_system_uphill_answer_packet"
    )
    assert proof.ready_answer_source_node_label == "Character System"
    assert proof.ready_answer_parent_node_label == "Story Outline"

    assert proof.ready_answer_consumed is True
    assert proof.ready_answer_consumption_id == (
        "v5_28_3_ready_uphill_answer_consumption_result"
    )
    assert proof.consumed_answer_count == 1
    assert proof.consumed_parent_node_label == "Story Outline"
    assert proof.consumed_child_node_label == "Character System"

    assert loop_report.ran is True
    assert loop_report.attempted_step_count == 2
    assert loop_report.completed_step_count == 2
    assert loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN

    assert history_report.built is True
    assert history_report.total_history_records == 2

    assert proof.runs_bounded_loop is True
    assert proof.uses_handler_registry is True
    assert proof.uses_ready_uphill_answer_handler is True
    assert proof.uses_ready_uphill_answer_consumption_handler is True
    assert proof.builds_runtime_history is True
    assert proof.deterministic_control_only is True

    assert proof.routes_child_questions is False
    assert proof.answers_descendant_child_questions is False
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

    print("PASS: v5_28_uphill_runtime_chain_runs_two_step_fixed_tree_chain")
    print(format_objective_agent_v5_28_uphill_runtime_chain_proof_report(proof))
    print()


if __name__ == "__main__":
    test_v5_28_uphill_runtime_chain_proof_contract_exists()
    test_v5_28_uphill_runtime_chain_proof_boundary_summary_states_chain_rules()
    test_v5_28_uphill_runtime_chain_runs_two_step_fixed_tree_chain()