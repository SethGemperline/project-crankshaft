from __future__ import annotations

import inspect

from level_synthesis import (
    LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED,
    LEVEL_SYNTHESIS_GATHER_STATUS_READY,
    LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION,
    build_immediate_child_source_gather_result,
    format_immediate_child_source_gather_result,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.2
# IMMEDIATE CHILD SOURCE GATHERER TESTS
# ============================================================
#
# Purpose:
# - Prove selected-node source gathering uses immediate children only.
# - Prove accepted child outputs can feed parent/workstream synthesis.
# - Prove parent/workstream artifacts can feed root/higher synthesis.
# - Prove raw descendant flattening is explicitly rejected.
#
# Boundary:
# - No AI call.
# - No artifact generation.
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


def make_parent_artifact(
    node,
    marker: str,
    *,
    created_at: str = "2026-06-02T09:00:00+00:00",
) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.14.2 Parent Artifact",
        integrated_summary=(
            f"{node.label} integrates immediate child outputs for marker {marker}."
        ),
        accepted_facts=[
            f"{node.label} parent-level fact for {marker}.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=[
            "Submit this synthesized parent artifact upward.",
        ],
        source_child_packet_refs=[
            f"child_output_{marker}_source_a",
            f"child_output_{marker}_source_b",
        ],
        operator_approval_ref=f"approval_{marker}",
        created_at=created_at,
        provider_run_ref=f"provider_run_{marker}",
        metadata={
            "v5_14_2_fixture": True,
        },
    )


def attach_parent_artifact(
    tree,
    label: str,
    marker: str,
    *,
    attached_at: str = "2026-06-02T09:05:00+00:00",
):
    node = find_node_by_label(tree, label)
    artifact = make_parent_artifact(
        node,
        marker,
        created_at=attached_at,
    )

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.14.2 immediate child source gather fixture.",
        attached_at=attached_at,
    )

    assert result.attached is True

    return node, artifact, result


def test_immediate_child_source_gatherer_contract_exists() -> None:
    import level_synthesis

    source = inspect.getsource(level_synthesis)

    assert (
        LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION
        == "v5_14_2_immediate_child_source_gatherer"
    )
    assert "class LevelSynthesisGatheredImmediateChildSource" in source
    assert "class LevelSynthesisImmediateChildSourceGatherResult" in source
    assert "def build_immediate_child_source_gather_result" in source
    assert "def format_immediate_child_source_gather_result" in source

    print("PASS: immediate_child_source_gatherer_contract_exists")
    print()


def test_workstream_gathers_only_immediate_accepted_child_outputs() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    result = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_GATHER_STATUS_READY
    assert result.objective_label == "Character System"
    assert result.source_count == 3
    assert result.expected_immediate_child_count == 3
    assert result.missing_immediate_child_count == 0
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True
    assert result.no_skipped_levels is True

    source_labels = [source.child_label for source in result.gathered_sources]
    assert source_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert all(
        source.source_kind == "accepted_child_output_source"
        for source in result.gathered_sources
    )
    assert all(
        source.raw_descendant_source is False
        for source in result.gathered_sources
    )

    formatted = format_immediate_child_source_gather_result(result)
    assert "Raw Descendant Flattening Rejected: True" in formatted
    assert "Protagonist" in formatted
    assert "Supporting Cast" in formatted

    print("PASS: workstream_gathers_only_immediate_accepted_child_outputs")
    print(formatted)
    print()


def test_root_rejects_raw_grandchild_flattening_when_workstreams_missing() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    root = find_node_by_label(tree, "Story Outline")

    result = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED
    assert result.objective_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert result.source_count == 0
    assert result.expected_immediate_child_count == 5
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True
    assert result.no_skipped_levels is False
    assert "raw_descendant_flattening_rejected" in result.blocking_flags

    gathered_labels = [source.child_label for source in result.gathered_sources]
    assert "Protagonist" not in gathered_labels
    assert "Antagonist / Opposition" not in gathered_labels
    assert "Supporting Cast" not in gathered_labels

    formatted = format_immediate_child_source_gather_result(result)
    assert "Raw Descendant Flattening Rejected: True" in formatted
    assert "Sources Gathered: 0/5" in formatted

    print("PASS: root_rejects_raw_grandchild_flattening_when_workstreams_missing")
    print(formatted)
    print()


def test_root_gathers_ready_workstream_artifact_not_raw_grandchildren() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)
    attach_parent_artifact(tree, "Character System", "character_system")

    root = find_node_by_label(tree, "Story Outline")

    result = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED
    assert result.objective_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert result.source_count == 1
    assert result.expected_immediate_child_count == 5
    assert result.missing_immediate_child_count == 4
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True

    source = result.gathered_sources[0]
    assert source.child_label == "Character System"
    assert source.source_kind == "parent_synthesis_artifact"
    assert source.source_ref == "parent_artifact_character_system"
    assert source.raw_descendant_source is False

    gathered_labels = [item.child_label for item in result.gathered_sources]
    assert "Protagonist" not in gathered_labels
    assert "Antagonist / Opposition" not in gathered_labels
    assert "Supporting Cast" not in gathered_labels

    print("PASS: root_gathers_ready_workstream_artifact_not_raw_grandchildren")
    print(format_immediate_child_source_gather_result(result))
    print()


def test_root_gathers_all_ready_immediate_workstream_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")
    attach_parent_artifact(tree, "Plot and Chapter Structure", "plot_structure")
    attach_parent_artifact(tree, "Setting and World Context", "setting_world")
    attach_parent_artifact(tree, "Draft and Review Pipeline", "draft_review")

    root = find_node_by_label(tree, "Story Outline")

    result = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_GATHER_STATUS_READY
    assert result.objective_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert result.source_count == 5
    assert result.expected_immediate_child_count == 5
    assert result.missing_immediate_child_count == 0
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True
    assert result.no_skipped_levels is True
    assert result.blocking_flags == []

    assert all(
        source.source_kind == "parent_synthesis_artifact"
        for source in result.gathered_sources
    )

    source_labels = [source.child_label for source in result.gathered_sources]
    assert source_labels == [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]

    print("PASS: root_gathers_all_ready_immediate_workstream_artifacts")
    print(format_immediate_child_source_gather_result(result))
    print()


if __name__ == "__main__":
    test_immediate_child_source_gatherer_contract_exists()
    test_workstream_gathers_only_immediate_accepted_child_outputs()
    test_root_rejects_raw_grandchild_flattening_when_workstreams_missing()
    test_root_gathers_ready_workstream_artifact_not_raw_grandchildren()
    test_root_gathers_all_ready_immediate_workstream_artifacts()

    print("ALL V5.14.2 IMMEDIATE CHILD SOURCE GATHERER TESTS PASSED")