from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.2.9
# TABBED LAYOUT CONSOLIDATION TESTS
# ============================================================
#
# Purpose:
# - Prove the center panel uses tabs for ObjectiveTree vs Legacy Map.
# - Prove the right panel uses tabs for Workflow, Selected Detail, Diagnostics.
# - Prove this reduces stacked homepage clutter without deleting tools.
#
# Boundary:
# - No real tkinter window creation.
# - Layout/visibility only.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.


def test_center_panel_uses_tabs_for_objective_tree_and_legacy_map() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    # V5.2.9 introduced the tabbed center layout.
    # V5.4.2 added the selected-path visual surface.
    # V5.5.1 splits that surface into a clean Operator Map and dense Debug Map.
    assert "V5.5.1 Operator Map vs Debug Map Split" in source
    assert "ttk.Notebook" in source
    assert "objective_tree_center_notebook" in source

    assert (
        'text="Selected-Path Map"' in source
        or 'text="Objective Agent Map"' in source
    )
    assert 'text="Debug Map"' in source
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source

    assert "objective_tree_visual_skeleton_text" in source
    assert "objective_tree_visual_debug_text" in source
    assert "objective_tree_main_view_text" in source
    assert "self.map_canvas" in source

    assert "Refresh Operator Map" in source
    assert "Refresh Debug Map" in source
    assert "Refresh ObjectiveTree View" in source
    assert "Runtime / Triad Mode" in source

    # V5.5.1 keeps the operator-facing selected-path map as the default.
    assert "self.objective_tree_center_notebook.select(visual_skeleton_tab)" in source

    # The old text tree and legacy map are still preserved.
    assert "fallback / diagnostic surface" in source
    assert "Legacy Triad Map — Compact Runtime Preview" in source

    print("PASS: center_panel_uses_tabs_for_objective_tree_and_legacy_map")
    print()

def test_right_panel_uses_tabs_for_workflow_selected_detail_and_diagnostics() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.2.9 Tabbed Layout Consolidation" in source
    assert "ttk.Notebook" in source
    assert "objective_tree_right_notebook" in source

    assert 'text="Workflow"' in source
    assert 'text="Selected Detail"' in source
    assert 'text="Diagnostics"' in source

    assert "Main Workflow Actions" in source
    assert "Workflow State" in source
    assert "objective_tree_workflow_state_text" in source

    assert "Selected Objective Detail — Primary Verification Panel" in source
    assert "objective_tree_selected_detail_text" in source

    assert "Diagnostics / Raw Views Access" in source
    assert "Artifact / Output Summary" in source
    assert "Compact Metadata / Inspector Summary" in source

    print("PASS: right_panel_uses_tabs_for_workflow_selected_detail_and_diagnostics")
    print()


def test_v5_2_9_preserves_layout_only_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_center_map,
        CrankshaftUIShell._build_right_panels,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.2.9 tabbed layout should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_9_preserves_layout_only_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.9 TABBED LAYOUT CONSOLIDATION TESTS")
    print("=" * 80)
    print()

    test_center_panel_uses_tabs_for_objective_tree_and_legacy_map()
    test_right_panel_uses_tabs_for_workflow_selected_detail_and_diagnostics()
    test_v5_2_9_preserves_layout_only_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.9 TABBED LAYOUT CONSOLIDATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()