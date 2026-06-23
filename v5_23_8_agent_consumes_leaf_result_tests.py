from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_execution_runtime import execute_owner_leaf_tasks_one_layer
from objective_agent_leaf_need_plan import build_leaf_need_plan_for_target_agent
from objective_agent_leaf_need_realization import realize_planned_leaf_needs_one_layer
from objective_agent_leaf_result_consumption import (
    OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
    consume_owner_leaf_results_one_layer,
    format_leaf_result_consumption_runtime_result,
    objective_agent_leaf_result_consumption_boundary_summary,
    validate_leaf_result_consumption_inputs,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.23.8
# AGENT CONSUMES LEAF RESULT TESTS
# ============================================================
#
# What this test proves:
# - A completed direct leaf result can be consumed into its owning agent.
# - The owning ObjectiveAgent state records consumed leaf refs and artifact refs.
# - The completed leaf task is marked consumed in the leaf task registry.
# - Consumption stops before packetization / uphill answer generation.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No leaf task execution in the consumption runtime itself.
# - No new leaf result artifact creation.
# - No child question routing.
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


def prepare_completed_character_system_leaf():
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
            "Create and consume local leaf work before answering the character-system question."
        ),
        reason="V5.23.8 needs a completed leaf to consume.",
        requested_output="Consume one completed direct leaf result.",
        context_summary="Character System should consume bounded local leaf work.",
        question_id="v5_23_8_leaf_consumption_parent_question",
        created_at="2026-06-05T17:00:00+00:00",
        routed_at="2026-06-05T17:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_8_leaf_consumption_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T17:02:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_8_leaf_consumption_parent_question",
        plan_id="v5_23_8_character_system_leaf_need_plan",
        built_at="2026-06-05T17:03:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None

    registry, leaf_registry, realization_result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=plan_result.plan,
        realization_id="v5_23_8_character_leaf_need_realization",
        preview_report_id="v5_23_8_leaf_preview_for_realization",
        created_at="2026-06-05T17:04:00+00:00",
        refreshed_at="2026-06-05T17:05:00+00:00",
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
        execution_id="v5_23_8_character_leaf_execution",
        executed_at="2026-06-05T17:06:00+00:00",
    )

    assert execution_result.executed is True

    return tree, registry, leaf_registry, story_outline, character_system, leaf_task_id


def test_leaf_result_consumption_contract_exists() -> None:
    import objective_agent_leaf_result_consumption

    source = inspect.getsource(objective_agent_leaf_result_consumption)

    assert (
        OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION
        == "v5_23_8_agent_consumes_leaf_result"
    )
    assert "class ObjectiveAgentLeafResultConsumptionRecord" in source
    assert "class ObjectiveAgentLeafResultConsumptionRuntimeResult" in source
    assert "def validate_leaf_result_consumption_inputs" in source
    assert "def consume_owner_leaf_results_one_layer" in source
    assert "def format_leaf_result_consumption_runtime_result" in source
    assert "def objective_agent_leaf_result_consumption_boundary_summary" in source

    print("PASS: leaf_result_consumption_contract_exists")
    print()


def test_leaf_result_consumption_boundary_summary_states_consumption_only_rules() -> None:
    summary = objective_agent_leaf_result_consumption_boundary_summary()
    text = "\n".join(summary)

    assert "consumes completed direct leaf results" in text
    assert "existing V5.16.7 leaf consumption helper" in text
    assert "updates the owning ObjectiveAgent state" in text
    assert "consumed leaf artifact refs" in text
    assert "marks completed leaf task records consumed" in text
    assert "refreshes lightweight node metadata" in text
    assert "does not execute leaf tasks" in text
    assert "does not create leaf result artifacts" in text
    assert "does not route child questions" in text
    assert "does not build child/parent packets" in text
    assert "does not build uphill answer packets" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: leaf_result_consumption_boundary_summary_states_consumption_only_rules")
    print()


def test_validate_leaf_result_consumption_inputs_accepts_completed_direct_leaf() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_completed_character_system_leaf()
    )

    blockers = validate_leaf_result_consumption_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
    )

    assert blockers == []

    missing_leaf = validate_leaf_result_consumption_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=["missing_leaf_task"],
    )

    assert "leaf_task_not_attached_to_owner:missing_leaf_task" in missing_leaf
    assert "missing_leaf_task:missing_leaf_task" in missing_leaf

    print("PASS: validate_leaf_result_consumption_inputs_accepts_completed_direct_leaf")
    print()


def test_character_system_consumes_completed_leaf_result_into_owner_state() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_completed_character_system_leaf()
    )

    structure_before = child_ids_snapshot(tree)

    owner_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    leaf_before = get_objective_agent_leaf_task(
        leaf_registry,
        leaf_task_id,
    )

    assert owner_state_before is not None
    assert leaf_before is not None

    assert owner_state_before.leaf_task_refs == [leaf_task_id]
    assert owner_state_before.consumed_leaf_task_refs == []
    assert owner_state_before.owned_artifact_refs == []
    assert owner_state_before.latest_agent_artifact_ref == ""

    assert leaf_before.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert leaf_before.produced_artifact_ref == f"leaf_artifact_{leaf_task_id}"

    registry, leaf_registry, result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_8_character_leaf_result_consumption",
        consumed_at="2026-06-05T17:07:00+00:00",
        refreshed_at="2026-06-05T17:08:00+00:00",
    )

    owner_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    leaf_after = get_objective_agent_leaf_task(
        leaf_registry,
        leaf_task_id,
    )

    assert result.consumed is True
    assert result.version == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION
    assert result.status == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_CONSUMED
    assert result.consumption_id == "v5_23_8_character_leaf_result_consumption"
    assert result.owner_node_label == "Character System"
    assert result.owner_agent_id == owner_state_before.agent_id

    assert result.requested_leaf_task_ids == [leaf_task_id]
    assert result.attempted_leaf_count == 1
    assert result.consumed_leaf_count == 1
    assert result.blocked_leaf_count == 0
    assert result.consumed_leaf_task_ids == [leaf_task_id]
    assert result.consumed_artifact_refs == [f"leaf_artifact_{leaf_task_id}"]
    assert len(result.consumption_records) == 1

    assert result.agent_registry_state_count_before == result.agent_registry_state_count_after
    assert result.leaf_registry_task_count_before == result.leaf_registry_task_count_after
    assert result.owner_leaf_ref_count_before == 1
    assert result.owner_leaf_ref_count_after == 1
    assert result.owner_consumed_leaf_ref_count_before == 0
    assert result.owner_consumed_leaf_ref_count_after == 1
    assert result.owner_artifact_ref_count_before == 0
    assert result.owner_artifact_ref_count_after == 1
    assert result.owner_latest_artifact_ref_before == ""
    assert result.owner_latest_artifact_ref_after == f"leaf_artifact_{leaf_task_id}"
    assert result.node_metadata_refreshed is True

    record = result.consumption_records[0]

    assert record.consumption_attempted is True
    assert record.consumed is True
    assert record.leaf_task_id == leaf_task_id
    assert record.owner_agent_id == owner_state_before.agent_id
    assert record.owner_node_id == character_system.objective_node_id
    assert record.owner_node_label == "Character System"
    assert record.artifact_ref == f"leaf_artifact_{leaf_task_id}"
    assert record.leaf_status_before == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert record.leaf_status_after == OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED
    assert record.owner_consumed_leaf_count_after == 1
    assert record.owner_latest_artifact_ref_after == f"leaf_artifact_{leaf_task_id}"
    assert record.consumption_result is not None
    assert record.blocking_flags == []

    assert owner_state_after is not None
    assert owner_state_after.leaf_task_refs == [leaf_task_id]
    assert owner_state_after.consumed_leaf_task_refs == [leaf_task_id]
    assert owner_state_after.owned_artifact_refs == [f"leaf_artifact_{leaf_task_id}"]
    assert owner_state_after.latest_agent_artifact_ref == f"leaf_artifact_{leaf_task_id}"
    assert "Character System consumed leaf task" in owner_state_after.local_state_summary
    assert owner_state_after.metadata["latest_consumed_leaf_task_ref"] == leaf_task_id
    assert owner_state_after.metadata["latest_consumed_leaf_artifact_ref"] == (
        f"leaf_artifact_{leaf_task_id}"
    )
    assert owner_state_after.metadata["consumed_leaf_task_count"] == 1

    assert leaf_after is not None
    assert leaf_after.status == OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED
    assert leaf_after.consumed_at == "2026-06-05T17:07:00+00:00"
    assert leaf_after.metadata["leaf_result_consumption_version"] == (
        OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION
    )
    assert leaf_after.metadata["consumed_by_owner_agent"] is True

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    assert node_payload["agent_id"] == owner_state_after.agent_id
    assert node_payload["direct_leaf_count"] == 1
    assert node_payload["consumed_leaf_count"] == 1
    assert node_payload["latest_agent_artifact_ref"] == f"leaf_artifact_{leaf_task_id}"

    # V5.23.8 intended mutations.
    assert result.consumes_leaf_results is True
    assert result.marks_leaf_tasks_consumed is True
    assert result.mutates_owner_agent_state is True
    assert result.attaches_artifacts_to_owner_agent_state is True
    assert result.mutates_leaf_task_registry is True

    # V5.23.8 protected boundaries.
    assert result.executes_leaf_tasks is False
    assert result.creates_leaf_result_artifacts is False
    assert result.routes_child_questions is False
    assert result.builds_child_or_parent_packets is False
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_consumes_completed_leaf_result_into_owner_state")
    print(format_leaf_result_consumption_runtime_result(result))
    print()


def test_leaf_result_consumption_can_auto_select_completed_owner_leaves() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_completed_character_system_leaf()
    )

    registry, leaf_registry, result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        consumption_id="v5_23_8_auto_select_leaf_consumption",
        consumed_at="2026-06-05T17:09:00+00:00",
    )

    assert result.consumed is True
    assert result.requested_leaf_task_ids == [leaf_task_id]
    assert result.consumed_leaf_task_ids == [leaf_task_id]

    print("PASS: leaf_result_consumption_can_auto_select_completed_owner_leaves")
    print()


def test_leaf_result_consumption_blocks_not_complete_leaf_without_mutation() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_completed_character_system_leaf()
    )

    # First consume succeeds and marks the leaf consumed.
    registry, leaf_registry, first_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_8_first_consumption",
        consumed_at="2026-06-05T17:10:00+00:00",
    )

    assert first_result.consumed is True

    # Second consume should block because the leaf is no longer complete
    # and the owner has already consumed it.
    registry, leaf_registry, second_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_8_second_consumption",
        consumed_at="2026-06-05T17:11:00+00:00",
    )

    assert second_result.consumed is False
    assert second_result.status == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED
    assert f"leaf_task_already_consumed_by_owner:{leaf_task_id}" in second_result.blocking_flags
    assert f"leaf_task_not_complete:{leaf_task_id}" in second_result.blocking_flags
    assert second_result.executes_leaf_tasks is False
    assert second_result.builds_uphill_answer is False
    assert second_result.mutates_owner_agent_state is False
    assert second_result.mutates_leaf_task_registry is False

    print("PASS: leaf_result_consumption_blocks_not_complete_leaf_without_mutation")
    print()

    assert first_result.consumed is True

    registry, leaf_registry, second_result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_8_second_consumption",
        consumed_at="2026-06-05T17:11:00+00:00",
    )

    assert second_result.consumed is False
    assert second_result.status == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED
    assert f"leaf_task_already_consumed_by_owner:{leaf_task_id}" in second_result.blocking_flags
    assert f"leaf_task_not_complete:{leaf_task_id}" in second_result.blocking_flags
    assert second_result.executes_leaf_tasks is False
    assert second_result.builds_uphill_answer is False

    print("PASS: leaf_result_consumption_blocks_not_complete_leaf_without_mutation")
    print()


def test_leaf_result_consumption_blocks_missing_owner_state() -> None:
    tree, registry, leaf_registry, story_outline, character_system, leaf_task_id = (
        prepare_completed_character_system_leaf()
    )

    empty_registry = make_objective_agent_registry()

    empty_registry, leaf_registry, result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=empty_registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=[leaf_task_id],
        consumption_id="v5_23_8_missing_owner_state_consumption",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED
    assert "missing_owner_agent_state" in result.blocking_flags
    assert result.consumes_leaf_results is False
    assert result.mutates_owner_agent_state is False
    assert result.mutates_leaf_task_registry is False

    print("PASS: leaf_result_consumption_blocks_missing_owner_state")
    print()


def test_leaf_result_consumption_blocks_missing_leaf_task() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    registry, leaf_registry, result = consume_owner_leaf_results_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        owner_node_id=character_system.objective_node_id,
        leaf_task_ids=["missing_leaf_task"],
        consumption_id="v5_23_8_missing_leaf_task_consumption",
    )

    assert result.consumed is False
    assert result.status == OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED
    assert "missing_owner_agent_state" in result.blocking_flags
    assert result.consumes_leaf_results is False
    assert result.mutates_leaf_task_registry is False

    print("PASS: leaf_result_consumption_blocks_missing_leaf_task")
    print()


if __name__ == "__main__":
    test_leaf_result_consumption_contract_exists()
    test_leaf_result_consumption_boundary_summary_states_consumption_only_rules()
    test_validate_leaf_result_consumption_inputs_accepts_completed_direct_leaf()
    test_character_system_consumes_completed_leaf_result_into_owner_state()
    test_leaf_result_consumption_can_auto_select_completed_owner_leaves()
    test_leaf_result_consumption_blocks_not_complete_leaf_without_mutation()
    test_leaf_result_consumption_blocks_missing_owner_state()
    test_leaf_result_consumption_blocks_missing_leaf_task()