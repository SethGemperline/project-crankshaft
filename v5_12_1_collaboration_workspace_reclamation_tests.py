from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.1
# COLLABORATION WORKSPACE RECLAMATION TESTS
# ============================================================
#
# Purpose:
# - Remove the large bottom command/report drawer and unused entry bar from
#   the default operator workspace.
# - Preserve a compact last-action/status indicator.
# - Preserve report history through developer/diagnostic access.
# - Reclaim workspace for center map and right collaboration surface.
#
# Boundary:
# - UI layout/default visibility only.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.
# - Does not alter V5.11 review/revision mechanics.


def test_default_ui_builds_compact_status_bar_not_bottom_drawer() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_ui)

    assert "V5.12.1 Collaboration Workspace Reclamation" in source
    assert "self._build_compact_last_action_bar()" in source
    assert "self._build_bottom_drawer()" not in source
    assert "Default operator path no longer calls either one" in source

    print("PASS: default_ui_builds_compact_status_bar_not_bottom_drawer")
    print()


def test_compact_last_action_bar_preserves_status_without_input_clutter() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_compact_last_action_bar)

    assert "V5.12.1 default bottom surface" in source
    assert "Last Action / Status" in source
    assert "textvariable=self.status_var" in source
    assert "textvariable=self.drawer_target_var" in source
    assert "Open History / Debug Drawer" in source

    assert "command_entry" not in source
    assert "Add Guidance" not in source
    assert "_make_text_widget" not in source

    print("PASS: compact_last_action_bar_preserves_status_without_input_clutter")
    print()


def test_developer_history_window_preserves_report_stream() -> None:
    assert hasattr(CrankshaftUIShell, "open_command_report_history_window")
    assert hasattr(CrankshaftUIShell, "_refresh_command_report_history_window")

    open_source = inspect.getsource(
        CrankshaftUIShell.open_command_report_history_window
    )
    refresh_source = inspect.getsource(
        CrankshaftUIShell._refresh_command_report_history_window
    )
    menu_source = inspect.getsource(CrankshaftUIShell._build_menu_strip)

    assert "Developer / Diagnostic Command History" in open_source
    assert "demoted from the primary V5.12 collaboration workspace" in open_source
    assert "Clear History" in open_source
    assert "drawer_lines" in refresh_source
    assert "Command / Report History (Developer)" in menu_source

    print("PASS: developer_history_window_preserves_report_stream")
    print()


def test_legacy_bottom_drawer_code_remains_available_but_demoted() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_bottom_drawer)

    assert "Preserved legacy V5.2.2 compact command/report drawer" in source
    assert "V5.12.1 no longer calls this function from the default operator path" in source
    assert "Command / Report Drawer — Compact" in source
    assert "Add Guidance" in source
    assert "height=4" in source

    print("PASS: legacy_bottom_drawer_code_remains_available_but_demoted")
    print()


def test_workspace_reclamation_preserves_layout_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_compact_last_action_bar,
        CrankshaftUIShell.open_command_report_history_window,
        CrankshaftUIShell._refresh_command_report_history_window,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_backend_calls = [
        "add_child_node(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "build_parent_synthesis_rebuild_result(",
        "request_ai_decomposition_proposal(",
        "update_parent_synthesis_review_capture_item_status(",
    ]

    for forbidden in forbidden_backend_calls:
        assert forbidden not in combined, forbidden

    print("PASS: workspace_reclamation_preserves_layout_only_boundary")
    print()


def main() -> None:
    test_default_ui_builds_compact_status_bar_not_bottom_drawer()
    test_compact_last_action_bar_preserves_status_without_input_clutter()
    test_developer_history_window_preserves_report_stream()
    test_legacy_bottom_drawer_code_remains_available_but_demoted()
    test_workspace_reclamation_preserves_layout_only_boundary()

    print("=" * 80)
    print("ALL V5.12.1 COLLABORATION WORKSPACE RECLAMATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()