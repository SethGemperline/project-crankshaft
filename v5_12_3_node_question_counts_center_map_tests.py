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
# PROJECT CRANKSHAFT V5.12.3
# NODE QUESTION COUNTS / CENTER-MAP ENTRY POINT TESTS
# ============================================================
#
# Purpose:
# - Show active parent synthesis questions on the center-map workstream.
# - Map active questions to immediate child cards when explicitly targeted or
#   when the question text identifies a child such as "Protagonist:".
#
# Boundary:
# - Display-only map visibility.
# - No AI/provider calls.
# - No approved guidance writeback.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No regeneration or synthesis behavior changes.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(*, tree, selected_objective_node_id):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        latest_child_output_source=None,
        latest_parent_synthesis_review_capture_result=None,
    )


def fake_question_capture_result(character_system, protagonist):
    items = [
        SimpleNamespace(
            review_item_id="question_protagonist_inferred",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "Protagonist: How does Lila's investigation connect to the cover-up?"
            ),
            target_type="unresolved",
            target_node_id="",
            target_label="",
        ),
        SimpleNamespace(
            review_item_id="question_protagonist_targeted",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            question_or_prompt=(
                "Clarify the protagonist's personal stake in the investigation."
            ),
            target_type="child",
            target_node_id=protagonist.objective_node_id,
            target_label="Protagonist",
        ),
        SimpleNamespace(
            review_item_id="question_antagonist_inferred",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "Resolve conflict/risk before final approval: "
                "Antagonist / Opposition: What is the antagonist concealing?"
            ),
            target_type="unresolved",
            target_node_id="",
            target_label="",
        ),
        SimpleNamespace(
            review_item_id="question_supporting_cast_inferred",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "Supporting Cast: Who helps Lila verify the evidence?"
            ),
            target_type="unresolved",
            target_node_id="",
            target_label="",
        ),
        SimpleNamespace(
            review_item_id="question_parent_unassigned",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=(
                "Does the overall character system support the final reveal?"
            ),
            target_type="parent",
            target_node_id=character_system.objective_node_id,
            target_label="Character System",
        ),
        SimpleNamespace(
            review_item_id="resolved_question_not_visible",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            question_or_prompt=(
                "Protagonist: This resolved item should not remain active."
            ),
            target_type="unresolved",
            target_node_id="",
            target_label="",
        ),
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=character_system.objective_node_id,
        objective_node_label=character_system.label,
        artifact_id="artifact_character_system_v5_12_3",
        operator_capture_ref="operator_capture_v5_12_3",
        review_item_count=len(items),
        open_item_count=4,
        review_items=items,
        message="Captured V5.12.3 node-question visibility fixture.",
    )


def prepare_shell_with_question_capture():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_review_capture_result = (
        fake_question_capture_result(character_system, protagonist)
    )

    return shell, character_system, protagonist


def test_node_question_visibility_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.12.3" in source
    assert "NODE QUESTION COUNTS / CENTER-MAP ENTRY POINT" in source
    assert "def _v5_12_node_question_counts_for_center_map" in source
    assert "def _v5_12_format_parent_question_badge_line" in source
    assert "def _v5_12_format_child_question_badge_line" in source

    print("PASS: node_question_visibility_helpers_exist")
    print()


def test_active_questions_map_to_parent_and_child_cards() -> None:
    shell, character_system, _protagonist = prepare_shell_with_question_capture()

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    counts = snapshot["node_question_counts"]

    child_by_label = {
        child["child_label"]: child
        for child in snapshot["child_statuses"]
    }

    assert counts["captured"] is True
    assert counts["active_total"] == 5
    assert counts["mapped_to_children"] == 4
    assert counts["parent_or_unassigned"] == 1

    assert counts["child_counts"][
        child_by_label["Protagonist"]["child_id"]
    ] == 2
    assert counts["child_counts"][
        child_by_label["Antagonist / Opposition"]["child_id"]
    ] == 1
    assert counts["child_counts"][
        child_by_label["Supporting Cast"]["child_id"]
    ] == 1

    assert snapshot["parent_id"] == character_system.objective_node_id

    print("PASS: active_questions_map_to_parent_and_child_cards")
    print()


def test_resolved_questions_do_not_remain_active_on_map() -> None:
    shell, _character_system, _protagonist = prepare_shell_with_question_capture()

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    counts = snapshot["node_question_counts"]

    assert counts["active_total"] == 5
    assert sum(counts["child_counts"].values()) == 4

    print("PASS: resolved_questions_do_not_remain_active_on_map")
    print()


def test_question_badge_lines_are_operator_readable() -> None:
    shell, _character_system, _protagonist = prepare_shell_with_question_capture()
    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    counts = snapshot["node_question_counts"]

    parent_line = CrankshaftUIShell._v5_12_format_parent_question_badge_line(
        shell,
        counts,
    )

    protagonist = next(
        child
        for child in snapshot["child_statuses"]
        if child["child_label"] == "Protagonist"
    )
    child_line = CrankshaftUIShell._v5_12_format_child_question_badge_line(
        shell,
        protagonist,
        counts,
    )

    assert parent_line == (
        "Collaboration: 5 active question(s)  ·  "
        "4 mapped to child cards  ·  "
        "1 parent / unassigned"
    )
    assert child_line == "Questions: 2 active"

    print("PASS: question_badge_lines_are_operator_readable")
    print()


def test_center_map_renderer_exposes_question_counts_without_new_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)
    child_badge_source = inspect.getsource(
        CrankshaftUIShell._v5_12_format_child_question_badge_line
    )

    assert "V5.12.3 Node Question Counts / Center-Map Entry Point" in source
    assert "_v5_12_format_parent_question_badge_line" in source
    assert "_v5_12_format_child_question_badge_line" in source
    assert "parent_question_badge_line" in source
    assert "child_question_badge_line" in source

    assert "Questions:" in child_badge_source

    assert "Ask AI" not in source
    assert "Begin Collaboration" not in source
    assert "Approve Guidance" not in source

    print("PASS: center_map_renderer_exposes_question_counts_without_new_actions")
    print()


def test_node_question_visibility_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._v5_12_node_question_counts_for_center_map,
        CrankshaftUIShell._v5_12_format_parent_question_badge_line,
        CrankshaftUIShell._v5_12_format_child_question_badge_line,
    ]

    source = "\n".join(inspect.getsource(method) for method in methods)

    forbidden = [
        "approve_collaboration_guidance(",
        "begin_maintenance_collaboration_session(",
        "request_ai_decomposition_proposal(",
        "generate_child_output_for_selected_objective_node(",
        "build_parent_synthesis_rebuild_result(",
        "write_child_output_source_to_upward_source_metadata(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for item in forbidden:
        assert item not in source, item

    print("PASS: node_question_visibility_preserves_display_only_boundary")
    print()


def main() -> None:
    test_node_question_visibility_helpers_exist()
    test_active_questions_map_to_parent_and_child_cards()
    test_resolved_questions_do_not_remain_active_on_map()
    test_question_badge_lines_are_operator_readable()
    test_center_map_renderer_exposes_question_counts_without_new_actions()
    test_node_question_visibility_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.12.3 NODE QUESTION COUNTS / CENTER-MAP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()