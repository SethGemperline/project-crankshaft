from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY,
    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION,
    build_child_output_source_from_generated_content,
    accept_child_output_source_for_upward_synthesis,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.6
# READINESS-GATED PARENT SYNTHESIS DRAFT TESTS
# ============================================================
#
# Purpose:
# - Prove parent synthesis draft generation can be gated by accepted child output readiness.
# - Prove the resulting parent packet/artifact uses accepted child output sources,
#   not scaffold ObjectiveTree metadata.
# - Prove not-ready parents are blocked before parent draft generation.
#
# Boundary:
# - Readiness-gated draft only.
# - No AI call.
# - No parent artifact attachment.
# - No review capture.
# - No ObjectiveTree node creation.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Judgment routing.
# - No global memory flooding.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.8.6 readiness-gated parent synthesis fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message=(
            "No parent synthesis artifact draft has been generated yet."
        ),
        latest_parent_synthesis_readiness_result=None,
        latest_parent_synthesis_readiness_message=(
            "Parent synthesis readiness has not been evaluated yet."
        ),
        latest_accepted_output_parent_synthesis_message=(
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        ),
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        objective_tree_visual_skeleton_text=None,
        objective_tree_card_map_canvas=None,
        objective_tree_card_map_frame=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def build_accepted_source_for_child(child, parent):
    return accept_child_output_source_for_upward_synthesis(
        build_child_output_source_from_generated_content(
            child_objective_node_id=child.objective_node_id,
            parent_objective_node_id=parent.objective_node_id,
            child_label=child.label,
            child_structural_role="child_objective",
            objective_answered=f"Generate accepted child output for {child.label}.",
            generated_content=(
                f"{child.label} generated accepted child output for the Character System. "
                f"This content is real accepted child material and should replace scaffold metadata."
            ),
            parent_ready_summary=(
                f"{child.label} accepted parent-ready summary for Character System synthesis."
            ),
            key_decisions=[
                f"{child.label} supplies a concrete Character System decision."
            ],
            assumptions=[
                f"{child.label} assumption supports parent integration."
            ],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[
                f"{child.label} reusable context for parent synthesis."
            ],
            provider_name="fake_child_output_provider",
            provider_run_ref=f"provider_run_{child.objective_node_id}_v5_8_6",
            generation_prompt_ref=f"prompt_{child.objective_node_id}_v5_8_6",
        ),
        operator_acceptance_ref=f"operator_acceptance_{child.objective_node_id}_v5_8_6",
        accepted_at="2026-05-16T05:20:00+00:00",
    )


def bridge_child(tree, child, parent):
    source = build_accepted_source_for_child(child, parent)

    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=child.objective_node_id,
        source=source,
        operator_bridge_ref=f"operator_bridge_{child.objective_node_id}_v5_8_6",
        notes="V5.8.6 accepted-output parent synthesis fixture.",
    )

    assert result.bridged, result.blocking_flags
    return source


def bridge_all_character_system_children(tree, character_system):
    for label in [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]:
        child = find_node_by_label(tree, label)
        bridge_child(tree, child, character_system)


def tree_shape_signature(tree):
    return {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_accepted_output_parent_synthesis_version_exists() -> None:
    assert (
        ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION
        == "v5_8_6_readiness_gated_parent_synthesis_from_accepted_outputs"
    )

    print("PASS: accepted_output_parent_synthesis_version_exists")
    print()


def test_not_ready_parent_blocks_ready_draft_generation() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    shape_before = tree_shape_signature(tree)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(shell)

    assert result is False
    assert shell.latest_parent_synthesis_artifact is None
    assert shell.latest_parent_synthesis_readiness_result is not None
    assert shell.latest_parent_synthesis_readiness_result.ready is False
    assert "readiness gate is not ready" in (
        shell.latest_accepted_output_parent_synthesis_message
    )
    assert "Parent synthesis NOT READY" in (
        shell.latest_parent_synthesis_readiness_result.message
    ) or "Parent synthesis is NOT READY" in (
        shell.latest_parent_synthesis_readiness_result.message
    )

    assert tree_shape_signature(tree) == shape_before

    print("PASS: not_ready_parent_blocks_ready_draft_generation")
    print()


def test_ready_parent_builds_draft_from_accepted_child_outputs() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    bridge_all_character_system_children(tree, character_system)
    shape_before = tree_shape_signature(tree)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(shell)

    assert result is True
    assert shell.latest_parent_synthesis_readiness_result is not None
    assert shell.latest_parent_synthesis_readiness_result.ready is True
    assert shell.latest_parent_synthesis_packet is not None
    assert shell.latest_parent_synthesis_artifact is not None
    assert "Ready parent synthesis draft built." in shell.status_var.value

    packet = shell.latest_parent_synthesis_packet
    artifact = shell.latest_parent_synthesis_artifact

    joined_summaries = "\n".join(packet.child_packet_summaries)

    assert "Protagonist accepted parent-ready summary" in joined_summaries
    assert "Antagonist / Opposition accepted parent-ready summary" in joined_summaries
    assert "Supporting Cast accepted parent-ready summary" in joined_summaries

    assert "preview source packet built from current ObjectiveTree child metadata" not in joined_summaries
    assert "Replace this preview packet with real accepted child output" not in joined_summaries

    assert "Protagonist accepted parent-ready summary" in artifact.integrated_summary
    assert "Antagonist / Opposition accepted parent-ready summary" in artifact.integrated_summary
    assert "Supporting Cast accepted parent-ready summary" in artifact.integrated_summary

    assert ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY in packet.metadata
    assert ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY in artifact.metadata

    packet_payload = packet.metadata[ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY]
    artifact_payload = artifact.metadata[ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY]

    assert packet_payload["readiness_ready"] is True
    assert artifact_payload["readiness_ready"] is True
    assert packet_payload["accepted_child_labels"] == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert artifact_payload["missing_child_labels"] == []

    assert tree_shape_signature(tree) == shape_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: ready_parent_builds_draft_from_accepted_child_outputs")
    print()


def test_ready_parent_status_and_preview_are_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    bridge_all_character_system_children(tree, character_system)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(shell)

    status_text = CrankshaftUIShell._format_accepted_output_parent_synthesis_status(
        shell
    )

    assert "ACCEPTED-OUTPUT PARENT SYNTHESIS STATUS" in status_text
    assert "Built V5.8.6 readiness-gated parent synthesis draft" in status_text
    assert "Latest artifact:" in status_text
    assert "Character System" in status_text

    preview_text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "ACCEPTED-OUTPUT PARENT SYNTHESIS MESSAGE" in preview_text
    assert "Built V5.8.6 readiness-gated parent synthesis draft" in preview_text
    assert "PARENT SYNTHESIS ARTIFACT DRAFT" in preview_text
    assert "Protagonist accepted parent-ready summary" in preview_text

    print("PASS: ready_parent_status_and_preview_are_operator_readable")
    print()


def test_ready_parent_button_and_status_sources_are_exposed() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    selected_detail_source = inspect.getsource(
        CrankshaftUIShell._format_selected_objective_detail_panel
    )
    workflow_source = inspect.getsource(
        CrankshaftUIShell._format_objective_tree_workflow_state_panel
    )

    assert 'text="Build Ready Parent Draft"' in right_panel_source
    assert "command=self._main_workflow_build_ready_parent_synthesis_draft" in (
        right_panel_source
    )
    assert "_format_accepted_output_parent_synthesis_status" in selected_detail_source
    assert "_format_accepted_output_parent_synthesis_status" in workflow_source

    print("PASS: ready_parent_button_and_status_sources_are_exposed")
    print()


def test_v5_8_6_preserves_ready_draft_only_boundary() -> None:
    methods = [
        CrankshaftUIShell.build_ready_parent_synthesis_draft_from_accepted_outputs,
        CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft,
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_8_6_preserves_ready_draft_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.6 READINESS-GATED PARENT SYNTHESIS DRAFT TESTS")
    print("=" * 80)
    print()

    test_accepted_output_parent_synthesis_version_exists()
    test_not_ready_parent_blocks_ready_draft_generation()
    test_ready_parent_builds_draft_from_accepted_child_outputs()
    test_ready_parent_status_and_preview_are_operator_readable()
    test_ready_parent_button_and_status_sources_are_exposed()
    test_v5_8_6_preserves_ready_draft_only_boundary()

    print("=" * 80)
    print("ALL V5.8.6 READINESS-GATED PARENT SYNTHESIS DRAFT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()