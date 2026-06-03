from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis import (
    HIGHER_SYNTHESIS_PACKET_STATUS_READY,
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.6
# HIGHER SYNTHESIS UI VISIBILITY TESTS
# ============================================================
#
# Purpose:
# - Surface V5.13.4 higher synthesis packet and V5.13.5 root draft preview
#   through existing operator UI/status surfaces.
# - Keep center-map / selected-detail ownership without creating a new button wall.
#
# Boundary:
# - No AI call.
# - No root artifact attachment.
# - No question capture.
# - No Node Chat expansion.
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
        artifact_id=f"artifact_{marker}_v5_13_6",
        owner_objective_node_id=workstream.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{workstream.label} — Parent Artifact",
        integrated_summary=(
            f"{workstream.label} is preserved as an operator-visible "
            f"higher synthesis input for marker {marker}."
        ),
        accepted_facts=[
            f"{workstream.label} visible fact one.",
            f"{workstream.label} visible fact two.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[
            "Optional maintenance-only question that must not interrupt UI visibility."
        ],
        revision_requests=[],
        recommended_next_actions=[
            "Carry this workstream into the root-facing preview."
        ],
        source_child_packet_refs=[
            f"packet_{marker}_child_1",
            f"packet_{marker}_child_2",
        ],
        operator_approval_ref=f"operator_approval_{marker}_v5_13_6",
        created_at="2026-05-30T00:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}_v5_13_6",
        metadata={
            "v5_13_6_fixture": True,
        },
    )


def attach_workstream_artifact(tree, label: str, marker: str):
    workstream = find_node_by_label(tree, label)
    artifact = make_parent_artifact(workstream, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=workstream.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}_v5_13_6",
        notes="V5.13.6 higher synthesis UI visibility fixture.",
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


def make_shell_stub(tree):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=find_node_by_label(
            tree,
            "Story Outline",
        ).objective_node_id,
        latest_higher_synthesis_readiness_report=None,
        latest_higher_synthesis_readiness_message="",
        latest_higher_synthesis_packet=None,
        latest_higher_synthesis_root_draft_preview=None,
        latest_higher_synthesis_root_preview_message="",
    )


def test_ui_visibility_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_13_6_build_and_store_higher_synthesis_root_preview" in source
    assert "_format_v5_13_6_higher_synthesis_root_preview" in source
    assert "V5.13.6 HIGHER SYNTHESIS UI VISIBILITY" in source

    print("PASS: ui_visibility_helpers_exist")
    print()


def test_ui_builds_and_stores_higher_packet_and_root_preview_from_tree() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)

    preview = (
        CrankshaftUIShell._v5_13_6_build_and_store_higher_synthesis_root_preview(
            shell
        )
    )

    assert shell.latest_higher_synthesis_packet is not None
    assert shell.latest_higher_synthesis_root_draft_preview is not None

    assert (
        shell.latest_higher_synthesis_packet.status
        == HIGHER_SYNTHESIS_PACKET_STATUS_READY
    )
    assert preview.status == HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY
    assert preview.ready_for_operator_review is True
    assert preview.question_interruption_required is False
    assert "ready for operator review" in (
        shell.latest_higher_synthesis_root_preview_message.lower()
    )

    print("PASS: ui_builds_and_stores_higher_packet_and_root_preview_from_tree")
    print()


def test_ui_formatter_surfaces_root_preview_without_question_capture() -> None:
    tree = build_default_novel_objective_tree()
    attach_three_workstream_artifacts(tree)

    shell = make_shell_stub(tree)

    formatted = CrankshaftUIShell._format_v5_13_6_higher_synthesis_root_preview(
        shell
    )

    assert "V5.13.6 HIGHER SYNTHESIS UI VISIBILITY" in formatted
    assert "V5.13.4 HIGHER-LEVEL SYNTHESIS PACKET" in formatted
    assert "V5.13.5 HIGHER-LEVEL ROOT DRAFT PREVIEW" in formatted
    assert "Ready for Higher-Level Draft Preview: True" in formatted
    assert "Ready for Operator Review: True" in formatted
    assert "Question Interruption Required: False" in formatted
    assert "- Story Foundation" in formatted
    assert "- Character System" in formatted
    assert "- Plot and Chapter Structure" in formatted
    assert "Optional maintenance-only question" not in formatted
    assert "does not call AI" in formatted

    print("PASS: ui_formatter_surfaces_root_preview_without_question_capture")
    print()


def test_existing_surfaces_reference_higher_synthesis_visibility_without_new_button_wall() -> None:
    status_source = inspect.getsource(
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status
    )
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )
    build_source = inspect.getsource(
        CrankshaftUIShell._build_right_panels
    )

    assert "_format_v5_13_6_higher_synthesis_root_preview" in status_source
    assert "_format_v5_13_6_higher_synthesis_root_preview" in preview_source
    assert "V5.13.6 HIGHER SYNTHESIS ROOT PREVIEW" in preview_source

    assert "Build Root Preview" not in build_source
    assert "Generate Higher Synthesis" not in build_source
    assert "Root Draft Button" not in build_source

    print("PASS: existing_surfaces_reference_higher_synthesis_visibility_without_new_button_wall")
    print()


def test_v5_13_6_preserves_display_only_boundary() -> None:
    helper_source = inspect.getsource(
        CrankshaftUIShell._v5_13_6_build_and_store_higher_synthesis_root_preview
    )

    forbidden = [
        "build_parent_synthesis_artifact_from_packet(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "request_grounded_node_ai_collaboration_turn(",
        "create_runtime_task(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle(",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in helper_source, forbidden_text

    print("PASS: v5_13_6_preserves_display_only_boundary")
    print()


def test_ui_does_not_mark_root_preview_ready_with_only_two_workstreams() -> None:
    tree = build_default_novel_objective_tree()

    attach_workstream_artifact(tree, "Story Foundation", "story_foundation")
    attach_workstream_artifact(tree, "Character System", "character_system")

    shell = make_shell_stub(tree)

    preview = (
        CrankshaftUIShell._v5_13_6_build_and_store_higher_synthesis_root_preview(
            shell
        )
    )

    assert shell.latest_higher_synthesis_packet is not None
    assert shell.latest_higher_synthesis_packet.available_input_count == 2
    assert (
        shell.latest_higher_synthesis_packet.ready_for_higher_level_draft_preview
        is False
    )

    assert preview.built is False
    assert preview.ready_for_operator_review is False
    assert "not ready" in shell.latest_higher_synthesis_root_preview_message.lower()

    formatted = CrankshaftUIShell._format_v5_13_6_higher_synthesis_root_preview(
        shell
    )

    assert "Available Workstream Inputs: 2/5" in formatted
    assert "Ready for Higher-Level Draft Preview: False" in formatted
    assert "Ready for Operator Review: False" in formatted
    assert "higher_synthesis_packet_not_ready_for_root_preview" in formatted

    print("PASS: ui_does_not_mark_root_preview_ready_with_only_two_workstreams")
    print()

def main() -> None:
    test_ui_visibility_helpers_exist()
    test_ui_builds_and_stores_higher_packet_and_root_preview_from_tree()
    test_ui_formatter_surfaces_root_preview_without_question_capture()
    test_ui_does_not_mark_root_preview_ready_with_only_two_workstreams()
    test_existing_surfaces_reference_higher_synthesis_visibility_without_new_button_wall()
    test_v5_13_6_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.13.6 HIGHER SYNTHESIS UI VISIBILITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()