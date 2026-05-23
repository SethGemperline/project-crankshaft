from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.11.1
# REVIEW ITEM DASHBOARD / CENTER MAP ENTRY TESTS
# ============================================================
#
# Purpose:
# - Add a right-side Review / Collaboration dashboard for captured review items.
# - Keep center map as the entry point through Review N Items.
# - Do not answer, target, regenerate, or resolve review items yet.
#
# Boundary:
# - UI/dashboard only.
# - Does not change review item status.
# - Does not request revision.
# - Does not regenerate child output.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


class FakeStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


class FakeNotebook:
    def __init__(self):
        self.selected = None

    def select(self, tab):
        self.selected = tab


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def fake_review_capture_result(parent_node):
    review_items = [
        SimpleNamespace(
            review_item_id="review_item_open_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "How should the antagonist challenge the protagonist's goal?"
            ),
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_1",
            target_type="unresolved",
        ),
        SimpleNamespace(
            review_item_id="review_item_revision_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            question_or_prompt="Clarify the supporting cast's function.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_1",
            target_type="child",
            target_label="Supporting Cast",
            target_node_id="objective_node_fake_supporting_cast",
        ),
        SimpleNamespace(
            review_item_id="review_item_resolved_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            question_or_prompt="Resolved context item.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_1",
            target_type="parent",
            target_label=parent_node.label,
            target_node_id=parent_node.objective_node_id,
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_1",
        operator_capture_ref="operator_capture_v5_11_1",
        review_item_count=3,
        open_item_count=1,
        review_items=review_items,
        message="Captured 3 synthesis review item(s) for V5.11.1.",
    )


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.1 review dashboard fixture.",
        latest_parent_synthesis_review_capture_result=None,
        objective_tree_review_collaboration_selected_item_id=None,
        objective_tree_review_collaboration_message="No review item selected.",
        objective_tree_right_notebook=FakeNotebook(),
        objective_tree_review_collaboration_tab="review_collaboration_tab",
        objective_tree_node_chat_tab="node_chat_tab",
        objective_tree_review_collaboration_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_views(message):
        shell.refreshed_message = message

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views

    return shell


def test_review_dashboard_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.1" in source
    assert "REVIEW ITEM DASHBOARD / CENTER MAP ENTRY" in source
    assert "def _format_v5_11_review_collaboration_panel" in source
    assert "def open_v5_11_review_collaboration_panel_from_center_map" in source

    print("PASS: review_dashboard_helpers_exist")
    print()


def test_review_dashboard_formats_item_list_and_selected_detail() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    text = CrankshaftUIShell._format_v5_11_review_collaboration_panel(shell)

    assert "V5.11.1 REVIEW / COLLABORATION DASHBOARD" in text
    assert "Future full AI chat / collaboration system" in text
    assert "Captured review items: 3" in text
    assert "1 open" in text
    assert "1 revision requested" in text
    assert "1 resolved" in text
    assert "How should the antagonist challenge" in text
    assert "Selected item:" in text
    assert "Available in later V5.11 slices:" in text

    print("PASS: review_dashboard_formats_item_list_and_selected_detail")
    print()


def test_review_collaboration_tab_is_added_to_right_panel_source() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "Review / Collaboration" in source
    assert "objective_tree_review_collaboration_tab" in source
    assert "objective_tree_review_collaboration_text" in source
    assert "Use Recommended (future)" in source
    assert "Future full AI chat / collaboration system" in source

    print("PASS: review_collaboration_tab_is_added_to_right_panel_source")
    print()


def test_center_review_action_routes_to_review_dashboard() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_run_center_primary_workflow_action)

    assert "open_v5_11_review_collaboration_panel_from_center_map" in source
    assert "Review / Collaboration dashboard" in source
    assert "open_parent_synthesis_packet_preview_window" in source

    print("PASS: center_review_action_routes_to_review_dashboard")
    print()


def test_center_review_entry_opens_primary_node_chat_surface() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    result = CrankshaftUIShell.open_v5_11_review_collaboration_panel_from_center_map(
        shell
    )

    assert result is True
    assert shell.objective_tree_right_notebook.selected == "node_chat_tab"
    assert (
        shell.status_var.value
        == "Opened V5.12.6 Node Chat for selected workstream issue."
    )
    assert (
        shell.drawer_lines[-1]
        == "Opened V5.12.6 Node Chat for selected workstream issue."
    )

    print("PASS: center_review_entry_opens_primary_node_chat_surface")
    print()


def main() -> None:
    test_review_dashboard_helpers_exist()
    test_review_dashboard_formats_item_list_and_selected_detail()
    test_review_collaboration_tab_is_added_to_right_panel_source()
    test_center_review_action_routes_to_review_dashboard()
    test_center_review_entry_opens_primary_node_chat_surface()

    print("=" * 80)
    print("ALL V5.11.1 REVIEW ITEM DASHBOARD / CENTER MAP ENTRY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()