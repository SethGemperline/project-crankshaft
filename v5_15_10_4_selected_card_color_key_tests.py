from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from objective_tree_visual_skeleton import build_selected_path_visual_map
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.10.4
# SELECTED CARD COLOR KEY TESTS
# ============================================================
#
# Purpose:
# - Fix live Band 3 card render failure:
#     KeyError: 'selected'
# - Ensure card-map colors expose the selected-card highlight key used by
#   ObjectiveTree card rendering.
#
# Boundary:
# - UI color/render safety only.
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


def make_shell_stub():
    return SimpleNamespace(
        colors={
            "panel": "#111820",
            "surface": "#18212b",
            "canvas_bg": "#0b121a",
            "muted": "#7f8b99",
            "text": "#dce6f2",
            "accent": "#8fb8ff",
        }
    )


def test_card_map_colors_include_selected_key() -> None:
    shell = make_shell_stub()

    colors = CrankshaftUIShell._card_map_colors(shell)

    assert "selected" in colors
    assert colors["selected"] == "#8fb8ff"

    print("PASS: card_map_colors_include_selected_key")
    print()


def test_build_child_objective_card_no_longer_fails_on_selected_color() -> None:
    tree = build_default_novel_objective_tree()
    story_foundation = find_node_by_label(tree, "Story Foundation")

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=story_foundation.objective_node_id,
    )

    child_band = model.get_band("child_objective")

    assert child_band is not None
    assert child_band.nodes

    # We are not creating Tk widgets in this test. This verifies the color
    # contract that caused the live Tk card build to fail.
    shell = make_shell_stub()
    colors = CrankshaftUIShell._card_map_colors(shell)

    assert "selected" in colors

    print("PASS: build_child_objective_card_no_longer_fails_on_selected_color")
    print()


def test_selected_color_contract_visible_in_ui_shell_source() -> None:
    source = inspect.getsource(CrankshaftUIShell._card_map_colors)

    assert '"selected"' in source
    assert "accent" in source

    print("PASS: selected_color_contract_visible_in_ui_shell_source")
    print()


if __name__ == "__main__":
    test_card_map_colors_include_selected_key()
    test_build_child_objective_card_no_longer_fails_on_selected_color()
    test_selected_color_contract_visible_in_ui_shell_source()

    print("ALL V5.15.10.4 SELECTED CARD COLOR KEY TESTS PASSED")