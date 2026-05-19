from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_SOURCE_METADATA_KEY,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.8
# PARENT REVIEW STATUS / NEXT-STEP CLARITY TESTS
# ============================================================
#
# Purpose:
# - After Capture Review Items, make the center workflow clearly show what happened.
# - Surface captured/open/revision/resolved counts.
# - Make the next parent action read like Review N Items.
#
# Boundary:
# - UI status/descriptor clarity only.
# - Does not answer review items.
# - Does not resolve review items.
# - Does not regenerate output.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.
# - Does not add autonomous review.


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
        objective_tree_selection_message="V5.10.8 parent review status fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_prompt_context=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="No child output has been generated yet.",
        latest_child_output_review_message="No child output has been reviewed yet.",
        latest_child_output_upward_source_bridge_message=(
            "No accepted child output has been bridged into upward-source metadata yet."
        ),
        latest_accepted_output_parent_synthesis_message=(
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def fake_review_capture_result(parent_node):
    review_items = [
        SimpleNamespace(status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN),
        SimpleNamespace(status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN),
        SimpleNamespace(status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED),
        SimpleNamespace(status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_10_8",
        operator_capture_ref="operator_capture_v5_10_8",
        review_item_count=4,
        open_item_count=2,
        review_items=review_items,
        message="Captured 4 synthesis review item(s) for V5.10.8.",
    )


def test_parent_review_status_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.8" in source
    assert "PARENT REVIEW STATUS / NEXT-STEP CLARITY" in source
    assert "def _v5_10_parent_review_counts_for_center_workflow" in source
    assert "def _v5_10_format_parent_review_status_line" in source

    print("PASS: parent_review_status_helpers_exist")
    print()


def test_snapshot_includes_parent_review_counts_after_capture() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    review_counts = snapshot["review_counts"]

    assert review_counts["captured"] is True
    assert review_counts["total"] == 4
    assert review_counts["open"] == 2
    assert review_counts["revision_requested"] == 1
    assert review_counts["resolved"] == 1
    assert snapshot["phase"] == "Parent review items captured"
    assert snapshot["next_action"] == "Review 2 open parent item(s)."

    print("PASS: snapshot_includes_parent_review_counts_after_capture")
    print()


def test_review_status_line_formats_operator_summary() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    line = CrankshaftUIShell._v5_10_format_parent_review_status_line(
        shell,
        snapshot,
    )

    assert line == (
        "Parent review: 4 captured  ·  "
        "2 open  ·  "
        "1 revision requested  ·  "
        "1 resolved"
    )

    print("PASS: review_status_line_formats_operator_summary")
    print()


def test_parent_action_button_reads_review_item_count() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    # Descriptor only reaches parent-review action after the child-output
    # workflow is complete, so this fixture forces that already-completed state.
    for child in tree.get_children(character_system.objective_node_id):
        child.metadata[CHILD_OUTPUT_SOURCE_METADATA_KEY] = {
            "acceptance_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
            "parent_ready_summary": (
                f"{child.label} accepted parent-ready summary for V5.10.8."
            ),
            "generated_content": (
                f"{child.label} generated accepted content for V5.10.8."
            ),
            "metadata": {},
        }

        child.metadata[CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY] = {
            "bridged": True,
            "message": f"{child.label} bridged upward for V5.10.8.",
        }

        child.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
            "parent_ready_summary": (
                f"{child.label} upward-ready summary for V5.10.8."
            ),
        }
    shell.latest_parent_synthesis_artifact_attachment_result = SimpleNamespace(
        attached=True,
        objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "open_parent_review"
    assert descriptor["button_text"] == "Review 2 Items"
    assert "4 captured" in descriptor["message"]
    assert "2 open" in descriptor["message"]

    print("PASS: parent_action_button_reads_review_item_count")
    print()


def test_render_surface_marks_parent_review_status_clarity() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.8 Parent Review Status / Next-Step Clarity" in source
    assert "_v5_10_format_parent_review_status_line" in source
    assert "review_status_line" in source
    assert "surfacing parent review counts after review-item capture" in source

    print("PASS: render_surface_marks_parent_review_status_clarity")
    print()


def main() -> None:
    test_parent_review_status_helpers_exist()
    test_snapshot_includes_parent_review_counts_after_capture()
    test_review_status_line_formats_operator_summary()
    test_parent_action_button_reads_review_item_count()
    test_render_surface_marks_parent_review_status_clarity()

    print("=" * 80)
    print("ALL V5.10.8 PARENT REVIEW STATUS / NEXT-STEP CLARITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()