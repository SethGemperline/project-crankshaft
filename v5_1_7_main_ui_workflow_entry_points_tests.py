from __future__ import annotations

import inspect
from types import SimpleNamespace

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.1.7
# MAIN UI WORKFLOW ENTRY POINTS TESTS
# ============================================================
#
# Purpose:
# - Prove main UI exposes selected-node/objective-tree workflow actions.
# - Prove actions delegate to existing V4.11/V4.13 workflow methods.
# - Prove this pass consolidates entry points without rebuilding workflows.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No new tree mutation logic.
# - No new parent assignment logic.
# - No new linkage backend logic.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


def make_shell_stub():
    shell = SimpleNamespace(
        calls=[],
        drawer_lines=[],
        status_var=SimpleNamespace(set=lambda value: shell.calls.append(("status", value))),
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
        decomposition_proposal_window=None,
        decomposition_proposal_text=None,
        objective_tree_inspector_window=None,
        objective_tree_inspector_text=None,
        parent_orchestration_window=None,
        parent_orchestration_text=None,
        objective_hierarchy_window=None,
        objective_hierarchy_text=None,
    )

    def record(name):
        def _inner():
            shell.calls.append(name)
        return _inner

    shell.propose_subchildren_for_selected_objective_tree_node = record(
        "propose_subchildren_for_selected_objective_tree_node"
    )
    shell.open_decomposition_proposal_window = record(
        "open_decomposition_proposal_window"
    )
    shell.preview_current_decomposition_proposal_as_objective_tree = record(
        "preview_current_decomposition_proposal_as_objective_tree"
    )
    shell.apply_current_objective_tree_preview_to_objective_tree = record(
        "apply_current_objective_tree_preview_to_objective_tree"
    )
    shell.approve_current_decomposition_proposal_into_parent_assignments = record(
        "approve_current_decomposition_proposal_into_parent_assignments"
    )
    shell.link_current_objective_tree_to_parent_assignments = record(
        "link_current_objective_tree_to_parent_assignments"
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.calls.append("refresh_decomposition_proposal_window")

    def _refresh_objective_tree_inspector_window():
        shell.calls.append("_refresh_objective_tree_inspector_window")

    def _refresh_parent_orchestration_window():
        shell.calls.append("_refresh_parent_orchestration_window")

    def _refresh_objective_hierarchy_window():
        shell.calls.append("_refresh_objective_hierarchy_window")

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = _refresh_objective_tree_inspector_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window

    return shell


def test_right_panel_exposes_main_workflow_action_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.1.7" in source
    assert "Main Workflow Actions" in source

    assert 'text="Propose Subchildren"' in source
    assert 'text="Open Proposal Review"' in source
    assert 'text="Preview Tree Nodes"' in source
    assert 'text="Apply Preview to ObjectiveTree"' in source
    assert 'text="Form Parent Assignments"' in source
    assert 'text="Link ObjectiveTree to Parent Assignments"' in source

    assert "_main_workflow_propose_subchildren_for_selected_node" in source
    assert "_main_workflow_open_proposal_review" in source
    assert "_main_workflow_preview_objective_tree_nodes" in source
    assert "_main_workflow_apply_preview_to_objective_tree" in source
    assert "_main_workflow_form_parent_assignments" in source
    assert "_main_workflow_link_objective_tree_to_parent_assignments" in source

    assert "Selected Objective Detail" in source
    assert "Artifact Panel" in source
    assert "Metadata / Inspector Panel" in source

    print("PASS: right_panel_exposes_main_workflow_action_buttons")
    print()


def test_main_workflow_wrapper_methods_exist() -> None:
    expected_methods = [
        "_main_workflow_refresh_after_action",
        "_run_main_workflow_entry_action",
        "_main_workflow_propose_subchildren_for_selected_node",
        "_main_workflow_open_proposal_review",
        "_main_workflow_preview_objective_tree_nodes",
        "_main_workflow_apply_preview_to_objective_tree",
        "_main_workflow_form_parent_assignments",
        "_main_workflow_link_objective_tree_to_parent_assignments",
    ]

    for method_name in expected_methods:
        assert hasattr(CrankshaftUIShell, method_name), method_name

    print("PASS: main_workflow_wrapper_methods_exist")
    print()


def test_main_workflow_entry_points_delegate_to_existing_actions() -> None:
    shell = make_shell_stub()

    assert CrankshaftUIShell._main_workflow_propose_subchildren_for_selected_node(shell)
    assert CrankshaftUIShell._main_workflow_open_proposal_review(shell)
    assert CrankshaftUIShell._main_workflow_preview_objective_tree_nodes(shell)
    assert CrankshaftUIShell._main_workflow_apply_preview_to_objective_tree(shell)
    assert CrankshaftUIShell._main_workflow_form_parent_assignments(shell)
    assert CrankshaftUIShell._main_workflow_link_objective_tree_to_parent_assignments(shell)

    assert "propose_subchildren_for_selected_objective_tree_node" in shell.calls
    assert "open_decomposition_proposal_window" in shell.calls
    assert "preview_current_decomposition_proposal_as_objective_tree" in shell.calls
    assert "apply_current_objective_tree_preview_to_objective_tree" in shell.calls
    assert "approve_current_decomposition_proposal_into_parent_assignments" in shell.calls
    assert "link_current_objective_tree_to_parent_assignments" in shell.calls

    assert "refresh_decomposition_proposal_window" in shell.calls
    assert "_refresh_objective_tree_inspector_window" in shell.calls
    assert "_refresh_parent_orchestration_window" in shell.calls
    assert "_refresh_objective_hierarchy_window" in shell.calls

    print("PASS: main_workflow_entry_points_delegate_to_existing_actions")
    print()


def test_missing_main_workflow_action_fails_safely() -> None:
    shell = SimpleNamespace(
        calls=[],
        drawer_lines=[],
        status_var=SimpleNamespace(set=lambda value: shell.calls.append(("status", value))),
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    result = CrankshaftUIShell._run_main_workflow_entry_action(
        shell,
        action_name="missing_action_name",
        missing_message="Missing action test.",
    )

    assert result is False
    assert ("status", "Missing action test.") in shell.calls
    assert shell.drawer_lines
    assert "Missing action test." in shell.drawer_lines[-1]

    print("PASS: missing_main_workflow_action_fails_safely")
    print()


def test_v5_1_7_preserves_entry_point_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_right_panels,
        CrankshaftUIShell._main_workflow_refresh_after_action,
        CrankshaftUIShell._run_main_workflow_entry_action,
        CrankshaftUIShell._main_workflow_propose_subchildren_for_selected_node,
        CrankshaftUIShell._main_workflow_open_proposal_review,
        CrankshaftUIShell._main_workflow_preview_objective_tree_nodes,
        CrankshaftUIShell._main_workflow_apply_preview_to_objective_tree,
        CrankshaftUIShell._main_workflow_form_parent_assignments,
        CrankshaftUIShell._main_workflow_link_objective_tree_to_parent_assignments,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_backend_calls = [
        "apply_objective_tree_preview_to_tree(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "link_parent_orchestration_to_objective_tree(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_backend_calls:
        assert forbidden not in combined, (
            f"V5.1.7 should expose entry points, not call backend/control logic directly: {forbidden}"
        )

    allowed_existing_ui_actions = [
        "propose_subchildren_for_selected_objective_tree_node",
        "open_decomposition_proposal_window",
        "preview_current_decomposition_proposal_as_objective_tree",
        "apply_current_objective_tree_preview_to_objective_tree",
        "approve_current_decomposition_proposal_into_parent_assignments",
        "link_current_objective_tree_to_parent_assignments",
    ]

    for allowed in allowed_existing_ui_actions:
        assert allowed in combined, allowed

    print("PASS: v5_1_7_preserves_entry_point_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.7 MAIN UI WORKFLOW ENTRY POINTS TESTS")
    print("=" * 80)
    print()

    test_right_panel_exposes_main_workflow_action_buttons()
    test_main_workflow_wrapper_methods_exist()
    test_main_workflow_entry_points_delegate_to_existing_actions()
    test_missing_main_workflow_action_fails_safely()
    test_v5_1_7_preserves_entry_point_only_boundary()

    print("=" * 80)
    print("ALL V5.1.7 MAIN UI WORKFLOW ENTRY POINTS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()