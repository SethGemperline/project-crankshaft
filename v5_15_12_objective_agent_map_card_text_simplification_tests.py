from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.12
# OBJECTIVE AGENT MAP CARD TEXT SIMPLIFICATION TESTS
# ============================================================
#
# Purpose:
# - Reduce visible card clutter on the Objective Agent Map.
# - Keep title, progress, and relevant action button.
# - Hide fine-print lines like waiting-on lists and click-for-detail.
#
# Boundary:
# - UI display only.
# - No ObjectiveTree structural changes.
# - No generation behavior changes.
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


def test_v5_15_12_card_text_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_12_compact_card_title" in source
    assert "_v5_15_12_compact_card_progress_line" in source
    assert "_v5_15_12_compact_card_action_detail" in source
    assert "Reduce card clutter on the Objective Agent Map" in source
    assert "Does not implement true generated leaf-task architecture" in source

    print("PASS: v5_15_12_card_text_helpers_exist")
    print()


def test_compact_card_title_uses_node_label() -> None:
    shell = SimpleNamespace()
    visual_node = SimpleNamespace(label="Character System")

    assert (
        CrankshaftUIShell._v5_15_12_compact_card_title(shell, visual_node)
        == "Character System"
    )

    print("PASS: compact_card_title_uses_node_label")
    print()


def test_compact_card_progress_line_for_story_outline() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Story Outline")
    root = find_node_by_label(tree, "Story Outline")

    line = CrankshaftUIShell._v5_15_12_compact_card_progress_line(
        shell,
        root.objective_node_id,
    )

    assert line == "0/5 ready"

    print("PASS: compact_card_progress_line_for_story_outline")
    print(line)
    print()


def test_compact_card_progress_line_for_character_system() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Character System")
    character_system = find_node_by_label(tree, "Character System")

    line = CrankshaftUIShell._v5_15_12_compact_card_progress_line(
        shell,
        character_system.objective_node_id,
    )

    assert line == "0/3 ready"

    print("PASS: compact_card_progress_line_for_character_system")
    print(line)
    print()


def test_compact_card_detail_is_hidden() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Story Outline")
    root = find_node_by_label(tree, "Story Outline")

    detail = CrankshaftUIShell._v5_15_12_compact_card_action_detail(
        shell,
        root.objective_node_id,
    )

    assert detail == ""

    print("PASS: compact_card_detail_is_hidden")
    print()


def test_visual_card_uses_v5_15_12_compact_helpers() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_v5_15_12_compact_card_title" in source
    assert "_v5_15_12_compact_card_action_detail" in source

    # V5.15.12 should hide the detailed waiting text on cards.
    assert "Waiting on:" not in source

    print("PASS: visual_card_uses_v5_15_12_compact_helpers")
    print()


def test_v5_15_12_preserves_execution_boundaries() -> None:
    checked = [
        CrankshaftUIShell._v5_15_12_compact_card_title,
        CrankshaftUIShell._v5_15_12_compact_card_progress_line,
        CrankshaftUIShell._v5_15_12_compact_card_action_detail,
    ]

    source = "\n".join(inspect.getsource(function) for function in checked)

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

    print("PASS: v5_15_12_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_12_card_text_helpers_exist()
    test_compact_card_title_uses_node_label()
    test_compact_card_progress_line_for_story_outline()
    test_compact_card_progress_line_for_character_system()
    test_compact_card_detail_is_hidden()
    test_visual_card_uses_v5_15_12_compact_helpers()
    test_v5_15_12_preserves_execution_boundaries()

    print("ALL V5.15.12 OBJECTIVE AGENT MAP CARD TEXT SIMPLIFICATION TESTS PASSED")