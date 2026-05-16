from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_CAPTURE_VERSION,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    build_parent_synthesis_review_items_from_artifact,
    capture_parent_synthesis_review_items_on_attached_artifact,
    format_parent_synthesis_review_capture_result,
    parent_synthesis_review_capture_has_open_items,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.7.6
# HUMAN QUESTION / REVISION REQUEST CAPTURE TESTS
# ============================================================
#
# Purpose:
# - Prove unresolved questions and revision requests are captured as structured
#   review metadata on an attached synthesis artifact.
# - Prove review capture does not answer questions or start revision loops.
# - Prove Selected Detail / Workflow / Preview surfaces can report review state.
#
# Boundary:
# - Capture only.
# - No AI call.
# - No synthesis execution.
# - No automatic revision loops.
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
        objective_tree_selection_message="V5.7.6 review capture fixture.",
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
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items have been captured yet."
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


def build_shell_with_attached_character_system_artifact():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)
    CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(shell)
    CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)

    assert shell.latest_parent_synthesis_artifact is not None
    assert shell.latest_parent_synthesis_artifact_attachment_result is not None
    assert shell.latest_parent_synthesis_artifact_attachment_result.attached

    return shell, tree, character_system


def test_review_capture_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_REVIEW_CAPTURE_VERSION
        == "v5_7_6_human_question_revision_request_capture"
    )

    print("PASS: review_capture_version_exists")
    print()


def test_build_review_items_from_synthesis_artifact() -> None:
    shell, tree, character_system = build_shell_with_attached_character_system_artifact()

    artifact = shell.latest_parent_synthesis_artifact
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    assert review_items
    assert all(item.status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN for item in review_items)

    item_types = {item.item_type for item in review_items}

    assert PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION in item_types
    assert PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK in item_types

    # V5.8.8 cleanup: duplicate "Answer open question..." wrappers should not
    # become second review items when the same question is already captured as
    # an open_question item.v5_8_8_review_capture_cleanup_tests.py
    assert not any(
        item.prompt.startswith("Answer open question before final approval:")
        for item in review_items
    )

    assert any("Replace this preview packet" in item.prompt for item in review_items)
    assert any("Resolve conflict/risk" in item.prompt for item in review_items)

    for item in review_items:
        assert item.source_artifact_id == artifact.artifact_id
        assert item.owner_objective_node_id == character_system.objective_node_id
        assert item.metadata.get("automation_allowed") is False

    print("PASS: build_review_items_from_synthesis_artifact")
    print()

def test_capture_review_items_on_attached_artifact_metadata() -> None:
    shell, tree, character_system = build_shell_with_attached_character_system_artifact()
    tree_before = copy.deepcopy(tree.to_dict())

    artifact = shell.latest_parent_synthesis_artifact
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    result = capture_parent_synthesis_review_items_on_attached_artifact(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact=artifact,
        review_items=review_items,
        operator_capture_ref="operator_capture_v5_7_6_character_system",
    )

    assert result.captured
    assert result.objective_node_id == character_system.objective_node_id
    assert result.objective_node_label == "Character System"
    assert result.artifact_id == artifact.artifact_id
    assert result.review_item_count == len(review_items)
    assert result.open_item_count == len(review_items)
    assert not result.blocking_flags
    assert parent_synthesis_review_capture_has_open_items(result) is True

    metadata = character_system.metadata

    assert PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY in metadata

    latest_capture = metadata[PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY]

    assert latest_capture["artifact_id"] == artifact.artifact_id
    assert latest_capture["review_item_count"] == len(review_items)
    assert latest_capture["open_item_count"] == len(review_items)
    assert latest_capture["automation_allowed"] is False
    assert latest_capture["revision_loop_started"] is False

    attachments = metadata["v5_7_parent_synthesis_artifacts"]
    attachment = attachments[-1]

    assert "review_capture" in attachment
    assert attachment["review_capture"]["operator_capture_ref"] == (
        "operator_capture_v5_7_6_character_system"
    )

    # Tree shape is unchanged; only selected-node metadata changed.
    assert tree.root_objective_node_id == tree_before["root_objective_node_id"]
    assert set(tree.nodes_by_id.keys()) == set(tree_before["nodes_by_id"].keys())

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: capture_review_items_on_attached_artifact_metadata")
    print()


def test_capture_blocks_when_artifact_not_attached() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)
    CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(shell)

    artifact = shell.latest_parent_synthesis_artifact
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    tree_before = copy.deepcopy(tree.to_dict())

    result = capture_parent_synthesis_review_items_on_attached_artifact(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
        artifact=artifact,
        review_items=review_items,
        operator_capture_ref="operator_capture_not_attached",
    )

    assert not result.captured
    assert "attached_artifact_not_found" in result.blocking_flags
    assert tree.to_dict() == tree_before

    print("PASS: capture_blocks_when_artifact_not_attached")
    print()


def test_ui_workflow_capture_review_items_after_attachment() -> None:
    shell, tree, character_system = build_shell_with_attached_character_system_artifact()

    result = CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(shell)

    assert result is True
    assert shell.latest_parent_synthesis_review_capture_result is not None
    assert shell.latest_parent_synthesis_review_capture_result.captured
    assert "Parent synthesis review items captured." in shell.status_var.value

    metadata = character_system.metadata

    assert PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY in metadata

    status_text = CrankshaftUIShell._format_selected_node_synthesis_artifact_status(
        shell
    )

    assert "SYNTHESIS REVIEW CAPTURE" in status_text
    assert "Review items:" in status_text
    assert "Open review items:" in status_text

    print("PASS: ui_workflow_capture_review_items_after_attachment")
    print()


def test_preview_window_content_reports_review_capture() -> None:
    shell, tree, character_system = build_shell_with_attached_character_system_artifact()

    CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(shell)

    text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "REVIEW CAPTURE MESSAGE" in text
    assert "PARENT SYNTHESIS REVIEW CAPTURE" in text
    assert "Captured: True" in text
    assert "Review Items:" in text
    assert "Open Items:" in text
    assert "revision_loop_started" not in text

    print("PASS: preview_window_content_reports_review_capture")
    print()


def test_review_capture_formatter_is_operator_readable() -> None:
    shell, tree, character_system = build_shell_with_attached_character_system_artifact()

    CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(shell)

    text = format_parent_synthesis_review_capture_result(
        shell.latest_parent_synthesis_review_capture_result
    )

    assert "PARENT SYNTHESIS REVIEW CAPTURE" in text
    assert "Captured: True" in text
    assert "Objective Node: Character System" in text
    assert "Review Items:" in text
    assert "Open Items:" in text
    assert "Priority:" in text

    print("PASS: review_capture_formatter_is_operator_readable")
    print()


def test_v5_7_6_preserves_capture_only_boundary() -> None:
    methods = [
        build_parent_synthesis_review_items_from_artifact,
        capture_parent_synthesis_review_items_on_attached_artifact,
        format_parent_synthesis_review_capture_result,
        CrankshaftUIShell.capture_review_items_for_latest_parent_synthesis_artifact,
        CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items,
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

    assert "revision_loop_started = True" not in combined
    assert "automation_allowed = True" not in combined

    print("PASS: v5_7_6_preserves_capture_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.6 HUMAN QUESTION / REVISION REQUEST CAPTURE TESTS")
    print("=" * 80)
    print()

    test_review_capture_version_exists()
    test_build_review_items_from_synthesis_artifact()
    test_capture_review_items_on_attached_artifact_metadata()
    test_capture_blocks_when_artifact_not_attached()
    test_ui_workflow_capture_review_items_after_attachment()
    test_preview_window_content_reports_review_capture()
    test_review_capture_formatter_is_operator_readable()
    test_v5_7_6_preserves_capture_only_boundary()

    print("=" * 80)
    print("ALL V5.7.6 HUMAN QUESTION / REVISION REQUEST CAPTURE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()