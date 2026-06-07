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
from objective_agent_v5_28_down_up_breath_freeze import (
    OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_VERSION,
    build_objective_agent_v5_28_down_up_breath_module_inventory,
    format_objective_agent_v5_28_down_up_breath_freeze_report,
    objective_agent_v5_28_down_up_breath_freeze_boundary_summary,
    run_objective_agent_v5_28_down_up_breath_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.5
# DOWN/UP RUNTIME BREATH FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.28 deterministic fixed-tree down/up runtime breath is frozen.
# - The runtime can complete:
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


def test_v5_28_down_up_breath_freeze_contract_exists() -> None:
    import objective_agent_v5_28_down_up_breath_freeze

    source = inspect.getsource(objective_agent_v5_28_down_up_breath_freeze)

    assert (
        OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_VERSION
        == "v5_28_5_down_up_breath_freeze"
    )
    assert "class ObjectiveAgentV528DownUpBreathFreezeModuleRecord" in source
    assert "class ObjectiveAgentV528DownUpBreathFreezeReport" in source
    assert "def build_objective_agent_v5_28_down_up_breath_module_inventory" in source
    assert "def objective_agent_v5_28_down_up_breath_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_28_down_up_breath_freeze_validation" in source
    assert "def format_objective_agent_v5_28_down_up_breath_freeze_report" in source

    print("PASS: v5_28_down_up_breath_freeze_contract_exists")
    print()


def test_v5_28_down_up_breath_module_inventory_lists_runtime_breath_components() -> None:
    inventory = build_objective_agent_v5_28_down_up_breath_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 4
    assert labels == [
        "V5.28.1",
        "V5.28.2",
        "V5.28.3",
        "V5.28.4",
    ]

    assert "objective_agent_ready_uphill_answer_runtime_handler.py" in modules
    assert "objective_agent_ready_uphill_answer_consumption_runtime_handler.py" in modules
    assert "objective_agent_v5_28_uphill_runtime_chain_proof.py" in modules
    assert "objective_agent_v5_28_full_down_up_breath_proof.py" in modules

    assert "v5_28_1_ready_uphill_answer_runtime_handler" in versions
    assert "v5_28_2_ready_uphill_answer_consumption_runtime_handler" in versions
    assert "v5_28_3_uphill_runtime_chain_proof" in versions
    assert "v5_28_4_full_down_up_breath_proof" in versions

    print("PASS: v5_28_down_up_breath_module_inventory_lists_runtime_breath_components")
    print()


def test_v5_28_down_up_breath_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_28_down_up_breath_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "fixed-tree deterministic down/up runtime breath" in text
    assert "V5.28.1 ready uphill answer runtime handler adapter" in text
    assert "V5.28.2 ready uphill answer consumption runtime handler adapter" in text
    assert "V5.28.3 fixed-tree uphill runtime chain proof passes" in text
    assert "V5.28.4 full fixed-tree down/up breath proof passes" in text
    assert "answer_child_question, consume_child_answer, complete_child_question_prerequisite, answer_uphill, and consume_uphill_answer" in text
    assert "child answer packets are built" in text
    assert "child answers are consumed" in text
    assert "child-question prerequisites become complete" in text
    assert "ready_to_answer_uphill" in text
    assert "source agent builds an uphill answer packet" in text
    assert "parent/source node consumes that uphill answer packet" in text
    assert "does not create organic child nodes" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not build parent/higher packets beyond parent consumption" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_28_down_up_breath_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_28_down_up_breath_freeze_validation_runs_full_breath_proof() -> None:
    tree, registry, loop_report, history_report, report = (
        run_objective_agent_v5_28_down_up_breath_freeze_validation(
            report_id="v5_28_5_down_up_breath_freeze_report"
        )
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_28_5_down_up_breath_freeze_report"

    assert report.module_inventory_count == 4
    assert len(report.module_records) == 4

    assert report.has_ready_uphill_answer_handler is True
    assert report.has_ready_uphill_answer_consumption_handler is True
    assert report.has_uphill_runtime_chain_proof is True
    assert report.has_full_down_up_breath_proof is True

    assert report.uphill_chain_proof_passed is True
    assert report.full_breath_proof_passed is True

    assert report.full_loop_ran is True
    assert report.full_loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
    assert report.full_attempted_step_count == 5
    assert report.full_completed_step_count == 5
    assert report.full_failed_step_count == 0
    assert report.full_pause_step_count == 0

    assert report.full_history_built is True
    assert report.full_history_record_count == 5
    assert report.full_history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
    ]

    assert report.routed_child_question_count == 3
    assert report.answer_context_count == 3
    assert report.built_child_answer_count == 3
    assert report.consumed_child_answer_count == 3
    assert report.completed_child_question_prerequisite_count == 3

    assert report.workflow_ready_to_answer_uphill is True
    assert report.workflow_complete_prerequisite_count == 3
    assert report.workflow_pending_prerequisite_count == 0

    assert report.ready_answer_built is True
    assert report.ready_answer_packet_id == "v5_28_4_character_system_uphill_answer_packet"
    assert report.ready_answer_consumed is True
    assert report.consumed_uphill_answer_count == 1

    assert report.child_nodes_with_answers == [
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

    assert report.runs_full_bounded_loop is True
    assert report.completes_downward_child_answer_side is True
    assert report.completes_upward_answer_side is True
    assert report.reaches_parent_consumption is True
    assert report.builds_runtime_history is True
    assert report.deterministic_control_only is True

    assert report.creates_organic_child_nodes is False
    assert report.creates_leaf_tasks is False
    assert report.executes_leaf_tasks is False
    assert report.consumes_leaf_results is False
    assert report.builds_parent_or_higher_packets is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False
    assert report.organic_growth_enabled is False

    assert report.blocking_flags == []

    print("PASS: v5_28_down_up_breath_freeze_validation_runs_full_breath_proof")
    print(format_objective_agent_v5_28_down_up_breath_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_28_down_up_breath_freeze_contract_exists()
    test_v5_28_down_up_breath_module_inventory_lists_runtime_breath_components()
    test_v5_28_down_up_breath_freeze_boundary_summary_states_freeze_rules()
    test_v5_28_down_up_breath_freeze_validation_runs_full_breath_proof()