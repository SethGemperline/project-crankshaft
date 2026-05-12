from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_BLOCKED,
    OBJECTIVE_NODE_STATUS_COMPLETE,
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
# PROJECT CRANKSHAFT V5.1.6
# BASIC ROLE / STATUS VISUAL CUE TESTS
# ============================================================
#
# Purpose:
# - Prove the ObjectiveTree main view shows lightweight role/status cues.
# - Prove root/integration/workstream/leaf nodes are visually distinguishable.
# - Prove status cues are visible without runtime behavior changes.
# - Prove V5.1.6 remains display/read-only and does not add map physics,
#   tree editing, runtime routing, or Judgment control.
#
# Boundary:
# - No real tkinter window creation in tests.
# - Display/read-only cues only.
# - No ObjectiveTree structural mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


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
        status=OBJECTIVE_NODE_STATUS_COMPLETE,
    )

    integration = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Final Exhibit Synthesis",
        objective_field_ref="field_child_final_synthesis",
        description="Synthesize lower branch outputs into the final exhibit concept.",
        status=OBJECTIVE_NODE_STATUS_BLOCKED,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=root,
        role=OBJECTIVE_ROLE_ROOT,
        role_source="v5_1_6_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=workstream,
        role=OBJECTIVE_ROLE_WORKSTREAM,
        role_source="v5_1_6_test",
        explicit_override=True,
    )

    build_and_attach_objective_tree_role_metadata_contract(
        tree=tree,
        node=integration,
        role=OBJECTIVE_ROLE_INTEGRATION,
        role_source="v5_1_6_test",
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
    )


def test_visual_cue_helpers_exist_and_return_expected_badges() -> None:
    shell = make_shell_stub()

    assert CrankshaftUIShell._objective_tree_role_visual_badge(shell, "root") == "[ROOT]"
    assert (
        CrankshaftUIShell._objective_tree_role_visual_badge(shell, "integration")
        == "[INTEGRATION]"
    )
    assert (
        CrankshaftUIShell._objective_tree_role_visual_badge(shell, "workstream")
        == "[WORKSTREAM]"
    )
    assert CrankshaftUIShell._objective_tree_role_visual_badge(shell, "leaf") == "[LEAF]"
    assert (
        CrankshaftUIShell._objective_tree_role_visual_badge(shell, "something")
        == "[UNKNOWN]"
    )

    assert (
        CrankshaftUIShell._objective_tree_status_visual_badge(shell, "active")
        == "[ACTIVE]"
    )
    assert (
        CrankshaftUIShell._objective_tree_status_visual_badge(shell, "proposed")
        == "[PROPOSED]"
    )
    assert (
        CrankshaftUIShell._objective_tree_status_visual_badge(shell, "complete")
        == "[COMPLETE]"
    )
    assert (
        CrankshaftUIShell._objective_tree_status_visual_badge(shell, "blocked")
        == "[BLOCKED]"
    )

    cue = CrankshaftUIShell._objective_tree_main_view_visual_cue(
        shell,
        role="workstream",
        status="proposed",
        selected=True,
        depth=2,
        child_count=3,
    )

    assert cue["role_badge"] == "[WORKSTREAM]"
    assert cue["status_badge"] == "[PROPOSED]"
    assert cue["selection_cue"] == "selected"
    assert cue["structure_cue"] == "branch"
    assert cue["depth_cue"] == "depth_2"

    print("PASS: visual_cue_helpers_exist_and_return_expected_badges")
    print()


def test_objective_tree_main_view_shows_role_and_status_visual_cues() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "V5.1.6 Basic role/status visual cues." in text
    assert "VISUAL CUE LEGEND" in text
    assert "[ROOT] top objective" in text
    assert "[INTEGRATION] synthesis / combining node" in text
    assert "[WORKSTREAM] child objective / branch of work" in text
    assert "[LEAF] terminal one-shot task candidate" in text

    assert "Tiny Mobile Museum Exhibit [ROOT] [ACTIVE]" in text
    assert ">> Visitor Experience Workstream [WORKSTREAM] [PROPOSED]" in text
    assert "Arrival Flow Leaf Task [LEAF] [COMPLETE]" in text
    assert "Final Exhibit Synthesis [INTEGRATION] [BLOCKED]" in text

    assert "visual_cue=selected, branch, depth_1" in text
    assert "visual_cue=not_selected, terminal, depth_2" in text
    assert "role=root" in text
    assert "role=workstream" in text
    assert "role=leaf" in text
    assert "role=integration" in text

    assert "V5.1.6 update: role and status badges" in text

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: objective_tree_main_view_shows_role_and_status_visual_cues")
    print()


def test_v5_1_6_visual_cues_preserve_previous_main_view_text_contracts() -> None:
    tree, root, workstream, leaf, integration = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    text = CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW" in text
    assert "VISIBLE OBJECTIVE STRUCTURE" in text
    assert ">> Visitor Experience Workstream" in text
    assert "Click-to-select from this main view comes in V5.1.4." in text
    assert "V5.1.4 update: rendered objective node label/id lines are now clickable" in text

    assert root.objective_node_id in text
    assert workstream.objective_node_id in text
    assert leaf.objective_node_id in text
    assert integration.objective_node_id in text

    print("PASS: v5_1_6_visual_cues_preserve_previous_main_view_text_contracts")
    print()


def test_v5_1_6_preserves_display_only_no_runtime_or_tree_mutation_boundary() -> None:
    methods = [
        CrankshaftUIShell._objective_tree_role_visual_badge,
        CrankshaftUIShell._objective_tree_status_visual_badge,
        CrankshaftUIShell._objective_tree_main_view_visual_cue,
        CrankshaftUIShell._format_objective_tree_main_view,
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
        "apply_latest_objective_tree_preview(",
        "link_objective_tree_to_parent_assignments(",
        "tag_bind(",
        "Canvas(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V5.1.6 visual cues should not call or mutate via {forbidden}"
        )

    tree, root, workstream, leaf, integration = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=workstream.objective_node_id,
    )

    CrankshaftUIShell._format_objective_tree_main_view(shell)

    assert tree.to_dict() == tree_before

    print("PASS: v5_1_6_preserves_display_only_no_runtime_or_tree_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.1.6 BASIC ROLE / STATUS VISUAL CUE TESTS")
    print("=" * 80)
    print()

    test_visual_cue_helpers_exist_and_return_expected_badges()
    test_objective_tree_main_view_shows_role_and_status_visual_cues()
    test_v5_1_6_visual_cues_preserve_previous_main_view_text_contracts()
    test_v5_1_6_preserves_display_only_no_runtime_or_tree_mutation_boundary()

    print("=" * 80)
    print("ALL V5.1.6 BASIC ROLE / STATUS VISUAL CUE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()