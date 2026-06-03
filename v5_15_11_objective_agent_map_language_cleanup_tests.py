from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.11
# OBJECTIVE AGENT MAP LANGUAGE CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Simplify the primary map language after V5.15 map-owned flow.
# - Rename Selected-Path Map toward Objective Agent Map.
# - Replace band headers with Grandparent / Parent / Child / [Future Leaf].
# - Keep future-leaf explanation while removing most band subtitle clutter.
#
# Boundary:
# - UI language/display only.
# - No ObjectiveTree structural changes beyond demo label wording.
# - No generation behavior changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No true generated leaf-task architecture.


def test_demo_root_label_is_story_outline() -> None:
    tree = build_default_novel_objective_tree()
    root = tree.get_root_node()

    assert root is not None
    assert root.label == "Story Outline"

    print("PASS: demo_root_label_is_story_outline")
    print()


def test_objective_agent_map_language_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_11_agent_map_band_label" in source
    assert "_v5_15_11_agent_map_band_purpose" in source
    assert "_v5_15_11_card_role_label" in source
    assert "_v5_15_11_compact_card_status_line" in source
    assert "Objective Agent Map" in source
    assert "Does not implement true generated leaf-task architecture" in source

    print("PASS: objective_agent_map_language_helpers_exist")
    print()


def test_band_labels_are_simplified() -> None:
    shell = SimpleNamespace()

    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_label(
            shell,
            "Root / Grandparent",
        )
        == "Grandparent"
    )
    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_label(
            shell,
            "Parent / Workstream",
        )
        == "Parent"
    )
    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_label(
            shell,
            "Child Objective",
        )
        == "Child"
    )
    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_label(
            shell,
            "Leaf / One-Shot Candidate",
        )
        == "[Future Leaf]"
    )

    print("PASS: band_labels_are_simplified")
    print()


def test_only_future_leaf_band_keeps_purpose_text() -> None:
    shell = SimpleNamespace()

    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_purpose(
            shell,
            "Root / Grandparent",
        )
        == ""
    )
    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_purpose(
            shell,
            "Parent / Workstream",
        )
        == ""
    )
    assert (
        CrankshaftUIShell._v5_15_11_agent_map_band_purpose(
            shell,
            "Child Objective",
        )
        == ""
    )

    future_text = CrankshaftUIShell._v5_15_11_agent_map_band_purpose(
        shell,
        "Leaf / One-Shot Candidate",
    )

    assert "Future one-shot leaf tasks" in future_text

    print("PASS: only_future_leaf_band_keeps_purpose_text")
    print()


def test_render_surface_uses_simplified_band_header_and_conditional_purpose() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert "_v5_15_11_agent_map_band_label" in source
    assert "Band {band_index}" not in source
    assert "cards_row = 1" in source
    assert "if purpose_text:" in source

    print("PASS: render_surface_uses_simplified_band_header_and_conditional_purpose")
    print()


def test_card_role_label_is_simplified_by_depth() -> None:
    shell = SimpleNamespace()

    grandparent = SimpleNamespace(depth=0)
    parent = SimpleNamespace(depth=1)
    child = SimpleNamespace(depth=2)
    leaf = SimpleNamespace(depth=3)

    assert CrankshaftUIShell._v5_15_11_card_role_label(shell, grandparent) == "Grandparent"
    assert CrankshaftUIShell._v5_15_11_card_role_label(shell, parent) == "Parent"
    assert CrankshaftUIShell._v5_15_11_card_role_label(shell, child) == "Child"
    assert CrankshaftUIShell._v5_15_11_card_role_label(shell, leaf) == "[Future Leaf]"

    print("PASS: card_role_label_is_simplified_by_depth")
    print()


def test_v5_15_11_preserves_execution_boundaries() -> None:
    checked = [
        CrankshaftUIShell._v5_15_11_agent_map_band_label,
        CrankshaftUIShell._v5_15_11_agent_map_band_purpose,
        CrankshaftUIShell._v5_15_11_card_role_label,
        CrankshaftUIShell._v5_15_11_compact_card_status_line,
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

    print("PASS: v5_15_11_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_demo_root_label_is_story_outline()
    test_objective_agent_map_language_helpers_exist()
    test_band_labels_are_simplified()
    test_only_future_leaf_band_keeps_purpose_text()
    test_render_surface_uses_simplified_band_header_and_conditional_purpose()
    test_card_role_label_is_simplified_by_depth()
    test_v5_15_11_preserves_execution_boundaries()

    print("ALL V5.15.11 OBJECTIVE AGENT MAP LANGUAGE CLEANUP TESTS PASSED")