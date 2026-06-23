from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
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
from objective_agent_prerequisite_readiness import (
    OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY,
    roll_up_prerequisite_readiness_from_execution_results,
)
from objective_agent_prerequisite_runtime import (
    OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY,
    build_bidirectional_growth_workflow_unit_from_v522_plans,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_ready_uphill_answer import (
    build_ready_workflow_uphill_answer_packet,
)
from objective_agent_ready_uphill_answer_consumption import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION,
    consume_ready_uphill_answer_at_parent,
    format_ready_uphill_answer_consumption_result,
    objective_agent_ready_uphill_answer_consumption_boundary_summary,
    validate_ready_uphill_answer_for_parent_consumption,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.11
# PARENT CONSUMES READY UPHILL ANSWER TESTS
# ============================================================
#
# What this test proves:
# - A parent/source agent can consume a V5.23.10 ready uphill answer.
# - The parent records the consumed child/workstream answer.
# - The child/workstream answer packet is marked consumed by the parent.
# - The workflow stops before parent/higher packetization or recursion.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No new answer generation in this runtime.
# - No child question routing in this runtime.
# - No descendant child answer generation.
# - No leaf task creation/execution/consumption in this runtime.
# - No parent/higher packet creation.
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


def prepare_built_ready_uphill_answer():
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
            "Use completed prerequisite work to answer the Character System question uphill."
        ),
        reason="V5.23.11 needs a built ready uphill answer.",
        requested_output="Consume one ready uphill answer at the parent.",
        context_summary="Story Outline should consume Character System's ready answer.",
        question_id="v5_23_11_parent_consumption_question",
        created_at="2026-06-05T18:00:00+00:00",
        routed_at="2026-06-05T18:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    child_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_11_parent_consumption_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T18:02:00+00:00",
    )

    assert child_strategy.built is True

    child_plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_11_parent_consumption_question",
        plan_id="v5_23_11_character_child_question_plan",
        built_at="2026-06-05T18:03:00+00:00",
    )

    assert child_plan_result.built is True
    assert child_plan_result.plan is not None

    leaf_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_11_parent_consumption_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T18:04:00+00:00",
    )

    assert leaf_strategy.built is True

    leaf_plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_11_parent_consumption_question",
        plan_id="v5_23_11_character_leaf_need_plan",
        built_at="2026-06-05T18:05:00+00:00",
    )

    assert leaf_plan_result.built is True
    assert leaf_plan_result.plan is not None

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=child_plan_result.plan,
        leaf_need_plan=leaf_plan_result.plan,
        workflow_id="v5_23_11_character_ready_workflow",
        created_at="2026-06-05T18:06:00+00:00",
    )

    registry, child_route_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=child_plan_result.plan,
        execution_id="v5_23_11_child_route_execution",
        preview_report_id="v5_23_11_child_route_preview",
        routed_at="2026-06-05T18:07:00+00:00",
    )

    assert child_route_result.executed is True

    registry, leaf_registry, realization_result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=leaf_plan_result.plan,
        realization_id="v5_23_11_leaf_realization",
        preview_report_id="v5_23_11_leaf_preview",
        created_at="2026-06-05T18:08:00+00:00",
        refreshed_at="2026-06-05T18:09:00+00:00",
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
        execution_id="v5_23_11_leaf_execution",
        executed_at="2026-06-05T18:10:00+00:00",
    )

    assert execution_result.executed is True

    registry, leaf_registry, leaf_consumption_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_11_leaf_consumption",
        consumed_at="2026-06-05T18:11:00+00:00",
        refreshed_at="2026-06-05T18:12:00+00:00",
    )

    assert leaf_consumption_result.consumed is True

    readiness_result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=child_route_result,
        leaf_consumption_result=leaf_consumption_result,
        rollup_id="v5_23_11_readiness_rollup",
    )

    assert readiness_result.rolled_up is True
    assert readiness_result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY
    assert readiness_result.updated_workflow is not None
    assert readiness_result.updated_workflow.status == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    )

    ready_workflow = readiness_result.updated_workflow

    registry, ready_answer_result = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=ready_workflow,
        readiness_result=readiness_result,
        answer_id="v5_23_11_ready_uphill_answer",
        answer_packet_id="v5_23_11_character_uphill_answer_packet",
        built_at="2026-06-05T18:13:00+00:00",
        answered_at="2026-06-05T18:14:00+00:00",
    )

    assert ready_answer_result.built is True

    return (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        ready_workflow,
        readiness_result,
        ready_answer_result,
    )


def test_ready_uphill_answer_consumption_contract_exists() -> None:
    import objective_agent_ready_uphill_answer_consumption

    source = inspect.getsource(objective_agent_ready_uphill_answer_consumption)

    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
        == "v5_23_11_parent_consumes_ready_uphill_answer"
    )
    assert "class ObjectiveAgentReadyUphillAnswerConsumptionRuntimeResult" in source
    assert "def validate_ready_uphill_answer_for_parent_consumption" in source
    assert "def consume_ready_uphill_answer_at_parent" in source
    assert "def format_ready_uphill_answer_consumption_result" in source
    assert "def objective_agent_ready_uphill_answer_consumption_boundary_summary" in source

    print("PASS: ready_uphill_answer_consumption_contract_exists")
    print()


def test_ready_uphill_answer_consumption_boundary_summary_states_parent_consumption_only_rules() -> None:
    summary = objective_agent_ready_uphill_answer_consumption_boundary_summary()
    text = "\n".join(summary)

    assert "consumes a ready uphill answer at the parent/source agent" in text
    assert "ready V5.23.1 workflow" in text
    assert "built V5.23.10 uphill answer result" in text
    assert "existing V5.21.5 parent answer consumption helper" in text
    assert "applies the child/workstream answer to the parent" in text
    assert "marks the child/workstream answer packet consumed" in text
    assert "does not generate a new answer" in text
    assert "does not route child questions" in text
    assert "does not answer descendant child questions" in text
    assert "does not create leaf tasks" in text
    assert "does not execute leaf tasks" in text
    assert "does not consume leaf results" in text
    assert "does not build parent/higher packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: ready_uphill_answer_consumption_boundary_summary_states_parent_consumption_only_rules")
    print()


def test_validate_ready_uphill_answer_for_parent_consumption_accepts_built_answer() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    blockers = validate_ready_uphill_answer_for_parent_consumption(
        tree=tree,
        registry=registry,
        workflow=workflow,
        ready_answer_result=ready_answer_result,
    )

    assert blockers == []

    blocked = validate_ready_uphill_answer_for_parent_consumption(
        tree=tree,
        registry=registry,
        workflow=None,
        ready_answer_result=ready_answer_result,
    )

    assert "missing_bidirectional_workflow" in blocked

    print("PASS: validate_ready_uphill_answer_for_parent_consumption_accepts_built_answer")
    print()


def test_story_outline_consumes_ready_uphill_answer_from_character_system() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    structure_before = child_ids_snapshot(tree)

    parent_state_before = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )
    child_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert child_state_before is not None
    assert child_state_before.metadata["latest_downhill_answer_packet_id"] == (
        "v5_23_11_character_uphill_answer_packet"
    )
    assert child_state_before.metadata["needs_downhill_answer_cycle"] is False
    assert parent_state_before is None

    registry, result = consume_ready_uphill_answer_at_parent(
        tree=tree,
        registry=registry,
        workflow=workflow,
        ready_answer_result=ready_answer_result,
        consumption_id="v5_23_11_parent_consumes_ready_answer",
        consumed_at="2026-06-05T18:15:00+00:00",
    )

    parent_state_after = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )
    child_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert result.consumed is True
    assert result.version == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_VERSION
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    assert result.consumption_id == "v5_23_11_parent_consumes_ready_answer"
    assert result.workflow_id == "v5_23_11_character_ready_workflow"
    assert result.workflow_status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert result.parent_node_label == "Story Outline"
    assert result.child_node_label == "Character System"
    assert result.answer_packet_id == "v5_23_11_character_uphill_answer_packet"
    assert result.question_id == "v5_23_11_parent_consumption_question"
    assert result.ready_answer_id == "v5_23_11_ready_uphill_answer"
    assert result.parent_status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.parent_cycle_index_after == 1
    assert result.consumed_answer_count == 1
    assert result.parent_state_updated is True
    assert result.child_state_updated is True
    assert result.parent_node_metadata_refreshed is True
    assert result.child_node_metadata_refreshed is True
    assert result.answer_consumption_result is not None
    assert result.answer_consumption_result.version == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
    )

    assert parent_state_after is not None
    assert parent_state_after.metadata["downhill_answer_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert parent_state_after.metadata["latest_consumed_downhill_answer_packet_id"] == (
        "v5_23_11_character_uphill_answer_packet"
    )
    assert parent_state_after.metadata["latest_consumed_downhill_question_id"] == (
        "v5_23_11_parent_consumption_question"
    )
    assert parent_state_after.metadata["consumed_downhill_answer_count"] == 1
    assert parent_state_after.metadata["clarification_loop_answer_received"] is True
    assert parent_state_after.metadata["does_not_generate_new_answer"] is True
    assert parent_state_after.metadata["does_not_create_runtime_task"] is True

    assert child_state_after is not None
    assert child_state_after.metadata["latest_downhill_answer_parent_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert child_state_after.metadata["latest_downhill_answer_consumed_by_parent_node_id"] == (
        story_outline.objective_node_id
    )

    parent_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    child_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert parent_payload["latest_consumed_downhill_answer_packet_id"] == (
        "v5_23_11_character_uphill_answer_packet"
    )
    assert parent_payload["consumed_downhill_answer_count"] == 1
    assert child_payload["latest_downhill_answer_parent_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )

    # V5.23.11 intended mutation.
    assert result.consumes_uphill_answer_at_parent is True
    assert result.mutates_parent_agent_state is True
    assert result.marks_child_answer_packet_consumed is True
    assert result.stores_consumed_answer_on_parent_state is True

    # V5.23.11 protected boundaries.
    assert result.generates_new_answer is False
    assert result.routes_child_questions is False
    assert result.answers_descendant_child_questions is False
    assert result.realizes_leaf_tasks is False
    assert result.executes_leaf_tasks is False
    assert result.consumes_leaf_results is False
    assert result.builds_parent_or_higher_packets is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_consumes_ready_uphill_answer_from_character_system")
    print(format_ready_uphill_answer_consumption_result(result))
    print()


def test_ready_uphill_answer_consumption_blocks_when_answer_missing() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    registry, result = consume_ready_uphill_answer_at_parent(
        tree=tree,
        registry=registry,
        workflow=workflow,
        ready_answer_result=None,
        consumption_id="v5_23_11_missing_ready_answer_consumption",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED
    assert "missing_ready_uphill_answer_result" in result.blocking_flags
    assert result.consumes_uphill_answer_at_parent is False
    assert result.generates_new_answer is False
    assert result.creates_runtime_tasks is False

    print("PASS: ready_uphill_answer_consumption_blocks_when_answer_missing")
    print()


def test_ready_uphill_answer_consumption_blocks_when_answer_workflow_mismatches() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    bad_answer = replace(
        ready_answer_result,
        workflow_id="different_workflow",
    )

    registry, result = consume_ready_uphill_answer_at_parent(
        tree=tree,
        registry=registry,
        workflow=workflow,
        ready_answer_result=bad_answer,
        consumption_id="v5_23_11_bad_ready_answer_consumption",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED
    assert "ready_answer_workflow_mismatch" in result.blocking_flags
    assert result.consumes_uphill_answer_at_parent is False

    print("PASS: ready_uphill_answer_consumption_blocks_when_answer_workflow_mismatches")
    print()


def test_ready_uphill_answer_consumption_blocks_when_parent_child_link_invalid() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
        ready_answer_result,
    ) = prepare_built_ready_uphill_answer()

    original_children = list(story_outline.child_objective_node_ids)
    story_outline.child_objective_node_ids = [
        child_id
        for child_id in story_outline.child_objective_node_ids
        if child_id != character_system.objective_node_id
    ]

    try:
        registry, result = consume_ready_uphill_answer_at_parent(
            tree=tree,
            registry=registry,
            workflow=workflow,
            ready_answer_result=ready_answer_result,
            consumption_id="v5_23_11_invalid_parent_child_consumption",
        )

        assert result.consumed is False
        assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED
        assert "child_not_current_immediate_child" in result.blocking_flags
        assert result.consumes_uphill_answer_at_parent is False
        assert result.generates_new_answer is False

    finally:
        story_outline.child_objective_node_ids = original_children

    print("PASS: ready_uphill_answer_consumption_blocks_when_parent_child_link_invalid")
    print()


def test_ready_uphill_answer_consumption_blocks_missing_workflow() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = consume_ready_uphill_answer_at_parent(
        tree=tree,
        registry=registry,
        workflow=None,
        ready_answer_result=None,
        consumption_id="v5_23_11_missing_workflow_consumption",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_STATUS_BLOCKED
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.consumes_uphill_answer_at_parent is False
    assert result.creates_runtime_tasks is False

    print("PASS: ready_uphill_answer_consumption_blocks_missing_workflow")
    print()


if __name__ == "__main__":
    test_ready_uphill_answer_consumption_contract_exists()
    test_ready_uphill_answer_consumption_boundary_summary_states_parent_consumption_only_rules()
    test_validate_ready_uphill_answer_for_parent_consumption_accepts_built_answer()
    test_story_outline_consumes_ready_uphill_answer_from_character_system()
    test_ready_uphill_answer_consumption_blocks_when_answer_missing()
    test_ready_uphill_answer_consumption_blocks_when_answer_workflow_mismatches()
    test_ready_uphill_answer_consumption_blocks_when_parent_child_link_invalid()
    test_ready_uphill_answer_consumption_blocks_missing_workflow()