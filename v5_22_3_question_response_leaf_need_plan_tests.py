from __future__ import annotations

import inspect

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND,
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    build_leaf_need_plan_for_target_agent,
    build_leaf_need_plan_from_strategy,
    build_planned_leaf_need_from_strategy,
    format_leaf_need_plan_build_result,
    validate_strategy_for_leaf_need_plan,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.22.3
# QUESTION RESPONSE LEAF NEED PLAN TESTS
# ============================================================
#
# What this test proves:
# - A spawn_leaf_request strategy can become a non-executing leaf need plan.
# - The plan describes bounded local work needed before answering uphill.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No leaf task creation.
# - No leaf task execution.
# - No recursive question execution.
# - No question routing.
# - No answer generation.
# - No parent answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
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


def prepare_character_system_spawn_leaf_strategy():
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
        question_text="Create a local leaf task before answering this character-system question.",
        reason="V5.22.3 needs a spawn_leaf_request strategy.",
        requested_output="Draft local task work before answering.",
        context_summary="This may need bounded local leaf work.",
        question_id="v5_22_3_leaf_strategy_question",
        created_at="2026-06-05T14:00:00+00:00",
        routed_at="2026-06-05T14:01:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_3_leaf_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T14:02:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None
    assert strategy_result.decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    )

    return tree, registry, story_outline, character_system, strategy_result


def test_leaf_need_plan_contract_exists() -> None:
    import objective_agent_leaf_need_plan

    source = inspect.getsource(objective_agent_leaf_need_plan)

    assert (
        OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION
        == "v5_22_3_question_response_leaf_need_plan"
    )
    assert "class ObjectiveAgentPlannedLeafNeed" in source
    assert "class ObjectiveAgentLeafNeedPlan" in source
    assert "class ObjectiveAgentLeafNeedPlanBuildResult" in source
    assert "def build_leaf_need_plan_for_target_agent" in source
    assert "def format_leaf_need_plan_build_result" in source

    print("PASS: leaf_need_plan_contract_exists")
    print()


def test_validate_strategy_for_leaf_need_plan_accepts_spawn_leaf_strategy() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_spawn_leaf_strategy()
    )

    blockers = validate_strategy_for_leaf_need_plan(
        strategy_result.strategy,
    )

    assert blockers == []

    answer_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_3_leaf_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    )

    assert answer_strategy_result.strategy is not None

    blocked = validate_strategy_for_leaf_need_plan(
        answer_strategy_result.strategy,
    )

    assert "strategy_decision_not_spawn_leaf_request" in blocked

    print("PASS: validate_strategy_for_leaf_need_plan_accepts_spawn_leaf_strategy")
    print()


def test_character_system_builds_leaf_need_plan() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_spawn_leaf_strategy()
    )
    structure_before = child_ids_snapshot(tree)

    result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_3_leaf_strategy_question",
        plan_id="v5_22_3_character_system_leaf_need_plan",
        built_at="2026-06-05T14:03:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION
    assert result.source_node_label == "Character System"
    assert result.parent_question_id == "v5_22_3_leaf_strategy_question"
    assert result.plan_id == "v5_22_3_character_system_leaf_need_plan"
    assert result.strategy_decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    )
    assert result.strategy_built is True
    assert result.leaf_need_plan_built is True
    assert result.planned_leaf_count == 1
    assert result.registry_valid is True
    assert result.blocking_flags == []

    plan = result.plan

    assert plan is not None
    assert plan.built is True
    assert plan.plan_kind == OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND
    assert plan.status == OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED
    assert plan.source_node_label == "Character System"
    assert plan.planned_leaf_count == 1
    assert plan.execute_required_later is True
    assert plan.leaf_realization_required_later is True
    assert plan.expected_result_direction == "local_then_uphill"

    leaf = plan.planned_leaf_needs[0]

    assert leaf.planned_leaf_id
    assert leaf.source_node_id == character_system.objective_node_id
    assert leaf.source_node_label == "Character System"
    assert leaf.parent_question_id == "v5_22_3_leaf_strategy_question"
    assert leaf.parent_source_node_label == "Story Outline"
    assert leaf.leaf_summary
    assert leaf.leaf_instruction
    assert leaf.expected_artifact_kind == "local_question_support_artifact"
    assert leaf.execute_required_later is True
    assert leaf.artifact_required_for_answer is True
    assert leaf.expected_result_direction == "local_then_uphill"
    assert leaf.blocking_flags == []

    # Important V5.22.3 boundary: planning does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_builds_leaf_need_plan")
    print(format_leaf_need_plan_build_result(result))
    print()


def test_build_leaf_need_plan_from_strategy_directly_preserves_strategy_fields() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_spawn_leaf_strategy()
    )

    plan = build_leaf_need_plan_from_strategy(
        tree=tree,
        strategy=strategy_result.strategy,
        plan_id="v5_22_3_direct_leaf_plan",
        built_at="2026-06-05T14:04:00+00:00",
    )

    assert plan.built is True
    assert plan.plan_id == "v5_22_3_direct_leaf_plan"
    assert plan.strategy_id == strategy_result.strategy_id
    assert plan.strategy_decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    )
    assert plan.parent_question_id == strategy_result.question_id
    assert plan.parent_source_node_label == "Story Outline"
    assert plan.planned_leaf_count == 1

    print("PASS: build_leaf_need_plan_from_strategy_directly_preserves_strategy_fields")
    print()


def test_planned_leaf_need_builder_uses_strategy_question() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_spawn_leaf_strategy()
    )

    leaf = build_planned_leaf_need_from_strategy(
        strategy=strategy_result.strategy,
        planned_leaf_id="v5_22_3_planned_leaf_need",
    )

    assert leaf.planned_leaf_id == "v5_22_3_planned_leaf_need"
    assert leaf.source_node_label == "Character System"
    assert leaf.parent_question_id == "v5_22_3_leaf_strategy_question"
    assert leaf.parent_source_node_label == "Story Outline"
    assert "v5_22_3_leaf_strategy_question" in leaf.leaf_instruction
    assert leaf.expected_artifact_kind == "local_question_support_artifact"
    assert leaf.blocking_flags == []

    print("PASS: planned_leaf_need_builder_uses_strategy_question")
    print()


def test_leaf_need_plan_blocks_non_leaf_strategy() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_spawn_leaf_strategy()
    )

    answer_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_3_leaf_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    )

    assert answer_strategy_result.strategy is not None

    plan = build_leaf_need_plan_from_strategy(
        tree=tree,
        strategy=answer_strategy_result.strategy,
    )

    assert plan.built is False
    assert plan.status == OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_BLOCKED
    assert "strategy_decision_not_spawn_leaf_request" in plan.blocking_flags

    print("PASS: leaf_need_plan_blocks_non_leaf_strategy")
    print()


def test_leaf_need_plan_builder_blocks_missing_context() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert result.built is False
    assert (
        "missing_target_agent_state" in result.blocking_flags
        or "downhill_answer_context_not_built" in result.blocking_flags
        or "question_response_strategy_not_built" in result.blocking_flags
    )

    print("PASS: leaf_need_plan_builder_blocks_missing_context")
    print()


def test_leaf_need_plan_builder_blocks_missing_tree_or_target() -> None:
    registry = make_objective_agent_registry()

    missing_tree = build_leaf_need_plan_for_target_agent(
        tree=None,
        registry=registry,
        target_node_id="target",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    tree = build_default_novel_objective_tree_static()

    missing_target = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id="missing_target",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: leaf_need_plan_builder_blocks_missing_tree_or_target")
    print()


def test_v5_22_3_preserves_architecture_boundaries() -> None:
    import objective_agent_leaf_need_plan

    source = inspect.getsource(objective_agent_leaf_need_plan)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "run_higher_root_workstream_consumption_cycle(",
        "build_root_output_artifact_for_higher_node(",
        "build_downhill_answer_packet_for_target_agent(",
        "consume_downhill_answer_packet_at_parent(",
        "route_downhill_question_packet_to_target_agent(",
        "build_and_route_downhill_question(",
        "build_downhill_question_packet(",
        "build_child_agent_leaf_task_request_from_decision(",
        "realize_agent_chosen_leaf_request(",
        "cosine_similarity",
        "from embedding",
        "import embedding",
        "get_embedding",
        "build_embedding",
        "import requests",
        "from requests",
        "requests.get(",
        "requests.post(",
        "requests.request(",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_22_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_leaf_need_plan_contract_exists()
    test_validate_strategy_for_leaf_need_plan_accepts_spawn_leaf_strategy()
    test_character_system_builds_leaf_need_plan()
    test_build_leaf_need_plan_from_strategy_directly_preserves_strategy_fields()
    test_planned_leaf_need_builder_uses_strategy_question()
    test_leaf_need_plan_blocks_non_leaf_strategy()
    test_leaf_need_plan_builder_blocks_missing_context()
    test_leaf_need_plan_builder_blocks_missing_tree_or_target()
    test_v5_22_3_preserves_architecture_boundaries()

    print("ALL V5.22.3 QUESTION RESPONSE LEAF NEED PLAN TESTS PASSED")