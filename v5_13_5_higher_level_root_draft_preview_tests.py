from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
    build_higher_synthesis_packet_from_tree,
    build_higher_synthesis_root_draft_preview_from_packet,
    build_higher_synthesis_root_draft_preview_from_tree,
    format_higher_synthesis_root_draft_preview,
    validate_higher_synthesis_root_draft_preview,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.5
# HIGHER-LEVEL ROOT DRAFT PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Turn a validated V5.13.4 higher synthesis packet into a root-facing
#   draft preview.
# - Prove multiple workstream artifacts produce one higher-level preview.
#
# Boundary:
# - No AI call.
# - No root artifact attachment.
# - No question capture.
# - No Node Chat.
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
        artifact_id=f"artifact_{marker}_v5_13_5",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} contributes a distinct higher-level synthesis "
            f"role for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} preserved fact one.",
            f"{workstream.label} preserved fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance question that must not interrupt root preview."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Carry this workstream into the root-facing preview."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_5",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_5",
        metadata={
            "v5_13_5_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_5",
        notes="V5.13.5 root draft preview fixture.",
        attached_at="2026-05-30T00:05:00+00:00",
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


def test_root_draft_preview_contract_exists() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    assert (
        HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION
        == "v5_13_5_higher_level_root_draft_preview"
    )
    assert "class HigherSynthesisRootDraftPreview" in source
    assert "def build_higher_synthesis_root_draft_preview_from_packet" in source
    assert "def validate_higher_synthesis_root_draft_preview" in source
    assert "def format_higher_synthesis_root_draft_preview" in source

    print("PASS: root_draft_preview_contract_exists")
    print()


def test_ready_packet_builds_root_facing_draft_preview() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_root_preview_v5_13_5",
        created_at="2026-05-30T00:10:00+00:00",
    )

    preview = build_higher_synthesis_root_draft_preview_from_packet(
        packet,
        preview_id="preview_root_v5_13_5",
        created_at="2026-05-30T00:15:00+00:00",
    )

    assert preview.version == HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION
    assert preview.built is True
    assert preview.status == HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY
    assert preview.source_packet_id == "packet_root_preview_v5_13_5"
    assert packet.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert preview.ready_for_operator_review is True
    assert preview.question_interruption_required is False
    assert len(preview.workstream_sections) == 3
    assert len(preview.integrated_root_outline) >= 4

    validation = validate_higher_synthesis_root_draft_preview(preview)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: ready_packet_builds_root_facing_draft_preview")
    print()


def test_root_preview_preserves_workstream_identity_and_carried_facts() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    preview = build_higher_synthesis_root_draft_preview_from_tree(
        tree=tree,
        packet_id="packet_identity_v5_13_5",
        preview_id="preview_identity_v5_13_5",
        created_at="2026-05-30T00:15:00+00:00",
    )

    labels = {
        section["workstream_label"]
        for section in preview.workstream_sections
    }

    assert labels == {
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
    }

    assert any(
        fact.startswith("Story Foundation:")
        for fact in preview.carried_forward_facts
    )
    assert any(
        fact.startswith("Character System:")
        for fact in preview.carried_forward_facts
    )
    assert any(
        fact.startswith("Plot and Chapter Structure:")
        for fact in preview.carried_forward_facts
    )

    print("PASS: root_preview_preserves_workstream_identity_and_carried_facts")
    print()


def test_root_preview_formatter_is_readable_and_zero_interruption() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    preview = build_higher_synthesis_root_draft_preview_from_tree(
        tree=tree,
        packet_id="packet_format_v5_13_5",
        preview_id="preview_format_v5_13_5",
        created_at="2026-05-30T00:15:00+00:00",
    )

    formatted = format_higher_synthesis_root_draft_preview(preview)

    assert "V5.13.5 HIGHER-LEVEL ROOT DRAFT PREVIEW" in formatted
    assert "Ready for Operator Review: True" in formatted
    assert "Question Interruption Required: False" in formatted
    assert "WORKSTREAM SECTIONS" in formatted
    assert "- Story Foundation" in formatted
    assert "- Character System" in formatted
    assert "- Plot and Chapter Structure" in formatted
    assert "INTEGRATED ROOT OUTLINE" in formatted
    assert "Setting and World Context: not yet available" in formatted
    assert "Draft and Review Pipeline: not yet available" in formatted
    assert "Optional maintenance question" not in formatted
    assert "does not call AI" in formatted

    print("PASS: root_preview_formatter_is_readable_and_zero_interruption")
    print()


def test_invalid_packet_blocks_root_preview_without_questions() -> None:
    tree = build_default_novel_objective_tree()

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_invalid_v5_13_5",
        created_at="2026-05-30T00:10:00+00:00",
    )

    preview = build_higher_synthesis_root_draft_preview_from_packet(
        packet,
        preview_id="preview_blocked_v5_13_5",
        created_at="2026-05-30T00:15:00+00:00",
    )

    assert preview.built is False
    assert preview.status == "blocked"
    assert preview.question_interruption_required is False
    assert "missing_workstream_inputs" in preview.blocking_flags

    print("PASS: invalid_packet_blocks_root_preview_without_questions")
    print()


def test_root_preview_preserves_no_execution_boundary() -> None:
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

    print("PASS: root_preview_preserves_no_execution_boundary")
    print()

def test_insufficient_packet_blocks_root_preview_even_with_some_inputs() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")

    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="packet_two_inputs_v5_13_5",
        created_at="2026-05-30T00:10:00+00:00",
    )

    preview = build_higher_synthesis_root_draft_preview_from_packet(
        packet,
        preview_id="preview_two_inputs_blocked_v5_13_5",
        created_at="2026-05-30T00:15:00+00:00",
    )

    assert packet.ready_for_higher_level_draft_preview is False
    assert preview.built is False
    assert preview.status == "blocked"
    assert preview.ready_for_operator_review is False
    assert preview.question_interruption_required is False
    assert (
        "higher_synthesis_packet_not_ready_for_root_preview"
        in preview.blocking_flags
    )

    print("PASS: insufficient_packet_blocks_root_preview_even_with_some_inputs")
    print()

def main() -> None:
    test_root_draft_preview_contract_exists()
    test_ready_packet_builds_root_facing_draft_preview()
    test_root_preview_preserves_workstream_identity_and_carried_facts()
    test_root_preview_formatter_is_readable_and_zero_interruption()
    test_invalid_packet_blocks_root_preview_without_questions()
    test_insufficient_packet_blocks_root_preview_even_with_some_inputs()
    test_root_preview_preserves_no_execution_boundary()

    print("=" * 80)
    print("ALL V5.13.5 HIGHER-LEVEL ROOT DRAFT PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()