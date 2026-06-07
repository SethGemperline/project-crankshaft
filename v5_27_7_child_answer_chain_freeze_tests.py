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
from objective_agent_v5_27_child_answer_chain_freeze import (
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_VERSION,
    build_objective_agent_v5_27_child_answer_chain_module_inventory,
    format_objective_agent_v5_27_child_answer_chain_freeze_report,
    objective_agent_v5_27_child_answer_chain_freeze_boundary_summary,
    run_objective_agent_v5_27_child_answer_chain_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.7
# CHILD-ANSWER RUNTIME CHAIN FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.27 deterministic child-answer runtime chain is frozen.
# - Handler registry, adapters, and fixed-tree chain proof are inventoried.
# - The bounded loop builds child answers, consumes them, completes
#   child-question prerequisites, and reaches ready_to_answer_uphill.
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


def test_v5_27_child_answer_chain_freeze_contract_exists() -> None:
    import objective_agent_v5_27_child_answer_chain_freeze

    source = inspect.getsource(objective_agent_v5_27_child_answer_chain_freeze)

    assert (
        OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_VERSION
        == "v5_27_7_child_answer_chain_freeze"
    )
    assert "class ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord" in source
    assert "class ObjectiveAgentV527ChildAnswerChainFreezeReport" in source
    assert "def build_objective_agent_v5_27_child_answer_chain_module_inventory" in source
    assert "def objective_agent_v5_27_child_answer_chain_freeze_boundary_summary" in source
    assert "def run_objective_agent_v5_27_child_answer_chain_freeze_validation" in source
    assert "def format_objective_agent_v5_27_child_answer_chain_freeze_report" in source

    print("PASS: v5_27_child_answer_chain_freeze_contract_exists")
    print()


def test_v5_27_child_answer_chain_module_inventory_lists_runtime_chain() -> None:
    inventory = build_objective_agent_v5_27_child_answer_chain_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 6
    assert labels == [
        "V5.27.1",
        "V5.27.2",
        "V5.27.3",
        "V5.27.4",
        "V5.27.5",
        "V5.27.6",
    ]

    assert "objective_agent_runtime_handler_registry.py" in modules
    assert "objective_agent_child_answer_context_runtime.py" in modules
    assert "objective_agent_child_answer_packet_runtime_handler.py" in modules
    assert "objective_agent_child_answer_consumption_runtime_handler.py" in modules
    assert "objective_agent_child_question_prerequisite_completion_runtime_handler.py" in modules
    assert "objective_agent_v5_27_child_answer_chain_runtime_proof.py" in modules

    assert "v5_27_1_runtime_handler_registry" in versions
    assert "v5_27_2_child_answer_context_runtime_handler" in versions
    assert "v5_27_3_child_answer_packet_runtime_handler" in versions
    assert "v5_27_4_child_answer_consumption_runtime_handler" in versions
    assert "v5_27_5_child_question_prerequisite_completion_runtime_handler" in versions
    assert "v5_27_6_child_answer_chain_runtime_proof" in versions

    print("PASS: v5_27_child_answer_chain_module_inventory_lists_runtime_chain")
    print()


def test_v5_27_child_answer_chain_freeze_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_27_child_answer_chain_freeze_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic child-answer runtime chain" in text
    assert "V5.27.1 handler registry" in text
    assert "V5.27.2 child answer context runtime layer" in text
    assert "V5.27.3 child answer packet runtime handler adapter" in text
    assert "V5.27.4 child answer consumption runtime handler adapter" in text
    assert "V5.27.5 child-question prerequisite completion runtime handler adapter" in text
    assert "V5.27.6 fixed-tree child-answer runtime proof passes" in text
    assert "answer_child_question, consume_child_answer, and complete_child_question_prerequisite" in text
    assert "child answer packets are built" in text
    assert "child answers are consumed" in text
    assert "child-question prerequisites become complete" in text
    assert "ready_to_answer_uphill" in text
    assert "does not build uphill answers" in text
    assert "does not consume uphill answers" in text
    assert "does not create, execute, or consume leaf work" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not call a live provider" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text

    print("PASS: v5_27_child_answer_chain_freeze_boundary_summary_states_freeze_rules")
    print()


def test_v5_27_child_answer_chain_freeze_validation_runs_child_answer_chain_proof() -> None:
    tree, registry, loop_report, history_report, report = (
        run_objective_agent_v5_27_child_answer_chain_freeze_validation(
            report_id="v5_27_7_child_answer_chain_freeze_report"
        )
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_VERSION
    assert report.status == OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_PASSED
    assert report.report_id == "v5_27_7_child_answer_chain_freeze_report"

    assert report.module_inventory_count == 6
    assert len(report.module_records) == 6

    assert report.has_handler_registry is True
    assert report.has_child_answer_context_runtime is True
    assert report.has_child_answer_packet_handler is True
    assert report.has_child_answer_consumption_handler is True
    assert report.has_child_question_prerequisite_completion_handler is True
    assert report.has_child_answer_chain_runtime_proof is True

    assert report.child_answer_chain_proof_passed is True

    assert report.loop_ran is True
    assert report.loop_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
    assert report.attempted_step_count == 3
    assert report.completed_step_count == 3
    assert report.failed_step_count == 0
    assert report.pause_step_count == 0

    assert report.history_built is True
    assert report.history_record_count == 3
    assert report.history_step_types == [
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    ]

    assert report.routed_child_question_count == 3
    assert report.answer_context_count == 3
    assert report.built_child_answer_count == 3
    assert report.consumed_child_answer_count == 3
    assert report.completed_child_question_prerequisite_count == 3

    assert report.workflow_ready_to_answer_uphill is True
    assert report.workflow_complete_prerequisite_count == 3
    assert report.workflow_pending_prerequisite_count == 0

    assert report.child_nodes_with_answers == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert loop_report.ran is True
    assert loop_report.attempted_step_count == 3
    assert loop_report.completed_step_count == 3

    assert history_report.built is True
    assert history_report.total_history_records == 3

    assert report.runs_bounded_loop is True
    assert report.uses_handler_registry is True
    assert report.builds_child_answer_packets is True
    assert report.consumes_child_answers is True
    assert report.completes_child_question_prerequisites is True
    assert report.reaches_ready_to_answer_uphill is True
    assert report.deterministic_control_only is True

    assert report.builds_uphill_answers is False
    assert report.consumes_uphill_answers is False
    assert report.creates_leaf_tasks is False
    assert report.executes_leaf_tasks is False
    assert report.consumes_leaf_results is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.calls_live_provider is False
    assert report.judgment_control_enabled is False
    assert report.organic_growth_enabled is False

    assert report.blocking_flags == []

    print("PASS: v5_27_child_answer_chain_freeze_validation_runs_child_answer_chain_proof")
    print(format_objective_agent_v5_27_child_answer_chain_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_27_child_answer_chain_freeze_contract_exists()
    test_v5_27_child_answer_chain_module_inventory_lists_runtime_chain()
    test_v5_27_child_answer_chain_freeze_boundary_summary_states_freeze_rules()
    test_v5_27_child_answer_chain_freeze_validation_runs_child_answer_chain_proof()