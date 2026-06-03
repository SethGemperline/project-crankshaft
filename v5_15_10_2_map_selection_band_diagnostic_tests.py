from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.10.2
# MAP SELECTION / BAND DIAGNOSTIC TRACE TESTS
# ============================================================
#
# Purpose:
# - Diagnose why selected parent/workstream children do not appear in Band 3.
# - Report selected node, raw child ids, tree.get_children, visual model bands,
#   and render-helper output.
#
# Boundary:
# - Diagnostic/report only.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No true generated leaf-task architecture.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(tree, selected_label: str):
    selected = find_node_by_label(tree, selected_label)

    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected.objective_node_id,
    )


def test_map_band_diagnostic_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_10_2_build_map_selection_band_diagnostic" in source
    assert "open_v5_15_10_2_map_band_diagnostic_window" in source
    assert "_v5_15_10_2_refresh_map_band_diagnostic_text" in source
    assert "V5.15.10.2 Map Band Diagnostic" in source
    assert "Diagnostic/report only" in source or "Diagnostic only" in source

    print("PASS: map_band_diagnostic_contract_exists")
    print()


def test_story_foundation_diagnostic_reports_tree_children_and_bands() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Story Foundation")

    report = CrankshaftUIShell._v5_15_10_2_build_map_selection_band_diagnostic(
        shell
    )

    assert "V5.15.10.2 MAP SELECTION / BAND DIAGNOSTIC" in report
    assert "Label: Story Foundation" in report
    assert "Depth: 1" in report
    assert "Raw child_objective_node_ids count: 3" in report
    assert "tree.get_children count: 3" in report
    assert "Premise and Genre" in report
    assert "Reader Promise and Tone" in report
    assert "Theme and Central Question" in report
    assert "Child Objective [child_objective]" in report
    assert "render-helper labels" in report

    print("PASS: story_foundation_diagnostic_reports_tree_children_and_bands")
    print(report)
    print()


def test_character_system_diagnostic_reports_tree_children_and_bands() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Character System")

    report = CrankshaftUIShell._v5_15_10_2_build_map_selection_band_diagnostic(
        shell
    )

    assert "Label: Character System" in report
    assert "Depth: 1" in report
    assert "Raw child_objective_node_ids count: 3" in report
    assert "tree.get_children count: 3" in report
    assert "Protagonist" in report
    assert "Antagonist / Opposition" in report
    assert "Supporting Cast" in report
    assert "Child Objective [child_objective]" in report
    assert "render-helper labels" in report

    print("PASS: character_system_diagnostic_reports_tree_children_and_bands")
    print(report)
    print()


def test_root_diagnostic_does_not_claim_root_children_are_band3_render_helper() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Story Outline")

    report = CrankshaftUIShell._v5_15_10_2_build_map_selection_band_diagnostic(
        shell
    )

    assert (
        "Label: Write a Novel" in report
        or "Label: Story Outline" in report
    )
    assert "Depth: 0" in report
    assert "tree.get_children count: 5" in report
    assert "Child Objective [child_objective]" in report

    child_band_section = report.split("Child Objective [child_objective]", 1)[1]
    child_band_section = child_band_section.split("Leaf / One-Shot Candidate", 1)[0]

    assert "render-helper count=0" in child_band_section

    print("PASS: root_diagnostic_does_not_claim_root_children_are_band3_render_helper")
    print()


def test_menu_exposes_map_band_diagnostic() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert "V5.15.10.2 Map Band Diagnostic" in source
    assert "open_v5_15_10_2_map_band_diagnostic_window" in source

    print("PASS: menu_exposes_map_band_diagnostic")
    print()


def test_v5_15_10_2_preserves_execution_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_10_2_build_map_selection_band_diagnostic
    )

    forbidden = [
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "attach_parent_synthesis_artifact",
        "generate_child_output",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_10_2_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_map_band_diagnostic_contract_exists()
    test_story_foundation_diagnostic_reports_tree_children_and_bands()
    test_character_system_diagnostic_reports_tree_children_and_bands()
    test_root_diagnostic_does_not_claim_root_children_are_band3_render_helper()
    test_menu_exposes_map_band_diagnostic()
    test_v5_15_10_2_preserves_execution_boundaries()

    print("ALL V5.15.10.2 MAP SELECTION / BAND DIAGNOSTIC TESTS PASSED")