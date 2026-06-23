from __future__ import annotations

from crankshaft_runtime_bridge import run_crankshaft_one_step
from crankshaft_workflow_bootstrap import (
    CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY,
    CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION,
    bootstrap_crankshaft_workflow,
    validate_crankshaft_workflow_bootstrap_result,
)
from objective_agent_registry import make_objective_agent_registry
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


def test_v5_42_1_workflow_bootstrap_passes():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )
    blockers = validate_crankshaft_workflow_bootstrap_result(result)

    assert result.version == CRANKSHAFT_WORKFLOW_BOOTSTRAP_VERSION
    assert result.bootstrapped is True, result.blocking_flags
    assert result.status == CRANKSHAFT_WORKFLOW_BOOTSTRAP_STATUS_READY
    assert blockers == []


def test_v5_42_1_bootstrap_initializes_root_and_child_agents():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    assert result.initialized_root_agent is True
    assert result.initialized_child_agent is True
    assert result.root_node_id
    assert result.child_node_id
    assert result.root_node_id != result.child_node_id
    assert len(result.bootstrapped_node_ids) == 2

    assert result.root_node_id in result.updated_registry.states_by_node_id
    assert result.child_node_id in result.updated_registry.states_by_node_id


def test_v5_42_1_bootstrap_seeds_scanner_visible_workflow_state():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    assert result.workflow is not None
    assert result.child_question_plan is not None
    assert result.child_question_plan.planned_question_count == 1
    assert result.scanner_finds_eligible_step is True
    assert result.first_eligible_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert result.first_eligible_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT


def test_v5_42_1_bootstrap_then_bridge_step_is_not_pause_report():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    bootstrap_result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    step_result = run_crankshaft_one_step(
        tree=tree,
        registry=bootstrap_result.updated_registry,
        workflow=bootstrap_result.workflow,
        child_question_plan=bootstrap_result.child_question_plan,
    )

    assert step_result.ran is True, step_result.blocking_flags
    assert step_result.selected_step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step_result.selected_step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step_result.last_result_ref == "child_question_route_execution_result"


def test_v5_42_1_bootstrap_preserves_boundaries():
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    result = bootstrap_crankshaft_workflow(
        tree=tree,
        registry=registry,
    )

    assert result.bootstrap_only is True
    assert result.completes_objectives is False
    assert result.completes_backbone_stage is False
    assert result.calls_live_provider is False
    assert result.mutates_objective_tree_structure is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False

if __name__ == "__main__":
    test_v5_42_1_workflow_bootstrap_passes()
    print("PASS: test_v5_42_1_workflow_bootstrap_passes")

    test_v5_42_1_bootstrap_initializes_root_and_child_agents()
    print("PASS: test_v5_42_1_bootstrap_initializes_root_and_child_agents")

    test_v5_42_1_bootstrap_seeds_scanner_visible_workflow_state()
    print("PASS: test_v5_42_1_bootstrap_seeds_scanner_visible_workflow_state")

    test_v5_42_1_bootstrap_then_bridge_step_is_not_pause_report()
    print("PASS: test_v5_42_1_bootstrap_then_bridge_step_is_not_pause_report")

    test_v5_42_1_bootstrap_preserves_boundaries()
    print("PASS: test_v5_42_1_bootstrap_preserves_boundaries")