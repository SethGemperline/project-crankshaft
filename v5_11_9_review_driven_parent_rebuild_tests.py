from __future__ import annotations

import inspect

from upward_synthesis import (
    PARENT_SYNTHESIS_REBUILD_METADATA_KEY,
)

from ui_shell import CrankshaftUIShell

from v5_11_6_targeted_feedback_regeneration_tests import (
    fake_review_capture_result,
    find_node_by_label,
    make_shell_stub,
)

from v5_9_7_parent_synthesis_rebuild_from_revised_outputs_tests import (
    bridge_all_character_system_children,
)

from objective_tree_demo_templates import build_default_novel_objective_tree


# ============================================================
# PROJECT CRANKSHAFT V5.11.9
# REVIEW-DRIVEN PARENT REBUILD TESTS
# ============================================================
#
# Purpose:
# - Rebuild the owning parent/workstream draft after a selected review item
#   drove child regeneration, acceptance, and upward write.
# - Reuse the existing V5.9.7 parent synthesis rebuild mechanism.
# - Preserve a lightweight origin review snapshot for later reconciliation.
#
# Boundary:
# - parent draft rebuild only.
# - Does not attach rebuilt artifact automatically.
# - Does not resolve review items automatically.
# - Does not recapture review items automatically.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


def prepare_shell_with_written_revised_protagonist_output():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    # Establish a fully ready original Character System draft first.
    bridge_all_character_system_children(tree, character_system, marker="ORIGINAL")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    # State required by existing V5.8/V5.9 parent-draft and rebuild paths.
    shell.latest_parent_synthesis_packet = None
    shell.latest_parent_synthesis_packet_message = (
        "No parent synthesis packet has been built yet."
    )
    shell.latest_parent_synthesis_artifact = None
    shell.latest_parent_synthesis_artifact_message = (
        "No parent synthesis artifact draft has been generated yet."
    )
    shell.latest_parent_synthesis_artifact_attachment_result = None
    shell.latest_parent_synthesis_artifact_attachment_message = (
        "No parent synthesis artifact has been attached yet."
    )
    shell.latest_parent_synthesis_readiness_result = None
    shell.latest_parent_synthesis_readiness_message = (
        "Parent synthesis readiness has not been evaluated yet."
    )
    shell.latest_accepted_output_parent_synthesis_message = (
        "No readiness-gated accepted-output parent synthesis draft has been built yet."
    )
    shell.latest_parent_synthesis_rebuild_result = None
    shell.latest_parent_synthesis_rebuild_message = (
        "No parent synthesis rebuild from revised outputs has been performed yet."
    )
    shell.latest_parent_synthesis_rebuild_count = 0
    shell.parent_synthesis_packet_preview_window = None
    shell.parent_synthesis_packet_preview_text = None
    shell.latest_review_driven_parent_rebuild_origin_item = None
    shell.latest_review_driven_parent_rebuild_message = (
        "No parent rebuild has been launched from a targeted review revision yet."
    )

    built = CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(
        shell
    )
    assert built is True

    original_packet_id = shell.latest_parent_synthesis_packet.synthesis_packet_id
    original_artifact_id = shell.latest_parent_synthesis_artifact.artifact_id

    # Simulate attached original draft and captured review item.
    shell.latest_parent_synthesis_artifact_attachment_result = type(
        "AttachmentStub",
        (),
        {"attached": True},
    )()
    shell.latest_parent_synthesis_artifact_attachment_message = (
        "Original Character System parent draft attached."
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system,
        protagonist,
    )
    shell.latest_parent_synthesis_review_capture_message = (
        "Original Character System review item captured."
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_regen_1"

    loaded = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )
    assert loaded is True

    regenerated = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )
    assert regenerated is True

    accepted = CrankshaftUIShell._v5_11_accept_regenerated_child_output_for_review_loop(
        shell
    )
    assert accepted is True

    written = CrankshaftUIShell._v5_11_write_accepted_regenerated_child_output_upward_source(
        shell
    )
    assert written is True

    return (
        shell,
        character_system,
        protagonist,
        original_packet_id,
        original_artifact_id,
    )


def test_review_driven_parent_rebuild_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.9" in source
    assert "REVIEW-DRIVEN REVISED PARENT SYNTHESIS REBUILD BRIDGE" in source
    assert "def _v5_11_rebuild_parent_synthesis_from_revised_feedback" in source

    print("PASS: review_driven_parent_rebuild_helpers_exist")
    print()


def test_written_revised_child_output_rebuilds_owning_parent_draft() -> None:
    (
        shell,
        character_system,
        _protagonist,
        original_packet_id,
        original_artifact_id,
    ) = prepare_shell_with_written_revised_protagonist_output()

    result = CrankshaftUIShell._v5_11_rebuild_parent_synthesis_from_revised_feedback(
        shell
    )

    rebuild_result = shell.latest_parent_synthesis_rebuild_result

    assert result is True
    assert rebuild_result is not None
    assert rebuild_result.rebuilt is True
    assert rebuild_result.parent_objective_node_id == character_system.objective_node_id
    assert shell.selected_objective_node_id == character_system.objective_node_id
    assert shell.latest_parent_synthesis_packet.synthesis_packet_id != original_packet_id
    assert shell.latest_parent_synthesis_artifact.artifact_id != original_artifact_id
    assert shell.latest_parent_synthesis_rebuild_count == 1
    assert PARENT_SYNTHESIS_REBUILD_METADATA_KEY in (
        shell.latest_parent_synthesis_artifact.metadata
    )
    assert "Originating review item remains pending explicit reconciliation" in (
        shell.latest_review_driven_parent_rebuild_message
    )

    print("PASS: written_revised_child_output_rebuilds_owning_parent_draft")
    print()


def test_rebuild_preserves_origin_item_while_clearing_stale_capture() -> None:
    shell, _character_system, _protagonist, _packet_id, _artifact_id = (
        prepare_shell_with_written_revised_protagonist_output()
    )

    result = CrankshaftUIShell._v5_11_rebuild_parent_synthesis_from_revised_feedback(
        shell
    )

    assert result is True
    assert shell.latest_review_driven_parent_rebuild_origin_item is not None
    assert (
        shell.latest_review_driven_parent_rebuild_origin_item.review_item_id
        == "review_item_regen_1"
    )

    # Existing V5.9.7 behavior remains correct: prior captured review state was
    # tied to the old draft and must not pretend to belong to the rebuilt draft.
    assert shell.latest_parent_synthesis_review_capture_result is None
    assert "rebuilt draft" in shell.latest_parent_synthesis_review_capture_message

    print("PASS: rebuild_preserves_origin_item_while_clearing_stale_capture")
    print()


def test_parent_rebuild_requires_upward_write_first() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system,
        protagonist,
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_regen_1"

    loaded = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )
    assert loaded is True

    regenerated = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )
    assert regenerated is True

    accepted = CrankshaftUIShell._v5_11_accept_regenerated_child_output_for_review_loop(
        shell
    )
    assert accepted is True

    result = CrankshaftUIShell._v5_11_rebuild_parent_synthesis_from_revised_feedback(
        shell
    )

    assert result is False
    assert "has not been written upward yet" in (
        shell.latest_review_driven_parent_rebuild_message
    )

    print("PASS: parent_rebuild_requires_upward_write_first")
    print()


def test_review_panel_exposes_rebuild_revised_parent_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.9 Review-Driven Revised Parent Synthesis Rebuild Bridge" in source
    assert "Rebuild Revised Parent" in source
    assert "V5.11.9 revised parent rebuild" in source

    print("PASS: review_panel_exposes_rebuild_revised_parent_button")
    print()


def test_context_block_exposes_parent_rebuild_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Parent rebuild: complete from revised child output" in source
    assert "Parent rebuild: revised upward source ready for rebuild." in source
    assert "Available now in V5.11.9" in source
    assert "rebuild parent draft from revised upward source" in source

    print("PASS: context_block_exposes_parent_rebuild_status")
    print()


def test_review_driven_parent_rebuild_preserves_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_rebuild_parent_synthesis_from_revised_feedback
    )

    forbidden_calls = [
        "attach_parent_synthesis_artifact_to_objective_node(",
        "update_parent_synthesis_review_capture_item_status(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, forbidden

    assert "_main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs" in source

    print("PASS: review_driven_parent_rebuild_preserves_boundaries")
    print()


def main() -> None:
    test_review_driven_parent_rebuild_helpers_exist()
    test_written_revised_child_output_rebuilds_owning_parent_draft()
    test_rebuild_preserves_origin_item_while_clearing_stale_capture()
    test_parent_rebuild_requires_upward_write_first()
    test_review_panel_exposes_rebuild_revised_parent_button()
    test_context_block_exposes_parent_rebuild_status()
    test_review_driven_parent_rebuild_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.9 REVIEW-DRIVEN PARENT REBUILD TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()