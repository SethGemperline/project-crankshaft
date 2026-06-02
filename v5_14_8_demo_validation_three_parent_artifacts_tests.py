from __future__ import annotations

import inspect

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED,
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    build_higher_synthesis_packet_from_tree,
    build_higher_synthesis_packet_from_v5_14_gate,
)
from level_synthesis import (
    LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING,
    LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD,
    LEVEL_SYNTHESIS_GATHER_STATUS_READY,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT,
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED,
    build_immediate_child_source_gather_result,
    build_level_synthesis_display_state,
    build_parent_workstream_synthesis_artifact_from_immediate_sources,
    build_root_higher_synthesis_gate_report,
    format_parent_workstream_synthesis_artifact_build_result,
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
# PROJECT CRANKSHAFT V5.14.8
# DEMO VALIDATION: THREE PARENT ARTIFACTS
# ============================================================
#
# Purpose:
# - Validate the demo-tree V5.14 path for three major parent/workstream nodes:
#   Story Foundation, Character System, and Plot and Chapter Structure.
# - Prove each parent/workstream gathers only immediate child sources.
# - Prove each parent/workstream builds a parent artifact before root/higher
#   synthesis is allowed to consume it.
# - Prove three parent artifacts are not enough for corrected V5.14 root/higher
#   synthesis when the root has five immediate workstreams.
#
# Boundary:
# - Validation only.
# - No AI call.
# - No provider root generation.
# - No root artifact attachment.
# - No automatic approval.
# - No question capture.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


DEMO_PARENT_WORKSTREAMS = {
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
}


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
    child_labels = DEMO_PARENT_WORKSTREAMS[workstream_label]

    for index, child_label in enumerate(child_labels, start=1):
        marker = (
            child_label.lower()
            .replace(" ", "_")
            .replace("/", "_")
            .replace("-", "_")
        )
        mark_child_output_accepted(
            tree,
            child_label,
            f"{marker}_{index}",
        )


def build_and_attach_workstream_parent_artifact(
    tree,
    workstream_label: str,
):
    workstream = find_node_by_label(tree, workstream_label)

    result = build_parent_workstream_synthesis_artifact_from_immediate_sources(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact_id=(
            "v5_14_8_parent_artifact_"
            + workstream_label.lower().replace(" ", "_").replace("/", "_")
        ),
        operator_approval_ref=(
            "operator_approved_v5_14_8_"
            + workstream_label.lower().replace(" ", "_").replace("/", "_")
        ),
        provider_run_ref="v5_14_8_demo_validation_deterministic_builder",
        created_at="2026-06-02T09:00:00+00:00",
        synthesis_notes=(
            "V5.14.8 demo validation: this parent artifact must synthesize "
            "only immediate child sources before root/higher synthesis."
        ),
    )

    assert result.built is True
    assert result.status == LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT
    assert result.artifact is not None

    attach_result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=result.artifact,
        operator_approval_ref=(
            "operator_attached_v5_14_8_"
            + workstream_label.lower().replace(" ", "_").replace("/", "_")
        ),
        notes=f"V5.14.8 demo validation attachment for {workstream_label}.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert attach_result.attached is True

    return workstream, result, attach_result


def test_v5_14_8_demo_validation_contract_exists() -> None:
    import level_synthesis
    import higher_synthesis

    level_source = inspect.getsource(level_synthesis)
    higher_source = inspect.getsource(higher_synthesis)

    assert "v5_14_3_parent_workstream_synthesis_artifact_builder" in level_source
    assert "v5_14_6_root_higher_synthesis_gate" in level_source
    assert "v5_14_7_higher_synthesis_packet_uses_root_higher_gate" in higher_source

    print("PASS: v5_14_8_demo_validation_contract_exists")
    print()


def test_three_demo_workstreams_show_children_ready_parent_missing_before_synthesis() -> None:
    tree = build_default_novel_objective_tree()

    for workstream_label in DEMO_PARENT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)

        workstream = find_node_by_label(tree, workstream_label)

        gather = build_immediate_child_source_gather_result(
            tree=tree,
            objective_node_id=workstream.objective_node_id,
        )

        assert gather.built is True
        assert gather.status == LEVEL_SYNTHESIS_GATHER_STATUS_READY
        assert gather.source_count == len(DEMO_PARENT_WORKSTREAMS[workstream_label])
        assert gather.expected_immediate_child_count == len(
            DEMO_PARENT_WORKSTREAMS[workstream_label]
        )
        assert gather.immediate_child_only is True
        assert gather.raw_descendant_flattening_rejected is True
        assert gather.no_skipped_levels is True

        gathered_labels = [
            source.child_label for source in gather.gathered_sources
        ]

        assert gathered_labels == DEMO_PARENT_WORKSTREAMS[workstream_label]

        display = build_level_synthesis_display_state(
            tree=tree,
            objective_node_id=workstream.objective_node_id,
        )

        assert display.built is True
        assert (
            display.display_state
            == LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING
        )
        assert display.children_ready is True
        assert display.parent_artifact_available is False

    print("PASS: three_demo_workstreams_show_children_ready_parent_missing_before_synthesis")
    print()


def test_story_foundation_character_system_and_plot_build_parent_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    build_results = {}

    for workstream_label in DEMO_PARENT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)
        workstream, build_result, attach_result = (
            build_and_attach_workstream_parent_artifact(
                tree,
                workstream_label,
            )
        )

        build_results[workstream_label] = build_result

        assert build_result.objective_label == workstream_label
        assert build_result.source_labels == DEMO_PARENT_WORKSTREAMS[workstream_label]
        assert build_result.source_count == len(
            DEMO_PARENT_WORKSTREAMS[workstream_label]
        )
        assert build_result.immediate_child_only is True
        assert build_result.raw_descendant_flattening_rejected is True
        assert build_result.no_skipped_levels is True
        assert build_result.attached_to_objective_tree is False

        artifact = build_result.artifact

        assert artifact is not None
        assert artifact.owner_objective_node_id == workstream.objective_node_id
        assert artifact.metadata["level_synthesis_version"] == (
            LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
        )
        assert artifact.metadata["immediate_child_only"] is True
        assert artifact.metadata["raw_descendant_flattening_rejected"] is True
        assert artifact.metadata["relationship_structure_present"] is True
        assert artifact.metadata["parent_level_decisions_present"] is True

        for child_label in DEMO_PARENT_WORKSTREAMS[workstream_label]:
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
        assert display.parent_artifact_available is True
        assert display.submitted_upward_ready is True

    character_artifact = build_results["Character System"].artifact
    assert character_artifact is not None
    assert "protagonist" in character_artifact.integrated_summary.lower()
    assert "antagonist" in character_artifact.integrated_summary.lower()
    assert "supporting cast" in character_artifact.integrated_summary.lower()
    assert "not as three isolated profiles" in character_artifact.integrated_summary

    print("PASS: story_foundation_character_system_and_plot_build_parent_artifacts")
    for label, result in build_results.items():
        print(f"--- {label} ---")
        print(format_parent_workstream_synthesis_artifact_build_result(result))
    print()


def test_three_parent_artifacts_do_not_unlock_v5_14_root_synthesis() -> None:
    tree = build_default_novel_objective_tree()

    for workstream_label in DEMO_PARENT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)
        build_and_attach_workstream_parent_artifact(tree, workstream_label)

    gate = build_root_higher_synthesis_gate_report(tree=tree)

    assert gate.built is True
    assert gate.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED
    assert gate.ready_for_higher_synthesis is False
    assert gate.gathered_source_count == 3
    assert gate.expected_immediate_child_count == 5
    assert gate.missing_immediate_child_count == 2
    assert gate.gathered_source_labels == [
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
    ]
    assert "Setting and World Context" in gate.missing_child_labels
    assert "Draft and Review Pipeline" in gate.missing_child_labels
    assert validate_root_higher_synthesis_gate(gate) is False

    gated_packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="v5_14_8_gated_three_parent_artifacts_packet",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert gated_packet.built is False
    assert gated_packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED
    assert gated_packet.available_input_count == 3
    assert gated_packet.total_workstream_count == 5
    assert gated_packet.missing_input_count == 2
    assert "Setting and World Context" in gated_packet.missing_workstream_labels
    assert "Draft and Review Pipeline" in gated_packet.missing_workstream_labels
    assert gated_packet.metadata["requires_root_higher_gate"] is True
    assert gated_packet.metadata["requires_all_immediate_parent_workstream_artifacts"] is True

    print("PASS: three_parent_artifacts_do_not_unlock_v5_14_root_synthesis")
    print()


def test_v5_13_legacy_three_artifact_path_remains_reachable_but_reclassified() -> None:
    tree = build_default_novel_objective_tree()

    for workstream_label in DEMO_PARENT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)
        build_and_attach_workstream_parent_artifact(tree, workstream_label)

    legacy_packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id="v5_14_8_legacy_three_parent_artifact_packet",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert legacy_packet.built is True
    assert legacy_packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    assert legacy_packet.available_input_count == 3

    gated_packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        packet_id="v5_14_8_gated_three_parent_artifact_packet",
        created_at="2026-06-02T10:00:00+00:00",
    )

    assert gated_packet.built is False
    assert gated_packet.status == HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED

    print("PASS: v5_13_legacy_three_artifact_path_remains_reachable_but_reclassified")
    print()


def test_v5_14_8_preserves_no_execution_or_question_capture_boundary() -> None:
    import level_synthesis
    import higher_synthesis

    combined_source = (
        inspect.getsource(level_synthesis)
        + "\n"
        + inspect.getsource(higher_synthesis)
    )

    forbidden = [
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in combined_source, forbidden_text

    print("PASS: v5_14_8_preserves_no_execution_or_question_capture_boundary")
    print()


if __name__ == "__main__":
    test_v5_14_8_demo_validation_contract_exists()
    test_three_demo_workstreams_show_children_ready_parent_missing_before_synthesis()
    test_story_foundation_character_system_and_plot_build_parent_artifacts()
    test_three_parent_artifacts_do_not_unlock_v5_14_root_synthesis()
    test_v5_13_legacy_three_artifact_path_remains_reachable_but_reclassified()
    test_v5_14_8_preserves_no_execution_or_question_capture_boundary()

    print("ALL V5.14.8 DEMO VALIDATION THREE PARENT ARTIFACTS TESTS PASSED")