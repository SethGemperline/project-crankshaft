from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_intake import (
    build_downhill_answer_cycle_context,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BLOCKED,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BUILT,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
    build_question_response_strategy_for_target_agent,
    build_question_response_strategy_from_answer_context,
    format_question_response_strategy_build_result,
    infer_question_response_strategy_decision,
    valid_question_response_strategy_decisions,
    validate_question_response_strategy_decision,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.22.1
# QUESTION RESPONSE STRATEGY CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - A child/workstream agent can choose a bounded response strategy for a
#   routed downhill question.
# - The strategy menu supports answer_from_state, ask_child_question,
#   spawn_leaf_request, ask_human, and block_needs_context.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No recursive question propagation.
# - No child question routing.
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


def prepare_routed_question_to_character_system(
    *,
    question_text: str = "What response strategy should Character System use?",
    requested_output: str = "Return a bounded strategy decision.",
    context_summary: str = "Character System should decide how to respond.",
):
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
        question_text=question_text,
        reason="V5.22.1 strategy selection test.",
        requested_output=requested_output,
        context_summary=context_summary,
        question_id="v5_22_1_strategy_question",
        created_at="2026-06-05T13:20:00+00:00",
        routed_at="2026-06-05T13:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    return tree, registry, story_outline, character_system


def test_question_response_strategy_contract_exists() -> None:
    import objective_agent_question_response_strategy

    source = inspect.getsource(objective_agent_question_response_strategy)

    assert (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION
        == "v5_22_1_question_response_strategy_contract"
    )
    assert "class ObjectiveAgentQuestionResponseStrategy" in source
    assert "class ObjectiveAgentQuestionResponseStrategyBuildResult" in source
    assert "def infer_question_response_strategy_decision" in source
    assert "def build_question_response_strategy_for_target_agent" in source
    assert "def format_question_response_strategy_build_result" in source

    print("PASS: question_response_strategy_contract_exists")
    print()


def test_strategy_decision_validator_lists_all_known_decisions() -> None:
    decisions = valid_question_response_strategy_decisions()

    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE in decisions
    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION in decisions
    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST in decisions
    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN in decisions
    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT in decisions

    assert validate_question_response_strategy_decision(
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE
    )
    assert not validate_question_response_strategy_decision("random_strategy")

    print("PASS: strategy_decision_validator_lists_all_known_decisions")
    print()


def test_character_system_strategy_defaults_to_block_when_no_state_context() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system()
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        built_at="2026-06-05T13:22:00+00:00",
    )

    assert result.built is False
    assert result.answer_context_built is True
    assert result.strategy_built is False
    assert result.decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
    )
    assert "question_response_strategy_needs_context" in result.blocking_flags
    assert result.strategy is not None
    assert result.strategy.status == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BLOCKED
    assert result.strategy.needs_more_context is True

    print("PASS: character_system_strategy_defaults_to_block_when_no_state_context")
    print(format_question_response_strategy_build_result(result))
    print()


def test_character_system_strategy_answers_from_state_when_local_summary_exists() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system()
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None

    updated_state = replace(
        state,
        local_state_summary="Character System has enough local context to answer.",
        latest_agent_artifact_ref="artifact_character_system_ready",
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        built_at="2026-06-05T13:23:00+00:00",
    )

    assert result.built is True
    assert result.strategy_built is True
    assert result.decision == (
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE
    )
    assert result.strategy is not None
    assert result.strategy.status == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BUILT
    assert result.strategy.can_answer_from_state is True
    assert result.strategy.recommended_next_action == "build_uphill_answer_packet"
    assert result.strategy.expected_result_direction == "uphill"
    assert result.blocking_flags == []

    print("PASS: character_system_strategy_answers_from_state_when_local_summary_exists")
    print()


def test_character_system_strategy_can_prefer_ask_child_question() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system(
            question_text="Ask child nodes for missing character details before answering.",
            requested_output="Use child information before answering.",
            context_summary="This may need downstream child input.",
        )
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T13:24:00+00:00",
    )

    assert result.built is True
    assert result.decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
    assert result.strategy is not None
    assert result.strategy.needs_child_question is True
    assert result.strategy.recommended_next_action == "draft_downhill_child_question_plan"
    assert len(result.strategy.proposed_child_question_targets) == 3
    assert result.blocking_flags == []

    print("PASS: character_system_strategy_can_prefer_ask_child_question")
    print()


def test_character_system_strategy_can_prefer_spawn_leaf_request() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system(
            question_text="Create a leaf task before answering this question.",
            requested_output="Draft local task work before answering.",
        )
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    )

    assert result.built is True
    assert result.decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
    assert result.strategy is not None
    assert result.strategy.needs_leaf_request is True
    assert result.strategy.proposed_leaf_request_summary
    assert result.strategy.recommended_next_action == "draft_leaf_request_plan"

    print("PASS: character_system_strategy_can_prefer_spawn_leaf_request")
    print()


def test_character_system_strategy_can_prefer_ask_human() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system(
            question_text="Ask human for intent before answering this question.",
            requested_output="Ask human.",
        )
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
    )

    assert result.built is True
    assert result.decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN
    assert result.strategy is not None
    assert result.strategy.needs_human_input is True
    assert result.strategy.proposed_human_question
    assert result.strategy.recommended_next_action == "draft_human_question"

    print("PASS: character_system_strategy_can_prefer_ask_human")
    print()


def test_strategy_inference_uses_question_content_when_no_preference() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system(
            question_text="Ask child nodes what character detail is missing.",
            requested_output="Use child information.",
            context_summary="This may need downstream child input.",
        )
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
    )

    decision = infer_question_response_strategy_decision(
        tree=tree,
        target_node_id=character_system.objective_node_id,
        answer_context=context,
    )

    assert decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION

    print("PASS: strategy_inference_uses_question_content_when_no_preference")
    print()


def test_strategy_builder_blocks_invalid_preferred_decision() -> None:
    tree, registry, story_outline, character_system = (
        prepare_routed_question_to_character_system()
    )

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="v5_22_1_strategy_question",
        preferred_decision="not_a_real_decision",
    )

    assert result.built is False
    assert result.decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
    assert "question_response_strategy_needs_context" in result.blocking_flags

    print("PASS: strategy_builder_blocks_invalid_preferred_decision")
    print()


def test_strategy_builder_blocks_missing_context() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert result.built is False
    assert (
        "missing_target_agent_state" in result.blocking_flags
        or "downhill_answer_context_not_built" in result.blocking_flags
    )

    print("PASS: strategy_builder_blocks_missing_context")
    print()


def test_strategy_builder_blocks_missing_tree_or_target() -> None:
    registry = make_objective_agent_registry()

    missing_tree = build_question_response_strategy_for_target_agent(
        tree=None,
        registry=registry,
        target_node_id="target",
    )

    assert missing_tree.built is False
    assert "missing_objective_tree" in missing_tree.blocking_flags

    tree = build_default_novel_objective_tree_static()

    missing_target = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id="missing_target",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: strategy_builder_blocks_missing_tree_or_target")
    print()


def test_v5_22_1_preserves_architecture_boundaries() -> None:
    import objective_agent_question_response_strategy

    source = inspect.getsource(objective_agent_question_response_strategy)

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
        "build_and_route_downhill_question(",
        "build_downhill_question_packet(",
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

    print("PASS: v5_22_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_question_response_strategy_contract_exists()
    test_strategy_decision_validator_lists_all_known_decisions()
    test_character_system_strategy_defaults_to_block_when_no_state_context()
    test_character_system_strategy_answers_from_state_when_local_summary_exists()
    test_character_system_strategy_can_prefer_ask_child_question()
    test_character_system_strategy_can_prefer_spawn_leaf_request()
    test_character_system_strategy_can_prefer_ask_human()
    test_strategy_inference_uses_question_content_when_no_preference()
    test_strategy_builder_blocks_invalid_preferred_decision()
    test_strategy_builder_blocks_missing_context()
    test_strategy_builder_blocks_missing_tree_or_target()
    test_v5_22_1_preserves_architecture_boundaries()

    print("ALL V5.22.1 QUESTION RESPONSE STRATEGY CONTRACT TESTS PASSED")