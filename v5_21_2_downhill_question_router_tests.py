from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
    build_downhill_question_packet,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_METADATA_KEY,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
    apply_downhill_question_packet_to_target_state,
    build_and_route_downhill_question,
    format_downhill_question_route_result,
    get_pending_downhill_questions_from_state,
    route_downhill_question_packet_to_target_agent,
    validate_downhill_question_packet_for_routing,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.2
# DOWNHILL QUESTION ROUTER TESTS
# ============================================================
#
# What this test proves:
# - A drafted downhill question can be routed into the target child agent state.
# - The child state records pending downhill questions.
# - The child is marked as needing a later answer cycle.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No child answer yet.
# - No parent answer consumption yet.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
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


def build_story_to_character_question(tree):
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    build_result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "What character-system clarification would improve the root story outline?"
        ),
        reason="Story Outline needs a more specific character-system clarification.",
        requested_output="Return one concise answer packet later.",
        context_summary="Story Outline is asking its immediate Character System child.",
        created_at="2026-06-05T11:40:00+00:00",
        question_id="v5_21_2_story_to_character_question",
    )

    assert build_result.built is True
    assert build_result.packet is not None

    return story_outline, character_system, build_result.packet


def test_downhill_question_router_contract_exists() -> None:
    import objective_agent_downhill_question_router

    source = inspect.getsource(objective_agent_downhill_question_router)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        == "v5_21_2_downhill_question_router"
    )
    assert "class ObjectiveAgentDownhillQuestionRouteResult" in source
    assert "def validate_downhill_question_packet_for_routing" in source
    assert "def route_downhill_question_packet_to_target_agent" in source
    assert "def build_and_route_downhill_question" in source
    assert "def format_downhill_question_route_result" in source

    print("PASS: downhill_question_router_contract_exists")
    print()


def test_validate_downhill_question_packet_for_routing_accepts_drafted_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)

    blockers = validate_downhill_question_packet_for_routing(packet)

    assert blockers == []

    invalid_status = replace(packet, status="answered_already")
    assert "downhill_question_not_drafted" in (
        validate_downhill_question_packet_for_routing(invalid_status)
    )

    invalid_direction = replace(packet, expected_answer_direction="sideways")
    assert "expected_answer_direction_not_uphill" in (
        validate_downhill_question_packet_for_routing(invalid_direction)
    )

    invalid_target = replace(packet, target_is_immediate_child=False)
    assert "target_not_immediate_child" in (
        validate_downhill_question_packet_for_routing(invalid_target)
    )

    print("PASS: validate_downhill_question_packet_for_routing_accepts_drafted_packet")
    print()


def test_story_outline_routes_question_to_character_system_agent_state() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=packet,
        routed_at="2026-06-05T11:41:00+00:00",
    )

    assert result.routed is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
    assert result.source_node_label == "Story Outline"
    assert result.target_node_label == "Character System"
    assert result.question_id == packet.question_id
    assert result.question_packet_valid is True
    assert result.target_agent_id
    assert result.target_status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.pending_question_count == 1
    assert result.question_already_pending is False
    assert result.target_state_updated is True
    assert result.node_metadata_refreshed is True
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["downhill_question_router_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
    )
    assert state.metadata["downhill_question_route_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED
    )
    assert state.metadata["downhill_question_pending_count"] == 1
    assert state.metadata["latest_downhill_question_id"] == packet.question_id
    assert state.metadata["needs_downhill_answer_cycle"] is True
    assert state.metadata["expected_answer_direction"] == "uphill"
    assert state.metadata["does_not_answer_question_yet"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    pending = get_pending_downhill_questions_from_state(state)

    assert len(pending) == 1
    assert pending[0]["question_id"] == packet.question_id
    assert pending[0]["route_version"] == OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
    assert pending[0]["route_status"] == OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED
    assert pending[0]["answer_status"] == "pending_answer"

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["downhill_question_router_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
    )
    assert node_payload["downhill_question_route_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTE_STATUS_ROUTED
    )
    assert node_payload["downhill_question_pending_count"] == 1
    assert node_payload["latest_downhill_question_id"] == packet.question_id
    assert node_payload["needs_downhill_answer_cycle"] is True

    # Important V5.21.2 boundary: routing does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_routes_question_to_character_system_agent_state")
    print(format_downhill_question_route_result(result))
    print()


def test_build_and_route_downhill_question_wrapper_routes_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_text="What should Character System clarify for Story Outline?",
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_id="v5_21_2_wrapper_question",
        created_at="2026-06-05T11:42:00+00:00",
        routed_at="2026-06-05T11:43:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True
    assert route_result.question_id == "v5_21_2_wrapper_question"

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["latest_downhill_question_id"] == (
        "v5_21_2_wrapper_question"
    )

    print("PASS: build_and_route_downhill_question_wrapper_routes_packet")
    print()


def test_routing_same_question_twice_is_idempotent_pending_count() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)
    registry = make_objective_agent_registry()

    registry, first = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=packet,
        routed_at="2026-06-05T11:44:00+00:00",
    )

    registry, second = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=packet,
        routed_at="2026-06-05T11:45:00+00:00",
    )

    assert first.routed is True
    assert first.pending_question_count == 1
    assert first.question_already_pending is False

    assert second.routed is True
    assert second.pending_question_count == 1
    assert second.question_already_pending is True

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert len(get_pending_downhill_questions_from_state(state)) == 1

    print("PASS: routing_same_question_twice_is_idempotent_pending_count")
    print()


def test_apply_downhill_question_packet_to_target_state_appends_pending_question() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)
    registry = make_objective_agent_registry()

    registry, binding = make_objective_agent_registry(), None

    # Use router path to acquire a real state shape, then test helper directly.
    registry, routed = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=packet,
        routed_at="2026-06-05T11:46:00+00:00",
    )

    assert routed.routed is True

    state = routed.updated_state

    assert state is not None

    new_packet = replace(
        packet,
        question_id="v5_21_2_second_question",
        question_text="Second pending question.",
    )

    updated_state, already_pending = apply_downhill_question_packet_to_target_state(
        state=state,
        packet=new_packet,
        routed_at="2026-06-05T11:47:00+00:00",
    )

    assert already_pending is False

    pending = get_pending_downhill_questions_from_state(updated_state)

    assert len(pending) == 2
    assert pending[-1]["question_id"] == "v5_21_2_second_question"
    assert updated_state.metadata["downhill_question_pending_count"] == 2
    assert updated_state.metadata["latest_downhill_question_id"] == (
        "v5_21_2_second_question"
    )

    print("PASS: apply_downhill_question_packet_to_target_state_appends_pending_question")
    print()


def test_router_blocks_invalid_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)
    registry = make_objective_agent_registry()

    invalid_packet = replace(
        packet,
        status="not_drafted",
    )

    registry, result = route_downhill_question_packet_to_target_agent(
        tree=tree,
        registry=registry,
        packet=invalid_packet,
    )

    assert result.routed is False
    assert "downhill_question_not_drafted" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: router_blocks_invalid_packet")
    print()


def test_router_blocks_target_no_longer_current_immediate_child() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline, character_system, packet = build_story_to_character_question(tree)
    registry = make_objective_agent_registry()

    original_children = list(story_outline.child_objective_node_ids)
    story_outline.child_objective_node_ids = [
        child_id
        for child_id in story_outline.child_objective_node_ids
        if child_id != character_system.objective_node_id
    ]

    try:
        registry, result = route_downhill_question_packet_to_target_agent(
            tree=tree,
            registry=registry,
            packet=packet,
        )

        assert result.routed is False
        assert "target_not_current_immediate_child" in result.blocking_flags
        assert registry.states_by_node_id == {}

    finally:
        story_outline.child_objective_node_ids = original_children

    print("PASS: router_blocks_target_no_longer_current_immediate_child")
    print()


def test_wrapper_blocks_when_question_build_fails() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=story_outline.objective_node_id,
        target_node_id=protagonist.objective_node_id,
        question_text="This skips Character System and should fail.",
    )

    assert build_result.built is False
    assert "target_not_immediate_child" in build_result.blocking_flags
    assert route_result.routed is False
    assert (
        "target_not_immediate_child" in route_result.blocking_flags
        or "downhill_question_build_failed" in route_result.blocking_flags
    )
    assert registry.states_by_node_id == {}

    print("PASS: wrapper_blocks_when_question_build_fails")
    print()


def test_v5_21_2_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_question_router

    source = inspect.getsource(objective_agent_downhill_question_router)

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
        "produce_downhill_answer",
        "consume_downhill_answer",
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

    print("PASS: v5_21_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_downhill_question_router_contract_exists()
    test_validate_downhill_question_packet_for_routing_accepts_drafted_packet()
    test_story_outline_routes_question_to_character_system_agent_state()
    test_build_and_route_downhill_question_wrapper_routes_packet()
    test_routing_same_question_twice_is_idempotent_pending_count()
    test_apply_downhill_question_packet_to_target_state_appends_pending_question()
    test_router_blocks_invalid_packet()
    test_router_blocks_target_no_longer_current_immediate_child()
    test_wrapper_blocks_when_question_build_fails()
    test_v5_21_2_preserves_architecture_boundaries()

    print("ALL V5.21.2 DOWNHILL QUESTION ROUTER TESTS PASSED")