from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_ATTACHMENT_VERSION,
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
    format_parent_synthesis_artifact_attachment_result,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.7.5
# ATTACH SYNTHESIS ARTIFACT TO OBJECTIVETREE NODE TESTS
# ============================================================
#
# Purpose:
# - Prove an approved parent synthesis artifact can attach to the selected
#   ObjectiveTree node.
# - Prove attachment writes only selected-node metadata.
# - Prove Selected Detail / Workflow / Preview surfaces can report attachment.
#
# Boundary:
# - Operator-approved attachment only.
# - No AI call.
# - No synthesis execution.
# - No ObjectiveTree node creation.
# - No ObjectiveTree shape mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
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
        objective_tree_selection_message="V5.7.5 attachment fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message=(
            "No parent synthesis artifact draft has been generated yet."
        ),
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_artifact_attachment_message=(
            "No parent synthesis artifact has been attached yet."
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


def build_shell_with_character_system_artifact():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)
    CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(shell)

    assert shell.latest_parent_synthesis_artifact is not None

    return shell, tree, character_system


def test_attachment_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_ARTIFACT_ATTACHMENT_VERSION
        == "v5_7_5_attach_synthesis_artifact_to_objective_node"
    )

    print("PASS: attachment_version_exists")
    print()


def test_attach_artifact_to_selected_objective_node_metadata() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()
    root = tree.get_root_node()
    protagonist = find_node_by_label(tree, "Protagonist")

    tree_before = copy.deepcopy(tree.to_dict())

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact=shell.latest_parent_synthesis_artifact,
        operator_approval_ref="operator_approval_v5_7_5_character_system",
        notes="Attach Character System synthesis package.",
    )

    assert result.attached
    assert result.objective_node_id == character_system.objective_node_id
    assert result.objective_node_label == "Character System"
    assert result.artifact_id == shell.latest_parent_synthesis_artifact.artifact_id
    assert result.metadata_key == PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY
    assert not result.blocking_flags

    metadata = character_system.metadata

    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY in metadata
    assert len(metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY]) == 1

    attachment = metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY][0]

    assert attachment["artifact_id"] == result.artifact_id
    assert attachment["operator_approval_ref"] == "operator_approval_v5_7_5_character_system"
    assert attachment["attached_objective_node_id"] == character_system.objective_node_id
    assert attachment["attached_objective_node_label"] == "Character System"

    # Tree shape is unchanged.
    assert tree.root_objective_node_id == tree_before["root_objective_node_id"]
    assert set(tree.nodes_by_id.keys()) == set(tree_before["nodes_by_id"].keys())
    assert root.child_objective_node_ids == tree_before["nodes_by_id"][root.objective_node_id]["child_objective_node_ids"]
    assert protagonist.child_objective_node_ids == tree_before["nodes_by_id"][protagonist.objective_node_id]["child_objective_node_ids"]

    # Attachment is not written to unrelated nodes.
    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY not in root.metadata
    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY not in protagonist.metadata

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: attach_artifact_to_selected_objective_node_metadata")
    print()


def test_attach_blocks_missing_operator_approval() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()
    tree_before = copy.deepcopy(tree.to_dict())

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact=shell.latest_parent_synthesis_artifact,
        operator_approval_ref="",
    )

    assert not result.attached
    assert "missing_operator_approval_ref" in result.blocking_flags
    assert tree.to_dict() == tree_before

    print("PASS: attach_blocks_missing_operator_approval")
    print()


def test_attach_blocks_wrong_selected_node() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()
    root = tree.get_root_node()
    assert root is not None

    tree_before = copy.deepcopy(tree.to_dict())

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=root.objective_node_id,
        artifact=shell.latest_parent_synthesis_artifact,
        operator_approval_ref="operator_approval_wrong_node",
    )

    assert not result.attached
    assert "artifact_owner_objective_node_mismatch" in result.blocking_flags
    assert tree.to_dict() == tree_before

    print("PASS: attach_blocks_wrong_selected_node")
    print()


def test_ui_workflow_attach_latest_artifact_to_selected_node() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()

    result = CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)

    assert result is True
    assert shell.latest_parent_synthesis_artifact_attachment_result is not None
    assert shell.latest_parent_synthesis_artifact_attachment_result.attached
    assert "Parent synthesis artifact attached." in shell.status_var.value

    metadata = character_system.metadata

    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY in metadata
    assert len(metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY]) == 1

    status_text = CrankshaftUIShell._format_selected_node_synthesis_artifact_status(
        shell
    )

    assert "SYNTHESIS ARTIFACT STATUS" in status_text
    assert "Attached artifacts: 1" in status_text
    assert "Character System" in status_text
    assert shell.latest_parent_synthesis_artifact.artifact_id in status_text

    print("PASS: ui_workflow_attach_latest_artifact_to_selected_node")
    print()


def test_preview_window_content_reports_attachment_status() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()

    CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)

    text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "ATTACHMENT MESSAGE" in text
    assert "PARENT SYNTHESIS ARTIFACT ATTACHMENT" in text
    assert "Attached: True" in text
    assert "Objective Node: Character System" in text
    assert shell.latest_parent_synthesis_artifact.artifact_id in text

    print("PASS: preview_window_content_reports_attachment_status")
    print()


def test_selected_detail_and_workflow_sources_include_synthesis_status() -> None:
    source_detail = inspect.getsource(CrankshaftUIShell._format_selected_objective_detail_panel)
    source_workflow = inspect.getsource(CrankshaftUIShell._format_objective_tree_workflow_state_panel)
    source_buttons = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "_format_selected_node_synthesis_artifact_status" in source_detail
    assert "_format_selected_node_synthesis_artifact_status" in source_workflow

    assert 'text="Approve + Attach Synthesis"' in source_buttons
    assert "command=self._main_workflow_attach_parent_synthesis_artifact" in source_buttons

    print("PASS: selected_detail_and_workflow_sources_include_synthesis_status")
    print()


def test_attachment_result_formatter_is_operator_readable() -> None:
    shell, tree, character_system = build_shell_with_character_system_artifact()

    CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)

    text = format_parent_synthesis_artifact_attachment_result(
        shell.latest_parent_synthesis_artifact_attachment_result
    )

    assert "PARENT SYNTHESIS ARTIFACT ATTACHMENT" in text
    assert "Attached: True" in text
    assert "Objective Node: Character System" in text
    assert "Operator Approval Ref:" in text
    assert "Attached Artifact Refs:" in text

    print("PASS: attachment_result_formatter_is_operator_readable")
    print()


def test_v5_7_5_preserves_attachment_only_boundary() -> None:
    methods = [
        attach_parent_synthesis_artifact_to_objective_node,
        CrankshaftUIShell.approve_and_attach_latest_parent_synthesis_artifact_to_selected_node,
        CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact,
        CrankshaftUIShell._format_selected_node_synthesis_artifact_status,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_7_5_preserves_attachment_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.5 ATTACH SYNTHESIS ARTIFACT TO OBJECTIVETREE NODE TESTS")
    print("=" * 80)
    print()

    test_attachment_version_exists()
    test_attach_artifact_to_selected_objective_node_metadata()
    test_attach_blocks_missing_operator_approval()
    test_attach_blocks_wrong_selected_node()
    test_ui_workflow_attach_latest_artifact_to_selected_node()
    test_preview_window_content_reports_attachment_status()
    test_selected_detail_and_workflow_sources_include_synthesis_status()
    test_attachment_result_formatter_is_operator_readable()
    test_v5_7_5_preserves_attachment_only_boundary()

    print("=" * 80)
    print("ALL V5.7.5 ATTACH SYNTHESIS ARTIFACT TO OBJECTIVETREE NODE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()