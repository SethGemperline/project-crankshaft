from __future__ import annotations

import inspect
from dataclasses import replace

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY, OBJECTIVE_AGENT_STATUS_READY
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    build_downhill_answer_packet_for_target_agent,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED,
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
    answer_packet_from_child_state,
    apply_downhill_answer_to_parent_state,
    build_consumed_downhill_answer_record,
    consume_downhill_answer_packet_at_parent,
    format_downhill_answer_consumption_result,
    mark_child_answer_packet_consumed_by_parent,
    validate_downhill_answer_packet_for_parent_consumption,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_intake import (
    prepare_downhill_question_answer_context_for_target_agent,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.5
# PARENT DOWNHILL ANSWER CONSUMPTION TESTS
# ============================================================
#
# What this test proves:
# - A parent/higher node can consume a child/workstream answer packet.
# - The child answer packet is marked consumed by the parent.
# - The parent state records the consumed clarification answer.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No new question generation.
# - No new answer generation outside V5.21.4 packet creation.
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


def prepare_answer_packet_ready_for_parent():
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
        question_text="What clarification answer should Character System return?",
        reason="Story Outline needs a clarification answer.",
        requested_output="Return one concise answer packet.",
        context_summary="Character System should answer from its bounded local state.",
        question_id="v5_21_5_story_to_character_question",
        created_at="2026-06-05T12:40:00+00:00",
        routed_at="2026-06-05T12:41:00+00:00",
    )

    assert build_result.built is True
    assert route_result.routed is True

    registry, intake_result = prepare_downhill_question_answer_context_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        built_at="2026-06-05T12:42:00+00:00",
        applied_at="2026-06-05T12:43:00+00:00",
    )

    assert intake_result.applied is True

    registry, answer_result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=character_system.objective_node_id,
        answer_packet_id="v5_21_5_character_answer_packet",
        built_at="2026-06-05T12:44:00+00:00",
        answered_at="2026-06-05T12:45:00+00:00",
    )

    assert answer_result.built is True

    return tree, registry, story_outline, character_system, answer_result


def test_downhill_answer_consumption_contract_exists() -> None:
    import objective_agent_downhill_answer_consumption

    source = inspect.getsource(objective_agent_downhill_answer_consumption)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
        == "v5_21_5_parent_downhill_answer_consumption"
    )
    assert "class ObjectiveAgentConsumedDownhillAnswerRecord" in source
    assert "class ObjectiveAgentDownhillAnswerConsumptionResult" in source
    assert "def answer_packet_from_child_state" in source
    assert "def consume_downhill_answer_packet_at_parent" in source
    assert "def format_downhill_answer_consumption_result" in source

    print("PASS: downhill_answer_consumption_contract_exists")
    print()


def test_answer_packet_from_child_state_reads_latest_packet_payload() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    packet = answer_packet_from_child_state(child_state)

    assert packet is not None
    assert packet.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    assert packet.status == OBJECTIVE_AGENT_DOWNHILL_ANSWER_STATUS_BUILT
    assert packet.answer_packet_id == "v5_21_5_character_answer_packet"
    assert packet.question_id == "v5_21_5_story_to_character_question"
    assert packet.source_node_id == story_outline.objective_node_id
    assert packet.target_node_id == character_system.objective_node_id
    assert packet.answer_direction == "uphill"

    print("PASS: answer_packet_from_child_state_reads_latest_packet_payload")
    print()


def test_validate_answer_packet_for_parent_consumption_accepts_current_immediate_child() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )
    packet = answer_packet_from_child_state(child_state)

    blockers = validate_downhill_answer_packet_for_parent_consumption(
        tree=tree,
        parent_node_id=story_outline.objective_node_id,
        child_node_id=character_system.objective_node_id,
        packet=packet,
    )

    assert blockers == []

    invalid_direction = replace(packet, answer_direction="sideways")
    assert "answer_direction_not_uphill" in (
        validate_downhill_answer_packet_for_parent_consumption(
            tree=tree,
            parent_node_id=story_outline.objective_node_id,
            child_node_id=character_system.objective_node_id,
            packet=invalid_direction,
        )
    )

    invalid_parent = replace(packet, source_node_id="wrong_parent")
    assert "answer_source_parent_mismatch" in (
        validate_downhill_answer_packet_for_parent_consumption(
            tree=tree,
            parent_node_id=story_outline.objective_node_id,
            child_node_id=character_system.objective_node_id,
            packet=invalid_parent,
        )
    )

    print("PASS: validate_answer_packet_for_parent_consumption_accepts_current_immediate_child")
    print()


def test_story_outline_consumes_character_system_downhill_answer_packet() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )
    structure_before = child_ids_snapshot(tree)

    registry, result = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id=story_outline.objective_node_id,
        child_node_id=character_system.objective_node_id,
        consumed_at="2026-06-05T12:46:00+00:00",
    )

    assert result.consumed is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
    assert result.parent_node_label == "Story Outline"
    assert result.child_node_label == "Character System"
    assert result.answer_packet_id == "v5_21_5_character_answer_packet"
    assert result.question_id == "v5_21_5_story_to_character_question"
    assert result.answer_packet_valid is True
    assert result.child_is_immediate_child is True
    assert result.parent_agent_id
    assert result.child_agent_id
    assert result.parent_status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.parent_cycle_index == 1
    assert result.parent_state_updated is True
    assert result.child_state_updated is True
    assert result.parent_node_metadata_refreshed is True
    assert result.child_node_metadata_refreshed is True
    assert result.consumed_answer_count == 1
    assert result.answer_summary
    assert result.registry_valid is True
    assert result.blocking_flags == []

    parent_state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )
    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None
    assert child_state is not None

    assert parent_state.metadata["downhill_answer_consumption_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
    )
    assert parent_state.metadata["downhill_answer_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert parent_state.metadata["latest_consumed_downhill_answer_packet_id"] == (
        "v5_21_5_character_answer_packet"
    )
    assert parent_state.metadata["latest_consumed_downhill_question_id"] == (
        "v5_21_5_story_to_character_question"
    )
    assert parent_state.metadata["consumed_downhill_answer_count"] == 1
    assert parent_state.metadata["clarification_loop_answer_received"] is True
    assert parent_state.metadata["answer_direction"] == "uphill"
    assert parent_state.metadata["does_not_generate_new_answer"] is True
    assert parent_state.metadata["does_not_create_runtime_task"] is True
    assert parent_state.metadata["does_not_mutate_runtime_topology"] is True

    assert child_state.metadata["latest_downhill_answer_parent_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert child_state.metadata["latest_downhill_answer_consumed_by_parent_node_id"] == (
        story_outline.objective_node_id
    )

    parent_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert parent_payload["downhill_answer_consumption_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
    )
    assert parent_payload["downhill_answer_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert parent_payload["latest_consumed_downhill_answer_packet_id"] == (
        "v5_21_5_character_answer_packet"
    )
    assert parent_payload["consumed_downhill_answer_count"] == 1

    child_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert child_payload["latest_downhill_answer_parent_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert child_payload["latest_downhill_answer_consumed_by_parent_node_id"] == (
        story_outline.objective_node_id
    )

    assert result.answer_packet is not None
    assert result.consumed_record is not None
    assert result.updated_parent_state is not None
    assert result.updated_child_state is not None

    # Important V5.21.5 boundary: parent answer consumption does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_consumes_character_system_downhill_answer_packet")
    print(format_downhill_answer_consumption_result(result))
    print()


def test_consumed_answer_record_preserves_packet_fields() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )
    packet = answer_packet_from_child_state(child_state)

    record = build_consumed_downhill_answer_record(
        packet=packet,
        consumed_at="2026-06-05T12:47:00+00:00",
    )

    assert record.answer_packet_id == packet.answer_packet_id
    assert record.question_id == packet.question_id
    assert record.parent_node_id == story_outline.objective_node_id
    assert record.child_node_id == character_system.objective_node_id
    assert record.answer_summary == packet.answer_summary
    assert record.answer_text == packet.answer_text
    assert record.answer_direction == "uphill"
    assert record.source_question_direction == "downhill"

    print("PASS: consumed_answer_record_preserves_packet_fields")
    print()


def test_apply_answer_to_parent_state_is_idempotent_by_answer_packet_id() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )
    packet = answer_packet_from_child_state(child_state)
    record = build_consumed_downhill_answer_record(packet=packet)

    from objective_agent_registry import acquire_or_initialize_objective_agent_state_for_node

    registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=story_outline.objective_node_id,
        bind_to_node_metadata=True,
    )

    parent_state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    first = apply_downhill_answer_to_parent_state(
        parent_state=parent_state,
        record=record,
    )

    second = apply_downhill_answer_to_parent_state(
        parent_state=first,
        record=record,
    )

    assert first.metadata["consumed_downhill_answer_count"] == 1
    assert second.metadata["consumed_downhill_answer_count"] == 1
    assert len(second.metadata["consumed_downhill_answer_records"]) == 1

    print("PASS: apply_answer_to_parent_state_is_idempotent_by_answer_packet_id")
    print()


def test_mark_child_answer_packet_consumed_by_parent_updates_child_payload() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    child_state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )
    packet = answer_packet_from_child_state(child_state)

    updated_child_state = mark_child_answer_packet_consumed_by_parent(
        child_state=child_state,
        packet=packet,
        consumed_at="2026-06-05T12:48:00+00:00",
    )

    packets = updated_child_state.metadata["downhill_answer_packets"]

    assert packets[0]["parent_consumption_status"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_STATUS_CONSUMED
    )
    assert packets[0]["consumed_by_parent_node_id"] == story_outline.objective_node_id
    assert updated_child_state.metadata["latest_downhill_answer_consumed_by_parent_node_id"] == (
        story_outline.objective_node_id
    )

    print("PASS: mark_child_answer_packet_consumed_by_parent_updates_child_payload")
    print()


def test_answer_consumption_blocks_missing_child_state() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, result = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id=story_outline.objective_node_id,
        child_node_id=character_system.objective_node_id,
    )

    assert result.consumed is False
    assert "missing_child_agent_state" in result.blocking_flags

    print("PASS: answer_consumption_blocks_missing_child_state")
    print()


def test_answer_consumption_blocks_non_immediate_child() -> None:
    tree, registry, story_outline, character_system, answer_result = (
        prepare_answer_packet_ready_for_parent()
    )

    original_children = list(story_outline.child_objective_node_ids)
    story_outline.child_objective_node_ids = [
        child_id
        for child_id in story_outline.child_objective_node_ids
        if child_id != character_system.objective_node_id
    ]

    try:
        registry, result = consume_downhill_answer_packet_at_parent(
            tree=tree,
            registry=registry,
            parent_node_id=story_outline.objective_node_id,
            child_node_id=character_system.objective_node_id,
        )

        assert result.consumed is False
        assert "child_not_current_immediate_child" in result.blocking_flags

    finally:
        story_outline.child_objective_node_ids = original_children

    print("PASS: answer_consumption_blocks_non_immediate_child")
    print()


def test_answer_consumption_blocks_missing_nodes() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    missing_parent_registry, missing_parent = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
        child_node_id="missing_child",
    )

    assert missing_parent.consumed is False
    assert "parent_node_missing" in missing_parent.blocking_flags

    story_outline = find_node_by_label(tree, "Story Outline")

    missing_child_registry, missing_child = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id=story_outline.objective_node_id,
        child_node_id="missing_child",
    )

    assert missing_child.consumed is False
    assert "child_node_missing" in missing_child.blocking_flags

    print("PASS: answer_consumption_blocks_missing_nodes")
    print()


def test_v5_21_5_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_answer_consumption

    source = inspect.getsource(objective_agent_downhill_answer_consumption)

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
        "build_downhill_question_packet(",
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

    print("PASS: v5_21_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_downhill_answer_consumption_contract_exists()
    test_answer_packet_from_child_state_reads_latest_packet_payload()
    test_validate_answer_packet_for_parent_consumption_accepts_current_immediate_child()
    test_story_outline_consumes_character_system_downhill_answer_packet()
    test_consumed_answer_record_preserves_packet_fields()
    test_apply_answer_to_parent_state_is_idempotent_by_answer_packet_id()
    test_mark_child_answer_packet_consumed_by_parent_updates_child_payload()
    test_answer_consumption_blocks_missing_child_state()
    test_answer_consumption_blocks_non_immediate_child()
    test_answer_consumption_blocks_missing_nodes()
    test_v5_21_5_preserves_architecture_boundaries()

    print("ALL V5.21.5 PARENT DOWNHILL ANSWER CONSUMPTION TESTS PASSED")