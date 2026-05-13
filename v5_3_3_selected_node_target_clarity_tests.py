from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_PROPOSED,
    make_objective_tree,
)

from objective_tree_subdecomposition import SelectedObjectiveNodeDecompositionResult

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.3.3
# SELECTED-NODE TARGET CLARITY TESTS
# ============================================================
#
# Purpose:
# - Make selected-node sub-decomposition visibly targeted.
# - Proposal Review should show "Subchildren for: <selected node>".
# - Workflow State should show selected-node target/depth/lineage.
# - Inspector selected-node status should frame generic fallback child labels
#   as subchildren of the selected node.
#
# Boundary:
# - Display/clarity only.
# - No ObjectiveTree mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.


def build_tree():
    tree = make_objective_tree(label="Four-Level Demo")

    root = tree.add_root_node(
        label="Build a four-level objective tree demo",
        objective_field_ref="field_root",
        description="Root objective.",
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
    )

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="TEST PARENT NODE",
        objective_field_ref="field_test_parent",
        description="Selected depth-1 workstream.",
        status=OBJECTIVE_NODE_STATUS_PROPOSED,
    )

    return tree, root, child


def build_selected_node_result(tree, root, child):
    proposal = SimpleNamespace(
        proposal_id="decomposition_proposal_v5_3_3",
        proposal_status="draft",
        source_objective_label=child.label,
        proposed_children=[
            SimpleNamespace(
                label="Audience and Purpose Framing",
                proposed_child_id="proposed_child_audience",
                suggested_artifact_target="Audience/purpose framing notes",
                suggested_dependency_refs=[],
            ),
            SimpleNamespace(
                label="Draft Artifact",
                proposed_child_id="proposed_child_draft",
                suggested_artifact_target="First-pass draft artifact",
                suggested_dependency_refs=["proposed_child_audience"],
            ),
        ],
    )

    validation = SimpleNamespace(
        is_valid=True,
        warning_flags=[],
    )

    result = SelectedObjectiveNodeDecompositionResult(
        selected_objective_node_id=child.objective_node_id,
        selected_objective_label=child.label,
        selected_objective_depth=child.depth,
        source="selected_node_deterministic_fallback",
        message=(
            "No AI decomposition provider configured. "
            "Using selected-node deterministic fallback proposal."
        ),
        proposal=proposal,
        validation=validation,
        tree_id=tree.tree_id,
        root_objective_node_id=root.objective_node_id,
        parent_objective_node_id=root.objective_node_id,
        lineage_refs=[root.objective_node_id, child.objective_node_id],
        lineage_labels=[root.label, child.label],
        used_ai_provider=False,
        used_fallback=True,
        notes="V5.3.3 target clarity fixture.",
    )

    return result, proposal, validation


def make_shell_stub(tree, child, result, proposal, validation):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=child.objective_node_id,
        objective_tree_selection_message="Selected TEST PARENT NODE.",
        latest_selected_node_decomposition_result=result,
        latest_selected_node_decomposition_message=(
            "Selected-node sub-decomposition generated. "
            "Subchildren for: TEST PARENT NODE; depth=1; "
            "lineage=Build a four-level objective tree demo -> TEST PARENT NODE; "
            "source=selected_node_deterministic_fallback; usable=True."
        ),
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=validation,
        latest_decomposition_proposal_source="selected_node_deterministic_fallback",
        latest_decomposition_proposal_source_message=(
            "Selected-node proposal generated. Subchildren for: TEST PARENT NODE."
        ),
        latest_ai_decomposition_adapter_result=None,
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
        objective_tree_workflow_state_text=None,
    )


def test_selected_node_target_clarity_block_names_target_depth_and_lineage() -> None:
    tree, root, child = build_tree()
    result, proposal, validation = build_selected_node_result(tree, root, child)
    shell = make_shell_stub(tree, child, result, proposal, validation)

    text = CrankshaftUIShell._format_selected_node_target_clarity_block(shell)

    assert "SELECTED-NODE TARGET" in text
    assert "Subchildren for: TEST PARENT NODE" in text
    assert f"Selected Node ID: {child.objective_node_id}" in text
    assert "Selected Depth: 1" in text
    assert "Lineage: Build a four-level objective tree demo -> TEST PARENT NODE" in text
    assert "Proposal Source: selected_node_deterministic_fallback" in text
    assert "This proposal targets only the selected ObjectiveTree node." in text
    assert "It does not decompose the full project tree." in text

    print("PASS: selected_node_target_clarity_block_names_target_depth_and_lineage")
    print()


def test_proposal_source_status_includes_selected_node_target_block() -> None:
    tree, root, child = build_tree()
    result, proposal, validation = build_selected_node_result(tree, root, child)
    shell = make_shell_stub(tree, child, result, proposal, validation)

    text = CrankshaftUIShell._format_decomposition_proposal_source_status(shell)

    assert "PROPOSAL SOURCE" in text
    assert "Source: selected_node_deterministic_fallback" in text
    assert "SELECTED-NODE TARGET" in text
    assert "Subchildren for: TEST PARENT NODE" in text
    assert "Proposed Subchildren: 2" in text

    print("PASS: proposal_source_status_includes_selected_node_target_block")
    print()


def test_selected_node_status_frames_generic_children_as_subchildren_of_target() -> None:
    tree, root, child = build_tree()
    result, proposal, validation = build_selected_node_result(tree, root, child)
    shell = make_shell_stub(tree, child, result, proposal, validation)

    text = CrankshaftUIShell._format_selected_node_decomposition_status(shell)

    assert "SELECTED-NODE SUB-DECOMPOSITION STATUS" in text
    assert "SUBCHILDREN TARGET" in text
    assert "Subchildren for: TEST PARENT NODE" in text
    assert "PROPOSED SUBCHILDREN FOR: TEST PARENT NODE" in text
    assert "Audience and Purpose Framing" in text
    assert "Draft Artifact" in text
    assert "Parent Target: TEST PARENT NODE" in text
    assert "Proposal only" in text
    assert "No ObjectiveTree nodes" in text

    print("PASS: selected_node_status_frames_generic_children_as_subchildren_of_target")
    print()


def test_workflow_state_selected_subchildren_detail_names_target() -> None:
    tree, root, child = build_tree()
    result, proposal, validation = build_selected_node_result(tree, root, child)
    shell = make_shell_stub(tree, child, result, proposal, validation)

    text = CrankshaftUIShell._format_objective_tree_workflow_state_panel(shell)

    assert "Selected node: TEST PARENT NODE" in text
    assert "[DONE] Selected-node subchildren" in text
    assert "target=TEST PARENT NODE" in text
    assert "depth=1" in text
    assert "lineage=Build a four-level objective tree demo -> TEST PARENT NODE" in text

    print("PASS: workflow_state_selected_subchildren_detail_names_target")
    print()


def test_v5_3_3_preserves_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._selected_node_target_summary_line,
        CrankshaftUIShell._format_selected_node_target_clarity_block,
        CrankshaftUIShell._format_decomposition_proposal_source_status,
        CrankshaftUIShell._format_selected_node_decomposition_status,
        CrankshaftUIShell._format_objective_tree_workflow_state_panel,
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
        assert forbidden not in combined, forbidden

    print("PASS: v5_3_3_preserves_display_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.3.3 SELECTED-NODE TARGET CLARITY TESTS")
    print("=" * 80)
    print()

    test_selected_node_target_clarity_block_names_target_depth_and_lineage()
    test_proposal_source_status_includes_selected_node_target_block()
    test_selected_node_status_frames_generic_children_as_subchildren_of_target()
    test_workflow_state_selected_subchildren_detail_names_target()
    test_v5_3_3_preserves_display_only_boundary()

    print("=" * 80)
    print("ALL V5.3.3 SELECTED-NODE TARGET CLARITY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()