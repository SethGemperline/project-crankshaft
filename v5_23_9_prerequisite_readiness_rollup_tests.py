from __future__ import annotations

import inspect

from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_propagation_plan import (
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_execution_runtime import execute_owner_leaf_tasks_one_layer
from objective_agent_leaf_need_plan import build_leaf_need_plan_for_target_agent
from objective_agent_leaf_need_realization import realize_planned_leaf_needs_one_layer
from objective_agent_leaf_result_consumption import consume_owner_leaf_results_one_layer
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_mixed_question_handling_plan import (
    build_mixed_question_handling_plan,
)
from objective_agent_prerequisite_readiness import (
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION,
    format_prerequisite_readiness_rollup_result,
    objective_agent_prerequisite_readiness_boundary_summary,
    roll_up_prerequisite_readiness_from_execution_results,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING,
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE,
    OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION,
    OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.9
# PREREQUISITE READINESS ROLLUP TESTS
# ============================================================
#
# What this test proves:
# - Completed bounded prerequisite work can update the V5.23.1 workflow.
# - V5.23.4 child-question route execution completes child-question prereqs.
# - V5.23.8 leaf result consumption completes leaf-need prereqs.
# - Workflow readiness flips to ready when all required prereqs are complete.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child question routing in the readiness rollup itself.
# - No child answer generation.
# - No leaf creation/execution/consumption in the readiness rollup itself.
# - No child/parent packet creation.
# - No uphill answer generation.
# - No parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No recursive execution.
# - No Judgment routing/control.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def prepare_character_system_route_and_leaf_plans():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Route child questions and perform local leaf work before answering uphill."
        ),
        reason="V5.23.9 needs prerequisite readiness rollup inputs.",
        requested_output="Roll completed prerequisite work back into workflow readiness.",
        context_summary="Character System should combine child-question and leaf prerequisites.",
        question_id="v5_23_9_readiness_parent_question",
        created_at="2026-06-05T17:20:00+00:00",
        routed_at="2026-06-05T17:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    child_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_9_readiness_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T17:22:00+00:00",
    )

    assert child_strategy_result.built is True

    child_plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_9_readiness_parent_question",
        plan_id="v5_23_9_character_child_question_plan",
        built_at="2026-06-05T17:23:00+00:00",
    )

    assert child_plan_result.built is True
    assert child_plan_result.plan is not None

    leaf_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_9_readiness_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T17:24:00+00:00",
    )

    assert leaf_strategy_result.built is True

    leaf_plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_9_readiness_parent_question",
        plan_id="v5_23_9_character_leaf_need_plan",
        built_at="2026-06-05T17:25:00+00:00",
    )

    assert leaf_plan_result.built is True
    assert leaf_plan_result.plan is not None

    return (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        child_plan_result.plan,
        leaf_plan_result.plan,
    )


def execute_child_route_prerequisite(tree, registry, child_plan):
    registry, result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=child_plan,
        execution_id="v5_23_9_child_route_execution",
        preview_report_id="v5_23_9_child_route_preview",
        routed_at="2026-06-05T17:26:00+00:00",
    )

    assert result.executed is True
    return registry, result


def execute_leaf_prerequisite(tree, registry, leaf_registry, character_system, leaf_plan):
    registry, leaf_registry, realization_result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=leaf_plan,
        realization_id="v5_23_9_leaf_realization",
        preview_report_id="v5_23_9_leaf_preview",
        created_at="2026-06-05T17:27:00+00:00",
        refreshed_at="2026-06-05T17:28:00+00:00",
    )

    assert realization_result.realized is True
    assert len(realization_result.created_leaf_task_ids) == 1

    leaf_task_id = realization_result.created_leaf_task_ids[0]

    registry, leaf_registry, execution_result = execute_owner_leaf_tasks_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        execution_id="v5_23_9_leaf_execution",
        executed_at="2026-06-05T17:29:00+00:00",
    )

    assert execution_result.executed is True

    registry, leaf_registry, consumption_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_9_leaf_consumption",
        consumed_at="2026-06-05T17:30:00+00:00",
        refreshed_at="2026-06-05T17:31:00+00:00",
    )

    assert consumption_result.consumed is True
    return registry, leaf_registry, consumption_result


def build_readiness_workflow(child_plan, leaf_plan):
    return build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=child_plan,
        leaf_need_plan=leaf_plan,
        workflow_id="v5_23_9_character_prerequisite_workflow",
        created_at="2026-06-05T17:32:00+00:00",
    )


def test_prerequisite_readiness_contract_exists() -> None:
    import objective_agent_prerequisite_readiness

    source = inspect.getsource(objective_agent_prerequisite_readiness)

    assert (
        OBJECTIVE_AGENT_PREREQUISITE_READINESS_VERSION
        == "v5_23_9_prerequisite_readiness_rollup"
    )
    assert "class ObjectiveAgentPrerequisiteReadinessUpdateRecord" in source
    assert "class ObjectiveAgentPrerequisiteReadinessRollupResult" in source
    assert "def roll_up_prerequisite_readiness_from_execution_results" in source
    assert "def format_prerequisite_readiness_rollup_result" in source
    assert "def objective_agent_prerequisite_readiness_boundary_summary" in source

    print("PASS: prerequisite_readiness_contract_exists")
    print()


def test_prerequisite_readiness_boundary_summary_states_rollup_only_rules() -> None:
    summary = objective_agent_prerequisite_readiness_boundary_summary()
    text = "\n".join(summary)

    assert "rolls bounded prerequisite execution results back into workflow readiness" in text
    assert "child-question prerequisites complete" in text
    assert "leaf-need prerequisites complete" in text
    assert "rebuilds V5.23.1 workflow readiness" in text
    assert "ready to answer uphill later" in text
    assert "does not route child questions" in text
    assert "does not answer child questions" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not consume leaf results" in text
    assert "does not build child/parent packets" in text
    assert "does not build uphill answer packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: prerequisite_readiness_boundary_summary_states_rollup_only_rules")
    print()


def test_prerequisite_readiness_rollup_completes_child_question_prerequisites_only() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        child_plan,
        leaf_plan,
    ) = prepare_character_system_route_and_leaf_plans()

    workflow = build_readiness_workflow(child_plan, leaf_plan)

    assert workflow.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    assert workflow.child_question_count == 3
    assert workflow.leaf_need_count == 1
    assert workflow.pending_prerequisite_count == 4

    registry, route_result = execute_child_route_prerequisite(
        tree,
        registry,
        child_plan,
    )

    result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=route_result,
        rollup_id="v5_23_9_child_route_readiness_rollup",
    )

    assert result.rolled_up is True
    assert result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_PENDING
    assert result.workflow_status_after == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    assert result.child_question_prerequisites_completed == 3
    assert result.leaf_need_prerequisites_completed == 0
    assert result.total_prerequisites_completed_by_rollup == 3
    assert result.complete_prerequisite_count_before == 0
    assert result.complete_prerequisite_count_after == 3
    assert result.pending_prerequisite_count_before == 4
    assert result.pending_prerequisite_count_after == 1
    assert result.ready_to_answer_uphill_after is False

    updated = result.updated_workflow
    assert updated is not None

    child_refs = [
        ref
        for ref in updated.prerequisite_refs
        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_CHILD_QUESTION
    ]
    leaf_refs = [
        ref
        for ref in updated.prerequisite_refs
        if ref.prerequisite_type == OBJECTIVE_AGENT_PREREQUISITE_TYPE_LEAF_NEED
    ]

    assert len(child_refs) == 3
    assert all(ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE for ref in child_refs)
    assert len(leaf_refs) == 1
    assert leaf_refs[0].status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_PENDING

    assert result.routes_child_questions is False
    assert result.consumes_leaf_results is False
    assert result.builds_uphill_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_objective_tree_structure is False

    print("PASS: prerequisite_readiness_rollup_completes_child_question_prerequisites_only")
    print(format_prerequisite_readiness_rollup_result(result))
    print()


def test_prerequisite_readiness_rollup_completes_leaf_need_after_consumption() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        child_plan,
        leaf_plan,
    ) = prepare_character_system_route_and_leaf_plans()

    workflow = build_readiness_workflow(child_plan, leaf_plan)

    registry, route_result = execute_child_route_prerequisite(
        tree,
        registry,
        child_plan,
    )

    partial = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=route_result,
        rollup_id="v5_23_9_partial_rollup_before_leaf",
    )

    assert partial.rolled_up is True
    assert partial.updated_workflow is not None
    assert partial.ready_to_answer_uphill_after is False

    registry, leaf_registry, consumption_result = execute_leaf_prerequisite(
        tree,
        registry,
        leaf_registry,
        character_system,
        leaf_plan,
    )

    result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=partial.updated_workflow,
        leaf_consumption_result=consumption_result,
        rollup_id="v5_23_9_leaf_consumption_readiness_rollup",
    )

    assert result.rolled_up is True
    assert result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY
    assert result.workflow_status_before == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_PENDING
    assert result.workflow_status_after == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert result.child_question_prerequisites_completed == 0
    assert result.leaf_need_prerequisites_completed == 1
    assert result.total_prerequisites_completed_by_rollup == 1
    assert result.complete_prerequisite_count_before == 3
    assert result.complete_prerequisite_count_after == 4
    assert result.pending_prerequisite_count_before == 1
    assert result.pending_prerequisite_count_after == 0
    assert result.ready_to_answer_uphill_before is False
    assert result.ready_to_answer_uphill_after is True
    assert result.all_required_prerequisites_complete_after is True

    updated = result.updated_workflow
    assert updated is not None
    assert updated.ready_to_answer_uphill is True
    assert updated.status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert all(
        ref.status == OBJECTIVE_AGENT_PREREQUISITE_STATUS_COMPLETE
        for ref in updated.prerequisite_refs
    )

    assert result.routes_child_questions is False
    assert result.realizes_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_child_or_parent_packets is False
    assert result.builds_uphill_answer is False
    assert result.recursive_execution_started is False

    print("PASS: prerequisite_readiness_rollup_completes_leaf_need_after_consumption")
    print(format_prerequisite_readiness_rollup_result(result))
    print()


def test_prerequisite_readiness_rollup_can_complete_all_prerequisites_at_once() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        child_plan,
        leaf_plan,
    ) = prepare_character_system_route_and_leaf_plans()

    workflow = build_readiness_workflow(child_plan, leaf_plan)

    registry, route_result = execute_child_route_prerequisite(
        tree,
        registry,
        child_plan,
    )

    registry, leaf_registry, consumption_result = execute_leaf_prerequisite(
        tree,
        registry,
        leaf_registry,
        character_system,
        leaf_plan,
    )

    result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=route_result,
        leaf_consumption_result=consumption_result,
        rollup_id="v5_23_9_all_prerequisites_rollup",
    )

    assert result.rolled_up is True
    assert result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY
    assert result.child_question_prerequisites_completed == 3
    assert result.leaf_need_prerequisites_completed == 1
    assert result.total_prerequisites_completed_by_rollup == 4
    assert result.complete_prerequisite_count_before == 0
    assert result.complete_prerequisite_count_after == 4
    assert result.pending_prerequisite_count_before == 4
    assert result.pending_prerequisite_count_after == 0
    assert result.ready_to_answer_uphill_after is True

    print("PASS: prerequisite_readiness_rollup_can_complete_all_prerequisites_at_once")
    print()


def test_prerequisite_readiness_rollup_blocks_missing_workflow() -> None:
    result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=None,
        rollup_id="v5_23_9_missing_workflow_rollup",
    )

    assert result.rolled_up is False
    assert result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.builds_uphill_answer is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False

    print("PASS: prerequisite_readiness_rollup_blocks_missing_workflow")
    print()


def test_prerequisite_readiness_rollup_noops_without_execution_results() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        child_plan,
        leaf_plan,
    ) = prepare_character_system_route_and_leaf_plans()

    workflow = build_readiness_workflow(child_plan, leaf_plan)

    result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        rollup_id="v5_23_9_no_execution_results_rollup",
    )

    assert result.rolled_up is False
    assert result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_BLOCKED
    assert result.total_prerequisites_completed_by_rollup == 0
    assert result.complete_prerequisite_count_after == 0
    assert result.pending_prerequisite_count_after == 4
    assert result.ready_to_answer_uphill_after is False
    assert result.builds_uphill_answer is False

    print("PASS: prerequisite_readiness_rollup_noops_without_execution_results")
    print()


if __name__ == "__main__":
    test_prerequisite_readiness_contract_exists()
    test_prerequisite_readiness_boundary_summary_states_rollup_only_rules()
    test_prerequisite_readiness_rollup_completes_child_question_prerequisites_only()
    test_prerequisite_readiness_rollup_completes_leaf_need_after_consumption()
    test_prerequisite_readiness_rollup_can_complete_all_prerequisites_at_once()
    test_prerequisite_readiness_rollup_blocks_missing_workflow()
    test_prerequisite_readiness_rollup_noops_without_execution_results()