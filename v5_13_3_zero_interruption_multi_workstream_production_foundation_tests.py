from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis_readiness import (
    HIGHER_SYNTHESIS_FIRST_PREVIEW_MINIMUM_INPUT_COUNT,
    HIGHER_SYNTHESIS_READINESS_VERSION,
    WORKSTREAM_INPUT_STATUS_AVAILABLE,
    WORKSTREAM_INPUT_STATUS_MISSING,
    build_higher_synthesis_readiness_report,
    format_higher_synthesis_readiness_report,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.3
# ZERO-INTERRUPTION MULTI-WORKSTREAM PRODUCTION FOUNDATION TESTS
# ============================================================
#
# Purpose:
# - Prove attached workstream artifacts accumulate as higher-synthesis inputs.
# - Prove three completed workstreams are enough for the first upward preview.
# - Prove the production path does not force question capture.
#
# Boundary:
# - No AI call.
# - No root synthesis generation.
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
        artifact_id=f"artifact_{marker}_v5_13_3",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Synthesis Artifact",
        integrated_summary=(
            f"{workstream.label} supplies a completed, preserved parent-level "
            "summary for eventual root synthesis."
        ),
        accepted_facts=[
            f"{workstream.label} has one accepted production fact."
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Historical maintenance-only question that must not interrupt production."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Carry this workstream artifact upward."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_3",
        created_at="2026-05-29T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_3",
        metadata={
            "v5_13_3_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_3",
        notes="V5.13.3 zero-interruption multi-workstream fixture.",
        attached_at="2026-05-29T00:05:00+00:00",
    )

    assert result.attached is True
    return workstream, artifact, result


def test_v5_13_3_contract_exists() -> None:
    assert (
        HIGHER_SYNTHESIS_READINESS_VERSION
        == "v5_13_3_zero_interruption_multi_workstream_production_foundation"
    )
    assert HIGHER_SYNTHESIS_FIRST_PREVIEW_MINIMUM_INPUT_COUNT == 3

    print("PASS: v5_13_3_contract_exists")
    print()


def test_clean_demo_tree_starts_with_zero_available_higher_inputs() -> None:
    tree = build_default_novel_objective_tree()

    report = build_higher_synthesis_readiness_report(tree=tree)

    assert report.built is True
    assert report.root_label in (
        "Write a Novel",
        "Story Outline",
    )
    assert report.total_workstream_count == 5
    assert report.available_input_count == 0
    assert report.missing_input_count == 5
    assert report.sufficient_for_first_multi_workstream_preview is False
    assert report.question_interruption_required is False

    assert all(
        item.status == WORKSTREAM_INPUT_STATUS_MISSING
        for item in report.workstream_inputs
    )

    print("PASS: clean_demo_tree_starts_with_zero_available_higher_inputs")
    print()


def test_three_workstream_artifacts_accumulate_as_higher_synthesis_inputs() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )

    report = build_higher_synthesis_readiness_report(tree=tree)

    assert report.available_input_count == 3
    assert report.missing_input_count == 2
    assert report.sufficient_for_first_multi_workstream_preview is True
    assert report.question_interruption_required is False

    available_labels = {
        item.workstream_label
        for item in report.workstream_inputs
        if item.status == WORKSTREAM_INPUT_STATUS_AVAILABLE
    }

    assert available_labels == {
        "Story Foundation",
        "Character System",
        "Plot and Chapter Structure",
    }

    for label in available_labels:
        node = find_node_by_label(tree, label)
        attachments = node.metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

        assert isinstance(attachments, list)
        assert len(attachments) == 1
        assert attachments[0]["artifact_id"]

    print("PASS: three_workstream_artifacts_accumulate_as_higher_synthesis_inputs")
    print()


def test_readiness_formatter_reports_progress_without_surfacing_question_interruptions() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )

    report = build_higher_synthesis_readiness_report(tree=tree)
    formatted = format_higher_synthesis_readiness_report(report)

    assert "V5.13.3 ZERO-INTERRUPTION MULTI-WORKSTREAM PRODUCTION READINESS" in formatted
    assert "Available Workstream Inputs: 3/5" in formatted
    assert "First Multi-Workstream Upward Preview Threshold: REACHED" in formatted
    assert "Story Foundation: available_for_higher_synthesis" in formatted
    assert "Character System: available_for_higher_synthesis" in formatted
    assert "Plot and Chapter Structure: available_for_higher_synthesis" in formatted
    assert "Production workstream completion does not capture parent review questions." in formatted
    assert "Historical maintenance-only question" not in formatted

    print(
        "PASS: readiness_formatter_reports_progress_without_surfacing_question_interruptions"
    )
    print()


def test_ui_refreshes_report_from_existing_attached_workstream_artifacts() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")
    attach_workstream_artifact(
        tree,
        "Plot and Chapter Structure",
        "plot_structure",
    )

    shell = SimpleNamespace(
        objective_tree_state=tree,
        latest_higher_synthesis_readiness_report=None,
        latest_higher_synthesis_readiness_message="",
    )

    report = CrankshaftUIShell._v5_13_3_refresh_higher_synthesis_readiness(shell)

    assert report.available_input_count == 3
    assert report.sufficient_for_first_multi_workstream_preview is True
    assert "3/5 workstream artifacts available" in (
        shell.latest_higher_synthesis_readiness_message
    )

    formatted = CrankshaftUIShell._format_v5_13_3_higher_synthesis_readiness(
        shell
    )

    assert "First Multi-Workstream Upward Preview Threshold: REACHED" in formatted

    print("PASS: ui_refreshes_report_from_existing_attached_workstream_artifacts")
    print()


def test_production_descriptor_no_longer_forces_review_capture_after_attachment() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_10_center_primary_action_descriptor
    )

    assert "workstream_artifact_ready_for_higher_synthesis" in source
    assert "Ready for Higher Synthesis" in source
    assert "does not force review-question capture" in source

    print(
        "PASS: production_descriptor_no_longer_forces_review_capture_after_attachment"
    )
    print()


def test_v5_13_3_module_preserves_no_question_or_execution_boundary() -> None:
    import higher_synthesis_readiness

    source = inspect.getsource(higher_synthesis_readiness)

    forbidden = [
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "capture_approved_guidance_from_conversation(",
        "build_parent_synthesis_artifact_from_packet(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: v5_13_3_module_preserves_no_question_or_execution_boundary")
    print()


def main() -> None:
    test_v5_13_3_contract_exists()
    test_clean_demo_tree_starts_with_zero_available_higher_inputs()
    test_three_workstream_artifacts_accumulate_as_higher_synthesis_inputs()
    test_readiness_formatter_reports_progress_without_surfacing_question_interruptions()
    test_ui_refreshes_report_from_existing_attached_workstream_artifacts()
    test_production_descriptor_no_longer_forces_review_capture_after_attachment()
    test_v5_13_3_module_preserves_no_question_or_execution_boundary()

    print("=" * 80)
    print(
        "ALL V5.13.3 ZERO-INTERRUPTION MULTI-WORKSTREAM "
        "PRODUCTION FOUNDATION TESTS PASSED"
    )
    print("=" * 80)


if __name__ == "__main__":
    main()