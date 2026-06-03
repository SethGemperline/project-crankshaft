from __future__ import annotations

import inspect

from level_synthesis import (
    LEVEL_SYNTHESIS_READINESS_VERSION,
    LEVEL_SYNTHESIS_STATUS_CHILDREN_MISSING,
    LEVEL_SYNTHESIS_STATUS_CHILDREN_READY_PARENT_UNSYNTHESIZED,
    LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY,
    LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_STALE,
    build_level_synthesis_readiness_report,
    format_level_synthesis_readiness_report,
    validate_no_skipped_synthesis_levels,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.1
# LEVEL-BY-LEVEL SYNTHESIS READINESS CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove level-by-level synthesis readiness exists as its own contract.
# - Prove ready raw descendants do not make root/higher synthesis ready.
# - Prove a parent/workstream with ready children but no parent artifact is
#   explicitly children_ready_parent_unsynthesized.
# - Prove an attached parent/workstream artifact makes that node upward-ready.
# - Prove stale parent artifacts are detected after child source changes.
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
        "accepted_at": accepted_at,
    }

    return node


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
        title=f"{node.label} — V5.14 Parent Artifact",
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
            "v5_14_1_fixture": True,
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
        notes="V5.14.1 level synthesis fixture.",
        attached_at=attached_at,
    )

    assert result.attached is True

    return node, artifact, result


def mark_character_system_children_ready(tree) -> None:
    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")


def test_level_synthesis_contract_exists() -> None:
    import level_synthesis

    source = inspect.getsource(level_synthesis)

    assert (
        LEVEL_SYNTHESIS_READINESS_VERSION
        == "v5_14_1_level_by_level_synthesis_readiness_contract"
    )
    assert "class LevelSynthesisImmediateChildState" in source
    assert "class LevelSynthesisReadinessReport" in source
    assert "def build_level_synthesis_readiness_report" in source
    assert "def validate_no_skipped_synthesis_levels" in source
    assert "def format_level_synthesis_readiness_report" in source

    print("PASS: level_synthesis_contract_exists")
    print()


def test_root_does_not_become_ready_from_raw_grandchild_outputs() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    root = find_node_by_label(tree, "Story Outline")

    report = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert report.built is True
    assert report.objective_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert report.synthesis_status == LEVEL_SYNTHESIS_STATUS_CHILDREN_MISSING
    assert report.upward_ready is False
    assert report.immediate_child_only is True
    assert report.no_skipped_levels is False

    assert "Character System" in report.missing_child_labels
    assert any(
        flag == "skipped_level_blocked:Character System"
        for flag in report.blocking_flags
    )
    assert validate_no_skipped_synthesis_levels(report) is False

    formatted = format_level_synthesis_readiness_report(report)
    assert "No Skipped Levels: False" in formatted
    assert "Character System" in formatted

    print("PASS: root_does_not_become_ready_from_raw_grandchild_outputs")
    print(formatted)
    print()


def test_parent_with_ready_children_but_no_parent_artifact_is_unsynthesized() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    report = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.objective_label == "Character System"
    assert (
        report.synthesis_status
        == LEVEL_SYNTHESIS_STATUS_CHILDREN_READY_PARENT_UNSYNTHESIZED
    )
    assert report.upward_ready is False
    assert report.immediate_child_count == 3
    assert report.ready_immediate_child_count == 3
    assert report.missing_immediate_child_count == 0
    assert report.selected_parent_artifact_available is False
    assert "selected_parent_synthesis_artifact_missing" in report.blocking_flags
    assert validate_no_skipped_synthesis_levels(report) is True

    print("PASS: parent_with_ready_children_but_no_parent_artifact_is_unsynthesized")
    print(format_level_synthesis_readiness_report(report))
    print()


def test_parent_artifact_makes_workstream_upward_ready() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_children_ready(tree)
    attach_parent_artifact(tree, "Character System", "character_system")

    character_system = find_node_by_label(tree, "Character System")

    report = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.synthesis_status == LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY
    assert report.upward_ready is True
    assert report.selected_parent_artifact_available is True
    assert report.selected_parent_artifact_id == "parent_artifact_character_system"
    assert report.no_skipped_levels is True
    assert report.blocking_flags == []
    assert validate_no_skipped_synthesis_levels(report) is True

    print("PASS: parent_artifact_makes_workstream_upward_ready")
    print(format_level_synthesis_readiness_report(report))
    print()


def test_parent_artifact_stale_after_newer_child_source_change() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(
        tree,
        "Protagonist",
        "protagonist",
        accepted_at="2026-06-02T08:00:00+00:00",
    )
    mark_child_output_accepted(
        tree,
        "Antagonist / Opposition",
        "antagonist",
        accepted_at="2026-06-02T08:00:00+00:00",
    )
    mark_child_output_accepted(
        tree,
        "Supporting Cast",
        "supporting_cast",
        accepted_at="2026-06-02T08:00:00+00:00",
    )

    attach_parent_artifact(
        tree,
        "Character System",
        "character_system_stale",
        attached_at="2026-06-02T09:00:00+00:00",
    )

    mark_child_output_accepted(
        tree,
        "Supporting Cast",
        "supporting_cast_revised",
        accepted_at="2026-06-02T10:00:00+00:00",
    )

    character_system = find_node_by_label(tree, "Character System")

    report = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert report.built is True
    assert report.synthesis_status == LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_STALE
    assert report.upward_ready is False
    assert report.selected_parent_artifact_available is True
    assert any(
        flag.startswith("parent_synthesis_stale_after_child_change:")
        for flag in report.blocking_flags
    )

    print("PASS: parent_artifact_stale_after_newer_child_source_change")
    print(format_level_synthesis_readiness_report(report))
    print()


if __name__ == "__main__":
    test_level_synthesis_contract_exists()
    test_root_does_not_become_ready_from_raw_grandchild_outputs()
    test_parent_with_ready_children_but_no_parent_artifact_is_unsynthesized()
    test_parent_artifact_makes_workstream_upward_ready()
    test_parent_artifact_stale_after_newer_child_source_change()

    print("ALL V5.14.1 LEVEL SYNTHESIS READINESS CONTRACT TESTS PASSED")