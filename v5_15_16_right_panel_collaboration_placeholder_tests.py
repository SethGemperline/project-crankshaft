from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.16
# RIGHT PANEL COLLABORATION PLACEHOLDER TESTS
# ============================================================
#
# Purpose:
# - Make the right panel a clean future Human Collaboration Panel by default.
# - Preserve existing right-side workflow/debug/detail/chat tools as fallback tabs.
# - Keep the Objective Agent Map as the current production surface.
#
# Boundary:
# - UI layout/default selection only.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No deletion of legacy tools.


def test_v5_15_16_collaboration_placeholder_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "PROJECT CRANKSHAFT V5.15.16" in source
    assert "RIGHT PANEL COLLABORATION PLACEHOLDER" in source
    assert "Human Collaboration Panel" in source
    assert (
        "Future node-collaboration workspace" in source
        or "Future Human Collaboration Workspace" in source
    )
    assert "objective_tree_collaboration_placeholder_tab" in source

    print("PASS: v5_15_16_collaboration_placeholder_exists")
    print()


def test_v5_15_16_preserves_existing_right_panel_tabs() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Collaboration"' in source
    assert 'text="Workflow"' in source
    assert 'text="Selected Detail"' in source
    assert 'text="Node Chat"' in source
    assert 'text="Legacy Review Tools"' in source
    assert 'text="Diagnostics"' in source

    print("PASS: v5_15_16_preserves_existing_right_panel_tabs")
    print()


def test_v5_15_16_collaboration_tab_is_default() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "self.objective_tree_right_notebook.select(collaboration_tab)" in source
    assert "self.objective_tree_right_notebook.select(selected_detail_tab)" not in source

    print("PASS: v5_15_16_collaboration_tab_is_default")
    print()


def test_v5_15_16_preserves_execution_boundaries() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    marker_index = source.find("PROJECT CRANKSHAFT V5.15.16")
    assert marker_index >= 0

    nearby_source = source[max(0, marker_index - 1000): marker_index + 3500]

    forbidden = [
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "generate_child_output",
        "attach_parent_synthesis_artifact",
        "_main_workflow_",
    ]

    for text in forbidden:
        assert text not in nearby_source, text

    print("PASS: v5_15_16_preserves_execution_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_16_collaboration_placeholder_exists()
    test_v5_15_16_preserves_existing_right_panel_tabs()
    test_v5_15_16_collaboration_tab_is_default()
    test_v5_15_16_preserves_execution_boundaries()

    print("ALL V5.15.16 RIGHT PANEL COLLABORATION PLACEHOLDER TESTS PASSED")