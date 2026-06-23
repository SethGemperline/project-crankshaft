from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    apply_downhill_answer_packet_to_child_state,
    build_deterministic_downhill_answer_packet,
    build_downhill_answer_packet_for_target_agent,
    format_downhill_answer_build_result,
    format_downhill_answer_packet,
    mark_pending_downhill_question_answered,
    validate_downhill_answer_context_for_answer_packet,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_intake import (
    build_downhill_answer_cycle_context,
    prepare_downhill_question_answer_context_for_target_agent,
)
from objective_agent_downhill_question_router import (
    build_and_route_downhill_question,
    get_pending_downhill_questions_from_state,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.4
# CHILD DOWNHILL QUESTION ANSWER PACKET TESTS
# ============================================================
#
# What this test proves:
# - A child/workstream agent can build an uphill answer packet for a routed
#   downhill question.
# - The pending question is marked answered on child state.
# - The answer packet is stored for later parent consumption.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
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


def prepare_answer_ready_character_system():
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
        question_text="What answer should Character System send uphill?",
        reason="Story Outline needs the Character System to clarify its workstream packet.",
        requested_output="Return one concise uphill answer packet.",
        context_summary="Character System should answer from its own bounded local state.",
        question_id="v5_21_4_story_to_character_question",
        created_at="2026-06-05T12:20:00+00:00",
        routed_at="2026-06-05T12:21:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    registry, intake_result = prepare_downhill_question_answer_context_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        built_at="2026-06-05T12:22:00+00:00",
        applied_at="2026-06-05T12:23:00+00:00",
    )

    assert intake_result.applied is True

    return tree, registry, story_outline, character_system, build_result, route_result, intake_result


def test_downhill_answer_contract_exists() -> None:
    import objective_agent_downhill_answer

    source = inspect.getsource(objective_agent_downhill_answer)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
        == "v5_21_4_child_downhill_question_answer_packet"
    )
    assert "class ObjectiveAgentDownhillAnswerPacket" in source
    assert "class ObjectiveAgentDownhillAnswerBuildResult" in source
    assert "def build_deterministic_downhill_answer_packet" in source
    assert "def build_downhill_answer_packet_for_target_agent" in source
    assert "def format_downhill_answer_packet" in source
    assert "def format_downhill_answer_build_result" in source

    print("PASS: downhill_answer_contract_exists")
    print()


def test_validate_downhill_answer_context_for_answer_packet_accepts_ready_context() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert context.built is True
    assert validate_downhill_answer_context_for_answer_packet(context) == []

    invalid_direction = replace(context, expected_answer_direction="sideways")
    assert "expected_answer_direction_not_uphill" in (
        validate_downhill_answer_context_for_answer_packet(invalid_direction)
    )

    invalid_required = replace(context, answer_required=False)
    assert "answer_not_required" in (
        validate_downhill_answer_context_for_answer_packet(invalid_required)
    )

    print("PASS: validate_downhill_answer_context_for_answer_packet_accepts_ready_context")
    print()


def test_deterministic_downhill_answer_packet_builds_from_context() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        built_at="2026-06-05T12:24:00+00:00",
    )

    packet = build_deterministic_downhill_answer_packet(
        context=context,
        created_at="2026-06-05T12:25:00+00:00",
        answer_packet_id="v5_21_4_answer_packet",
    )

    assert packet.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert packet.answer_packet_id == "v5_21_4_answer_packet"
    assert packet.packet_kind == OBJECTIVE_AGENT_DOWNHILL_ANSWER_PACKET_KIND
    assert packet.status == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert packet.question_id == "v5_21_4_story_to_character_question"
    assert packet.source_node_label == "Story Outline"
    assert packet.target_node_label == "Character System"
    assert packet.source_question_direction == "downhill"
    assert packet.answer_direction == "uphill"
    assert packet.answer_text
    assert packet.answer_summary
    assert packet.confidence == 0.8
    assert packet.blocking_flags == []

    print("PASS: deterministic_downhill_answer_packet_builds_from_context")
    print(format_downhill_answer_packet(packet))
    print()


def test_character_system_builds_uphill_answer_packet_and_marks_question_answered() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )
    structure_before = child_ids_snapshot(tree)

    registry, result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        answer_packet_id="v5_21_4_character_answer_packet",
        built_at="2026-06-05T12:26:00+00:00",
        answered_at="2026-06-05T12:27:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert result.question_id == "v5_21_4_story_to_character_question"
    assert result.answer_packet_id == "v5_21_4_character_answer_packet"
    assert result.source_node_label == "Story Outline"
    assert result.target_node_label == "Character System"
    assert result.answer_context_built is True
    assert result.answer_packet_built is True
    assert result.target_state_updated is True
    assert result.pending_question_marked_answered is True
    assert result.node_metadata_refreshed is True
    assert result.target_agent_id
    assert result.target_status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.answer_direction == "uphill"
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.metadata["downhill_answer_version"] == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert state.metadata["downhill_answer_status"] == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert state.metadata["latest_downhill_answer_packet_id"] == "v5_21_4_character_answer_packet"
    assert state.metadata["latest_answered_downhill_question_id"] == (
        "v5_21_4_story_to_character_question"
    )
    assert state.metadata["downhill_answer_packet_count"] == 1
    assert state.metadata["pending_downhill_answer_count"] == 0
    assert state.metadata["needs_downhill_answer_cycle"] is False
    assert state.metadata["answer_direction"] == "uphill"
    assert state.metadata["does_not_consume_answer_at_parent_yet"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    pending = get_pending_downhill_questions_from_state(state)

    assert len(pending) == 1
    assert pending[0]["question_id"] == "v5_21_4_story_to_character_question"
    assert pending[0]["answer_status"] == "answered"
    assert pending[0]["answer_packet_id"] == "v5_21_4_character_answer_packet"

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["downhill_answer_version"] == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert node_payload["downhill_answer_status"] == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert node_payload["latest_downhill_answer_packet_id"] == (
        "v5_21_4_character_answer_packet"
    )
    assert node_payload["latest_answered_downhill_question_id"] == (
        "v5_21_4_story_to_character_question"
    )
    assert node_payload["downhill_answer_packet_count"] == 1
    assert node_payload["pending_downhill_answer_count"] == 0

    assert result.answer_context is not None
    assert result.answer_packet is not None
    assert result.updated_state is not None

    # Important V5.21.4 boundary: answer packet build does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_builds_uphill_answer_packet_and_marks_question_answered")
    print(format_downhill_answer_build_result(result))
    print()


def test_mark_pending_downhill_question_answered_updates_matching_payload() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )
    packet = build_deterministic_downhill_answer_packet(
        context=context,
        answer_packet_id="v5_21_4_mark_helper_packet",
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    updated_pending, marked = mark_pending_downhill_question_answered(
        state=state,
        answer_packet=packet,
        answered_at="2026-06-05T12:28:00+00:00",
    )

    assert marked is True
    assert len(updated_pending) == 1
    assert updated_pending[0]["answer_status"] == "answered"
    assert updated_pending[0]["answer_packet_id"] == "v5_21_4_mark_helper_packet"

    print("PASS: mark_pending_downhill_question_answered_updates_matching_payload")
    print()


def test_apply_downhill_answer_packet_to_child_state_stores_answer_payload() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )

    context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )
    packet = build_deterministic_downhill_answer_packet(
        context=context,
        answer_packet_id="v5_21_4_apply_helper_packet",
    )

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    updated_state, marked = apply_downhill_answer_packet_to_child_state(
        state=state,
        answer_packet=packet,
        answered_at="2026-06-05T12:29:00+00:00",
    )

    assert marked is True
    assert updated_state.metadata["latest_downhill_answer_packet_id"] == (
        "v5_21_4_apply_helper_packet"
    )
    assert updated_state.metadata["downhill_answer_packet_count"] == 1
    assert updated_state.metadata["pending_downhill_answer_count"] == 0
    assert updated_state.metadata["needs_downhill_answer_cycle"] is False
    assert len(updated_state.metadata["downhill_answer_packets"]) == 1

    print("PASS: apply_downhill_answer_packet_to_child_state_stores_answer_payload")
    print()


def test_answer_packet_blocks_without_pending_question_context() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
    )

    assert result.built is False
    assert (
        "missing_target_agent_state" in result.blocking_flags
        or "downhill_answer_context_not_built" in result.blocking_flags
    )

    print("PASS: answer_packet_blocks_without_pending_question_context")
    print()


def test_answer_packet_blocks_selected_question_not_pending() -> None:
    tree, registry, story_outline, character_system, build_result, route_result, intake_result = (
        prepare_answer_ready_character_system()
    )

    registry, result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        selected_question_id="missing_question_id",
    )

    assert result.built is False
    assert "selected_question_not_pending_or_routable" in result.blocking_flags

    print("PASS: answer_packet_blocks_selected_question_not_pending")
    print()


def test_v5_21_4_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_answer

    source = inspect.getsource(objective_agent_downhill_answer)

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

    print("PASS: v5_21_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_downhill_answer_contract_exists()
    test_validate_downhill_answer_context_for_answer_packet_accepts_ready_context()
    test_deterministic_downhill_answer_packet_builds_from_context()
    test_character_system_builds_uphill_answer_packet_and_marks_question_answered()
    test_mark_pending_downhill_question_answered_updates_matching_payload()
    test_apply_downhill_answer_packet_to_child_state_stores_answer_payload()
    test_answer_packet_blocks_without_pending_question_context()
    test_answer_packet_blocks_selected_question_not_pending()
    test_v5_21_4_preserves_architecture_boundaries()

    print("ALL V5.21.4 CHILD DOWNHILL QUESTION ANSWER PACKET TESTS PASSED")