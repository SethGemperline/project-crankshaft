from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_child_question_route_execution import (
    execute_planned_child_question_routing_one_layer,
)
from objective_agent_downhill_answer import OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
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
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION,
    build_ready_workflow_uphill_answer_packet,
    format_ready_workflow_uphill_answer_result,
    objective_agent_ready_uphill_answer_boundary_summary,
    validate_ready_workflow_for_uphill_answer,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.10
# READY WORKFLOW UPHILL ANSWER TESTS
# ============================================================
#
# What this test proves:
# - A ready V5.23.1 prerequisite workflow can produce an uphill answer packet.
# - V5.23.9 readiness gates answer generation.
# - The owning ObjectiveAgent marks the original parent question answered.
# - The parent has not consumed the answer yet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No parent answer consumption.
# - No child question routing in this answer runtime.
# - No descendant child answer generation.
# - No leaf task creation/execution/consumption in this answer runtime.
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


def prepare_ready_character_system_workflow():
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
        reason="V5.23.10 needs a ready prerequisite workflow.",
        requested_output="Return one bounded uphill answer packet.",
        context_summary="Character System should answer only after prerequisites are ready.",
        question_id="v5_23_10_ready_answer_parent_question",
        created_at="2026-06-05T17:40:00+00:00",
        routed_at="2026-06-05T17:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    child_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_10_ready_answer_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T17:42:00+00:00",
    )

    assert child_strategy.built is True

    child_plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_10_ready_answer_parent_question",
        plan_id="v5_23_10_character_child_question_plan",
        built_at="2026-06-05T17:43:00+00:00",
    )

    assert child_plan_result.built is True
    assert child_plan_result.plan is not None

    leaf_strategy = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_10_ready_answer_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T17:44:00+00:00",
    )

    assert leaf_strategy.built is True

    leaf_plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_10_ready_answer_parent_question",
        plan_id="v5_23_10_character_leaf_need_plan",
        built_at="2026-06-05T17:45:00+00:00",
    )

    assert leaf_plan_result.built is True
    assert leaf_plan_result.plan is not None

    workflow = build_bidirectional_growth_workflow_unit_from_v522_plans(
        child_question_plan=child_plan_result.plan,
        leaf_need_plan=leaf_plan_result.plan,
        workflow_id="v5_23_10_character_ready_workflow",
        created_at="2026-06-05T17:46:00+00:00",
    )

    assert workflow.ready_to_answer_uphill is False

    registry, child_route_result = execute_planned_child_question_routing_one_layer(
        tree=tree,
        registry=registry,
        plan=child_plan_result.plan,
        execution_id="v5_23_10_child_route_execution",
        preview_report_id="v5_23_10_child_route_preview",
        routed_at="2026-06-05T17:47:00+00:00",
    )

    assert child_route_result.executed is True

    registry, leaf_registry, realization_result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=leaf_plan_result.plan,
        realization_id="v5_23_10_leaf_realization",
        preview_report_id="v5_23_10_leaf_preview",
        created_at="2026-06-05T17:48:00+00:00",
        refreshed_at="2026-06-05T17:49:00+00:00",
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
        execution_id="v5_23_10_leaf_execution",
        executed_at="2026-06-05T17:50:00+00:00",
    )

    assert execution_result.executed is True

    registry, leaf_registry, consumption_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_10_leaf_consumption",
        consumed_at="2026-06-05T17:51:00+00:00",
        refreshed_at="2026-06-05T17:52:00+00:00",
    )

    assert consumption_result.consumed is True

    readiness_result = roll_up_prerequisite_readiness_from_execution_results(
        workflow=workflow,
        child_route_result=child_route_result,
        leaf_consumption_result=consumption_result,
        rollup_id="v5_23_10_readiness_rollup",
    )

    assert readiness_result.rolled_up is True
    assert readiness_result.status == OBJECTIVE_AGENT_PREREQUISITE_READINESS_STATUS_READY
    assert readiness_result.updated_workflow is not None
    assert readiness_result.updated_workflow.status == (
        OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    )

    return (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        readiness_result.updated_workflow,
        readiness_result,
    )


def test_ready_uphill_answer_contract_exists() -> None:
    import objective_agent_ready_uphill_answer

    source = inspect.getsource(objective_agent_ready_uphill_answer)

    assert (
        OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION
        == "v5_23_10_ready_workflow_uphill_answer"
    )
    assert "class ObjectiveAgentReadyUphillAnswerResult" in source
    assert "def validate_ready_workflow_for_uphill_answer" in source
    assert "def build_ready_workflow_uphill_answer_packet" in source
    assert "def format_ready_workflow_uphill_answer_result" in source
    assert "def objective_agent_ready_uphill_answer_boundary_summary" in source

    print("PASS: ready_uphill_answer_contract_exists")
    print()


def test_ready_uphill_answer_boundary_summary_states_answer_only_rules() -> None:
    summary = objective_agent_ready_uphill_answer_boundary_summary()
    text = "\n".join(summary)

    assert "builds an uphill answer packet" in text
    assert "ready_to_answer_uphill" in text
    assert "V5.23.9 readiness rollup" in text
    assert "V5.21.4 deterministic downhill answer packet builder" in text
    assert "marks the original parent downhill question answered" in text
    assert "stores the uphill answer packet" in text
    assert "does not consume the answer at the parent" in text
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

    print("PASS: ready_uphill_answer_boundary_summary_states_answer_only_rules")
    print()


def test_validate_ready_workflow_for_uphill_answer_accepts_ready_workflow() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    blockers = validate_ready_workflow_for_uphill_answer(
        tree=tree,
        registry=registry,
        workflow=workflow,
        readiness_result=readiness_result,
    )

    assert blockers == []

    blocked = validate_ready_workflow_for_uphill_answer(
        tree=tree,
        registry=registry,
        workflow=None,
    )

    assert "missing_bidirectional_workflow" in blocked

    print("PASS: validate_ready_workflow_for_uphill_answer_accepts_ready_workflow")
    print()


def test_character_system_builds_ready_workflow_uphill_answer_packet() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    structure_before = child_ids_snapshot(tree)

    state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state_before is not None
    assert state_before.latest_agent_artifact_ref
    assert state_before.consumed_leaf_task_refs
    assert state_before.metadata["needs_downhill_answer_cycle"] is True

    registry, result = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=workflow,
        readiness_result=readiness_result,
        answer_id="v5_23_10_ready_uphill_answer",
        answer_packet_id="v5_23_10_character_uphill_answer_packet",
        built_at="2026-06-05T17:53:00+00:00",
        answered_at="2026-06-05T17:54:00+00:00",
    )

    state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_VERSION
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BUILT
    assert result.answer_id == "v5_23_10_ready_uphill_answer"
    assert result.workflow_id == "v5_23_10_character_ready_workflow"
    assert result.workflow_status == OBJECTIVE_AGENT_BIDIRECTIONAL_WORKFLOW_STATUS_READY
    assert result.source_node_label == "Character System"
    assert result.parent_source_node_label == "Story Outline"
    assert result.parent_question_id == "v5_23_10_ready_answer_parent_question"
    assert result.answer_packet_id == "v5_23_10_character_uphill_answer_packet"
    assert result.answer_direction == "uphill"
    assert result.answer_summary
    assert result.answer_build_result is not None
    assert result.answer_build_result.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert result.answer_build_result.built is True
    assert result.answer_build_result.pending_question_marked_answered is True
    assert result.answer_build_result.answer_packet is not None
    assert result.answer_build_result.answer_packet.child_latest_artifact_ref == (
        state_before.latest_agent_artifact_ref
    )

    assert result.registry_valid is True
    assert result.registry_state_count_before == result.registry_state_count_after
    assert result.pending_downhill_answer_count_after == 0
    assert result.latest_agent_artifact_ref == state_before.latest_agent_artifact_ref

    assert state_after is not None
    assert state_after.status == OBJECTIVE_AGENT_STATUS_READY
    assert state_after.metadata["latest_downhill_answer_packet_id"] == (
        "v5_23_10_character_uphill_answer_packet"
    )
    assert state_after.metadata["latest_answered_downhill_question_id"] == (
        "v5_23_10_ready_answer_parent_question"
    )
    assert state_after.metadata["pending_downhill_answer_count"] == 0
    assert state_after.metadata["needs_downhill_answer_cycle"] is False
    assert state_after.metadata["does_not_consume_answer_at_parent_yet"] is True
    assert len(state_after.metadata["downhill_answer_packets"]) == 1

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    assert node_payload["latest_downhill_answer_packet_id"] == (
        "v5_23_10_character_uphill_answer_packet"
    )
    assert node_payload["pending_downhill_answer_count"] == 0

    # V5.23.10 intended mutation.
    assert result.builds_uphill_answer is True
    assert result.mutates_answering_agent_state is True
    assert result.marks_parent_question_answered is True
    assert result.stores_answer_packet_on_agent_state is True

    # V5.23.10 protected boundaries.
    assert result.consumes_uphill_answer_at_parent is False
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

    print("PASS: character_system_builds_ready_workflow_uphill_answer_packet")
    print(format_ready_workflow_uphill_answer_result(result))
    print()


def test_ready_uphill_answer_blocks_when_workflow_not_ready() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    not_ready_workflow = replace(
        workflow,
        status="pending_prerequisites",
        ready_to_answer_uphill=False,
        all_required_prerequisites_complete=False,
    )

    registry, result = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=not_ready_workflow,
        answer_id="v5_23_10_not_ready_answer",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED
    assert "workflow_not_ready_to_answer_uphill" in result.blocking_flags
    assert "workflow_ready_flag_false" in result.blocking_flags
    assert "workflow_required_prerequisites_not_complete" in result.blocking_flags
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False
    assert result.creates_runtime_tasks is False

    print("PASS: ready_uphill_answer_blocks_when_workflow_not_ready")
    print()


def test_ready_uphill_answer_blocks_when_readiness_result_mismatches() -> None:
    (
        tree,
        registry,
        leaf_registry,
        story_outline,
        character_system,
        workflow,
        readiness_result,
    ) = prepare_ready_character_system_workflow()

    bad_readiness_result = replace(
        readiness_result,
        workflow_id="different_workflow",
    )

    registry, result = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=workflow,
        readiness_result=bad_readiness_result,
        answer_id="v5_23_10_bad_readiness_answer",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED
    assert "readiness_result_workflow_mismatch" in result.blocking_flags
    assert result.builds_uphill_answer is False

    print("PASS: ready_uphill_answer_blocks_when_readiness_result_mismatches")
    print()


def test_ready_uphill_answer_blocks_missing_workflow() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = build_ready_workflow_uphill_answer_packet(
        tree=tree,
        registry=registry,
        workflow=None,
        answer_id="v5_23_10_missing_workflow_answer",
    )

    assert result.built is False
    assert result.status == OBJECTIVE_AGENT_READY_UPHILL_ANSWER_STATUS_BLOCKED
    assert "missing_bidirectional_workflow" in result.blocking_flags
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False

    print("PASS: ready_uphill_answer_blocks_missing_workflow")
    print()


if __name__ == "__main__":
    test_ready_uphill_answer_contract_exists()
    test_ready_uphill_answer_boundary_summary_states_answer_only_rules()
    test_validate_ready_workflow_for_uphill_answer_accepts_ready_workflow()
    test_character_system_builds_ready_workflow_uphill_answer_packet()
    test_ready_uphill_answer_blocks_when_workflow_not_ready()
    test_ready_uphill_answer_blocks_when_readiness_result_mismatches()
    test_ready_uphill_answer_blocks_missing_workflow()