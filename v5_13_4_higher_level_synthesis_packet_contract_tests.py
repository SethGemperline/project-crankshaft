from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_INSUFFICIENT_INPUTS,
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    HIGHER_SYNTHESIS_PACKET_VERSION,
    build_higher_synthesis_packet_from_tree,
    format_higher_synthesis_packet,
    validate_higher_synthesis_packet,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.4
# HIGHER-LEVEL SYNTHESIS PACKET CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Gather preserved workstream parent artifacts into one higher-level packet.
# - Prove the packet preserves workstream identity and source artifact refs.
# - Prepare V5.13.5 root/higher-level draft preview.
#
# Boundary:
# - No AI call.
# - No root draft generation.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_parent_artifact(workstream, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"artifact_{marker}_v5_13_4",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Synthesis Artifact",
        integrated_summary=(
            f"{workstream.label} provides preserved parent-level material "
            f"for higher synthesis marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} accepted fact A for higher synthesis.",
            f"{workstream.label} accepted fact B for higher synthesis.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Maintenance-only optional question that must not interrupt packet building."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Carry this workstream upward into root preview."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_4",
        created_at="2026-05-29T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_4",
        metadata={
            "v5_13_4_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_4",
        notes="V5.13.4 higher synthesis packet fixture.",
        attached_at="2026-05-29T00:05:00+00:00",
    )

    assert result.attached is True
    return workstream, artifact, result


def attach_three_workstream_artifacts(tree):
    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )


def test_higher_synthesis_packet_contract_exists() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    assert (
        HIGHER_SYNTHESIS_PACKET_VERSION
        == "v5_13_4_higher_level_synthesis_packet_contract"
    )
    assert "class HigherSynthesisPacketInput" in source
    assert "class HigherSynthesisPacket" in source
    assert "def build_higher_synthesis_packet_from_tree" in source
    assert "def validate_higher_synthesis_packet" in source
    assert "def format_higher_synthesis_packet" in source

    print("PASS: higher_synthesis_packet_contract_exists")
    print()


def test_clean_tree_builds_not_ready_packet_without_questions() -> None:
    tree = build_default_novel_objective_tree()

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_clean_tree_v5_13_4",
        created_at="2026-05-29T00:10:00+00:00",
    )

    assert packet.version == HIGHER_SYNTHESIS_PACKET_VERSION
    assert packet.built is True
    assert packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_INSUFFICIENT_INPUTS
    assert packet.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert packet.available_input_count == 0
    assert packet.total_workstream_count == 5
    assert packet.ready_for_higher_level_draft_preview is False
    assert packet.question_interruption_required is False
    assert packet.workstream_inputs == []

    validation = validate_higher_synthesis_packet(packet)

    assert validation.is_valid is False
    assert "missing_workstream_inputs" in validation.blocking_flags
    assert "question_interruption_required" not in validation.blocking_flags

    print("PASS: clean_tree_builds_not_ready_packet_without_questions")
    print()


def test_three_workstream_artifacts_build_ready_higher_synthesis_packet() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_three_workstreams_v5_13_4",
        created_at="2026-05-29T00:10:00+00:00",
    )

    assert packet.built is True
    assert packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    assert packet.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert packet.available_input_count == 3
    assert packet.missing_input_count == 2
    assert packet.ready_for_higher_level_draft_preview is True
    assert packet.question_interruption_required is False

    labels = {item.workstream_label for item in packet.workstream_inputs}

    assert labels == {
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
    }

    for item in packet.workstream_inputs:
        assert item.latest_artifact_id
        assert item.integrated_summary
        assert item.accepted_facts
        assert item.source_child_packet_refs

    validation = validate_higher_synthesis_packet(packet)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: three_workstream_artifacts_build_ready_higher_synthesis_packet")
    print()


def test_packet_preserves_distinct_workstream_identity_instead_of_flattening() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_identity_v5_13_4",
        created_at="2026-05-29T00:10:00+00:00",
    )

    by_label = {
        item.workstream_label: item
        for item in packet.workstream_inputs
    }

    assert by_label["Story Foundation"].latest_artifact_id == (
        "artifact_story_foundation_v5_13_4"
    )
    assert by_label["Character System"].latest_artifact_id == (
        "artifact_character_system_v5_13_4"
    )
    assert by_label["Plot and Chapter Structure"].latest_artifact_id == (
        "artifact_plot_structure_v5_13_4"
    )

    assert "Do not flatten all inputs into one anonymous blob." in (
        packet.synthesis_instructions
    )

    print("PASS: packet_preserves_distinct_workstream_identity_instead_of_flattening")
    print()


def test_packet_formatter_shows_ready_state_and_omits_question_noise() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_format_v5_13_4",
        created_at="2026-05-29T00:10:00+00:00",
    )

    formatted = format_higher_synthesis_packet(packet)

    assert "V5.13.4 HIGHER-LEVEL SYNTHESIS PACKET" in formatted
    assert "Status: ready_for_higher_level_draft_preview" in formatted
    assert "Available Workstream Inputs: 3/5" in formatted
    assert "Ready for Higher-Level Draft Preview: True" in formatted
    assert "Question Interruption Required: False" in formatted
    assert "- Story Foundation" in formatted
    assert "- Character System" in formatted
    assert "- Plot and Chapter Structure" in formatted
    assert "Setting and World Context" in formatted
    assert "Draft and Review Pipeline" in formatted
    assert "Maintenance-only optional question" not in formatted

    print("PASS: packet_formatter_shows_ready_state_and_omits_question_noise")
    print()


def test_higher_synthesis_packet_preserves_no_execution_boundary() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    forbidden = [
        "build_parent_synthesis_artifact_from_packet(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: higher_synthesis_packet_preserves_no_execution_boundary")
    print()


def main() -> None:
    test_higher_synthesis_packet_contract_exists()
    test_clean_tree_builds_not_ready_packet_without_questions()
    test_three_workstream_artifacts_build_ready_higher_synthesis_packet()
    test_packet_preserves_distinct_workstream_identity_instead_of_flattening()
    test_packet_formatter_shows_ready_state_and_omits_question_noise()
    test_higher_synthesis_packet_preserves_no_execution_boundary()

    print("=" * 80)
    print("ALL V5.13.4 HIGHER-LEVEL SYNTHESIS PACKET CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()