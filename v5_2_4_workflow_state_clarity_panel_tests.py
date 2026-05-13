from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_decomposer import build_objective_decomposition_proposal
from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.2.4
# WORKFLOW STATE CLARITY PANEL TESTS
# ============================================================
#
# Purpose:
# - Prove the main UI exposes a plain-language workflow state panel.
# - Prove proposal / preview / application / parent assignment / linkage state
#   is understandable without opening raw inspector output.
# - Prove this is display-only and does not perform workflow actions.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.


class FakeTextWidget:
    def __init__(self):
        self.content = ""
        self.state_log = []

    def configure(self, **kwargs):
        if "state" in kwargs:
            self.state_log.append(kwargs["state"])

    def delete(self, start, end):
        self.content = ""

    def insert(self, index, text):
        self.content = text


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    return tree, root


def build_sample_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description="Create a tiny mobile exhibit about extinct snack foods.",
        artifact_target="Tiny museum exhibit concept package",
        constraints="Small, mobile, low-cost, educational, and funny.",
        notes="V5.2.4 workflow state test.",
    )


def make_shell_stub(
    *,
    tree=None,
    selected_objective_node_id=None,
    proposal=None,
    validation=None,
    preview=None,
    application=None,
    parent_approval=None,
    parent_unit=None,
    linkage=None,
    selected_subchildren=None,
):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=validation,
        latest_objective_tree_preview=preview,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=application,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=parent_approval,
        parent_orchestration_unit=parent_unit,
        latest_objective_tree_linkage_result=linkage,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_result=selected_subchildren,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        objective_tree_workflow_state_text=None,
        objective_tree_main_view_text=None,
        objective_tree_selected_detail_text=None,
    )


def test_right_panel_exposes_workflow_state_panel() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.2.9" in source or "V5.2.4" in source
    assert "Main Workflow Actions" in source
    assert "Workflow State" in source
    assert "objective_tree_workflow_state_text" in source
    assert "height=24" in source

    # V5.2.9 puts Workflow State in a tab instead of stacking it above detail.
    assert "ttk.Notebook" in source
    assert 'text="Workflow"' in source

    print("PASS: right_panel_exposes_workflow_state_panel")
    print()


def test_workflow_state_panel_reports_empty_initial_state_and_next_step() -> None:
    shell = SimpleNamespace(
        objective_tree_state=None,
        selected_objective_node_id=None,
        objective_tree_selection_message="",
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_decomposition_parent_approval_result=None,
        parent_orchestration_unit=None,
        latest_objective_tree_linkage_result=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
    )

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "WORKFLOW STATE" in text
    assert "V5.3.1 workflow state source cleanup." in text

    assert "Current selection:" in text
    assert "Selected node: none" in text
    assert "Selected node id: none" in text
    assert "Selected node children: 0" in text

    assert "[TODO] Proposal: not created yet" in text
    assert "[TODO] Proposal edits: no proposal to edit yet" in text
    assert "[TODO] ObjectiveTree preview" in text
    assert "[TODO] ObjectiveTree applied" in text
    assert "[TODO] Parent assignments: not formed yet" in text
    assert "[TODO] Tree/assignment linkage" in text
    assert "[TODO] Selected-node subchildren:" in text
    assert "not generated for current selected node" in text

    assert "Durable state evidence:" in text
    assert "ObjectiveTree node count: 0" in text
    assert "Applied nodes beyond root: 0" in text
    assert "Selected node child count: 0" in text
    assert "Linked assignment count: 0" in text

    assert "Recommended next step:" in text
    assert "Create/propose child assignments from the current objective." in text

    assert "Display only." in text
    assert "Does not create RuntimeTasks." in text
    assert "Does not mutate RuntimeTopology." in text
    assert "Does not execute work." in text

    print("PASS: workflow_state_panel_reports_empty_initial_state_and_next_step")
    print()


def test_workflow_state_panel_reports_progressive_workflow_state() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_proposal()

    validation = SimpleNamespace(is_valid=True)
    preview = SimpleNamespace(child_previews=[object(), object(), object()])
    application = SimpleNamespace(application_id="application_v5_2_4")
    parent_unit = SimpleNamespace(
        child_assignments=[
            SimpleNamespace(assignment_id="assignment_1"),
            SimpleNamespace(assignment_id="assignment_2"),
        ]
    )
    parent_approval = SimpleNamespace(parent_unit=parent_unit)
    linkage = SimpleNamespace(
        objective_node_to_assignment_refs_map={
            "objective_node_a": ["assignment_1"],
            "objective_node_b": ["assignment_2"],
        }
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        proposal=proposal,
        validation=validation,
        preview=preview,
        application=application,
        parent_approval=parent_approval,
        parent_unit=parent_unit,
        linkage=linkage,
    )

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "[DONE] Proposal: available" in text
    assert "children=3" in text or "children=" in text
    assert "validation=valid" in text
    assert "[DONE] Proposal edits: proposal exists" in text
    assert "[DONE] ObjectiveTree preview: built; preview children=3" in text
    assert "[DONE] ObjectiveTree applied: applied to ObjectiveTree" in text
    assert "[DONE] Parent assignments: formed; child assignments=2" in text
    assert "[DONE] Tree/assignment linkage: linked; objective nodes linked=2" in text

    assert "Select a node, review detail, or propose subchildren for the selected node." in text

    print("PASS: workflow_state_panel_reports_progressive_workflow_state")
    print()


def test_workflow_state_panel_reports_selected_node_subchildren_state() -> None:
    tree, root = build_sample_tree()
    proposal = build_sample_proposal()

    selected_subchildren = SimpleNamespace(
        selected_objective_node_id=root.objective_node_id,
        selected_objective_label=root.label,
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
        proposal=proposal,
        preview=SimpleNamespace(child_previews=[]),
        application=SimpleNamespace(application_id="application_v5_2_4"),
        parent_unit=SimpleNamespace(child_assignments=[]),
        linkage=SimpleNamespace(objective_node_to_assignment_refs_map={}),
        selected_subchildren=selected_subchildren,
    )

    shell.latest_selected_node_decomposition_message = (
        "Selected-node sub-decomposition generated for Tiny Mobile Museum Exhibit."
    )

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "[DONE] Selected-node subchildren" in text
    assert "Selected-node sub-decomposition generated" in text
    assert "Open Proposal Review to inspect selected-node subchildren proposal." in text

    print("PASS: workflow_state_panel_reports_selected_node_subchildren_state")
    print()


def test_refresh_workflow_state_panel_updates_fake_widget() -> None:
    tree, root = build_sample_tree()
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )
    shell.objective_tree_workflow_state_text = fake_text

    CrankshaftUIShell._refresh_objective_tree_workflow_state_panel(shell)

    assert "WORKFLOW STATE" in fake_text.content
    assert "Tiny Mobile Museum Exhibit" in fake_text.content
    assert fake_text.state_log == ["normal", "disabled"]

    print("PASS: refresh_workflow_state_panel_updates_fake_widget")
    print()


def test_v5_2_4_preserves_display_only_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._format_objective_tree_workflow_state_panel,
        CrankshaftUIShell._refresh_objective_tree_workflow_state_panel,
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel,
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
            f"V5.2.4 workflow state panel should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_4_preserves_display_only_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.4 WORKFLOW STATE CLARITY PANEL TESTS")
    print("=" * 80)
    print()

    test_right_panel_exposes_workflow_state_panel()
    test_workflow_state_panel_reports_empty_initial_state_and_next_step()
    test_workflow_state_panel_reports_progressive_workflow_state()
    test_workflow_state_panel_reports_selected_node_subchildren_state()
    test_refresh_workflow_state_panel_updates_fake_widget()
    test_v5_2_4_preserves_display_only_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.4 WORKFLOW STATE CLARITY PANEL TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()