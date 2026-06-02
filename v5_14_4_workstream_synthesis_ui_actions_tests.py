from __future__ import annotations

import inspect
from types import SimpleNamespace

from level_synthesis import (
    LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.14.4
# WORKSTREAM SYNTHESIS UI ACTIONS TESTS
# ============================================================
#
# Purpose:
# - Expose V5.14.3 parent/workstream artifact building through the existing
#   center-map selected-node workflow action.
# - Keep synthesis action attached to the selected parent/workstream card.
# - Avoid adding another side-panel/bottom-drawer button pile.
#
# Boundary:
# - UI action routing only.
# - No AI call.
# - No automatic artifact attachment.
# - No question capture.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


class DummyStatusVar:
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


def mark_character_system_children_ready(tree) -> None:
    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")


def make_shell_stub(tree, selected_label: str):
    selected = find_node_by_label(tree, selected_label)

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected.objective_node_id,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message="",
        latest_accepted_output_parent_synthesis_message="",
        latest_level_synthesis_parent_artifact_build_result=None,
        latest_level_synthesis_parent_artifact_build_message="",
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_artifact_attachment_message="",
        latest_higher_synthesis_readiness_message="",
        status_var=DummyStatusVar(),
        drawer_lines=[],
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)

    return shell


def patch_safe_refreshes():
    original_detail = CrankshaftUIShell._safe_refresh_selected_objective_detail_panel
    original_workflow = CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel
    original_visual = CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = lambda self: None

    return original_detail, original_workflow, original_visual


def restore_safe_refreshes(originals):
    (
        original_detail,
        original_workflow,
        original_visual,
    ) = originals

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = original_detail
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = original_workflow
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = original_visual


def test_workstream_synthesis_ui_action_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "build_level_parent_workstream_synthesis_artifact_for_selected_node" in source
    assert "_main_workflow_build_level_parent_synthesis_artifact" in source
    assert "_v5_14_4_center_parent_synthesis_action_descriptor" in source
    assert "build_level_parent_synthesis_artifact" in source
    assert "Synthesize Parent" in source
    assert "build_parent_workstream_synthesis_artifact_from_immediate_sources" in source

    print("PASS: workstream_synthesis_ui_action_contract_exists")
    print()


def test_center_descriptor_exposes_synthesize_parent_when_children_ready() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree, "Character System")

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "build_level_parent_synthesis_artifact"
    assert descriptor["button_text"] == "Synthesize Parent"
    assert descriptor["target_parent_id"] == shell.selected_objective_node_id
    assert "Character System" in descriptor["message"]

    print("PASS: center_descriptor_exposes_synthesize_parent_when_children_ready")
    print(descriptor)
    print()


def test_center_action_builds_v5_14_parent_artifact_without_attachment() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree, "Character System")
    originals = patch_safe_refreshes()

    try:
        descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

        assert descriptor["action_key"] == "build_level_parent_synthesis_artifact"

        result = CrankshaftUIShell._v5_10_run_center_primary_workflow_action(
            shell
        )

        assert result is True
    finally:
        restore_safe_refreshes(originals)

    build_result = shell.latest_level_synthesis_parent_artifact_build_result
    artifact = shell.latest_parent_synthesis_artifact
    character_system = find_node_by_label(tree, "Character System")

    assert build_result is not None
    assert build_result.built is True
    assert artifact is not None
    assert artifact.owner_objective_node_id == character_system.objective_node_id
    assert artifact.metadata["level_synthesis_version"] == (
        LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
    )
    assert artifact.metadata["immediate_child_only"] is True
    assert artifact.metadata["raw_descendant_flattening_rejected"] is True

    # V5.14.4 build action is draft-only. It must not attach automatically.
    assert (
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
        not in character_system.metadata
    )

    assert "Built parent/workstream synthesis artifact" in (
        shell.latest_level_synthesis_parent_artifact_build_message
    )

    print("PASS: center_action_builds_v5_14_parent_artifact_without_attachment")
    print(shell.latest_level_synthesis_parent_artifact_build_message)
    print()


def test_descriptor_moves_to_attach_after_v5_14_artifact_build() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree, "Character System")
    originals = patch_safe_refreshes()

    try:
        result = (
            CrankshaftUIShell._main_workflow_build_level_parent_synthesis_artifact(
                shell
            )
        )
        assert result is True
    finally:
        restore_safe_refreshes(originals)

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "attach_parent_draft"
    assert descriptor["button_text"] == "Attach Parent Artifact"

    print("PASS: descriptor_moves_to_attach_after_v5_14_artifact_build")
    print(descriptor)
    print()


def test_v5_14_4_does_not_create_new_button_wall() -> None:
    build_right_panels_source = inspect.getsource(
        CrankshaftUIShell._build_right_panels
    )
    render_center_source = inspect.getsource(
        CrankshaftUIShell._render_v5_10_center_workflow_surface
    )

    assert "Synthesize Parent" not in build_right_panels_source
    assert "build_level_parent_synthesis_artifact" not in build_right_panels_source

    assert "_v5_10_center_primary_action_descriptor" in render_center_source

    print("PASS: v5_14_4_does_not_create_new_button_wall")
    print()


if __name__ == "__main__":
    test_workstream_synthesis_ui_action_contract_exists()
    test_center_descriptor_exposes_synthesize_parent_when_children_ready()
    test_center_action_builds_v5_14_parent_artifact_without_attachment()
    test_descriptor_moves_to_attach_after_v5_14_artifact_build()
    test_v5_14_4_does_not_create_new_button_wall()

    print("ALL V5.14.4 WORKSTREAM SYNTHESIS UI ACTIONS TESTS PASSED")