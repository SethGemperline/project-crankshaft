from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION,
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
    build_higher_synthesis_packet_from_v5_14_gate,
    build_higher_synthesis_root_draft_preview_from_v5_14_gate,
    format_higher_synthesis_root_draft_preview,
    validate_higher_synthesis_packet,
    validate_higher_synthesis_root_draft_preview,
)
from level_synthesis import (
    LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD,
    LEVEL_SYNTHESIS_GATHER_STATUS_READY,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT,
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY,
    build_immediate_child_source_gather_result,
    build_level_synthesis_display_state,
    build_parent_workstream_synthesis_artifact_from_immediate_sources,
    build_root_higher_synthesis_gate_report,
    format_root_higher_synthesis_gate_report,
    validate_root_higher_synthesis_gate,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.9
# FULL FIVE-WORKSTREAM ROOT PREVIEW VALIDATION
# ============================================================
#
# Purpose:
# - Validate the corrected V5.14 full demo chain:
#   immediate child outputs -> five parent/workstream artifacts ->
#   V5.14 root/higher gate -> gated higher synthesis packet ->
#   root draft preview.
# - Prove all five root workstreams are required and consumed.
# - Prove root preview uses parent/workstream artifacts, not raw descendants.
#
# Boundary:
# - Validation only.
# - No AI call.
# - No provider root generation.
# - No root draft attachment.
# - No automatic approval beyond test fixture attachment.
# - No question capture.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


DEMO_ROOT_WORKSTREAMS = {
    "Story Foundation": [
        "Premise and Genre",
        "Reader Promise and Tone",
        "Theme and Central Question",
    ],
    "Character System": [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ],
    "Plot and Chapter Structure": [
        "Act I Setup",
        "Act II Escalation",
        "Act III Resolution",
        "Continuity Review",
    ],
    "Setting and World Context": [
        "Primary Setting",
        "Rules and Constraints",
        "Key Locations",
    ],
    "Draft and Review Pipeline": [
        "Opening Scene Plan",
        "Chapter Drafting Pass",
        "Revision and Consistency Pass",
    ],
}


RAW_DESCENDANT_LABELS_THAT_ROOT_MUST_NOT_CONSUME = [
    "Premise and Genre",
    "Reader Promise and Tone",
    "Theme and Central Question",
    "Protagonist",
    "Antagonist / Opposition",
    "Supporting Cast",
    "Act I Setup",
    "Act II Escalation",
    "Act III Resolution",
    "Continuity Review",
    "Primary Setting",
    "Rules and Constraints",
    "Key Locations",
    "Opening Scene Plan",
    "Chapter Drafting Pass",
    "Revision and Consistency Pass",
]


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def marker_for_label(label: str) -> str:
    return (
        label.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
    )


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
        "parent_ready_summary": (
            f"{label} accepted immediate-child output summary for {marker}."
        ),
        "accepted_facts": [
            f"{label} accepted immediate-child fact for {marker}.",
        ],
        "accepted_at": accepted_at,
    }

    return node


def mark_workstream_children_ready(tree, workstream_label: str) -> None:
    for index, child_label in enumerate(DEMO_ROOT_WORKSTREAMS[workstream_label], start=1):
        mark_child_output_accepted(
            tree,
            child_label,
            f"{marker_for_label(child_label)}_{index}",
        )


def mark_all_workstream_children_ready(tree) -> None:
    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)


def build_and_attach_workstream_parent_artifact(
    tree,
    workstream_label: str,
):
    workstream = find_node_by_label(tree, workstream_label)

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact_id=f"v5_14_9_parent_artifact_{marker_for_label(workstream_label)}",
        operator_approval_ref=f"operator_approved_v5_14_9_{marker_for_label(workstream_label)}",
        provider_run_ref="v5_14_9_full_five_workstream_validation_builder",
        created_at="2026-06-02T09:00:00+00:00",
        synthesis_notes=(
            "V5.14.9 full five-workstream validation: this parent artifact "
            "synthesizes only immediate child sources before root/higher synthesis."
        ),
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT
    assert result.artifact is not None
    assert result.source_labels == DEMO_ROOT_WORKSTREAMS[workstream_label]
    assert result.immediate_child_only is True
    assert result.raw_descendant_flattening_rejected is True
    assert result.no_skipped_levels is True

    attach_result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=result.artifact,
        operator_approval_ref=f"operator_attached_v5_14_9_{marker_for_label(workstream_label)}",
        notes=f"V5.14.9 full demo validation attachment for {workstream_label}.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert attach_result.attached is True

    return workstream, result, attach_result


def build_and_attach_all_five_parent_artifacts(tree):
    results = {}

    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        workstream, build_result, attach_result = (
            build_and_attach_workstream_parent_artifact(
                tree,
                workstream_label,
            )
        )

        results[workstream_label] = {
            "workstream": workstream,
            "build_result": build_result,
            "attach_result": attach_result,
        }

    return results


def test_v5_14_9_full_five_workstream_validation_contract_exists() -> None:
    import higher_synthesis
    import level_synthesis

    higher_source = inspect.getsource(higher_synthesis)
    level_source = inspect.getsource(level_synthesis)

    assert "v5_14_7_higher_synthesis_packet_uses_root_higher_gate" in higher_source
    assert "build_higher_synthesis_packet_from_v5_14_gate" in higher_source
    assert "build_higher_synthesis_root_draft_preview_from_v5_14_gate" in higher_source

    assert "v5_14_6_root_higher_synthesis_gate" in level_source
    assert "v5_14_3_parent_workstream_synthesis_artifact_builder" in level_source

    print("PASS: v5_14_9_full_five_workstream_validation_contract_exists")
    print()


def test_all_five_workstreams_build_and_attach_parent_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    mark_all_workstream_children_ready(tree)
    results = build_and_attach_all_five_parent_artifacts(tree)

    assert set(results.keys()) == set(DEMO_ROOT_WORKSTREAMS.keys())

    for workstream_label, bundle in results.items():
        workstream = bundle["workstream"]
        build_result = bundle["build_result"]

        assert build_result.built is True
        assert build_result.source_count == len(DEMO_ROOT_WORKSTREAMS[workstream_label])
        assert build_result.source_labels == DEMO_ROOT_WORKSTREAMS[workstream_label]

        artifact = build_result.artifact

        assert artifact is not None
        assert artifact.metadata["level_synthesis_version"] == (
            LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
        )
        assert artifact.metadata["immediate_child_only"] is True
        assert artifact.metadata["raw_descendant_flattening_rejected"] is True
        assert artifact.metadata["no_skipped_levels"] is True
        assert artifact.metadata["relationship_structure_present"] is True
        assert artifact.metadata["parent_level_decisions_present"] is True

        for child_label in DEMO_ROOT_WORKSTREAMS[workstream_label]:
            assert child_label in artifact.integrated_summary

        assert "Relationship / interaction structure" in artifact.integrated_summary
        assert "Raw descendant flattening was rejected" in artifact.integrated_summary

        latest_payload = workstream.metadata[
            PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
        ]

        assert latest_payload["artifact_id"] == artifact.artifact_id

        display = build_level_synthesis_display_state(
            tree=tree,
            objective_node_id=workstream.objective_node_id,
        )

        assert display.built is True
        assert display.display_state == LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD
        assert display.submitted_upward_ready is True

    print("PASS: all_five_workstreams_build_and_attach_parent_artifacts")
    print()


def test_root_gate_ready_after_all_five_parent_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    mark_all_workstream_children_ready(tree)
    build_and_attach_all_five_parent_artifacts(tree)

    gate = build_root_higher_synthesis_gate_report(tree=tree)

    assert gate.built is True
    assert gate.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY
    assert gate.ready_for_higher_synthesis is True
    assert gate.immediate_child_only is True
    assert gate.requires_parent_workstream_artifacts is True
    assert gate.raw_descendant_flattening_rejected is True
    assert gate.no_skipped_levels is True

    assert gate.expected_immediate_child_count == 5
    assert gate.gathered_source_count == 5
    assert gate.missing_immediate_child_count == 0
    assert gate.missing_child_labels == []
    assert gate.rejected_non_parent_artifact_labels == []
    assert gate.blocking_flags == []

    assert gate.gathered_source_labels == list(DEMO_ROOT_WORKSTREAMS.keys())
    assert all(
        kind == "parent_synthesis_artifact"
        for kind in gate.gathered_source_kinds
    )

    assert validate_root_higher_synthesis_gate(gate) is True

    formatted = format_root_higher_synthesis_gate_report(gate)

    assert "Ready For Higher Synthesis: True" in formatted
    assert "Immediate Sources Gathered: 5/5" in formatted
    assert "Rejected Non-Parent Artifact Sources: none" in formatted

    print("PASS: root_gate_ready_after_all_five_parent_artifacts")
    print(formatted)
    print()


def test_gated_higher_packet_uses_all_five_parent_artifacts_only() -> None:
    tree = build_default_novel_objective_tree()

    mark_all_workstream_children_ready(tree)
    build_and_attach_all_five_parent_artifacts(tree)

    packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="v5_14_9_full_five_workstream_gated_packet",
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

    assert labels == list(DEMO_ROOT_WORKSTREAMS.keys())

    for item in packet.workstream_inputs:
        assert item.latest_artifact_id.startswith("v5_14_9_parent_artifact_")
        assert item.latest_artifact_title
        assert item.integrated_summary
        assert item.accepted_facts
        assert item.source_child_packet_refs

    packet_text = "\n".join(
        [
            item.workstream_label
            + "\n"
            + item.integrated_summary
            for item in packet.workstream_inputs
        ]
    )

    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        assert workstream_label in labels
        assert workstream_label in packet_text

    # Root packet should not use raw descendant labels as source identities.
    packet_input_labels = {
        item.workstream_label for item in packet.workstream_inputs
    }

    for raw_label in RAW_DESCENDANT_LABELS_THAT_ROOT_MUST_NOT_CONSUME:
        assert raw_label not in packet_input_labels

    validation = validate_higher_synthesis_packet(packet)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: gated_higher_packet_uses_all_five_parent_artifacts_only")
    print()


def test_gated_root_draft_preview_ready_from_all_five_parent_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    mark_all_workstream_children_ready(tree)
    build_and_attach_all_five_parent_artifacts(tree)

    preview = build_higher_synthesis_root_draft_preview_from_v5_14_gate(
        tree=tree,
        packet_id="v5_14_9_full_five_workstream_packet",
        preview_id="v5_14_9_full_five_workstream_root_preview",
        created_at="2026-06-02T10:15:00+00:00",
    )

    assert preview.built is True
    assert preview.status == HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY
    assert preview.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert preview.ready_for_operator_review is True
    assert preview.question_interruption_required is False
    assert len(preview.workstream_sections) == 5
    assert len(preview.integrated_root_outline) >= 5

    section_labels = [
        section["workstream_label"]
        for section in preview.workstream_sections
    ]

    assert section_labels == list(DEMO_ROOT_WORKSTREAMS.keys())

    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        assert any(
            fact.startswith(f"{workstream_label}:")
            for fact in preview.carried_forward_facts
        )

    formatted = format_higher_synthesis_root_draft_preview(preview)

    assert "Ready for Operator Review: True" in formatted
    assert "Question Interruption Required: False" in formatted

    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        assert f"- {workstream_label}" in formatted

    assert "Setting and World Context: not yet available" not in formatted
    assert "Draft and Review Pipeline: not yet available" not in formatted

    validation = validate_higher_synthesis_root_draft_preview(preview)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: gated_root_draft_preview_ready_from_all_five_parent_artifacts")
    print(formatted)
    print()


def test_v5_14_9_preserves_no_execution_generation_or_attachment_boundary() -> None:
    import higher_synthesis
    import level_synthesis

    combined_source = (
        inspect.getsource(level_synthesis)
        + "\n"
        + inspect.getsource(higher_synthesis)
    )

    forbidden = [
        "generate_higher_synthesis_root_draft_from_packet(",
        "attach_higher_synthesis_root_draft_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in combined_source, forbidden_text

    print("PASS: v5_14_9_preserves_no_execution_generation_or_attachment_boundary")
    print()


if __name__ == "__main__":
    test_v5_14_9_full_five_workstream_validation_contract_exists()
    test_all_five_workstreams_build_and_attach_parent_artifacts()
    test_root_gate_ready_after_all_five_parent_artifacts()
    test_gated_higher_packet_uses_all_five_parent_artifacts_only()
    test_gated_root_draft_preview_ready_from_all_five_parent_artifacts()
    test_v5_14_9_preserves_no_execution_generation_or_attachment_boundary()

    print("ALL V5.14.9 FULL FIVE-WORKSTREAM ROOT PREVIEW VALIDATION TESTS PASSED")