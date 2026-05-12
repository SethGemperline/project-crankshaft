from __future__ import annotations

import inspect

from ui_shell import (
    CRANKSHAFT_UI_HEADER_SUBTITLE,
    CRANKSHAFT_UI_HEADER_TITLE,
    CRANKSHAFT_UI_VERSION_LABEL,
    CRANKSHAFT_UI_WINDOW_TITLE,
    CrankshaftUIShell,
)


# ============================================================
# PROJECT CRANKSHAFT V5.2.7
# TITLE / VERSION / LABEL CLEANUP TESTS
# ============================================================
#
# Purpose:
# - Prove visible UI identity no longer says V4.9 Scoped Runtime Dashboard.
# - Prove title/header labels reflect V5.2 ObjectiveTree-first direction.
# - Prove this pass is display-only.
#
# Boundary:
# - No real tkinter window creation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.


def test_ui_identity_constants_reflect_v5_2_objective_tree_direction() -> None:
    assert CRANKSHAFT_UI_VERSION_LABEL == "V5.2"
    assert "V5.2" in CRANKSHAFT_UI_WINDOW_TITLE
    assert "ObjectiveTree" in CRANKSHAFT_UI_WINDOW_TITLE
    assert "V5.2" in CRANKSHAFT_UI_HEADER_TITLE
    assert "ObjectiveTree" in CRANKSHAFT_UI_HEADER_TITLE
    assert "ObjectiveTree-first" in CRANKSHAFT_UI_HEADER_SUBTITLE
    assert "Runtime/Triad" in CRANKSHAFT_UI_HEADER_SUBTITLE
    assert "Diagnostics" in CRANKSHAFT_UI_HEADER_SUBTITLE

    assert "V4.9" not in CRANKSHAFT_UI_WINDOW_TITLE
    assert "Scoped Runtime Dashboard" not in CRANKSHAFT_UI_WINDOW_TITLE
    assert "V4.9" not in CRANKSHAFT_UI_HEADER_TITLE
    assert "Scoped Runtime Dashboard" not in CRANKSHAFT_UI_HEADER_TITLE

    print("PASS: ui_identity_constants_reflect_v5_2_objective_tree_direction")
    print()


def test_root_title_uses_current_identity_constant() -> None:
    source = inspect.getsource(CrankshaftUIShell.__init__)

    assert "self.root.title(CRANKSHAFT_UI_WINDOW_TITLE)" in source
    assert "Project Crankshaft V4.9 - Scoped Runtime Dashboard" not in source
    assert "Scoped Runtime Dashboard" not in source

    print("PASS: root_title_uses_current_identity_constant")
    print()


def test_menu_header_uses_current_identity_constants() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert "CRANKSHAFT_UI_HEADER_TITLE" in source
    assert "CRANKSHAFT_UI_HEADER_SUBTITLE" in source
    assert "CRANKSHAFT_UI_VERSION_LABEL" in source
    assert "Version:" in source

    assert "Project Crankshaft V4.9" not in source
    assert "Scoped Runtime Dashboard" not in source

    print("PASS: menu_header_uses_current_identity_constants")
    print()


def test_ui_identity_summary_is_operator_readable() -> None:
    assert hasattr(CrankshaftUIShell, "_format_ui_identity_summary")

    text = CrankshaftUIShell._format_ui_identity_summary(object())

    assert "PROJECT CRANKSHAFT UI IDENTITY" in text
    assert "Version Label: V5.2" in text
    assert "ObjectiveTree-first main operating surface" in text
    assert "Runtime / Triad mode remains available" in text
    assert "Diagnostics mode remains available" in text

    assert "V4.9" not in text
    assert "Scoped Runtime Dashboard" not in text

    print("PASS: ui_identity_summary_is_operator_readable")
    print()


def test_v5_2_7_preserves_display_only_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell.__init__,
        CrankshaftUIShell._build_menu_strip,
        CrankshaftUIShell._format_ui_identity_summary,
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
            f"V5.2.7 title/label cleanup should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_7_preserves_display_only_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.7 TITLE / VERSION / LABEL CLEANUP TESTS")
    print("=" * 80)
    print()

    test_ui_identity_constants_reflect_v5_2_objective_tree_direction()
    test_root_title_uses_current_identity_constant()
    test_menu_header_uses_current_identity_constants()
    test_ui_identity_summary_is_operator_readable()
    test_v5_2_7_preserves_display_only_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.7 TITLE / VERSION / LABEL CLEANUP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()