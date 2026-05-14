from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_visual_skeleton import (
    VISUAL_BAND_OVERFLOW_MODE,
    VISUAL_BAND_SOFT_NODE_LIMIT,
    build_selected_path_visual_map,
    format_selected_path_visual_map,
    format_visual_band_overflow_notes,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.4.7
# VISUAL READABILITY / OVERFLOW HANDLING TESTS
# ============================================================
#
# Purpose:
# - Keep Selected-Path Map readable when a band has approximately 5-8 visible
#   nodes.
# - Add compact count/index/density/overflow hints.
# - Avoid full graph-engine overreach.
#
# Boundary:
# - Display/model only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No Judgment routing.
# - No leaf execution semantics.
# - No full graph layout engine.


def build_overflow_tree(child_count: int = 8):
    tree = make_objective_tree(label="V5.4.7 Overflow Demo")

    root = tree.add_root_node(
        label="Root Overflow Objective",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    children = []

    for index in range(1, child_count + 1):
        children.append(
            tree.add_child_node(
                parent_objective_node_id=root.objective_node_id,
                label=f"Visible Workstream {index}",
                objective_field_ref=f"field_workstream_{index}",
                description=f"Visible workstream {index}.",
                status=OBJECTIVE_NODE_STATUS_PROPOSED,
            )
        )

    return tree, root, children


def test_visual_band_overflow_notes_describe_first_pass_limits_without_graph_engine() -> None:
    text = format_visual_band_overflow_notes()

    assert "VISUAL BAND OVERFLOW — FIRST PASS" in text
    assert f"Soft Node Limit Per Band: {VISUAL_BAND_SOFT_NODE_LIMIT}" in text
    assert VISUAL_BAND_OVERFLOW_MODE in text
    assert "Nodes are not hidden in V5.4.7." in text
    assert "This is not a zoomable graph engine." in text
    assert "This is not a RuntimeTopology map." in text

    print("PASS: visual_band_overflow_notes_describe_first_pass_limits_without_graph_engine")
    print()


def test_selected_path_model_reports_overflow_metadata_for_many_visible_children() -> None:
    tree, root, children = build_overflow_tree(child_count=8)

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    parent_band = model.get_band("parent_workstream")

    assert parent_band is not None
    assert parent_band.node_count == 8
    assert parent_band.has_overflow is True
    assert parent_band.overflow_count == 3
    assert parent_band.display_density == "compact_overflow"
    assert "8 visible nodes" in parent_band.overflow_summary
    assert f"soft limit={VISUAL_BAND_SOFT_NODE_LIMIT}" in parent_band.overflow_summary
    assert VISUAL_BAND_OVERFLOW_MODE in parent_band.overflow_summary

    labels = [node.label for node in parent_band.nodes]

    assert labels[0] == "Visible Workstream 1"
    assert labels[-1] == "Visible Workstream 8"

    print("PASS: selected_path_model_reports_overflow_metadata_for_many_visible_children")
    print()


def test_visual_map_formatter_numbers_nodes_and_reports_overflow() -> None:
    tree, root, children = build_overflow_tree(child_count=8)

    model = build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    text = format_selected_path_visual_map(model)

    assert "display_density=compact_overflow" in text
    assert "has_overflow=True" in text
    assert "overflow_summary=8 visible nodes" in text
    assert "[1/8]" in text
    assert "[8/8]" in text
    assert "Visible Workstream 1" in text
    assert "Visible Workstream 8" in text

    print("PASS: visual_map_formatter_numbers_nodes_and_reports_overflow")
    print()


def test_ui_visual_skeleton_surface_shows_overflow_hints_and_all_visible_nodes() -> None:
    tree, root, children = build_overflow_tree(child_count=8)

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=root.objective_node_id,
        parent_orchestration_unit=None,
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_parent_approval_result=None,
        latest_objective_tree_linkage_result=None,
    )

    text = CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(shell)

    assert "V5.4.7 Visual Readability / Overflow Handling." in text
    assert "VISUAL BAND OVERFLOW — FIRST PASS" in text
    assert "Display Density: compact_overflow" in text
    assert "Has Overflow: True" in text
    assert "Overflow Summary: 8 visible nodes" in text
    assert "[1/8]" in text
    assert "[8/8]" in text
    assert "Visible Workstream 1" in text
    assert "Visible Workstream 8" in text
    assert "Does not build a full graph engine." in text

    print("PASS: ui_visual_skeleton_surface_shows_overflow_hints_and_all_visible_nodes")
    print()


def test_v5_4_7_preserves_no_mutation_no_runtime_boundary() -> None:
    tree, root, children = build_overflow_tree(child_count=8)
    tree_before = copy.deepcopy(tree.to_dict())

    build_selected_path_visual_map(
        tree=tree,
        selected_objective_node_id=root.objective_node_id,
    )

    assert tree.to_dict() == tree_before

    methods = [
        format_visual_band_overflow_notes,
        build_selected_path_visual_map,
        format_selected_path_visual_map,
        CrankshaftUIShell._format_objective_tree_visual_skeleton_surface,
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
        "assign_triad_to_objective_node(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_4_7_preserves_no_mutation_no_runtime_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.4.7 VISUAL READABILITY / OVERFLOW HANDLING TESTS")
    print("=" * 80)
    print()

    test_visual_band_overflow_notes_describe_first_pass_limits_without_graph_engine()
    test_selected_path_model_reports_overflow_metadata_for_many_visible_children()
    test_visual_map_formatter_numbers_nodes_and_reports_overflow()
    test_ui_visual_skeleton_surface_shows_overflow_hints_and_all_visible_nodes()
    test_v5_4_7_preserves_no_mutation_no_runtime_boundary()

    print("=" * 80)
    print("ALL V5.4.7 VISUAL READABILITY / OVERFLOW HANDLING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()