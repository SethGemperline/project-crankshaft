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
    OBJECTIVE_ROLE_ROOT,
    OBJECTIVE_ROLE_WORKSTREAM,
    build_and_attach_objective_tree_role_metadata_contract,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.2.2
# OBJECTIVETREE MODE LAYOUT REBUILD TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree Mode gives the ObjectiveTree main view more priority.
# - Prove the legacy triad map is demoted to a compact runtime preview.
# - Prove the bottom drawer is compacted.
# - Prove this is layout-only, with no backend/runtime behavior changes.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No RuntimeTask creation.
# - No execution.
# - No deletion of legacy tools.


def build_sample_tree():
    tree = make_objective_tree(label="Tiny Mobile Museum Exhibit")

    root = tree.add_root_node(
        label="Tiny Mobile Museum Exhibit",
        objective_field_ref="field_root_snack_museum",
        description="Create a tiny mobile exhibit about extinct snack foods.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Flow Planning",
        objective_field_ref="field_child_visitor_flow",
        description="Plan how visitors move through the exhibit.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_2_2_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=child,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_2_2_test",
        explicit_override=True,
    )

    return tree, root, child


def make_shell_stub(*, tree=None, selected_objective_node_id=None):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        parent_orchestration_unit=None,
    )


def test_center_layout_prioritizes_objective_tree_surface_and_demotes_triad_map() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_center_map)

    assert "ObjectiveTree Mode" in source
    assert "ObjectiveTree" in source
    assert "objective_tree_main_view_text" in source
    assert "Legacy Triad Map" in source
    assert "Demoted in ObjectiveTree Mode" in source
    assert "Runtime / Triad Mode" in source
    assert "map_canvas" in source

    # V5.2.9 moves ObjectiveTree and Legacy Map into tabs rather than stacking them.
    assert "ttk.Notebook" in source
    assert "objective_tree_center_notebook" in source

    print("PASS: center_layout_prioritizes_objective_tree_surface_and_demotes_triad_map")
    print()


def test_bottom_drawer_is_compacted_for_objective_tree_layout() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_bottom_drawer)

    assert "V5.2.2 compact command/report drawer" in source
    assert "Command / Report Drawer — Compact" in source
    assert "height=4" in source
    assert "Add Guidance" in source
    assert "Clear" in source

    print("PASS: bottom_drawer_is_compacted_for_objective_tree_layout")
    print()


def test_objective_tree_main_view_still_formats_nodes_after_layout_rebuild() -> None:
    tree, root, child = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=child.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW" in text
    assert "Tiny Mobile Museum Exhibit" in text
    assert "Visitor Flow Planning" in text
    assert ">>" in text
    assert "Visitor Flow Planning" in text
    assert "[ROOT]" in text
    assert "[WORKSTREAM]" in text
    root_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, root)
    assert f"id={root_compact_id}" in text
    child_compact_id = CrankshaftUIShell._objective_tree_readable_node_id(shell, child)
    assert f"id={child_compact_id}" in text

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: objective_tree_main_view_still_formats_nodes_after_layout_rebuild")
    print()


def test_v5_2_2_preserves_layout_only_no_backend_runtime_boundary() -> None:
    methods = [
        CrankshaftUIShell._build_center_map,
        CrankshaftUIShell._build_bottom_drawer,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "create_parent_orchestration_unit",
        "add_child_work_assignment",
        "approve_decomposition_proposal_into_parent_assignments",
        "create_runtime_task",
        "execute_runtime_task_with_microcycle",
        "build_runtime_topology_from_cycle",
        "apply_objective_tree_preview_to_tree",
        "link_parent_orchestration_to_objective_tree",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.2.2 layout rebuild should not call backend/runtime logic: {forbidden}"
        )

    print("PASS: v5_2_2_preserves_layout_only_no_backend_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.2.2 OBJECTIVETREE MODE LAYOUT REBUILD TESTS")
    print("=" * 80)
    print()

    test_center_layout_prioritizes_objective_tree_surface_and_demotes_triad_map()
    test_bottom_drawer_is_compacted_for_objective_tree_layout()
    test_objective_tree_main_view_still_formats_nodes_after_layout_rebuild()
    test_v5_2_2_preserves_layout_only_no_backend_runtime_boundary()

    print("=" * 80)
    print("ALL V5.2.2 OBJECTIVETREE MODE LAYOUT REBUILD TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()