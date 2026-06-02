from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED,
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION,
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
    build_higher_synthesis_packet_from_tree,
    build_higher_synthesis_packet_from_v5_14_gate,
    build_higher_synthesis_root_draft_preview_from_v5_14_gate,
    validate_higher_synthesis_packet,
    validate_higher_synthesis_root_draft_preview,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.7
# HIGHER SYNTHESIS PACKET USES ROOT/HIGHER GATE TESTS
# ============================================================
#
# Purpose:
# - Add an explicit V5.14 higher synthesis packet path that consumes only
#   V5.14.6 gate-approved immediate parent/workstream artifacts.
# - Preserve old V5.13 higher synthesis packet builder for compatibility.
# - Prove partial workstream availability that was acceptable for V5.13 first
#   preview is blocked in the corrected V5.14 path.
# - Prove all immediate workstream artifacts produce a valid packet and root
#   draft preview.
#
# Boundary:
# - No AI call.
# - No root artifact generation.
# - No artifact attachment except test fixtures.
# - No question capture.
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


def mark_child_output_accepted(tree, label: str, marker: str):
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
        "accepted_at": "2026-06-02T08:00:00+00:00",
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
        title=f"{node.label} — V5.14.7 Parent Artifact",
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
            "v5_14_7_fixture": True,
        },
    )


def attach_parent_artifact(tree, label: str, marker: str):
    node = find_node_by_label(tree, label)
    artifact = make_parent_artifact(node, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.14.7 gated higher synthesis packet fixture.",
        attached_at="2026-06-02T09:05:00+00:00",
    )

    assert result.attached is True
    return node, artifact, result


def attach_three_workstream_artifacts(tree):
    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")
    attach_parent_artifact(tree, "Plot and Chapter Structure", "plot_structure")


def attach_all_root_workstream_artifacts(tree):
    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")
    attach_parent_artifact(tree, "Plot and Chapter Structure", "plot_structure")
    attach_parent_artifact(tree, "Setting and World Context", "setting_world")
    attach_parent_artifact(tree, "Draft and Review Pipeline", "draft_review")


def test_higher_synthesis_packet_v5_14_gate_contract_exists() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    assert (
        HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION
        == "v5_14_7_higher_synthesis_packet_uses_root_higher_gate"
    )
    assert "def build_higher_synthesis_packet_from_v5_14_gate_report" in source
    assert "def build_higher_synthesis_packet_from_v5_14_gate" in source
    assert "def build_higher_synthesis_root_draft_preview_from_v5_14_gate" in source
    assert "build_root_higher_synthesis_gate_report" in source
    assert "validate_root_higher_synthesis_gate" in source

    print("PASS: higher_synthesis_packet_v5_14_gate_contract_exists")
    print()


def test_v5_14_packet_blocks_raw_grandchildren_and_missing_workstreams() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")

    packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="packet_v5_14_raw_grandchildren_blocked",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert packet.built is False
    assert packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED
    assert packet.ready_for_higher_level_draft_preview is False
    assert packet.available_input_count == 0
    assert packet.total_workstream_count == 5
    assert "Character System" in packet.missing_workstream_labels
    assert "v5_14_root_higher_gate_not_ready" in packet.blocking_flags
    assert "root_higher_skipped_synthesis_level_blocked" in packet.blocking_flags
    assert packet.metadata["requires_root_higher_gate"] is True
    assert packet.metadata["raw_descendant_flattening_rejected"] is True

    validation = validate_higher_synthesis_packet(packet)

    assert validation.is_valid is False

    print("PASS: v5_14_packet_blocks_raw_grandchildren_and_missing_workstreams")
    print()


def test_v5_14_packet_blocks_partial_workstream_artifacts_that_v5_13_allowed() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    legacy_packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="legacy_v5_13_three_workstream_packet",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert legacy_packet.built is True
    assert legacy_packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    assert legacy_packet.available_input_count == 3

    gated_packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="gated_v5_14_three_workstream_packet",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert gated_packet.built is False
    assert gated_packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED
    assert gated_packet.ready_for_higher_level_draft_preview is False
    assert gated_packet.available_input_count == 3
    assert gated_packet.total_workstream_count == 5
    assert gated_packet.missing_input_count == 2
    assert "Setting and World Context" in gated_packet.missing_workstream_labels
    assert "Draft and Review Pipeline" in gated_packet.missing_workstream_labels
    assert "v5_14_root_higher_gate_not_ready" in gated_packet.blocking_flags
    assert gated_packet.metadata["requires_all_immediate_parent_workstream_artifacts"] is True

    print("PASS: v5_14_packet_blocks_partial_workstream_artifacts_that_v5_13_allowed")
    print()


def test_v5_14_packet_ready_with_all_immediate_workstream_artifacts() -> None:
    tree = build_default_novel_objective_tree()
    attach_all_root_workstream_artifacts(tree)

    packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="packet_v5_14_all_workstreams_ready",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert packet.built is True
    assert packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    assert packet.ready_for_higher_level_draft_preview is True
    assert packet.available_input_count == 5
    assert packet.total_workstream_count == 5
    assert packet.missing_input_count == 0
    assert packet.missing_workstream_labels == []
    assert packet.blocking_flags == []
    assert packet.metadata["v5_14_gate_packet_version"] == (
        HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION
    )
    assert packet.metadata["requires_root_higher_gate"] is True
    assert packet.metadata["requires_all_immediate_parent_workstream_artifacts"] is True
    assert packet.metadata["immediate_child_only"] is True
    assert packet.metadata["raw_descendant_flattening_rejected"] is True
    assert packet.metadata["no_skipped_levels"] is True

    labels = [item.workstream_label for item in packet.workstream_inputs]

    assert labels == [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
        "Setting and World Context",
        "Draft and Review Pipeline",
    ]

    assert all(
        item.latest_artifact_id.startswith("parent_artifact_")
        for item in packet.workstream_inputs
    )

    validation = validate_higher_synthesis_packet(packet)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: v5_14_packet_ready_with_all_immediate_workstream_artifacts")
    print()


def test_v5_14_gate_packet_builds_root_draft_preview_only_when_gate_ready() -> None:
    blocked_tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(blocked_tree)

    blocked_preview = build_higher_synthesis_root_draft_preview_from_v5_14_gate(
        tree=blocked_tree,
        packet_id="packet_blocked_preview_v5_14_7",
        preview_id="preview_blocked_v5_14_7",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert blocked_preview.built is False
    assert blocked_preview.ready_for_operator_review is False
    assert blocked_preview.status != HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY

    ready_tree = build_default_novel_objective_tree()
    attach_all_root_workstream_artifacts(ready_tree)

    ready_preview = build_higher_synthesis_root_draft_preview_from_v5_14_gate(
        tree=ready_tree,
        packet_id="packet_ready_preview_v5_14_7",
        preview_id="preview_ready_v5_14_7",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert ready_preview.built is True
    assert ready_preview.status == HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY
    assert ready_preview.ready_for_operator_review is True
    assert len(ready_preview.workstream_sections) == 5

    validation = validate_higher_synthesis_root_draft_preview(ready_preview)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: v5_14_gate_packet_builds_root_draft_preview_only_when_gate_ready")
    print()


def test_v5_14_packet_preserves_no_execution_boundary() -> None:
    import higher_synthesis

    source = inspect.getsource(higher_synthesis)

    forbidden = [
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

    print("PASS: v5_14_packet_preserves_no_execution_boundary")
    print()


if __name__ == "__main__":
    test_higher_synthesis_packet_v5_14_gate_contract_exists()
    test_v5_14_packet_blocks_raw_grandchildren_and_missing_workstreams()
    test_v5_14_packet_blocks_partial_workstream_artifacts_that_v5_13_allowed()
    test_v5_14_packet_ready_with_all_immediate_workstream_artifacts()
    test_v5_14_gate_packet_builds_root_draft_preview_only_when_gate_ready()
    test_v5_14_packet_preserves_no_execution_boundary()

    print("ALL V5.14.7 HIGHER SYNTHESIS PACKET USES ROOT GATE TESTS PASSED")