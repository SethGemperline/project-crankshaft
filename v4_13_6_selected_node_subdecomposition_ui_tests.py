from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.6
# SELECTED-NODE SUB-DECOMPOSITION UI TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree Inspector exposes a selected-node sub-decomposition action.
# - Prove the UI action generates a proposal from selected/root ObjectiveTree node.
# - Prove the generated proposal becomes the current Decomposition Proposal.
# - Prove selected-node proposal generation is non-mutating.
# - Prove no-provider fallback is visible.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No automatic recursive expansion.
# - No ObjectiveTree node creation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.


def fake_selected_node_ai_provider(prompt: str, schema: dict) -> str:
    assert "Visitor Flow Planning" in prompt
    assert "Decompose only the selected objective node" in prompt
    assert "children" in schema["properties"]

    return json.dumps(
        {
            "children": [
                {
                    "label": "Arrival and Entry Flow",
                    "description": "Define arrival, orientation, and first visitor action.",
                    "instructions": "Create an arrival and entry-flow sub-objective.",
                    "artifact_target": "Arrival and entry-flow brief",
                    "scope_notes": "Immediate subchild only; do not design the full exhibit.",
                    "dependencies": [],
                    "rationale": "Visitors need an entry/orientation path first.",
                    "suggested_order": 1,
                },
                {
                    "label": "Station Sequence Review",
                    "description": "Plan station order and identify flow bottlenecks.",
                    "instructions": "Create station sequence review as a second sub-objective.",
                    "artifact_target": "Station sequence review",
                    "scope_notes": "Flow review only; no fabrication.",
                    "dependencies": ["Arrival and Entry Flow"],
                    "rationale": "Station order depends on entry flow.",
                    "suggested_order": 2,
                },
            ],
            "context_policy": "Use selected node and lineage only.",
            "revision_policy": "Further decomposition requires another operator checkpoint.",
            "assumptions": ["The exhibit remains compact."],
            "open_questions": ["How many visitors should the exhibit support at once?"],
            "recommended_scope_limits": ["Immediate subchildren only."],
        }
    )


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
        description="Plan how visitors move through the tiny mobile museum exhibit.",
        status="proposed",
    )

    sibling = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Snack Display Content",
        objective_field_ref="field_child_display_content",
        description="Plan snack-history display content.",
        status="proposed",
    )

    return tree, root, child, sibling


def make_shell_stub(
    *,
    tree=None,
    selected_objective_node_id=None,
    provider=None,
):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        latest_objective_tree_linkage_result=None,
        latest_objective_tree_linkage_message=(
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        ),
        parent_orchestration_unit=None,
        drawer_lines=[],
        refresh_count=0,
        inspector_refresh_count=0,
        ai_decomposition_response_provider=provider,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.refresh_count += 1

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )

    return shell


def test_inspector_window_exposes_propose_subchildren_button() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_objective_tree_inspector_window)

    assert 'text="Propose Subchildren"' in source
    assert "propose_subchildren_for_selected_objective_tree_node" in source

    print("PASS: inspector_window_exposes_propose_subchildren_button")
    print()


def test_selected_node_ui_helper_methods_exist_and_use_v4_12_5_backend() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "propose_subchildren_for_selected_objective_tree_node",
    )
    assert hasattr(
        CrankshaftUIShell,
        "_format_selected_node_decomposition_status",
    )
    assert hasattr(
        CrankshaftUIShell,
        "_get_selected_node_decomposition_response_provider",
    )

    source = inspect.getsource(
        CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node
    )

    assert "request_selected_objective_node_decomposition" in source
    assert "Does not create ObjectiveTree nodes" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not recursively decompose the whole tree" in source

    print("PASS: selected_node_ui_helper_methods_exist_and_use_v4_12_5_backend")
    print()


def test_selected_node_proposal_generation_targets_selected_node_without_mutation() -> None:
    tree, root, selected_child, sibling = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=selected_child.objective_node_id,
        provider=fake_selected_node_ai_provider,
    )

    CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node(shell)

    assert shell.latest_selected_node_decomposition_result is not None
    assert "Selected-node sub-decomposition generated" in (
        shell.latest_selected_node_decomposition_message
    )
    assert shell.latest_decomposition_proposal is not None
    assert shell.latest_decomposition_proposal_validation is not None
    assert shell.latest_decomposition_proposal.source_objective_label == (
        "Visitor Flow Planning"
    )

    labels = {
        child.label
        for child in shell.latest_decomposition_proposal.proposed_children
    }

    assert "Arrival and Entry Flow" in labels
    assert "Station Sequence Review" in labels

    assert shell.latest_objective_tree_preview is None
    assert "Preview ObjectiveTree nodes before applying" in (
        shell.latest_objective_tree_preview_message
    )
    assert shell.latest_objective_tree_application_result is None
    assert shell.latest_objective_tree_linkage_result is None

    assert shell.refresh_count >= 1
    assert shell.inspector_refresh_count >= 1
    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: selected_node_proposal_generation_targets_selected_node_without_mutation")
    print()


def test_selected_node_no_provider_fallback_is_visible_and_non_mutating() -> None:
    tree, root, selected_child, sibling = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=selected_child.objective_node_id,
        provider=None,
    )

    CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node(shell)

    result = shell.latest_selected_node_decomposition_result

    assert result is not None
    assert result.used_fallback is True
    assert result.used_ai_provider is False
    assert result.source == "selected_node_deterministic_fallback"
    assert "No AI decomposition provider configured" in result.message
    assert shell.latest_decomposition_proposal is not None
    assert shell.latest_decomposition_proposal.source_objective_label == (
        selected_child.label
    )

    assert tree.to_dict() == tree_before

    print("PASS: selected_node_no_provider_fallback_is_visible_and_non_mutating")
    print()


def test_selected_node_status_formatting_appears_in_inspector_output() -> None:
    tree, root, selected_child, sibling = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=selected_child.objective_node_id,
        provider=fake_selected_node_ai_provider,
    )

    before_text = CrankshaftUIShell._format_selected_node_decomposition_status(shell)

    assert "SELECTED-NODE SUB-DECOMPOSITION STATUS" in before_text
    assert "No selected-node sub-decomposition result" in before_text

    CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node(shell)

    after_text = CrankshaftUIShell._format_selected_node_decomposition_status(shell)

    assert "SELECTED-NODE SUB-DECOMPOSITION STATUS" in after_text
    assert "Visitor Flow Planning" in after_text
    assert "selected_node_ai_adapter" in after_text
    assert "Proposal only" in after_text
    assert "No ObjectiveTree nodes" in after_text

    inspector_text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "SELECTED-NODE SUB-DECOMPOSITION STATUS" in inspector_text
    assert "Arrival and Entry Flow" in inspector_text

    print("PASS: selected_node_status_formatting_appears_in_inspector_output")
    print()


def test_selected_node_generation_falls_back_to_root_when_no_selection() -> None:
    tree, root, selected_child, sibling = build_sample_tree()

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=None,
        provider=None,
    )

    CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node(shell)

    assert shell.latest_selected_node_decomposition_result is not None
    assert shell.latest_decomposition_proposal is not None
    assert shell.latest_decomposition_proposal.source_objective_label == root.label

    print("PASS: selected_node_generation_falls_back_to_root_when_no_selection")
    print()


def test_selected_node_generation_missing_tree_fails_safely() -> None:
    shell = make_shell_stub(
        tree=None,
        selected_objective_node_id=None,
        provider=fake_selected_node_ai_provider,
    )

    CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node(shell)

    assert shell.latest_selected_node_decomposition_result is None
    assert "No ObjectiveTree state is available" in (
        shell.latest_selected_node_decomposition_message
    )

    print("PASS: selected_node_generation_missing_tree_fails_safely")
    print()


def test_v4_13_6_selected_node_ui_preserves_runtime_topology_and_tree_mutation_boundary() -> None:
    methods = [
        CrankshaftUIShell._get_selected_node_decomposition_response_provider,
        CrankshaftUIShell.propose_subchildren_for_selected_objective_tree_node,
        CrankshaftUIShell._format_selected_node_decomposition_status,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "apply_objective_tree_preview_to_tree",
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V4.13.6 selected-node UI should not call runtime/tree mutation boundary: {forbidden}"
        )

    print("PASS: v4_13_6_selected_node_ui_preserves_runtime_topology_and_tree_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.6 SELECTED-NODE SUB-DECOMPOSITION UI TESTS")
    print("=" * 80)
    print()

    test_inspector_window_exposes_propose_subchildren_button()
    test_selected_node_ui_helper_methods_exist_and_use_v4_12_5_backend()
    test_selected_node_proposal_generation_targets_selected_node_without_mutation()
    test_selected_node_no_provider_fallback_is_visible_and_non_mutating()
    test_selected_node_status_formatting_appears_in_inspector_output()
    test_selected_node_generation_falls_back_to_root_when_no_selection()
    test_selected_node_generation_missing_tree_fails_safely()
    test_v4_13_6_selected_node_ui_preserves_runtime_topology_and_tree_mutation_boundary()

    print("=" * 80)
    print("ALL V4.13.6 SELECTED-NODE SUB-DECOMPOSITION UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()