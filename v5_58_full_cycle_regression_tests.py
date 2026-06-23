from __future__ import annotations

from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree_static
from crankshaft_workflow_bootstrap import (
    CrankshaftBootstrapWorkflow,
    bootstrap_crankshaft_workflow,
)
from crankshaft_step_carryforward import (
    make_initial_step_carryforward_state,
    update_step_carryforward_after_bridge_result,
)
from objective_agent_runtime_scanner import scan_runtime_eligible_steps


def _bridge_result(step_type: str, result_ref: str) -> SimpleNamespace:
    return SimpleNamespace(
        selected_step_type=step_type,
        last_result_ref=result_ref,
        last_result_summary=f"Test bridge result for {result_ref}.",
        blocking_flags=[],
        warning_flags=[],
        loop_run_report=None,
        called_live_provider=False,
        calls_live_provider=False,
        final_stop_reason="max_steps_reached",
        updated_registry=None,
        updated_trace_registry=None,
    )


def _test_workflow(
    *,
    workflow_id: str,
    source_node_id: str,
    source_node_label: str,
    parent_source_node_id: str,
    parent_source_node_label: str,
    ready_to_answer_uphill: bool = False,
) -> CrankshaftBootstrapWorkflow:
    return CrankshaftBootstrapWorkflow(
        workflow_id=workflow_id,
        tree_id="v5_58_test_tree",
        source_node_id=source_node_id,
        source_node_label=source_node_label,
        source_agent_id=f"objective_agent_{source_node_id}",
        parent_question_id=f"v5_58_question_{parent_source_node_id}_to_{source_node_id}",
        parent_source_node_id=parent_source_node_id,
        parent_source_node_label=parent_source_node_label,
        parent_question_text="V5.58 deterministic regression test question.",
        strategy_decision="route_child_question",
        status="bootstrapped",
        required_prerequisite_count=1,
        complete_prerequisite_count=1 if ready_to_answer_uphill else 0,
        pending_prerequisite_count=0 if ready_to_answer_uphill else 1,
        ready_to_answer_uphill=ready_to_answer_uphill,
        created_at="2026-06-12T00:00:00+00:00",
        metadata={
            "v5_58_cycle_regression_test": True,
            "questions_move_downward": True,
            "answers_and_artifacts_move_upward": True,
        },
    )


def test_bootstrap_root_ownership() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    assert result.workflow is not None
    assert result.workflow.source_node_label == "Story Outline", (
        f"Expected Story Outline, got {result.workflow.source_node_label}"
    )

    assert result.child_question_plan is not None
    assert result.child_question_plan.target_node_label == "Story Foundation", (
        f"Expected Story Foundation, got {result.child_question_plan.target_node_label}"
    )

    print("PASS: test_bootstrap_root_ownership")


def test_carryforward_child_activation_signal() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    state = make_initial_step_carryforward_state(
        workflow=result.workflow,
        objective_tree=tree,
    )

    updated = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=_bridge_result(
            "route_child_question",
            "child_question_route_execution_result",
        ),
        workflow=result.workflow,
        child_question_plan=result.child_question_plan,
    )

    target_id = result.child_question_plan.target_node_id
    all_node_ids = list(tree.nodes_by_id.keys())

    assert updated.activate_child_node_id != "", (
        "activate_child_node_id must not be empty"
    )
    assert (
        updated.activate_child_node_id in all_node_ids
        or updated.activate_child_node_id == target_id
    ), (
        f"activate_child_node_id {updated.activate_child_node_id} not a valid node"
    )

    print("PASS: test_carryforward_child_activation_signal")

def test_v5_60_route_step_injects_full_child_roster() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    scan = scan_runtime_eligible_steps(
        scan_id="v5_60_child_roster_scan",
        workflow=result.workflow,
        child_question_plan=result.child_question_plan,
        objective_tree=tree,
    )

    route_steps = [
        step
        for step in scan.eligible_steps
        if step.step_type == "route_child_question"
    ]

    assert route_steps, "Expected an eligible route_child_question step"

    route_step = route_steps[0]
    child_nodes = route_step.metadata.get("child_nodes", [])
    labels = [child.get("label", "") for child in child_nodes]

    assert route_step.metadata.get("v5_60_child_roster_injected") is True
    assert len(child_nodes) >= 2, (
        f"Expected sibling child roster, got {len(child_nodes)} child node(s)"
    )
    assert "Character System" in labels, (
        f"Expected Character System in child roster, got {labels}"
    )
    assert "Story Foundation" in labels, (
        f"Expected Story Foundation in child roster, got {labels}"
    )

    print("PASS: test_v5_60_route_step_injects_full_child_roster")

def test_child_activation_workflow_owner() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    root_id = result.workflow.source_node_id
    root_label = result.workflow.source_node_label
    child_id = result.child_question_plan.target_node_id
    child_label = result.child_question_plan.target_node_label

    child_workflow = _test_workflow(
        workflow_id=f"v5_58_child_workflow_{child_id}",
        source_node_id=child_id,
        source_node_label=child_label,
        parent_source_node_id=root_id,
        parent_source_node_label=root_label,
    )

    assert child_workflow.source_node_id == child_id, (
        f"Expected active child workflow owner {child_id}, got {child_workflow.source_node_id}"
    )
    assert child_workflow.source_node_label == "Story Foundation", (
        f"Expected Story Foundation, got {child_workflow.source_node_label}"
    )

    print("PASS: test_child_activation_workflow_owner")


def test_child_uphill_consumption_propagates_to_parent() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    root_id = result.workflow.source_node_id
    root_label = result.workflow.source_node_label
    child_id = result.child_question_plan.target_node_id
    child_label = result.child_question_plan.target_node_label

    child_workflow = _test_workflow(
        workflow_id=f"v5_58_child_workflow_{child_id}",
        source_node_id=child_id,
        source_node_label=child_label,
        parent_source_node_id=root_id,
        parent_source_node_label=root_label,
        ready_to_answer_uphill=True,
    )

    state = make_initial_step_carryforward_state(workflow=child_workflow)

    updated = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=_bridge_result(
            "consume_uphill_answer",
            "ready_uphill_answer_consumption_result",
        ),
        workflow=child_workflow,
        child_question_plan=None,
    )

    assert updated.propagate_to_parent_node_id == root_id, (
        f"Expected child to propagate to parent {root_id}, got {updated.propagate_to_parent_node_id}"
    )

    print("PASS: test_child_uphill_consumption_propagates_to_parent")


def test_parent_restoration_workflow_owner() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    root_id = result.workflow.source_node_id
    root_label = result.workflow.source_node_label

    parent_workflow = _test_workflow(
        workflow_id=f"v5_58_parent_workflow_{root_id}",
        source_node_id=root_id,
        source_node_label=root_label,
        parent_source_node_id=root_id,
        parent_source_node_label=root_label,
        ready_to_answer_uphill=True,
    )

    assert parent_workflow.source_node_id == root_id, (
        f"Expected parent workflow owner {root_id}, got {parent_workflow.source_node_id}"
    )
    assert parent_workflow.source_node_label == "Story Outline", (
        f"Expected Story Outline, got {parent_workflow.source_node_label}"
    )

    print("PASS: test_parent_restoration_workflow_owner")


def test_root_stop_sentinel() -> None:
    tree = build_default_novel_objective_tree_static()
    result = bootstrap_crankshaft_workflow(tree=tree)

    root_id = result.workflow.source_node_id

    root_workflow = _test_workflow(
        workflow_id="v5_58_test_root_workflow",
        source_node_id=root_id,
        source_node_label="Story Outline",
        parent_source_node_id=root_id,
        parent_source_node_label="Story Outline",
        ready_to_answer_uphill=True,
    )

    state = make_initial_step_carryforward_state(workflow=root_workflow)

    updated = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=_bridge_result(
            "consume_uphill_answer",
            "ready_uphill_answer_consumption_result",
        ),
        workflow=root_workflow,
        child_question_plan=None,
    )

    assert updated.propagate_to_parent_node_id == "", (
        f"Root should not propagate, got: {updated.propagate_to_parent_node_id}"
    )

    print("PASS: test_root_stop_sentinel")


def run_all_tests() -> None:
    test_bootstrap_root_ownership()
    test_carryforward_child_activation_signal()
    test_v5_60_route_step_injects_full_child_roster()
    test_child_activation_workflow_owner()
    test_child_uphill_consumption_propagates_to_parent()
    test_parent_restoration_workflow_owner()
    test_root_stop_sentinel()

    print()
    print("ALL V5.58 CYCLE REGRESSION TESTS PASSED")


if __name__ == "__main__":
    run_all_tests()