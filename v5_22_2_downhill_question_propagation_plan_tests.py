from __future__ import annotations

import inspect

from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND,
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_BLOCKED,
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED,
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    build_downhill_propagation_plan_for_target_agent,
    build_downhill_propagation_plan_from_strategy,
    build_planned_child_question_from_strategy,
    format_downhill_propagation_plan_build_result,
    validate_strategy_for_downhill_propagation_plan,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.22.2
# DOWNHILL QUESTION PROPAGATION PLAN TESTS
# ============================================================
#
# What this test proves:
# - An ask_child_question strategy can become a non-executing propagation plan.
# - Character System can plan questions to its immediate children.
# - Planned questions are drafted but not routed.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No recursive question execution.
# - No question routing for planned child questions.
# - No leaf spawning.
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


def prepare_character_system_ask_child_strategy():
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
        question_text="Ask child nodes what character detail is missing before answering.",
        reason="V5.22.2 needs an ask_child_question strategy.",
        requested_output="Use child information before answering.",
        context_summary="This may need downstream child input.",
        question_id="v5_22_2_strategy_question",
        created_at="2026-06-05T13:40:00+00:00",
        routed_at="2026-06-05T13:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_2_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T13:42:00+00:00",
    )

    assert strategy_result.built is True
    assert strategy_result.strategy is not None
    assert strategy_result.decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
    )

    return tree, registry, story_outline, character_system, strategy_result


def test_downhill_propagation_plan_contract_exists() -> None:
    import objective_agent_downhill_propagation_plan

    source = inspect.getsource(objective_agent_downhill_propagation_plan)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION
        == "v5_22_2_downhill_question_propagation_plan"
    )
    assert "class ObjectiveAgentPlannedDownhillChildQuestion" in source
    assert "class ObjectiveAgentDownhillPropagationPlan" in source
    assert "class ObjectiveAgentDownhillPropagationPlanBuildResult" in source
    assert "def build_downhill_propagation_plan_for_target_agent" in source
    assert "def format_downhill_propagation_plan_build_result" in source

    print("PASS: downhill_propagation_plan_contract_exists")
    print()


def test_validate_strategy_for_downhill_propagation_plan_accepts_ask_child_strategy() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_ask_child_strategy()
    )

    blockers = validate_strategy_for_downhill_propagation_plan(
        strategy_result.strategy,
    )

    assert blockers == []

    answer_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_2_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    )

    assert answer_strategy_result.strategy is not None

    blocked = validate_strategy_for_downhill_propagation_plan(
        answer_strategy_result.strategy,
    )

    assert "strategy_decision_not_ask_child_question" in blocked

    print("PASS: validate_strategy_for_downhill_propagation_plan_accepts_ask_child_strategy")
    print()


def test_character_system_builds_propagation_plan_to_immediate_children() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_ask_child_strategy()
    )
    structure_before = child_ids_snapshot(tree)

    result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_2_strategy_question",
        plan_id="v5_22_2_character_system_plan",
        built_at="2026-06-05T13:43:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION
    assert result.source_node_label == "Character System"
    assert result.parent_question_id == "v5_22_2_strategy_question"
    assert result.plan_id == "v5_22_2_character_system_plan"
    assert result.strategy_decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
    )
    assert result.strategy_built is True
    assert result.propagation_plan_built is True
    assert result.immediate_child_count == 3
    assert result.planned_question_count == 3
    assert result.registry_valid is True
    assert result.blocking_flags == []

    plan = result.plan

    assert plan is not None
    assert plan.built is True
    assert plan.plan_kind == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND
    assert plan.status == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED
    assert plan.source_node_label == "Character System"
    assert plan.planned_question_count == 3
    assert plan.execute_required_later is True
    assert plan.routing_required_later is True
    assert plan.expected_answer_direction == "uphill"

    labels = [
        question.target_node_label
        for question in plan.planned_questions
    ]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for planned in plan.planned_questions:
        assert planned.planned_question_id
        assert planned.source_node_id == character_system.objective_node_id
        assert planned.parent_question_id == "v5_22_2_strategy_question"
        assert planned.parent_source_node_label == "Story Outline"
        assert planned.question_kind == OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION
        assert planned.question_text
        assert planned.reason
        assert planned.requested_output
        assert planned.context_summary
        assert planned.planned_packet is not None
        assert planned.planned_packet.routing_required is True
        assert planned.planned_packet.answer_required is True
        assert planned.planned_packet.expected_answer_direction == "uphill"
        assert planned.blocking_flags == []

    # Important V5.22.2 boundary: planning does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_builds_propagation_plan_to_immediate_children")
    print(format_downhill_propagation_plan_build_result(result))
    print()


def test_build_plan_from_strategy_directly_preserves_strategy_fields() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_ask_child_strategy()
    )

    plan = build_downhill_propagation_plan_from_strategy(
        tree=tree,
        strategy=strategy_result.strategy,
        plan_id="v5_22_2_direct_plan",
        built_at="2026-06-05T13:44:00+00:00",
    )

    assert plan.built is True
    assert plan.plan_id == "v5_22_2_direct_plan"
    assert plan.strategy_id == strategy_result.strategy_id
    assert plan.strategy_decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
    )
    assert plan.parent_question_id == strategy_result.question_id
    assert plan.parent_source_node_label == "Story Outline"
    assert plan.planned_question_count == 3

    print("PASS: build_plan_from_strategy_directly_preserves_strategy_fields")
    print()


def test_planned_child_question_builder_targets_one_immediate_child() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_ask_child_strategy()
    )
    protagonist = find_node_by_label(tree, "Protagonist")

    planned = build_planned_child_question_from_strategy(
        tree=tree,
        strategy=strategy_result.strategy,
        target_child_node_id=protagonist.objective_node_id,
        planned_question_id="v5_22_2_planned_protagonist_question",
        created_at="2026-06-05T13:45:00+00:00",
    )

    assert planned.planned_question_id == "v5_22_2_planned_protagonist_question"
    assert planned.source_node_label == "Character System"
    assert planned.target_node_label == "Protagonist"
    assert planned.parent_question_id == "v5_22_2_strategy_question"
    assert planned.planned_packet is not None
    assert planned.planned_packet.question_id == "v5_22_2_planned_protagonist_question"
    assert planned.planned_packet.source_node_id == character_system.objective_node_id
    assert planned.planned_packet.target_node_id == protagonist.objective_node_id
    assert planned.blocking_flags == []

    print("PASS: planned_child_question_builder_targets_one_immediate_child")
    print()


def test_propagation_plan_blocks_non_ask_child_strategy() -> None:
    tree, registry, story_outline, character_system, strategy_result = (
        prepare_character_system_ask_child_strategy()
    )

    answer_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_2_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    )

    assert answer_strategy_result.strategy is not None

    plan = build_downhill_propagation_plan_from_strategy(
        tree=tree,
        strategy=answer_strategy_result.strategy,
    )

    assert plan.built is False
    assert plan.status == OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_BLOCKED
    assert "strategy_decision_not_ask_child_question" in plan.blocking_flags

    print("PASS: propagation_plan_blocks_non_ask_child_strategy")
    print()


def test_propagation_plan_blocks_source_without_children() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=character_system.objective_node_id,
        target_node_id=supporting_cast.objective_node_id,
        question_text="Ask child nodes before answering.",
        question_id="v5_22_2_leaf_strategy_question",
    )

    assert build_result.built is True
    assert route_result.routed is True

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=supporting_cast.objective_node_id,
        selected_question_id="v5_22_2_leaf_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    )

    assert strategy_result.strategy is not None

    plan = build_downhill_propagation_plan_from_strategy(
        tree=tree,
        strategy=strategy_result.strategy,
    )

    assert plan.built is False
    assert "source_node_has_no_immediate_children" in plan.blocking_flags


def test_propagation_plan_builder_blocks_missing_context() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    result = build_downhill_propagation_plan_for_target_agent(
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

    print("PASS: propagation_plan_builder_blocks_missing_context")
    print()


def test_propagation_plan_builder_blocks_missing_tree_or_target() -> None:
    registry = make_objective_agent_registry()

    missing_tree = build_downhill_propagation_plan_for_target_agent(
        tree=None,
        registry=registry,
        target_node_id="target",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    tree = build_default_novel_objective_tree_static()

    missing_target = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id="missing_target",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: propagation_plan_builder_blocks_missing_tree_or_target")
    print()


def test_v5_22_2_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_propagation_plan

    source = inspect.getsource(objective_agent_downhill_propagation_plan)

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

    print("PASS: v5_22_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_downhill_propagation_plan_contract_exists()
    test_validate_strategy_for_downhill_propagation_plan_accepts_ask_child_strategy()
    test_character_system_builds_propagation_plan_to_immediate_children()
    test_build_plan_from_strategy_directly_preserves_strategy_fields()
    test_planned_child_question_builder_targets_one_immediate_child()
    test_propagation_plan_blocks_non_ask_child_strategy()
    test_propagation_plan_blocks_source_without_children()
    test_propagation_plan_builder_blocks_missing_context()
    test_propagation_plan_builder_blocks_missing_tree_or_target()
    test_v5_22_2_preserves_architecture_boundaries()

    print("ALL V5.22.2 DOWNHILL QUESTION PROPAGATION PLAN TESTS PASSED")