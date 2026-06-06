from __future__ import annotations

import inspect

from objective_agent_v5_24_child_question_freeze import (
    OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION,
    build_objective_agent_v5_24_child_question_module_inventory,
    format_objective_agent_v5_24_child_question_freeze_report,
    objective_agent_v5_24_child_question_boundary_summary,
    run_objective_agent_v5_24_child_question_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.24.6
# CHILD QUESTION COMPLETION FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.24 child-question prerequisite completion is now end-to-end.
# - Planned child questions route, become targets, become answer contexts,
#   get answered by child agents, get consumed by the asking node, and then
#   complete workflow prerequisites.
# - The workflow becomes ready_to_answer_uphill from consumed child answers.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No leaf task creation/execution/consumption.
# - No original parent uphill answer generation.
# - No original parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No uncontrolled recursive execution.
# - No Judgment routing/control.


def test_v5_24_child_question_freeze_contract_exists() -> None:
    import objective_agent_v5_24_child_question_freeze

    source = inspect.getsource(objective_agent_v5_24_child_question_freeze)

    assert (
        OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION
        == "v5_24_6_child_question_completion_freeze"
    )
    assert "class ObjectiveAgentV524ChildQuestionModuleRecord" in source
    assert "class ObjectiveAgentV524ChildQuestionFreezeReport" in source
    assert "def build_objective_agent_v5_24_child_question_module_inventory" in source
    assert "def objective_agent_v5_24_child_question_boundary_summary" in source
    assert "def run_objective_agent_v5_24_child_question_freeze_validation" in source
    assert "def format_objective_agent_v5_24_child_question_freeze_report" in source

    print("PASS: v5_24_child_question_freeze_contract_exists")
    print()


def test_v5_24_child_question_module_inventory_lists_completion_chain() -> None:
    inventory = build_objective_agent_v5_24_child_question_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 5
    assert labels == ["V5.24.1", "V5.24.2", "V5.24.3", "V5.24.4", "V5.24.5"]

    assert "objective_agent_child_question_completion.py" in modules
    assert "objective_agent_child_question_answer_context.py" in modules
    assert "objective_agent_child_answer_packet_runtime.py" in modules
    assert "objective_agent_child_answer_consumption_runtime.py" in modules
    assert "objective_agent_child_question_prerequisite_completion.py" in modules

    assert "v5_24_1_child_question_completion_contract" in versions
    assert "v5_24_5_child_question_prerequisite_completion_rollup" in versions

    print("PASS: v5_24_child_question_module_inventory_lists_completion_chain")
    print()


def test_v5_24_child_question_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_24_child_question_boundary_summary()
    text = "\n".join(summary)

    assert "routed child-question prerequisite completion chain" in text
    assert "planned child questions route" in text
    assert "completion targets" in text
    assert "answer contexts" in text
    assert "children can build answer packets" in text
    assert "asking node can consume child answer packets" in text
    assert "child-question prerequisites complete after asking-node consumption" in text
    assert "workflow can become ready_to_answer_uphill" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not consume leaf results" in text
    assert "does not build the original parent uphill answer" in text
    assert "does not consume an original parent uphill answer" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_24_child_question_boundary_summary_states_freeze_rules")
    print()


def test_v5_24_child_question_freeze_validation_runs_full_child_question_chain() -> None:
    tree, registry, report = run_objective_agent_v5_24_child_question_freeze_validation(
        parent_node_label="Story Outline",
        asking_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_24_CHILD_QUESTION_FREEZE_VERSION
    assert report.parent_node_label == "Story Outline"
    assert report.asking_node_label == "Character System"
    assert report.workflow_id == "v5_24_6_child_question_freeze_workflow"
    assert report.workflow_status == "ready_to_answer_uphill"
    assert report.workflow_ready is True

    assert report.child_route_executed is True
    assert report.completion_contract_built is True
    assert report.answer_contexts_built is True
    assert report.child_answers_built is True
    assert report.child_answers_consumed is True
    assert report.child_prerequisites_completed is True

    assert report.routed_child_question_count == 3
    assert report.completion_target_count == 3
    assert report.answer_context_count == 3
    assert report.child_answer_packet_count == 3
    assert report.consumed_child_answer_count == 3
    assert report.completed_child_prerequisite_count == 3

    assert report.ready_to_answer_uphill_before_completion is False
    assert report.ready_to_answer_uphill_after_completion is True

    assert report.tree_structure_unchanged is True
    assert report.no_leaf_work is True
    assert report.no_original_parent_uphill_answer is True
    assert report.no_runtime_task_created is True
    assert report.no_runtime_topology_mutated is True
    assert report.no_objective_tree_structure_mutated is True
    assert report.no_recursive_execution_started is True
    assert report.no_live_provider_call is True
    assert report.no_judgment_control is True

    assert report.module_inventory_count == 5
    assert report.blocking_flags == []

    print("PASS: v5_24_child_question_freeze_validation_runs_full_child_question_chain")
    print(format_objective_agent_v5_24_child_question_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_24_child_question_freeze_contract_exists()
    test_v5_24_child_question_module_inventory_lists_completion_chain()
    test_v5_24_child_question_boundary_summary_states_freeze_rules()
    test_v5_24_child_question_freeze_validation_runs_full_child_question_chain()