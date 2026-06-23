from __future__ import annotations

import inspect

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_COMPARISON,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_GAP_CHECK,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_REVISION_REQUEST,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
    build_downhill_question_packet,
    format_downhill_question_build_result,
    format_downhill_question_packet,
    validate_downhill_question_kind,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.1
# DOWNHILL QUESTION CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - A parent/higher node can draft a structured question to an immediate child.
# - Questions move downhill, answers are expected uphill.
# - The contract blocks non-immediate-child targets.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No question routing yet.
# - No child answer yet.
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


def test_downhill_question_contract_exists() -> None:
    import objective_agent_downhill_question

    source = inspect.getsource(objective_agent_downhill_question)

    assert (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
        == "v5_21_1_downhill_question_contract"
    )
    assert "class ObjectiveAgentDownhillQuestionPacket" in source
    assert "class ObjectiveAgentDownhillQuestionBuildResult" in source
    assert "def build_downhill_question_packet" in source
    assert "def format_downhill_question_packet" in source
    assert "def format_downhill_question_build_result" in source

    print("PASS: downhill_question_contract_exists")
    print()


def test_question_kind_validator_allows_known_kinds() -> None:
    assert validate_downhill_question_kind(
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION
    )
    assert validate_downhill_question_kind(
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_COMPARISON
    )
    assert validate_downhill_question_kind(
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_GAP_CHECK
    )
    assert validate_downhill_question_kind(
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_REVISION_REQUEST
    )
    assert not validate_downhill_question_kind("random_question_kind")

    print("PASS: question_kind_validator_allows_known_kinds")
    print()


def test_story_outline_can_ask_character_system_downhill_question() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "How should the protagonist and antagonist pressures be adjusted "
            "to better support the central story arc?"
        ),
        reason=(
            "Story Outline consumed the Character System workstream packet but "
            "needs a clearer comparison of opposing pressures."
        ),
        requested_output=(
            "Return a concise answer packet comparing protagonist pressure and "
            "antagonist pressure, with one recommended adjustment."
        ),
        context_summary=(
            "Story Outline is asking only its immediate Character System "
            "workstream child. Character System may use its own local state."
        ),
        created_at="2026-06-05T11:20:00+00:00",
        question_id="v5_21_1_story_to_character_question",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
    assert result.source_node_label == "Story Outline"
    assert result.target_node_label == "Character System"
    assert result.question_id == "v5_21_1_story_to_character_question"
    assert result.question_kind == OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION
    assert result.source_family_resolved is True
    assert result.source_has_children is True
    assert result.target_is_immediate_child is True
    assert result.blocking_flags == []

    packet = result.packet

    assert packet is not None
    assert packet.status == OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED
    assert packet.source_node_id == story_outline.objective_node_id
    assert packet.target_node_id == character_system.objective_node_id
    assert packet.target_is_immediate_child is True
    assert packet.expected_answer_direction == "uphill"
    assert packet.routing_required is True
    assert packet.answer_required is True
    assert packet.reason
    assert packet.requested_output
    assert packet.context_summary
    assert packet.source_depth == 0
    assert packet.target_depth == 1
    assert "parent" in packet.source_family_role_labels

    # Important V5.21.1 boundary: contract build does not mutate tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_can_ask_character_system_downhill_question")
    print(format_downhill_question_build_result(result))
    print()


def test_character_system_can_ask_protagonist_downhill_question() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=character_system.objective_node_id,
        target_node_id=protagonist.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_GAP_CHECK,
        question_text="What unresolved wound detail is still missing from your arc seed?",
        requested_output="Return one missing detail and why it matters.",
        created_at="2026-06-05T11:21:00+00:00",
    )

    assert result.built is True
    assert result.source_node_label == "Character System"
    assert result.target_node_label == "Protagonist"
    assert result.target_is_immediate_child is True
    assert result.packet is not None
    assert result.packet.expected_answer_direction == "uphill"

    print("PASS: character_system_can_ask_protagonist_downhill_question")
    print()


def test_downhill_question_blocks_non_immediate_descendant_target() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    protagonist = find_node_by_label(tree, "Protagonist")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=protagonist.objective_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text="This should not be allowed directly.",
    )

    assert result.built is False
    assert result.source_family_resolved is True
    assert result.source_has_children is True
    assert result.target_is_immediate_child is False
    assert "target_not_immediate_child" in result.blocking_flags

    print("PASS: downhill_question_blocks_non_immediate_descendant_target")
    print()


def test_downhill_question_blocks_sibling_target() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    plot_structure = find_node_by_label(tree, "Plot and Chapter Structure")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=character_system.objective_node_id,
        target_node_id=plot_structure.objective_node_id,
        question_text="Sibling targeting should not be allowed by downhill contract.",
    )

    assert result.built is False
    assert "target_not_immediate_child" in result.blocking_flags

    print("PASS: downhill_question_blocks_sibling_target")
    print()


def test_downhill_question_blocks_missing_question_text() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_text="",
    )

    assert result.built is False
    assert "missing_question_text" in result.blocking_flags

    print("PASS: downhill_question_blocks_missing_question_text")
    print()


def test_downhill_question_blocks_invalid_question_kind() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_kind="invalid_kind",
        question_text="Question text is present.",
    )

    assert result.built is False
    assert "invalid_question_kind" in result.blocking_flags

    print("PASS: downhill_question_blocks_invalid_question_kind")
    print()


def test_downhill_question_blocks_missing_source_or_target() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")

    missing_source = build_downhill_question_packet(
        tree=tree,
        source_node_id="missing_source",
        target_node_id=story_outline.objective_node_id,
        question_text="Question text.",
    )

    assert missing_source.built is False
    assert "source_node_missing" in missing_source.blocking_flags

    missing_target = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id="missing_target",
        question_text="Question text.",
    )

    assert missing_target.built is False
    assert "target_node_missing" in missing_target.blocking_flags

    print("PASS: downhill_question_blocks_missing_source_or_target")
    print()


def test_downhill_question_blocks_missing_tree() -> None:
    result = build_downhill_question_packet(
        tree=None,
        source_node_id="source",
        target_node_id="target",
        question_text="Question text.",
    )

    assert result.built is False
    assert "missing_objective_tree" in result.blocking_flags

    print("PASS: downhill_question_blocks_missing_tree")
    print()


def test_downhill_question_formatters_include_question_direction() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")

    result = build_downhill_question_packet(
        tree=tree,
        source_node_id=story_outline.objective_node_id,
        target_node_id=character_system.objective_node_id,
        question_text="What should be clarified?",
        created_at="2026-06-05T11:22:00+00:00",
    )

    assert result.built is True
    assert result.packet is not None

    packet_text = format_downhill_question_packet(result.packet)
    result_text = format_downhill_question_build_result(result)

    assert "DOWNHILL QUESTION PACKET" in packet_text
    assert "Expected answer direction: uphill" in packet_text
    assert "Routing required: True" in packet_text
    assert "Answer required: True" in packet_text
    assert "DOWNHILL QUESTION BUILD RESULT" in result_text
    assert "Target is immediate child: True" in result_text

    print("PASS: downhill_question_formatters_include_question_direction")
    print()


def test_v5_21_1_preserves_architecture_boundaries() -> None:
    import objective_agent_downhill_question

    source = inspect.getsource(objective_agent_downhill_question)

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

    print("PASS: v5_21_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_downhill_question_contract_exists()
    test_question_kind_validator_allows_known_kinds()
    test_story_outline_can_ask_character_system_downhill_question()
    test_character_system_can_ask_protagonist_downhill_question()
    test_downhill_question_blocks_non_immediate_descendant_target()
    test_downhill_question_blocks_sibling_target()
    test_downhill_question_blocks_missing_question_text()
    test_downhill_question_blocks_invalid_question_kind()
    test_downhill_question_blocks_missing_source_or_target()
    test_downhill_question_blocks_missing_tree()
    test_downhill_question_formatters_include_question_direction()
    test_v5_21_1_preserves_architecture_boundaries()

    print("ALL V5.21.1 DOWNHILL QUESTION CONTRACT TESTS PASSED")