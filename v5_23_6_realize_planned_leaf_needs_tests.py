from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    build_leaf_need_plan_for_target_agent,
)
from objective_agent_leaf_need_realization import (
    OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED,
    OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_REALIZED,
    OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION,
    format_planned_leaf_need_realization_result,
    objective_agent_leaf_need_realization_boundary_summary,
    realize_planned_leaf_needs_one_layer,
    validate_planned_leaf_need_realization_inputs,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
    get_direct_leaf_tasks_for_agent,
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
# PROJECT CRANKSHAFT V5.23.6
# REALIZE PLANNED LEAF NEEDS TESTS
# ============================================================
#
# What this test proves:
# - A V5.22.3 planned leaf need can become a real pending leaf task record.
# - The leaf task is registered in the leaf registry.
# - The owning ObjectiveAgent state receives the direct leaf task ref.
# - Ownership stays local: parent nodes do not consume raw descendant leaves.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No leaf task execution.
# - No leaf result artifact creation.
# - No leaf result consumption.
# - No child question routing.
# - No answer generation.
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


def prepare_character_system_leaf_need_plan():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "Create local leaf work before answering the character-system question."
        ),
        reason="V5.23.6 needs planned leaf realization.",
        requested_output="Realize one pending direct leaf task.",
        context_summary="Character System should create bounded local leaf work.",
        question_id="v5_23_6_leaf_realization_parent_question",
        created_at="2026-06-05T16:20:00+00:00",
        routed_at="2026-06-05T16:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_6_leaf_realization_parent_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T16:22:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None

    plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_23_6_leaf_realization_parent_question",
        plan_id="v5_23_6_character_system_leaf_need_plan",
        built_at="2026-06-05T16:23:00+00:00",
    )

    assert plan_result.built is True
    assert plan_result.plan is not None
    assert plan_result.plan.planned_leaf_count == 1

    return tree, registry, story_outline, character_system, plan_result.plan


def test_leaf_need_realization_contract_exists() -> None:
    import objective_agent_leaf_need_realization

    source = inspect.getsource(objective_agent_leaf_need_realization)

    assert (
        OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION
        == "v5_23_6_realize_planned_leaf_needs"
    )
    assert "class ObjectiveAgentPlannedLeafNeedRealizationRecord" in source
    assert "class ObjectiveAgentPlannedLeafNeedRealizationResult" in source
    assert "def validate_planned_leaf_need_realization_inputs" in source
    assert "def realize_planned_leaf_needs_one_layer" in source
    assert "def format_planned_leaf_need_realization_result" in source
    assert "def objective_agent_leaf_need_realization_boundary_summary" in source

    print("PASS: leaf_need_realization_contract_exists")
    print()


def test_leaf_need_realization_boundary_summary_states_realization_only_rules() -> None:
    summary = objective_agent_leaf_need_realization_boundary_summary()
    text = "\n".join(summary)

    assert "realizes planned leaf needs" in text
    assert "requires a V5.23.5 leaf preview" in text
    assert "ObjectiveAgentLeafRequestDraft" in text
    assert "existing V5.17.6 leaf request bridge" in text
    assert "registers leaf tasks" in text
    assert "attaches leaf task refs" in text
    assert "belongs directly to the agent that planned it" in text
    assert "does not execute leaf tasks" in text
    assert "does not create leaf result artifacts" in text
    assert "does not consume leaf results" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not start recursive execution" in text
    assert "No live AI/provider call" in text
    assert "No Artificial Judgment" in text

    print("PASS: leaf_need_realization_boundary_summary_states_realization_only_rules")
    print()


def test_validate_planned_leaf_need_realization_inputs_accepts_built_plan() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )
    leaf_registry = make_objective_agent_leaf_task_registry()

    blockers = validate_planned_leaf_need_realization_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=plan,
    )

    assert blockers == []

    invalid_version = replace(plan, version="wrong_version")

    assert "invalid_leaf_need_plan_version" in (
        validate_planned_leaf_need_realization_inputs(
            tree=tree,
            agent_registry=registry,
            leaf_registry=leaf_registry,
            plan=invalid_version,
        )
    )

    missing_leaf_registry = validate_planned_leaf_need_realization_inputs(
        tree=tree,
        agent_registry=registry,
        leaf_registry=None,
        plan=plan,
    )

    assert "missing_leaf_task_registry" in missing_leaf_registry

    print("PASS: validate_planned_leaf_need_realization_inputs_accepts_built_plan")
    print()


def test_character_system_realizes_planned_leaf_need_into_pending_direct_leaf_record() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )
    leaf_registry = make_objective_agent_leaf_task_registry()

    structure_before = child_ids_snapshot(tree)
    agent_registry_state_count_before = len(registry.states_by_node_id)
    leaf_registry_task_count_before = len(leaf_registry.leaf_tasks_by_id)

    owner_state_before = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert owner_state_before is not None
    assert owner_state_before.agent_id == plan.source_agent_id
    assert owner_state_before.leaf_task_refs == []

    registry, leaf_registry, result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=plan,
        realization_id="v5_23_6_character_leaf_need_realization",
        preview_report_id="v5_23_6_character_leaf_need_preview_for_realization",
        created_at="2026-06-05T16:24:00+00:00",
        refreshed_at="2026-06-05T16:25:00+00:00",
    )

    owner_state_after = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert result.realized is True
    assert result.version == OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_VERSION
    assert result.status == OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_REALIZED
    assert result.realization_id == "v5_23_6_character_leaf_need_realization"
    assert result.source_node_label == "Character System"
    assert result.source_agent_id == plan.source_agent_id
    assert result.plan_id == "v5_23_6_character_system_leaf_need_plan"
    assert result.plan_version == OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION
    assert result.parent_question_id == "v5_23_6_leaf_realization_parent_question"
    assert result.preview_built is True

    assert result.planned_leaf_need_count == 1
    assert result.attempted_leaf_count == 1
    assert result.realized_leaf_count == 1
    assert result.blocked_leaf_count == 0
    assert len(result.created_leaf_task_ids) == 1
    assert len(result.realization_records) == 1

    assert result.agent_registry_state_count_before == agent_registry_state_count_before
    assert result.agent_registry_state_count_after == agent_registry_state_count_before
    assert result.leaf_registry_task_count_before == leaf_registry_task_count_before
    assert result.leaf_registry_task_count_after == leaf_registry_task_count_before + 1
    assert result.owner_leaf_ref_count_before == 0
    assert result.owner_leaf_ref_count_after == 1
    assert result.node_metadata_refreshed is True
    assert result.agent_registry_valid is True
    assert result.leaf_registry_valid is True

    record = result.realization_records[0]

    assert record.realization_attempted is True
    assert record.realized is True
    assert record.owner_agent_id == plan.source_agent_id
    assert record.owner_node_id == character_system.objective_node_id
    assert record.owner_node_label == "Character System"
    assert record.leaf_task_id in result.created_leaf_task_ids
    assert record.leaf_registered is True
    assert record.leaf_ref_attached is True
    assert record.bridge_record is not None
    assert record.blocking_flags == []

    leaf_task_id = result.created_leaf_task_ids[0]

    assert leaf_task_id in leaf_registry.leaf_tasks_by_id

    leaf_task = leaf_registry.leaf_tasks_by_id[leaf_task_id]

    assert leaf_task.version == OBJECTIVE_AGENT_LEAF_TASK_VERSION
    assert leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED
    assert leaf_task.owner_agent_id == plan.source_agent_id
    assert leaf_task.owner_node_id == character_system.objective_node_id
    assert leaf_task.owner_node_label == "Character System"
    assert leaf_task.instruction
    assert leaf_task.expected_artifact_type
    assert leaf_task.metadata["direct_owner_agent_id"] == plan.source_agent_id
    assert leaf_task.metadata["direct_owner_node_id"] == character_system.objective_node_id
    assert leaf_task.metadata["does_not_create_objective_tree_node"] is True
    assert leaf_task.metadata["does_not_create_runtime_task"] is True
    assert leaf_task.metadata["does_not_execute_leaf"] is True

    direct_leaves = get_direct_leaf_tasks_for_agent(
        leaf_registry,
        plan.source_agent_id,
    )

    assert len(direct_leaves) == 1
    assert direct_leaves[0].leaf_task_id == leaf_task_id

    assert owner_state_after is not None
    assert owner_state_after.leaf_task_refs == [leaf_task_id]
    assert owner_state_after.consumed_leaf_task_refs == []

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    assert node_payload["agent_id"] == plan.source_agent_id
    assert node_payload["direct_leaf_count"] == 1
    assert node_payload["consumed_leaf_count"] == 0

    # V5.23.6 intended mutations.
    assert result.realizes_leaf_tasks is True
    assert result.creates_leaf_task_records is True
    assert result.mutates_leaf_task_registry is True
    assert result.attaches_leaf_refs_to_agent_state is True

    # V5.23.6 protected boundaries.
    assert result.executes_leaf_tasks is False
    assert result.creates_leaf_result_artifacts is False
    assert result.consumes_leaf_results is False
    assert result.routes_child_questions is False
    assert result.builds_uphill_answer is False
    assert result.consumes_uphill_answer_at_parent is False
    assert result.mutates_runtime_topology is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.calls_live_provider is False
    assert result.judgment_control_enabled is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_realizes_planned_leaf_need_into_pending_direct_leaf_record")
    print(format_planned_leaf_need_realization_result(result))
    print()


def test_planned_leaf_need_realization_blocks_invalid_preview_without_mutation() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )
    leaf_registry = make_objective_agent_leaf_task_registry()

    changed_leaf_needs = list(plan.planned_leaf_needs)
    changed_leaf_needs[0] = replace(
        changed_leaf_needs[0],
        leaf_instruction="",
    )

    invalid_plan = replace(
        plan,
        planned_leaf_needs=changed_leaf_needs,
    )

    structure_before = child_ids_snapshot(tree)
    leaf_registry_count_before = len(leaf_registry.leaf_tasks_by_id)

    registry, leaf_registry, result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=invalid_plan,
        realization_id="v5_23_6_invalid_leaf_realization",
        created_at="2026-06-05T16:26:00+00:00",
    )

    assert result.realized is False
    assert result.status == OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED
    assert result.preview_built is False
    assert "missing_leaf_instruction" in result.blocking_flags
    assert result.attempted_leaf_count == 0
    assert result.realized_leaf_count == 0
    assert result.realizes_leaf_tasks is False
    assert result.creates_leaf_task_records is False
    assert result.attaches_leaf_refs_to_agent_state is False
    assert len(leaf_registry.leaf_tasks_by_id) == leaf_registry_count_before
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: planned_leaf_need_realization_blocks_invalid_preview_without_mutation")
    print()


def test_planned_leaf_need_realization_blocks_missing_owner_agent_state() -> None:
    tree, registry, story_outline, character_system, plan = (
        prepare_character_system_leaf_need_plan()
    )
    leaf_registry = make_objective_agent_leaf_task_registry()

    empty_registry = make_objective_agent_registry()

    empty_registry, leaf_registry, result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=empty_registry,
        leaf_registry=leaf_registry,
        plan=plan,
        realization_id="v5_23_6_missing_owner_state_realization",
        created_at="2026-06-05T16:27:00+00:00",
    )

    assert result.realized is False
    assert result.status == OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED
    assert "missing_owner_agent_state" in result.blocking_flags
    assert result.realizes_leaf_tasks is False
    assert result.creates_leaf_task_records is False
    assert result.attaches_leaf_refs_to_agent_state is False
    assert len(leaf_registry.leaf_tasks_by_id) == 0

    print("PASS: planned_leaf_need_realization_blocks_missing_owner_agent_state")
    print()


def test_planned_leaf_need_realization_blocks_missing_plan() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    registry, leaf_registry, result = realize_planned_leaf_needs_one_layer(
        tree=tree,
        agent_registry=registry,
        leaf_registry=leaf_registry,
        plan=None,
        realization_id="v5_23_6_missing_plan_realization",
    )

    assert result.realized is False
    assert result.status == OBJECTIVE_AGENT_LEAF_NEED_REALIZATION_STATUS_BLOCKED
    assert "missing_leaf_need_plan" in result.blocking_flags
    assert result.realizes_leaf_tasks is False
    assert result.creates_leaf_task_records is False
    assert result.attaches_leaf_refs_to_agent_state is False

    print("PASS: planned_leaf_need_realization_blocks_missing_plan")
    print()


if __name__ == "__main__":
    test_leaf_need_realization_contract_exists()
    test_leaf_need_realization_boundary_summary_states_realization_only_rules()
    test_validate_planned_leaf_need_realization_inputs_accepts_built_plan()
    test_character_system_realizes_planned_leaf_need_into_pending_direct_leaf_record()
    test_planned_leaf_need_realization_blocks_invalid_preview_without_mutation()
    test_planned_leaf_need_realization_blocks_missing_owner_agent_state()
    test_planned_leaf_need_realization_blocks_missing_plan()