from __future__ import annotations

import inspect

from objective_agent_v5_23_freeze import (
    OBJECTIVE_AGENT_V5_23_FREEZE_VERSION,
    build_objective_agent_v5_23_module_inventory,
    format_objective_agent_v5_23_freeze_report,
    objective_agent_v5_23_boundary_summary,
    run_objective_agent_v5_23_freeze_validation,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.12
# BIDIRECTIONAL GROWTH WORKFLOW FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.23 has a complete bounded planned prerequisite execution workflow.
# - Child-question and leaf prerequisites can be executed one layer.
# - Completed prerequisites can produce an uphill answer.
# - The parent can consume the ready uphill answer.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No uncontrolled recursive execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No Judgment routing/control.


def test_v5_23_freeze_contract_exists() -> None:
    import objective_agent_v5_23_freeze

    source = inspect.getsource(objective_agent_v5_23_freeze)

    assert (
        OBJECTIVE_AGENT_V5_23_FREEZE_VERSION
        == "v5_23_12_bidirectional_growth_workflow_freeze"
    )
    assert "class ObjectiveAgentV523ModuleRecord" in source
    assert "class ObjectiveAgentV523FreezeReport" in source
    assert "def build_objective_agent_v5_23_module_inventory" in source
    assert "def objective_agent_v5_23_boundary_summary" in source
    assert "def run_objective_agent_v5_23_freeze_validation" in source
    assert "def format_objective_agent_v5_23_freeze_report" in source

    print("PASS: v5_23_freeze_contract_exists")
    print()


def test_v5_23_module_inventory_lists_bidirectional_growth_components() -> None:
    inventory = build_objective_agent_v5_23_module_inventory()

    labels = [record.slice_label for record in inventory]
    modules = [record.module_name for record in inventory]
    versions = [record.version for record in inventory]

    assert len(inventory) == 11
    assert labels[0] == "V5.23.1"
    assert labels[-1] == "V5.23.11"

    assert "objective_agent_prerequisite_runtime.py" in modules
    assert "objective_agent_plan_inspector.py" in modules
    assert "objective_agent_child_question_route_preview.py" in modules
    assert "objective_agent_child_question_route_execution.py" in modules
    assert "objective_agent_leaf_need_preview.py" in modules
    assert "objective_agent_leaf_need_realization.py" in modules
    assert "objective_agent_leaf_execution_runtime.py" in modules
    assert "objective_agent_leaf_result_consumption.py" in modules
    assert "objective_agent_prerequisite_readiness.py" in modules
    assert "objective_agent_ready_uphill_answer.py" in modules
    assert "objective_agent_ready_uphill_answer_consumption.py" in modules

    assert "v5_23_1_bidirectional_growth_workflow_contract" in versions
    assert "v5_23_11_parent_consumes_ready_uphill_answer" in versions

    print("PASS: v5_23_module_inventory_lists_bidirectional_growth_components")
    print()


def test_v5_23_boundary_summary_states_freeze_rules() -> None:
    summary = objective_agent_v5_23_boundary_summary()
    text = "\n".join(summary)

    assert "bounded bidirectional growth workflow" in text
    assert "V5.22 non-executing prerequisite plans" in text
    assert "inspect plans" in text
    assert "route planned child questions" in text
    assert "preview, realize, execute, and consume direct leaf work" in text
    assert "workflow readiness" in text
    assert "build an uphill answer" in text
    assert "parent consume the ready uphill answer" in text
    assert "does not perform uncontrolled recursive execution" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_23_boundary_summary_states_freeze_rules")
    print()


def test_v5_23_freeze_validation_runs_full_bounded_bidirectional_workflow() -> None:
    tree, registry, leaf_registry, report = run_objective_agent_v5_23_freeze_validation(
        parent_node_label="Story Outline",
        target_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_23_FREEZE_VERSION
    assert report.parent_node_label == "Story Outline"
    assert report.target_node_label == "Character System"
    assert report.workflow_id == "v5_23_12_freeze_workflow"
    assert report.workflow_ready is True
    assert report.workflow_status == "ready_to_answer_uphill"

    assert report.plan_inspection_built is True
    assert report.child_route_preview_built is True
    assert report.child_routes_executed is True
    assert report.leaf_preview_built is True
    assert report.leaf_realized is True
    assert report.leaf_executed is True
    assert report.leaf_consumed is True
    assert report.readiness_rolled_up is True
    assert report.readiness_status == "workflow_prerequisites_ready"
    assert report.ready_answer_built is True
    assert report.parent_consumed_answer is True

    assert report.routed_child_question_count == 3
    assert report.realized_leaf_count == 1
    assert report.executed_leaf_count == 1
    assert report.consumed_leaf_count == 1
    assert report.consumed_parent_answer_count == 1

    assert report.tree_structure_unchanged is True
    assert report.no_runtime_task_created is True
    assert report.no_runtime_topology_mutated is True
    assert report.no_objective_tree_structure_mutated is True
    assert report.no_recursive_execution_started is True
    assert report.no_live_provider_call is True
    assert report.no_judgment_control is True
    assert report.module_inventory_count == 11
    assert report.blocking_flags == []

    print("PASS: v5_23_freeze_validation_runs_full_bounded_bidirectional_workflow")
    print(format_objective_agent_v5_23_freeze_report(report))
    print()


if __name__ == "__main__":
    test_v5_23_freeze_contract_exists()
    test_v5_23_module_inventory_lists_bidirectional_growth_components()
    test_v5_23_boundary_summary_states_freeze_rules()
    test_v5_23_freeze_validation_runs_full_bounded_bidirectional_workflow()