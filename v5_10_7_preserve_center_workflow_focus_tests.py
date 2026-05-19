from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.7
# PRESERVE CENTER WORKFLOW FOCUS TESTS
# ============================================================
#
# Purpose:
# - Keep parent/workstream center workflow focus after child-card actions.
# - Existing V5.8/V5.9 methods may temporarily need selected child nodes.
# - The operator-facing center map should return to the parent/workstream card.
#
# Boundary:
# - UI selection/focus restoration only.
# - Does not change generation/review/upward backend semantics.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.
# - Does not add autonomous approval.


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
        objective_tree_selection_message="V5.10.7 focus fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_prompt_context=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="Generated child output from focus fixture.",
        latest_child_output_regeneration_message="Regenerated child output from focus fixture.",
        latest_child_output_review_message="Reviewed child output from focus fixture.",
        latest_child_output_upward_source_bridge_message="Wrote upward from focus fixture.",
        latest_accepted_output_parent_synthesis_message=(
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
        refreshed_messages=[],
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_views(message):
        shell.refreshed_messages.append(message)

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views

    return shell


def test_focus_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.7" in source
    assert "PRESERVE CENTER WORKFLOW FOCUS" in source
    assert "def _v5_10_preserved_parent_focus_for_child_action" in source
    assert "def _v5_10_restore_center_workflow_focus_after_child_action" in source

    print("PASS: focus_helpers_exist")
    print()


def test_preserved_parent_focus_detects_child_from_current_parent() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    protagonist = next(
        child
        for child in snapshot["child_statuses"]
        if child["child_label"] == "Protagonist"
    )

    parent_id = CrankshaftUIShell._v5_10_preserved_parent_focus_for_child_action(
        shell,
        protagonist,
    )

    assert parent_id == character_system.objective_node_id

    print("PASS: preserved_parent_focus_detects_child_from_current_parent")
    print()


def test_restore_center_workflow_focus_reselects_parent() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )

    CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
        shell,
        character_system.objective_node_id,
        status_message="restore focus test",
    )

    assert shell.selected_objective_node_id == character_system.objective_node_id
    assert "V5.10.7 preserved center workflow focus" in (
        shell.objective_tree_selection_message
    )
    assert shell.refreshed_messages == ["restore focus test"]

    print("PASS: restore_center_workflow_focus_reselects_parent")
    print()


def test_child_card_runners_restore_focus_after_actions() -> None:
    workflow_source = inspect.getsource(
        CrankshaftUIShell._v5_10_run_child_card_workflow_action
    )
    review_source = inspect.getsource(
        CrankshaftUIShell._v5_10_run_child_card_review_action
    )
    primary_source = inspect.getsource(
        CrankshaftUIShell._v5_10_run_center_primary_workflow_action
    )

    assert "_v5_10_preserved_parent_focus_for_child_action" in workflow_source
    assert "_v5_10_restore_center_workflow_focus_after_child_action" in workflow_source
    assert "_v5_10_preserved_parent_focus_for_child_action" in review_source
    assert "_v5_10_restore_center_workflow_focus_after_child_action" in review_source
    assert "_v5_10_restore_center_workflow_focus_after_child_action" in primary_source

    print("PASS: child_card_runners_restore_focus_after_actions")
    print()


def test_render_surface_marks_v5_10_7_focus_preservation() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.7 Preserve Center Workflow Focus" in source
    assert "preserving parent/workstream focus after child-card actions" in source

    print("PASS: render_surface_marks_v5_10_7_focus_preservation")
    print()


def main() -> None:
    test_focus_helpers_exist()
    test_preserved_parent_focus_detects_child_from_current_parent()
    test_restore_center_workflow_focus_reselects_parent()
    test_child_card_runners_restore_focus_after_actions()
    test_render_surface_marks_v5_10_7_focus_preservation()

    print("=" * 80)
    print("ALL V5.10.7 PRESERVE CENTER WORKFLOW FOCUS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()