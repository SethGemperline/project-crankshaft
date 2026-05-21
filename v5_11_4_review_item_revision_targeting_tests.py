from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.11.4
# REVIEW ITEM REVISION TARGETING TESTS
# ============================================================
#
# Purpose:
# - Let selected review items carry operator-selected revision targets.
# - Support targeting selected ObjectiveTree node, parent/workstream, or unresolved.
# - Prepare later regeneration feedback without starting regeneration.
#
# Boundary:
# - target metadata only.
# - Does not answer review items.
# - Does not regenerate child output.
# - Does not rebuild parent synthesis.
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
            review_item_id="review_item_target_1",
            item_type="open_question",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            question_or_prompt="Clarify protagonist wound and conspiracy link.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_4",
            target_type="unresolved",
            target_label="",
            target_node_id="",
            metadata={},
        ),
        SimpleNamespace(
            review_item_id="review_item_target_2",
            item_type="open_question",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt="Clarify antagonist pressure method.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_4",
            target_type="unresolved",
            target_label="",
            target_node_id="",
            metadata={},
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_4",
        operator_capture_ref="operator_capture_v5_11_4",
        review_item_count=2,
        open_item_count=1,
        review_items=review_items,
        message="Captured 2 synthesis review item(s) for V5.11.4.",
    )


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.4 revision targeting fixture.",
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items have been captured yet."
        ),
        latest_parent_synthesis_review_status_message=(
            "No parent synthesis review item status update has been performed yet."
        ),
        objective_tree_review_collaboration_selected_item_id=None,
        objective_tree_review_collaboration_message="No review item selected.",
        objective_tree_right_notebook=FakeNotebook(),
        objective_tree_review_collaboration_tab="review_collaboration_tab",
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


def test_revision_targeting_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.4" in source
    assert "REVIEW ITEM REVISION TARGETING" in source
    assert "def _v5_11_apply_selected_review_item_target" in source
    assert "def _v5_11_target_selected_review_item_to_selected_node" in source
    assert "def _v5_11_target_selected_review_item_to_parent" in source
    assert "def _v5_11_clear_selected_review_item_target" in source

    print("PASS: revision_targeting_helpers_exist")
    print()


def test_selected_review_item_can_target_selected_child_node() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_target_1"

    result = CrankshaftUIShell._v5_11_target_selected_review_item_to_selected_node(
        shell
    )

    item = shell.latest_parent_synthesis_review_capture_result.review_items[0]

    assert result is True
    assert item.target_type == "child"
    assert item.target_label == "Protagonist"
    assert item.target_node_id == protagonist.objective_node_id
    assert item.metadata["targeting_version"] == "V5.11.4"

    text = CrankshaftUIShell._format_v5_11_review_collaboration_panel(shell)

    assert "Likely target: child / Protagonist" in text

    print("PASS: selected_review_item_can_target_selected_child_node")
    print()


def test_selected_review_item_can_target_parent_workstream() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_target_1"

    result = CrankshaftUIShell._v5_11_target_selected_review_item_to_parent(shell)

    item = shell.latest_parent_synthesis_review_capture_result.review_items[0]

    assert result is True
    assert item.target_type == "parent"
    assert item.target_label == "Character System"
    assert item.target_node_id == character_system.objective_node_id

    text = CrankshaftUIShell._format_v5_11_review_collaboration_panel(shell)

    assert "Likely target: parent / Character System" in text

    print("PASS: selected_review_item_can_target_parent_workstream")
    print()


def test_selected_review_item_target_can_be_cleared() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_target_1"

    CrankshaftUIShell._v5_11_target_selected_review_item_to_selected_node(shell)

    clear_result = CrankshaftUIShell._v5_11_clear_selected_review_item_target(shell)

    item = shell.latest_parent_synthesis_review_capture_result.review_items[0]

    assert clear_result is True
    assert item.target_type == "unresolved"
    assert item.target_label == ""
    assert item.target_node_id == ""

    text = CrankshaftUIShell._format_v5_11_review_collaboration_panel(shell)

    assert "Likely target: unresolved" in text

    print("PASS: selected_review_item_target_can_be_cleared")
    print()


def test_review_panel_source_exposes_targeting_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.4 Review Item Revision Targeting" in source
    assert "Target Selected Node" in source
    assert "Target Parent" in source
    assert "Clear Target" in source
    assert "V5.11.4 revision targeting" in source

    print("PASS: review_panel_source_exposes_targeting_buttons")
    print()


def test_context_block_shows_v5_11_4_available_now() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Available now in V5.11.4" in source
    assert "target selected node / parent / unresolved" in source

    print("PASS: context_block_shows_v5_11_4_available_now")
    print()


def test_revision_targeting_preserves_boundaries() -> None:
    methods = [
        CrankshaftUIShell._v5_11_apply_selected_review_item_target,
        CrankshaftUIShell._v5_11_target_selected_review_item_to_selected_node,
        CrankshaftUIShell._v5_11_target_selected_review_item_to_parent,
        CrankshaftUIShell._v5_11_clear_selected_review_item_target,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "build_regeneration_feedback_from_review_item(",
        "regenerate_child_output_for_selected_objective_node(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: revision_targeting_preserves_boundaries")
    print()


def main() -> None:
    test_revision_targeting_helpers_exist()
    test_selected_review_item_can_target_selected_child_node()
    test_selected_review_item_can_target_parent_workstream()
    test_selected_review_item_target_can_be_cleared()
    test_review_panel_source_exposes_targeting_buttons()
    test_context_block_shows_v5_11_4_available_now()
    test_revision_targeting_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.4 REVIEW ITEM REVISION TARGETING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()