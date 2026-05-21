from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.11.3
# REVIEW ITEM LIFECYCLE ACTIONS TESTS
# ============================================================
#
# Purpose:
# - Make selected review items actionable from Review / Collaboration.
# - Support Resolve, Defer, Ignore, Request Revision, and Next Open.
# - Keep center-map review counts accurate after status changes.
#
# Boundary:
# - status/lifecycle actions only.
# - Does not capture freeform answers.
# - Does not edit targets.
# - Does not request regeneration.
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
            review_item_id="review_item_open_1",
            item_type="open_question",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt="How does Lila's past connect to the conspiracy?",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_3",
            target_type="unresolved",
            metadata={},
        ),
        SimpleNamespace(
            review_item_id="review_item_open_2",
            item_type="open_question",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt="What pressure does the antagonist apply?",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_3",
            target_type="child",
            target_label="Antagonist / Opposition",
            target_node_id="objective_node_fake_antagonist",
            metadata={},
        ),
        SimpleNamespace(
            review_item_id="review_item_resolved_1",
            item_type="resolved",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            question_or_prompt="Already resolved item.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_3",
            target_type="parent",
            target_label=parent_node.label,
            target_node_id=parent_node.objective_node_id,
            metadata={},
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_3",
        operator_capture_ref="operator_capture_v5_11_3",
        review_item_count=3,
        open_item_count=2,
        review_items=review_items,
        message="Captured 3 synthesis review item(s) for V5.11.3.",
    )


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.3 lifecycle fixture.",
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
        refreshed_selected_detail=False,
        refreshed_workflow=False,
        refreshed_map=False,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_views(message):
        shell.refreshed_message = message

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_views = refresh_views

    return shell


def test_lifecycle_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.3" in source
    assert "REVIEW ITEM LIFECYCLE ACTIONS" in source
    assert "def _v5_11_set_selected_review_item_status" in source
    assert "def _v5_11_select_next_open_review_item" in source
    assert "def _v5_11_resolve_selected_review_item" in source
    assert "def _v5_11_defer_selected_review_item" in source
    assert "def _v5_11_ignore_selected_review_item" in source
    assert "def _v5_11_request_revision_for_selected_review_item" in source

    print("PASS: lifecycle_helpers_exist")
    print()


def test_selected_review_item_can_be_resolved() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_open_1"

    result = CrankshaftUIShell._v5_11_resolve_selected_review_item(shell)

    updated = shell.latest_parent_synthesis_review_capture_result

    assert result is True
    assert updated.review_items[0].status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED
    assert updated.open_item_count == 1
    assert "resolved" in shell.latest_parent_synthesis_review_status_message
    assert shell.objective_tree_review_collaboration_selected_item_id == "review_item_open_1"

    print("PASS: selected_review_item_can_be_resolved")
    print()


def test_selected_review_item_can_request_revision() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_open_2"

    result = CrankshaftUIShell._v5_11_request_revision_for_selected_review_item(shell)

    updated = shell.latest_parent_synthesis_review_capture_result

    assert result is True
    assert updated.review_items[1].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED
    )
    assert updated.open_item_count == 1
    assert "revision_requested" in shell.latest_parent_synthesis_review_status_message

    print("PASS: selected_review_item_can_request_revision")
    print()


def test_selected_review_item_can_be_deferred_and_ignored() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = "review_item_open_1"

    defer_result = CrankshaftUIShell._v5_11_defer_selected_review_item(shell)

    assert defer_result is True
    assert shell.latest_parent_synthesis_review_capture_result.review_items[0].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED
    )

    shell.objective_tree_review_collaboration_selected_item_id = "review_item_open_2"

    ignore_result = CrankshaftUIShell._v5_11_ignore_selected_review_item(shell)

    assert ignore_result is True
    assert shell.latest_parent_synthesis_review_capture_result.review_items[1].status == (
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED
    )
    assert shell.latest_parent_synthesis_review_capture_result.open_item_count == 0

    print("PASS: selected_review_item_can_be_deferred_and_ignored")
    print()


def test_next_open_selection_skips_closed_items() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )

    CrankshaftUIShell._v5_11_resolve_selected_review_item(shell)

    selected = CrankshaftUIShell._v5_11_select_next_open_review_item(shell)

    assert selected is True
    assert shell.objective_tree_review_collaboration_selected_item_id == (
        "review_item_open_2"
    )

    print("PASS: next_open_selection_skips_closed_items")
    print()


def test_review_panel_source_exposes_lifecycle_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.3 Review Item Lifecycle Actions" in source
    assert "Next Open" in source
    assert "Resolve" in source
    assert "Defer" in source
    assert "Ignore" in source
    assert "Request Revision" in source

    print("PASS: review_panel_source_exposes_lifecycle_buttons")
    print()


def test_context_block_shows_lifecycle_action_hint() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Lifecycle:" in source
    assert "Available now in V5.11." in source
    assert "mark resolved / deferred / ignored" in source
    assert "Revision requested. Later slices will route this to a target child" in source

    print("PASS: context_block_shows_lifecycle_action_hint")
    print()

def test_lifecycle_actions_preserve_boundaries() -> None:
    methods = [
        CrankshaftUIShell._v5_11_set_selected_review_item_status,
        CrankshaftUIShell._v5_11_resolve_selected_review_item,
        CrankshaftUIShell._v5_11_defer_selected_review_item,
        CrankshaftUIShell._v5_11_ignore_selected_review_item,
        CrankshaftUIShell._v5_11_request_revision_for_selected_review_item,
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

    print("PASS: lifecycle_actions_preserve_boundaries")
    print()


def main() -> None:
    test_lifecycle_helpers_exist()
    test_selected_review_item_can_be_resolved()
    test_selected_review_item_can_request_revision()
    test_selected_review_item_can_be_deferred_and_ignored()
    test_next_open_selection_skips_closed_items()
    test_review_panel_source_exposes_lifecycle_buttons()
    test_context_block_shows_lifecycle_action_hint()
    test_lifecycle_actions_preserve_boundaries()

    print("=" * 80)
    print("ALL V5.11.3 REVIEW ITEM LIFECYCLE ACTIONS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()