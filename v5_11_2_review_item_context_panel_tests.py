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
# PROJECT CRANKSHAFT V5.11.2
# REVIEW ITEM CONTEXT PANEL TESTS
# ============================================================
#
# Purpose:
# - Improve selected review item detail with compact context.
# - Show source, likely target, related context, excerpt, and why the item exists.
# - Avoid giant raw metadata dumps.
#
# Boundary:
# - UI context display only.
# - Does not answer review items.
# - Does not change review item status.
# - Does not edit targets.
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
            review_item_id="review_item_context_1",
            item_type="open_question",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "How does Lily's past as a marine biologist affect her current activism?"
            ),
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_2",
            target_type="child",
            target_label="Protagonist",
            target_node_id="objective_node_fake_protagonist",
            related_type="child",
            related_label="Protagonist",
            related_node_id="objective_node_fake_protagonist",
            context_excerpt=(
                "The parent synthesis mentions Lily as the protagonist and connects "
                "her scientific background to environmental activism."
            ),
            why_exists=(
                "Captured because the parent synthesis introduced a protagonist "
                "motivation that may need stronger grounding."
            ),
        ),
        SimpleNamespace(
            review_item_id="review_item_no_context_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            question_or_prompt="Clarify the supporting cast's function.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_2",
            target_type="unresolved",
        ),
        SimpleNamespace(
            review_item_id="review_item_resolved_1",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            question_or_prompt="Resolved context item.",
            source_label=parent_node.label,
            source_node_id=parent_node.objective_node_id,
            source_artifact_ref="artifact_character_system_v5_11_2",
            target_type="parent",
            target_label=parent_node.label,
            target_node_id=parent_node.objective_node_id,
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_2",
        operator_capture_ref="operator_capture_v5_11_2",
        review_item_count=3,
        open_item_count=1,
        review_items=review_items,
        message="Captured 3 synthesis review item(s) for V5.11.2.",
    )


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.2 review context fixture.",
        latest_parent_synthesis_review_capture_result=None,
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


def test_review_context_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "V5.11.2 Review Item Context Panel" in source
    assert "def _v5_11_review_item_context_excerpt" in source
    assert "def _v5_11_review_item_why_exists" in source
    assert "def _v5_11_review_item_related_context_line" in source
    assert "def _v5_11_format_selected_review_item_context_block" in source

    print("PASS: review_context_helpers_exist")
    print()


def test_selected_item_context_block_shows_grounding_fields() -> None:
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
    assert "How does Lily's past as a marine biologist" in text
    assert "Likely target: child / Protagonist" in text
    assert "Related context: type=child; label=Protagonist" in text
    assert "Context excerpt:" in text
    assert "scientific background to environmental activism" in text
    assert "Why this item exists:" in text
    assert "may need stronger grounding" in text

    print("PASS: selected_item_context_block_shows_grounding_fields")
    print()


def test_selected_item_context_block_has_missing_context_fallback() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = fake_review_capture_result(
        character_system
    )
    shell.objective_tree_review_collaboration_selected_item_id = (
        "review_item_no_context_1"
    )

    text = CrankshaftUIShell._format_v5_11_review_collaboration_panel(shell)

    assert "Clarify the supporting cast's function." in text
    assert "Context excerpt is not available yet." in text
    assert "Future collaboration mode should let the operator ask what this means" in text
    assert "Capture rationale is not available yet." in text
    assert "Target: unresolved" not in text
    assert "Likely target: unresolved" in text

    print("PASS: selected_item_context_block_has_missing_context_fallback")
    print()


def test_future_collaboration_note_is_visible_without_enabling_ai() -> None:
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

    assert "Future collaboration mode:" in text
    assert "ask for context, e.g. “Who is Lily?”" in text
    assert "revise the premise if the generated assumption is wrong" in text
    assert "use AI assistance later through Use Recommended" in text

    print("PASS: future_collaboration_note_is_visible_without_enabling_ai")
    print()


def test_review_dashboard_still_does_not_mutate_or_regenerate() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "update_parent_synthesis_review_capture_item_status" not in source
    assert "build_regeneration_feedback_from_review_item" not in source
    assert "regenerate_child_output_for_selected_objective_node" not in source
    assert "create_runtime_task" not in source
    assert "RuntimeTask" not in source
    assert "execute_runtime_task" not in source
    assert "runtime_topology_state" not in source

    print("PASS: review_dashboard_still_does_not_mutate_or_regenerate")
    print()


def main() -> None:
    test_review_context_helpers_exist()
    test_selected_item_context_block_shows_grounding_fields()
    test_selected_item_context_block_has_missing_context_fallback()
    test_future_collaboration_note_is_visible_without_enabling_ai()
    test_review_dashboard_still_does_not_mutate_or_regenerate()

    print("=" * 80)
    print("ALL V5.11.2 REVIEW ITEM CONTEXT PANEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()