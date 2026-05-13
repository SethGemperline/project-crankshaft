from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
    validate_objective_tree,
)

from objective_tree_roles import (
    OBJECTIVE_ROLE_INTEGRATION,
    OBJECTIVE_ROLE_ROOT,
    OBJECTIVE_ROLE_WORKSTREAM,
    build_and_attach_objective_tree_role_metadata_contract,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.1.3
# OBJECTIVETREE MAIN VIEW SKELETON TESTS
# ============================================================
#
# Purpose:
# - Prove the main UI exposes an ObjectiveTree-first structure view.
# - Prove the main view formats ObjectiveTree nodes with label, depth, role,
#   status, children, and secondary developer ID.
# - Prove existing selected-node state is visible.
# - Prove V5.1.3 remains read-only and does not add click selection,
#   runtime routing, tree mutation, or map redraw behavior.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No click-to-select yet.
# - No ObjectiveTree structural mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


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

    workstream = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Experience Workstream",
        objective_field_ref="field_child_visitor_experience",
        description="Plan visitor promise, flow, and exhibit experience.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    leaf = tree.add_child_node(
        parent_objective_node_id=workstream.objective_node_id,
        label="Arrival Flow Leaf Task",
        objective_field_ref="field_leaf_arrival_flow",
        description="Define arrival and orientation flow.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    integration = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Final Exhibit Synthesis",
        objective_field_ref="field_child_final_synthesis",
        description="Synthesize lower branch outputs into the final exhibit concept.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_1_3_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_3_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=integration,
        role=OBJECTIVE_ROLE_INTEGRATION,
        role_source="v5_1_3_test",
        explicit_override=True,
    )

    return tree, root, workstream, leaf, integration


def make_shell_stub(*, tree=None, selected_objective_node_id=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=None,
        objective_tree_main_view_text=None,
    )


def test_center_map_builds_objective_tree_main_view_without_removing_legacy_map() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    # Original V5.1.3 contract:
    # ObjectiveTree main UI surface exists, and the legacy triad map is not removed.
    #
    # V5.2.9 update:
    # ObjectiveTree and Legacy Triad Map now live in tabs instead of stacked panels.
    assert "ObjectiveTree" in source
    assert "objective_tree_main_view_text" in source
    assert "Refresh ObjectiveTree View" in source
    assert "Open Inspector" in source
    assert "Open Proposal Review" in source

    assert "Legacy Triad Map" in source
    assert "map_canvas" in source
    assert "_on_canvas_resize" in source

    assert "ttk.Notebook" in source
    assert "objective_tree_center_notebook" in source
    assert 'text="ObjectiveTree"' in source
    assert 'text="Legacy Triad Map"' in source

    print("PASS: center_map_builds_objective_tree_main_view_without_removing_legacy_map")
    print()


def test_main_view_formatter_shows_tree_nodes_roles_status_and_secondary_ids() -> None:
    tree = make_objective_tree(label="V5.1.3 Test Tree")

    root = tree.add_root_node(
        label="Root Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Child Objective",
        objective_field_ref="field_child",
        description="Child objective.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=child.objective_node_id,
        objective_tree_selection_message="Selected child objective.",
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW" in text
    assert "VISIBLE OBJECTIVE STRUCTURE" in text

    assert "Root Objective" in text
    assert "Child Objective" in text

    # V5.3.5 keeps status/role visible through readable badges and node blocks.
    assert "[ACTIVE]" in text
    assert "[PROPOSED]" in text
    assert "role=" in text
    assert "role_label=" in text
    assert "role_source=" in text

    # V5.3.4/V5.3.5 add structural depth language.
    assert "[Root Objective]" in text
    assert "[Workstream]" in text
    assert "structural_level=Root Objective" in text
    assert "structural_level=Workstream" in text

    # IDs are still present, but may be compacted by V5.3.5.
    root_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, root)
    child_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, child)

    assert f"id={root_compact_id}" in text
    assert f"id={child_compact_id}" in text

    # Selected marker should still appear.
    assert ">>" in text

    print("PASS: main_view_formatter_shows_tree_nodes_roles_status_and_secondary_ids")
    print()


def test_main_view_formatter_handles_empty_tree_state_safely() -> None:
    shell = make_shell_stub(tree=None)

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "NO OBJECTIVETREE STATE" in text
    assert "No ObjectiveTree state is currently available." in text
    assert "Does not mutate ObjectiveTree" in text

    print("PASS: main_view_formatter_handles_empty_tree_state_safely")
    print()


def test_refresh_objective_tree_main_view_updates_fake_text_widget() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()
    fake_text = FakeTextWidget()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=integration.objective_node_id,
    )
    shell.objective_tree_main_view_text = fake_text

    CrankshaftUIShell._refresh_objective_tree_main_view(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW" in fake_text.content
    assert "Final Exhibit Synthesis" in fake_text.content
    assert ">>" in fake_text.content
    assert "Final Exhibit Synthesis" in fake_text.content
    assert fake_text.state_log == ["normal", "disabled"]

    print("PASS: refresh_objective_tree_main_view_updates_fake_text_widget")
    print()


def test_v5_1_3_preserves_no_click_selection_runtime_or_tree_mutation_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_center_map,
        CrankshaftUIShell._objective_tree_main_view_nodes_in_display_order,
        CrankshaftUIShell._objective_tree_main_view_role_for_node,
        CrankshaftUIShell._format_objective_tree_main_view,
        CrankshaftUIShell._refresh_objective_tree_main_view,
        CrankshaftUIShell._safe_refresh_objective_tree_main_view,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "assign_triad_to_objective_node",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "set_selected_objective_node_id(",
        ".bind(\"<Button-1>\"",
        ".bind('<Button-1>'",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.1.3 main view skeleton should not call or mutate via {forbidden}"
        )

    tree, root, workstream, leaf, integration = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert tree.to_dict() == tree_before

    print("PASS: v5_1_3_preserves_no_click_selection_runtime_or_tree_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.3 OBJECTIVETREE MAIN VIEW SKELETON TESTS")
    print("=" * 80)
    print()

    test_center_map_builds_objective_tree_main_view_without_removing_legacy_map()
    test_main_view_formatter_shows_tree_nodes_roles_status_and_secondary_ids()
    test_main_view_formatter_handles_empty_tree_state_safely()
    test_refresh_objective_tree_main_view_updates_fake_text_widget()
    test_v5_1_3_preserves_no_click_selection_runtime_or_tree_mutation_boundary()

    print("=" * 80)
    print("ALL V5.1.3 OBJECTIVETREE MAIN VIEW SKELETON TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()