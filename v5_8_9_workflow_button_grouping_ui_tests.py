from __future__ import annotations

import inspect

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.9
# WORKFLOW BUTTON GROUPING / UI BREATHING ROOM TESTS
# ============================================================
#
# Purpose:
# - Reduce the Workflow tab button pile discovered during V5.8.7 manual testing.
# - Preserve all main workflow actions while grouping them into action tabs.
# - Restore Workflow State readability by keeping action controls compact.
#
# Boundary:
# - UI layout only.
# - No backend behavior changes.
# - No AI call.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No artifact attachment.
# - No Judgment routing.
# - No global memory flooding.


def test_workflow_actions_use_grouped_notebook() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Main Workflow Actions — Grouped"' in source
    assert "workflow_actions_notebook = ttk.Notebook" in source

    assert "tree_actions_tab" in source
    assert "child_output_actions_tab" in source
    assert "parent_synthesis_actions_tab" in source
    assert "review_attach_actions_tab" in source

    assert 'text="Tree"' in source
    assert 'text="Child Output"' in source
    assert 'text="Parent Synthesis"' in source
    assert 'text="Review / Attach"' in source

    print("PASS: workflow_actions_use_grouped_notebook")
    print()


def test_workflow_grouping_preserves_tree_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    expected = [
        ('text="Propose Subchildren"', "command=self._main_workflow_propose_subchildren_for_selected_node"),
        ('text="Open Proposal Review"', "command=self._main_workflow_open_proposal_review"),
        ('text="Preview Tree Nodes"', "command=self._main_workflow_preview_objective_tree_nodes"),
        ('text="Apply Preview"', "command=self._main_workflow_apply_preview_to_objective_tree"),
        ('text="Form Parent Assignments"', "command=self._main_workflow_form_parent_assignments"),
        ('text="Link Tree + Assignments"', "command=self._main_workflow_link_objective_tree_to_parent_assignments"),
    ]

    for label, command in expected:
        assert label in source, label
        assert command in source, command

    print("PASS: workflow_grouping_preserves_tree_actions")
    print()


def test_workflow_grouping_preserves_child_output_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    expected = [
        ('text="Generate Child Output"', "command=self._main_workflow_generate_child_output_for_selected_node"),
        ('text="Open Child Output Review"', "command=self.open_child_output_review_window"),
        ('text="Accept Child Output"', "command=self._main_workflow_accept_child_output_for_upward_synthesis"),
        ('text="Write Upward Source"', "command=self._main_workflow_write_accepted_child_output_upward_source"),
    ]

    for label, command in expected:
        assert label in source, label
        assert command in source, command

    print("PASS: workflow_grouping_preserves_child_output_actions")
    print()


def test_workflow_grouping_preserves_parent_synthesis_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    expected = [
        ('text="Build Synthesis Packet"', "command=self._main_workflow_build_parent_synthesis_packet"),
        ('text="Open Synthesis Preview"', "command=self.open_parent_synthesis_packet_preview_window"),
        ('text="Check Synthesis Readiness"', "command=self._main_workflow_check_parent_synthesis_readiness"),
        ('text="Generate Synthesis Draft"', "command=self._main_workflow_generate_parent_synthesis_artifact"),
        ('text="Build Ready Parent Draft"', "command=self._main_workflow_build_ready_parent_synthesis_draft"),
    ]

    for label, command in expected:
        assert label in source, label
        assert command in source, command

    print("PASS: workflow_grouping_preserves_parent_synthesis_actions")
    print()


def test_workflow_grouping_preserves_review_attach_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    expected = [
        ('text="Approve + Attach Synthesis"', "command=self._main_workflow_attach_parent_synthesis_artifact"),
        ('text="Capture Review Items"', "command=self._main_workflow_capture_parent_synthesis_review_items"),
    ]

    for label, command in expected:
        assert label in source, label
        assert command in source, command

    print("PASS: workflow_grouping_preserves_review_attach_actions")
    print()


def test_workflow_state_panel_remains_primary_readable_area() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "workflow_tab.rowconfigure(1, weight=1)" in source
    assert "workflow_state_frame.grid(row=1, column=0, sticky=\"nsew\")" in source
    assert "self.objective_tree_workflow_state_text = self._make_text_widget" in source
    assert "height=24" in source

    # Action controls should remain in row 0, leaving row 1 as the expanding
    # Workflow State area.
    assert "workflow_actions_frame.grid(row=0, column=0, sticky=\"ew\"" in source

    print("PASS: workflow_state_panel_remains_primary_readable_area")
    print()


def test_v5_8_9_preserves_layout_only_boundary() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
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
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "build_parent_synthesis_artifact_from_packet(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, forbidden

    print("PASS: v5_8_9_preserves_layout_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.9 WORKFLOW BUTTON GROUPING / UI BREATHING ROOM TESTS")
    print("=" * 80)
    print()

    test_workflow_actions_use_grouped_notebook()
    test_workflow_grouping_preserves_tree_actions()
    test_workflow_grouping_preserves_child_output_actions()
    test_workflow_grouping_preserves_parent_synthesis_actions()
    test_workflow_grouping_preserves_review_attach_actions()
    test_workflow_state_panel_remains_primary_readable_area()
    test_v5_8_9_preserves_layout_only_boundary()

    print("=" * 80)
    print("ALL V5.8.9 WORKFLOW BUTTON GROUPING / UI BREATHING ROOM TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()