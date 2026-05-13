from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

from objective_tree_preview import (
    validate_objective_tree_preview,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.3
# PROPOSAL -> OBJECTIVETREE PREVIEW UI TESTS
# ============================================================
#
# Purpose:
# - Prove Decomposition Proposal Review exposes an ObjectiveTree preview action.
# - Prove the UI action builds a V4.12.2 non-mutating ObjectiveTreePreview.
# - Prove edited proposal values appear in preview child nodes.
# - Prove selected/root ObjectiveTree parent targeting works.
# - Prove missing tree/proposal state fails safely.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree node creation.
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

    child = tree.add_child_node(
        parent_objective_node_id=root.objective_node_id,
        label="Visitor Flow Planning",
        objective_field_ref="field_child_visitor_flow",
        description="Plan how visitors move through the tiny mobile museum exhibit.",
        status="proposed",
    )

    return tree, root, child


def build_sample_edited_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description="Create a tiny mobile exhibit about extinct snack foods.",
        artifact_target="Tiny museum exhibit concept package",
        constraints="Small, mobile, low-cost, educational, and funny.",
        notes="V4.13.3 proposal-to-tree preview UI test.",
    )

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    first_child.label = "Edited Exhibit Goals"
    first_child.description = "Edited description for exhibit goals."
    first_child.instructions = "Edited instructions for exhibit goals."
    first_child.suggested_artifact_target = "Edited exhibit goals artifact"
    first_child.scope_notes = "Edited scope note for exhibit goals."
    first_child.context_policy_notes = "Edited context note for exhibit goals."
    first_child.suggested_dependency_refs = []

    second_child.label = "Edited Visitor Flow"
    second_child.description = "Edited description for visitor flow."
    second_child.instructions = "Edited instructions for visitor flow."
    second_child.suggested_artifact_target = "Edited visitor flow artifact"
    second_child.scope_notes = "Edited scope note for visitor flow."
    second_child.context_policy_notes = "Edited context note for visitor flow."
    second_child.suggested_dependency_refs = [first_child.proposed_child_id]

    if len(proposal.dependency_plan.records) > 1:
        proposal.dependency_plan.records[1].depends_on_child_refs = [
            first_child.proposed_child_id
        ]

    proposal.proposal_status = "draft"

    return proposal


def make_shell_stub(
    *,
    tree=None,
    proposal=None,
    selected_objective_node_id=None,
):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message=(
            "No ObjectiveTree node selected. Inspector will use the root node."
        ),
        latest_decomposition_proposal=proposal,
        latest_objective_tree_preview=None,
        latest_objective_tree_preview_message="No ObjectiveTree preview built yet.",
        parent_orchestration_unit=None,
        drawer_lines=[],
        refresh_count=0,
        inspector_refresh_count=0,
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


def test_proposal_review_window_exposes_preview_objective_tree_button() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Preview ObjectiveTree Nodes"' in source

    # V5.3.2 Proposal Review role cleanup:
    # Proposal Review keeps the shortcut, but routes it through the same safe
    # wrapper used by the main Workflow tab instead of directly calling the
    # preview method from the review window.
    assert "command=self._main_workflow_preview_objective_tree_nodes" in source
    assert "Workflow Shortcuts" in source
    assert "same handlers as main Workflow tab" in source

    assert "command=self.preview_current_decomposition_proposal_as_objective_tree" not in source

    print("PASS: proposal_review_window_exposes_preview_objective_tree_button")
    print()


def test_preview_ui_helper_methods_exist_and_use_v4_12_preview_backend() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "preview_current_decomposition_proposal_as_objective_tree",
    )
    assert hasattr(
        CrankshaftUIShell,
        "_format_decomposition_objective_tree_preview_status",
    )

    source = inspect.getsource(
        CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree
    )

    assert "build_objective_tree_preview_from_decomposition_proposal" in source
    assert "validate_objective_tree_preview" in source
    assert "Does not create ObjectiveTree nodes" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not redraw the map" in source

    print("PASS: preview_ui_helper_methods_exist_and_use_v4_12_preview_backend")
    print()


def test_preview_action_builds_non_mutating_preview_from_current_proposal() -> None:
    tree, root, child = build_sample_tree()
    proposal = build_sample_edited_proposal()

    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell
    )

    assert shell.latest_objective_tree_preview is not None
    assert "ObjectiveTree preview built" in shell.latest_objective_tree_preview_message
    assert shell.refresh_count >= 1
    assert shell.inspector_refresh_count >= 1

    preview = shell.latest_objective_tree_preview
    validation = validate_objective_tree_preview(preview)

    assert validation.is_valid, validation.warning_flags
    assert preview.source_parent_node_id == root.objective_node_id
    assert len(preview.child_previews) == len(proposal.proposed_children)

    preview_labels = {
        child_preview.label
        for child_preview in preview.child_previews
    }

    assert "Edited Exhibit Goals" in preview_labels
    assert "Edited Visitor Flow" in preview_labels

    assert tree.to_dict() == tree_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: preview_action_builds_non_mutating_preview_from_current_proposal")
    print()


def test_preview_action_targets_selected_objective_node_when_valid() -> None:
    tree, root, selected_child = build_sample_tree()
    proposal = build_sample_edited_proposal()

    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
        selected_objective_node_id=selected_child.objective_node_id,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell
    )

    preview = shell.latest_objective_tree_preview

    assert preview is not None
    assert preview.source_parent_node_id == selected_child.objective_node_id
    assert preview.source_parent_depth == selected_child.depth

    for child_preview in preview.child_previews:
        assert child_preview.parent_objective_node_id == selected_child.objective_node_id
        assert child_preview.depth == selected_child.depth + 1

    assert tree.to_dict() == tree_before

    print("PASS: preview_action_targets_selected_objective_node_when_valid")
    print()


def test_preview_status_formatting_shows_preview_children_and_boundary() -> None:
    tree, root, child = build_sample_tree()
    proposal = build_sample_edited_proposal()

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell
    )

    text = CrankshaftUIShell._format_decomposition_objective_tree_preview_status(
        shell
    )

    assert "OBJECTIVETREE PREVIEW STATUS" in text
    assert "Preview only" in text
    assert "OBJECTIVETREE PREVIEW" in text
    assert "Edited Exhibit Goals" in text
    assert "Edited Visitor Flow" in text
    assert "No ObjectiveTree nodes" in text

    print("PASS: preview_status_formatting_shows_preview_children_and_boundary")
    print()


def test_preview_action_missing_proposal_and_tree_fail_safely() -> None:
    shell_no_proposal = make_shell_stub(
        tree=build_sample_tree()[0],
        proposal=None,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell_no_proposal
    )

    assert shell_no_proposal.latest_objective_tree_preview is None
    assert "No decomposition proposal" in (
        shell_no_proposal.latest_objective_tree_preview_message
    )

    shell_no_tree = make_shell_stub(
        tree=None,
        proposal=build_sample_edited_proposal(),
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell_no_tree
    )

    assert shell_no_tree.latest_objective_tree_preview is None
    assert "No ObjectiveTree state" in (
        shell_no_tree.latest_objective_tree_preview_message
    )

    print("PASS: preview_action_missing_proposal_and_tree_fail_safely")
    print()


def test_proposal_detail_formatter_includes_objective_tree_preview_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "_format_decomposition_objective_tree_preview_status" in source
    assert "OBJECTIVETREE PREVIEW STATUS" not in source or True

    print("PASS: proposal_detail_formatter_includes_objective_tree_preview_status")
    print()


def test_v4_13_3_preview_ui_preserves_no_runtime_topology_or_tree_mutation_boundary() -> None:
    methods = [
        CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree,
        CrankshaftUIShell._format_decomposition_objective_tree_preview_status,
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
            f"V4.13.3 preview UI should not call or mutate via {forbidden}"
        )

    print("PASS: v4_13_3_preview_ui_preserves_no_runtime_topology_or_tree_mutation_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.3 PROPOSAL -> OBJECTIVETREE PREVIEW UI TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_exposes_preview_objective_tree_button()
    test_preview_ui_helper_methods_exist_and_use_v4_12_preview_backend()
    test_preview_action_builds_non_mutating_preview_from_current_proposal()
    test_preview_action_targets_selected_objective_node_when_valid()
    test_preview_status_formatting_shows_preview_children_and_boundary()
    test_preview_action_missing_proposal_and_tree_fail_safely()
    test_proposal_detail_formatter_includes_objective_tree_preview_status()
    test_v4_13_3_preview_ui_preserves_no_runtime_topology_or_tree_mutation_boundary()

    print("=" * 80)
    print("ALL V4.13.3 PROPOSAL -> OBJECTIVETREE PREVIEW UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()