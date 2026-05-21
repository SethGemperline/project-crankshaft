from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    ParentSynthesisReviewItem,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.11.5
# REVIEW ITEM TARGETED FEEDBACK BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Convert selected revision-requested child-targeted review item into
#   regeneration feedback.
# - Reuse existing V5.9.6 review-to-regeneration bridge.
# - Do not regenerate automatically.
#
# Boundary:
# - feedback bridge only.
# - Does not regenerate child output.
# - Does not accept child output.
# - Does not write upward-source metadata.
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


def fake_review_capture_result(parent_node, protagonist_node):
    review_items = [
        ParentSynthesisReviewItem(
            review_item_id="review_item_feedback_1",
            item_type=PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            owner_objective_node_id=parent_node.objective_node_id,
            source_artifact_id="artifact_character_system_v5_11_5",
            source_field="unresolved_questions",
            prompt="Protagonist: Clarify protagonist wound and conspiracy link.",
            reason=(
                "The protagonist revision needs to connect the wound, external goal, "
                "and conspiracy pressure more directly."
            ),
            priority="normal",
            created_at="2026-05-20T00:00:00+00:00",
            metadata={
                "target_type": "child",
                "target_label": "Protagonist",
                "target_node_id": protagonist_node.objective_node_id,
                "targeting_version": "V5.11.4",
            },
        ),
        ParentSynthesisReviewItem(
            review_item_id="review_item_feedback_open_2",
            item_type=PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            owner_objective_node_id=parent_node.objective_node_id,
            source_artifact_id="artifact_character_system_v5_11_5",
            source_field="unresolved_questions",
            prompt="Antagonist / Opposition: Clarify antagonist pressure method.",
            reason="This item has not been marked revision_requested yet.",
            priority="normal",
            created_at="2026-05-20T00:00:00+00:00",
            metadata={
                "target_type": "unresolved",
                "target_label": "",
                "target_node_id": "",
            },
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id="artifact_character_system_v5_11_5",
        operator_capture_ref="operator_capture_v5_11_5",
        review_item_count=2,
        open_item_count=1,
        review_items=review_items,
        message="Captured 2 synthesis review item(s) for V5.11.5.",
    )

def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.11.5 targeted feedback fixture.",
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items have been captured yet."
        ),
        latest_parent_synthesis_review_status_message=(
            "No parent synthesis review item status update has been performed yet."
        ),
        latest_review_item_regeneration_feedback=None,
        latest_review_item_regeneration_feedback_message=(
            "No review item has been converted into child-output regeneration feedback yet."
        ),
        latest_child_output_regeneration_operator_notes="",
        latest_child_output_regeneration_message=(
            "No child output regeneration has been requested yet."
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


def test_targeted_feedback_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.5" in source
    assert "REVIEW ITEM TO TARGETED REGENERATION FEEDBACK BRIDGE" in source
    assert "def _v5_11_load_selected_review_item_as_regeneration_feedback" in source

    print("PASS: targeted_feedback_helpers_exist")
    print()


def test_selected_child_targeted_revision_item_loads_feedback() -> None:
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
    shell.objective_tree_review_collaboration_selected_item_id = (
        "review_item_feedback_1"
    )

    result = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )

    feedback = shell.latest_review_item_regeneration_feedback

    assert result is True
    assert feedback is not None
    assert feedback.review_item_id == "review_item_feedback_1"
    assert feedback.target_child_label == "Protagonist"
    assert "Clarify protagonist wound" in feedback.regeneration_notes
    assert shell.latest_child_output_regeneration_operator_notes == (
        feedback.regeneration_notes
    )
    assert shell.selected_objective_node_id == protagonist.objective_node_id
    assert "Regeneration has not run yet" in shell.latest_child_output_regeneration_message

    print("PASS: selected_child_targeted_revision_item_loads_feedback")
    print()


def test_feedback_load_rejects_unresolved_target() -> None:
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
    shell.objective_tree_review_collaboration_selected_item_id = (
        "review_item_feedback_open_2"
    )

    result = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )

    assert result is False
    assert shell.latest_review_item_regeneration_feedback is None
    assert "must be marked revision_requested" in (
        shell.latest_review_item_regeneration_feedback_message
    )

    print("PASS: feedback_load_rejects_unresolved_target")
    print()


def test_feedback_load_rejects_parent_target() -> None:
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
    shell.objective_tree_review_collaboration_selected_item_id = (
        "review_item_feedback_1"
    )

    item = shell.latest_parent_synthesis_review_capture_result.review_items[0]
    item.metadata["target_type"] = "parent"
    item.metadata["target_label"] = "Character System"
    item.metadata["target_node_id"] = character_system.objective_node_id

    result = CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback(
        shell
    )

    assert result is False
    assert shell.latest_review_item_regeneration_feedback is None
    assert "must target a child node first" in (
        shell.latest_review_item_regeneration_feedback_message
    )

    print("PASS: feedback_load_rejects_parent_target")
    print()


def test_review_panel_source_exposes_load_feedback_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.5 Review Item -> Targeted Regeneration Feedback Bridge" in source
    assert "Load Feedback" in source
    assert "V5.11.5 targeted feedback bridge" in source

    print("PASS: review_panel_source_exposes_load_feedback_button")
    print()


def test_context_block_shows_feedback_loaded_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Regeneration feedback: loaded for targeted child." in source
    assert "Available now in V5.11.5" in source
    assert "load targeted review item as regeneration feedback" in source

    print("PASS: context_block_shows_feedback_loaded_status")
    print()


def test_targeted_feedback_bridge_preserves_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_load_selected_review_item_as_regeneration_feedback
    )

    forbidden_calls = [
        "regenerate_child_output_for_selected_objective_node(",
        "accept_latest_child_output_for_upward_synthesis(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, forbidden

    assert "build_regeneration_feedback_from_review_item" in source

    print("PASS: targeted_feedback_bridge_preserves_boundaries")
    print()


def main() -> None:
    test_targeted_feedback_helpers_exist()
    test_selected_child_targeted_revision_item_loads_feedback()
    test_feedback_load_rejects_unresolved_target()
    test_feedback_load_rejects_parent_target()
    test_review_panel_source_exposes_load_feedback_button()
    test_context_block_shows_feedback_loaded_status()
    test_targeted_feedback_bridge_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.5 REVIEW ITEM TARGETED FEEDBACK BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()