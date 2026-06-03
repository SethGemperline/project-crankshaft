from __future__ import annotations

import inspect

from level_synthesis import (
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BLOCKED,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT,
    build_parent_workstream_synthesis_artifact_from_immediate_sources,
    format_parent_workstream_synthesis_artifact_build_result,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.3
# PARENT / WORKSTREAM SYNTHESIS ARTIFACT BUILDER TESTS
# ============================================================
#
# Purpose:
# - Prove a selected parent/workstream can build a real parent artifact
#   from immediate child sources gathered by V5.14.2.
# - Prove the artifact contains relationship structure, parent-level decisions,
#   immediate-child provenance, and no-skipped-level metadata.
# - Prove root/workstream synthesis is blocked when intermediate levels are
#   missing.
# - Prove artifact building does not attach automatically.
#
# Boundary:
# - No AI call.
# - No automatic artifact attachment.
# - No root synthesis generation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No question capture.
# - No UI wiring.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def mark_child_output_accepted(
    tree,
    label: str,
    marker: str,
    *,
    accepted_at: str = "2026-06-02T08:00:00+00:00",
):
    node = find_node_by_label(tree, label)

    node.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "source_kind": "accepted_child_output_source",
        "child_output_source_id": f"child_output_{marker}",
        "acceptance_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        "synthesis_ready": True,
        "parent_ready_summary": f"{label} accepted output summary for {marker}.",
        "accepted_facts": [
            f"{label} accepted fact for {marker}.",
        ],
        "accepted_at": accepted_at,
    }

    return node


def mark_character_system_children_ready(tree) -> None:
    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")


def test_parent_workstream_artifact_builder_contract_exists() -> None:
    import level_synthesis

    source = inspect.getsource(level_synthesis)

    assert (
        LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
        == "v5_14_3_parent_workstream_synthesis_artifact_builder"
    )
    assert "class LevelSynthesisParentArtifactBuildResult" in source
    assert (
        "def build_parent_workstream_synthesis_artifact_from_immediate_sources"
        in source
    )
    assert "def format_parent_workstream_synthesis_artifact_build_result" in source

    print("PASS: parent_workstream_artifact_builder_contract_exists")
    print()


def test_character_system_builds_real_parent_artifact_from_immediate_children() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact_id="artifact_character_system_v5_14_3",
        operator_approval_ref="operator_review_pending_character_system_v5_14_3",
        created_at="2026-06-02T09:00:00+00:00",
        synthesis_notes="Test synthesis should produce relationship structure.",
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT
    assert result.objective_label == "Character System"
    assert result.source_count == 3
    assert result.source_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True
    assert result.no_skipped_levels is True
    assert result.attached_to_objective_tree is False
    assert result.requires_operator_approval is True
    assert result.blocking_flags == []

    artifact = result.artifact
    assert artifact is not None
    assert artifact.artifact_id == "artifact_character_system_v5_14_3"
    assert artifact.owner_objective_node_id == character_system.objective_node_id
    assert artifact.artifact_type == "V5.14 Parent/Workstream Synthesis Artifact"

    assert "Relationship / interaction structure" in artifact.integrated_summary
    assert "protagonist" in artifact.integrated_summary.lower()
    assert "antagonist" in artifact.integrated_summary.lower()
    assert "supporting cast" in artifact.integrated_summary.lower()
    assert "not as three isolated profiles" in artifact.integrated_summary
    assert "Raw descendant flattening was rejected" in artifact.integrated_summary

    assert artifact.unresolved_questions == []
    assert artifact.revision_requests == []
    assert len(artifact.source_child_packet_refs) >= 3

    assert artifact.metadata["level_synthesis_version"] == (
        LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
    )
    assert artifact.metadata["immediate_child_only"] is True
    assert artifact.metadata["raw_descendant_flattening_rejected"] is True
    assert artifact.metadata["no_skipped_levels"] is True
    assert artifact.metadata["relationship_structure_present"] is True
    assert artifact.metadata["parent_level_decisions_present"] is True
    assert artifact.metadata["requires_operator_approval"] is True
    assert artifact.metadata["attached_to_objective_tree"] is False

    # Builder does not attach automatically.
    assert (
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
        not in character_system.metadata
    )

    formatted = format_parent_workstream_synthesis_artifact_build_result(result)
    assert "V5.14.3 PARENT / WORKSTREAM SYNTHESIS ARTIFACT BUILDER" in formatted
    assert "Character System" in formatted
    assert "Relationship / interaction structure" in formatted

    print("PASS: character_system_builds_real_parent_artifact_from_immediate_children")
    print(formatted)
    print()


def test_root_parent_artifact_builder_blocks_when_workstreams_missing() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    root = find_node_by_label(tree, "Story Outline")

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=root.objective_node_id,
        artifact_id="artifact_root_should_not_build_v5_14_3",
        created_at="2026-06-02T09:00:00+00:00",
    )

    assert result.built is False
    assert result.status == LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BLOCKED
    assert result.artifact is None
    assert result.objective_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert result.source_count == 0
    assert result.no_skipped_levels is False
    assert "immediate_child_sources_not_ready" in result.blocking_flags
    assert "skipped_level_sources_blocked" in result.blocking_flags
    assert any(
        flag.startswith("skipped_level_blocked:")
        for flag in result.blocking_flags
    )

    print("PASS: root_parent_artifact_builder_blocks_when_workstreams_missing")
    print(format_parent_workstream_synthesis_artifact_build_result(result))
    print()


def test_built_artifact_can_be_operator_attached_after_review() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact_id="artifact_character_system_attach_after_review_v5_14_3",
        operator_approval_ref="operator_review_pending_character_system_attach_v5_14_3",
        created_at="2026-06-02T09:00:00+00:00",
    )

    assert result.built is True
    assert result.artifact is not None

    assert (
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
        not in character_system.metadata
    )

    attach_result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact=result.artifact,
        operator_approval_ref="operator_approved_character_system_attach_v5_14_3",
        notes="V5.14.3 explicit operator attachment test.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert attach_result.attached is True
    assert (
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
        in character_system.metadata
    )

    latest_payload = character_system.metadata[
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
    ]

    assert latest_payload["artifact_id"] == (
        "artifact_character_system_attach_after_review_v5_14_3"
    )
    assert latest_payload["operator_approval_ref"] == (
        "operator_approved_character_system_attach_v5_14_3"
    )

    print("PASS: built_artifact_can_be_operator_attached_after_review")
    print(attach_result.message)
    print()


def test_builder_creates_generic_parent_level_relationship_structure() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(tree, "Premise and Genre", "premise")
    mark_child_output_accepted(tree, "Reader Promise and Tone", "reader_promise_tone")
    mark_child_output_accepted(tree, "Theme and Central Question", "theme_question")

    story_foundation = find_node_by_label(tree, "Story Foundation")

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=story_foundation.objective_node_id,
        artifact_id="artifact_story_foundation_v5_14_3",
        created_at="2026-06-02T09:00:00+00:00",
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT
    assert result.source_count == 3

    artifact = result.artifact
    assert artifact is not None
    assert "Relationship / interaction structure" in artifact.integrated_summary
    assert "Premise and Genre" in artifact.integrated_summary
    assert "Reader Promise and Tone" in artifact.integrated_summary
    assert "Theme and Central Question" in artifact.integrated_summary
    assert "parent/workstream is now represented by a single synthesized artifact" in (
        artifact.integrated_summary
    )
    assert "Raw descendant flattening was rejected" in artifact.integrated_summary

    print("PASS: builder_creates_generic_parent_level_relationship_structure")
    print(format_parent_workstream_synthesis_artifact_build_result(result))
    print()


if __name__ == "__main__":
    test_parent_workstream_artifact_builder_contract_exists()
    test_character_system_builds_real_parent_artifact_from_immediate_children()
    test_root_parent_artifact_builder_blocks_when_workstreams_missing()
    test_built_artifact_can_be_operator_attached_after_review()
    test_builder_creates_generic_parent_level_relationship_structure()

    print("ALL V5.14.3 PARENT WORKSTREAM SYNTHESIS ARTIFACT BUILDER TESTS PASSED")