from __future__ import annotations

import inspect

from level_synthesis import (
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED,
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY,
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION,
    build_root_higher_synthesis_gate_report,
    format_root_higher_synthesis_gate_report,
    validate_root_higher_synthesis_gate,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.6
# ROOT / HIGHER SYNTHESIS GATE TESTS
# ============================================================
#
# Purpose:
# - Prove root/higher synthesis is blocked when intermediate parent/workstream
#   artifacts are missing.
# - Prove raw grandchildren / accepted child-output sources cannot satisfy
#   root/higher synthesis.
# - Prove root/higher synthesis becomes ready only when immediate workstream
#   parent artifacts are available.
# - Preserve V5.13 root/higher plumbing by gating before packet/root generation.
#
# Boundary:
# - Gate/report only.
# - No higher synthesis packet rebuild yet.
# - No root artifact generation.
# - No AI call.
# - No automatic artifact attachment.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No question capture.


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


def mark_character_system_grandchildren_ready(tree) -> None:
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
        title=f"{node.label} — V5.14.6 Parent Artifact",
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
            "v5_14_6_fixture": True,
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
        notes="V5.14.6 root/higher gate fixture.",
        attached_at=attached_at,
    )

    assert result.attached is True

    return node, artifact, result


def attach_all_root_workstream_artifacts(tree) -> None:
    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")
    attach_parent_artifact(tree, "Plot and Chapter Structure", "plot_structure")
    attach_parent_artifact(tree, "Setting and World Context", "setting_world")
    attach_parent_artifact(tree, "Draft and Review Pipeline", "draft_review")


def test_root_higher_gate_contract_exists() -> None:
    import level_synthesis

    source = inspect.getsource(level_synthesis)

    assert (
        LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION
        == "v5_14_6_root_higher_synthesis_gate"
    )
    assert "class LevelSynthesisRootHigherGateReport" in source
    assert "def build_root_higher_synthesis_gate_report" in source
    assert "def validate_root_higher_synthesis_gate" in source
    assert "def format_root_higher_synthesis_gate_report" in source

    print("PASS: root_higher_gate_contract_exists")
    print()


def test_root_gate_blocks_raw_grandchildren_when_workstream_missing() -> None:
    tree = build_default_novel_objective_tree()

    mark_character_system_grandchildren_ready(tree)

    report = build_root_higher_synthesis_gate_report(tree=tree)

    assert report.built is True
    assert report.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED
    assert report.ready_for_higher_synthesis is False
    assert report.immediate_child_only is True
    assert report.requires_parent_workstream_artifacts is True
    assert report.raw_descendant_flattening_rejected is True
    assert report.no_skipped_levels is False
    assert report.gathered_source_count == 0
    assert report.expected_immediate_child_count == 5
    assert "Character System" in report.missing_child_labels
    assert "root_higher_immediate_child_sources_not_ready" in report.blocking_flags
    assert "root_higher_skipped_synthesis_level_blocked" in report.blocking_flags
    assert validate_root_higher_synthesis_gate(report) is False

    formatted = format_root_higher_synthesis_gate_report(report)
    assert "Ready For Higher Synthesis: False" in formatted
    assert "Requires Parent/Workstream Artifacts: True" in formatted
    assert "Character System" in formatted

    print("PASS: root_gate_blocks_raw_grandchildren_when_workstream_missing")
    print(formatted)
    print()


def test_root_gate_blocks_direct_accepted_output_on_root_workstream() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(
        tree,
        "Character System",
        "character_system_direct_output_not_parent_artifact",
    )

    report = build_root_higher_synthesis_gate_report(tree=tree)

    assert report.built is True
    assert report.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED
    assert report.ready_for_higher_synthesis is False
    assert report.gathered_source_count == 1
    assert "Character System" in report.gathered_source_labels
    assert "accepted_child_output_source" in report.gathered_source_kinds
    assert "Character System" in report.rejected_non_parent_artifact_labels
    assert "accepted_child_output_source" in report.rejected_non_parent_artifact_kinds
    assert "root_higher_requires_parent_workstream_artifacts" in report.blocking_flags
    assert (
        "root_higher_rejected_accepted_child_output_or_raw_descendant_source"
        in report.blocking_flags
    )
    assert validate_root_higher_synthesis_gate(report) is False

    print("PASS: root_gate_blocks_direct_accepted_output_on_root_workstream")
    print(format_root_higher_synthesis_gate_report(report))
    print()


def test_root_gate_blocks_partial_parent_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    attach_parent_artifact(tree, "Character System", "character_system")

    report = build_root_higher_synthesis_gate_report(tree=tree)

    assert report.built is True
    assert report.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED
    assert report.ready_for_higher_synthesis is False
    assert report.gathered_source_count == 1
    assert report.expected_immediate_child_count == 5
    assert report.missing_immediate_child_count == 4
    assert report.gathered_source_labels == ["Character System"]
    assert report.gathered_source_kinds == ["parent_synthesis_artifact"]
    assert "Story Foundation" in report.missing_child_labels
    assert "root_higher_immediate_child_sources_not_ready" in report.blocking_flags
    assert validate_root_higher_synthesis_gate(report) is False

    print("PASS: root_gate_blocks_partial_parent_artifacts")
    print(format_root_higher_synthesis_gate_report(report))
    print()


def test_root_gate_ready_when_all_immediate_workstream_artifacts_ready() -> None:
    tree = build_default_novel_objective_tree()

    attach_all_root_workstream_artifacts(tree)

    report = build_root_higher_synthesis_gate_report(tree=tree)

    assert report.built is True
    assert report.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY
    assert report.ready_for_higher_synthesis is True
    assert report.immediate_child_only is True
    assert report.requires_parent_workstream_artifacts is True
    assert report.raw_descendant_flattening_rejected is True
    assert report.no_skipped_levels is True
    assert report.expected_immediate_child_count == 5
    assert report.gathered_source_count == 5
    assert report.missing_immediate_child_count == 0
    assert report.missing_child_labels == []
    assert report.rejected_non_parent_artifact_labels == []
    assert report.blocking_flags == []
    assert validate_root_higher_synthesis_gate(report) is True

    assert report.gathered_source_labels == [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]
    assert all(
        kind == "parent_synthesis_artifact"
        for kind in report.gathered_source_kinds
    )

    print("PASS: root_gate_ready_when_all_immediate_workstream_artifacts_ready")
    print(format_root_higher_synthesis_gate_report(report))
    print()


def test_root_gate_does_not_delete_or_replace_v5_13_plumbing() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    assert "build_higher_synthesis_packet_from_tree" in source
    assert "build_higher_synthesis_root_draft_preview_from_tree" in source
    assert "HIGHER_SYNTHESIS_PACKET_VERSION" in source
    assert "v5_13_4_higher_level_synthesis_packet_contract" in source

    print("PASS: root_gate_does_not_delete_or_replace_v5_13_plumbing")
    print()


if __name__ == "__main__":
    test_root_higher_gate_contract_exists()
    test_root_gate_blocks_raw_grandchildren_when_workstream_missing()
    test_root_gate_blocks_direct_accepted_output_on_root_workstream()
    test_root_gate_blocks_partial_parent_artifacts()
    test_root_gate_ready_when_all_immediate_workstream_artifacts_ready()
    test_root_gate_does_not_delete_or_replace_v5_13_plumbing()

    print("ALL V5.14.6 ROOT / HIGHER SYNTHESIS GATE TESTS PASSED")