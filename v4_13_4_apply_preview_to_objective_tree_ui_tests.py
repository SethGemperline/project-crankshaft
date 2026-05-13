from __future__ import annotations

import copy
import inspect
from types import SimpleNamespace

from microcycle import build_demo_microcycle

from objective_tree import (
    OBJECTIVE_NODE_STATUS_ACTIVE,
    make_objective_tree,
    validate_objective_tree,
)

from objective_decomposer import (
    build_objective_decomposition_proposal,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    validate_objective_tree_node_metadata_contract,
)

from objective_tree_preview import (
    validate_objective_tree_preview,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.4
# APPLY PREVIEW TO OBJECTIVETREE UI TESTS
# ============================================================
#
# Purpose:
# - Prove Decomposition Proposal Review exposes Apply Preview to ObjectiveTree.
# - Prove the UI action applies the latest preview only with explicit approval.
# - Prove created nodes preserve edited proposal/preview values and metadata.
# - Prove duplicate apply is rejected safely without additional mutation.
#
# Boundary:
# - No real tkinter window creation in tests.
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

    return tree, root


def build_sample_edited_proposal():
    proposal = build_objective_decomposition_proposal(
        objective_label="Tiny Mobile Museum Exhibit",
        objective_description="Create a tiny mobile exhibit about extinct snack foods.",
        artifact_target="Tiny museum exhibit concept package",
        constraints="Small, mobile, low-cost, educational, and funny.",
        notes="V4.13.4 apply-preview UI test.",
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
        latest_objective_tree_application_result=None,
        latest_objective_tree_application_message=(
            "No ObjectiveTree preview application has been performed yet."
        ),
        parent_orchestration_unit=None,
        runtime_tasks=[],
        active_runtime_task=None,
        drawer_lines=[],
        refresh_count=0,
        inspector_refresh_count=0,
        hierarchy_refresh_count=0,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.refresh_count += 1

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    def _refresh_objective_hierarchy_window():
        shell.hierarchy_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window

    return shell


def build_shell_with_preview():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
        selected_objective_node_id=None,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(
        shell
    )

    assert shell.latest_objective_tree_preview is not None

    preview_validation = validate_objective_tree_preview(
        shell.latest_objective_tree_preview
    )

    assert preview_validation.is_valid, preview_validation.warning_flags

    return shell, tree, root, proposal


def test_proposal_review_window_exposes_apply_preview_button() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)

    assert 'text="Apply Preview to ObjectiveTree"' in source

    # V5.3.2 Proposal Review role cleanup:
    # Proposal Review keeps the shortcut, but routes it through the same safe
    # wrapper used by the main Workflow tab instead of directly calling the
    # apply method from the review window.
    assert "command=self._main_workflow_apply_preview_to_objective_tree" in source
    assert "Workflow Shortcuts" in source
    assert "same handlers as main Workflow tab" in source

    assert "command=self.apply_current_objective_tree_preview_to_objective_tree" not in source

    print("PASS: proposal_review_window_exposes_apply_preview_button")
    print()


def test_apply_preview_helper_methods_exist_and_use_v4_12_application_backend() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "apply_current_objective_tree_preview_to_objective_tree",
    )
    assert hasattr(
        CrankshaftUIShell,
        "_format_decomposition_objective_tree_application_status",
    )

    source = inspect.getsource(
        CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree
    )

    assert "apply_objective_tree_preview_to_tree" in source
    assert "format_objective_tree_preview_application_result" not in source
    assert "Creates ObjectiveTree nodes only" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not redraw the map" in source

    print("PASS: apply_preview_helper_methods_exist_and_use_v4_12_application_backend")
    print()


def test_apply_preview_creates_tree_nodes_only_after_explicit_approval() -> None:
    shell, tree, root, proposal = build_shell_with_preview()

    tree_before_apply = copy.deepcopy(tree.to_dict())

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_apply",
    )

    assert shell.latest_objective_tree_application_result is not None
    assert "Applied ObjectiveTree preview" in (
        shell.latest_objective_tree_application_message
    )

    result = shell.latest_objective_tree_application_result

    assert result.applied is True
    assert result.created_node_count == len(proposal.proposed_children)
    assert len(result.created_objective_node_refs) == len(proposal.proposed_children)
    assert result.operator_approval_ref == "operator_approval_v4_13_4_test_apply"

    assert tree.to_dict() != tree_before_apply

    children = tree.get_children(root.objective_node_id)

    child_labels = {
        child.label
        for child in children
    }

    assert "Edited Exhibit Goals" in child_labels
    assert "Edited Visitor Flow" in child_labels

    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: apply_preview_creates_tree_nodes_only_after_explicit_approval")
    print()


def test_created_nodes_preserve_metadata_and_edited_preview_values() -> None:
    shell, tree, root, proposal = build_shell_with_preview()

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_metadata",
    )

    result = shell.latest_objective_tree_application_result

    first_node_ref = result.created_objective_node_refs[0]
    first_node = tree.get_node(first_node_ref)
    metadata = first_node.metadata[OBJECTIVE_TREE_METADATA_KEY]

    assert first_node.label == "Edited Exhibit Goals"
    assert first_node.description == "Edited description for exhibit goals."
    assert metadata["child_label_snapshot"] == "Edited Exhibit Goals"
    assert metadata["child_description_snapshot"] == (
        "Edited description for exhibit goals."
    )
    assert metadata["child_artifact_target_snapshot"] == (
        "Edited exhibit goals artifact"
    )
    assert metadata["operator_approved"] is True
    assert metadata["operator_approval_ref"] == (
        "operator_approval_v4_13_4_test_metadata"
    )
    assert metadata["applied_to_objective_node_id"] == first_node.objective_node_id

    metadata_validation = validate_objective_tree_node_metadata_contract(first_node)

    assert metadata_validation.is_valid, metadata_validation.warning_flags

    print("PASS: created_nodes_preserve_metadata_and_edited_preview_values")
    print()

def test_refresh_tree_state_preserves_ui_applied_preview_tree() -> None:
    shell, tree, root, proposal = build_shell_with_preview()

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_refresh_preserve",
    )

    tree_after_apply = copy.deepcopy(tree.to_dict())
    applied_child_count = len(tree.get_children(root.objective_node_id))

    cycle = build_demo_microcycle()
    cycle.start_new_job(
        objective_label="Cycle Rebuild Would Be Different",
        objective_description="This cycle tree should not overwrite the UI-applied tree.",
        artifact_target="Cycle artifact",
        constraints="None.",
    )
    shell.cycle = cycle

    CrankshaftUIShell.refresh_objective_tree_state(shell)

    assert shell.objective_tree_state is tree
    assert tree.to_dict() == tree_after_apply
    assert len(tree.get_children(root.objective_node_id)) == applied_child_count
    assert "ObjectiveTree state preserved" in shell.objective_tree_selection_message

    print("PASS: refresh_tree_state_preserves_ui_applied_preview_tree")
    print()

def test_application_status_formatting_reports_created_nodes_and_boundary() -> None:
    shell, tree, root, proposal = build_shell_with_preview()

    text_before = CrankshaftUIShell._format_decomposition_objective_tree_application_status(
        shell
    )

    assert "OBJECTIVETREE APPLICATION STATUS" in text_before
    assert "No ObjectiveTree preview application result" in text_before

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_format",
    )

    text_after = CrankshaftUIShell._format_decomposition_objective_tree_application_status(
        shell
    )

    assert "OBJECTIVETREE APPLICATION STATUS" in text_after
    assert "Applied ObjectiveTree preview" in text_after
    assert "OBJECTIVETREE PREVIEW APPLICATION RESULT" in text_after
    assert "Created Node Count:" in text_after
    assert "No ParentOrchestrationUnit" in text_after
    assert "No RuntimeTopology" in text_after

    print("PASS: application_status_formatting_reports_created_nodes_and_boundary")
    print()


def test_apply_preview_missing_preview_or_approval_fails_safely_without_mutation() -> None:
    tree, root = build_sample_tree()
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        proposal=build_sample_edited_proposal(),
    )

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_should_not_apply",
    )

    assert shell.latest_objective_tree_application_result is None
    assert "No ObjectiveTree preview is available" in (
        shell.latest_objective_tree_application_message
    )
    assert tree.to_dict() == tree_before

    shell, tree, root, proposal = build_shell_with_preview()
    tree_before_no_approval = copy.deepcopy(tree.to_dict())

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="",
    )

    # In real UI, blank approval would open a dialog. In test stubs there is no root/dialog,
    # so this path may set a safe message or raise only if code incorrectly tries to force UI.
    # We keep the actual no-approval backend behavior covered in V4.12.3.
    assert tree.to_dict() == tree_before_no_approval

    print("PASS: apply_preview_missing_preview_or_approval_fails_safely_without_mutation")
    print()


def test_duplicate_apply_is_rejected_without_additional_mutation() -> None:
    shell, tree, root, proposal = build_shell_with_preview()

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_duplicate_a",
    )

    tree_after_first_apply = copy.deepcopy(tree.to_dict())

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_4_test_duplicate_b",
    )

    assert tree.to_dict() == tree_after_first_apply
    assert "Failed to apply ObjectiveTree preview" in (
        shell.latest_objective_tree_application_message
    )
    assert "already exist under this parent" in (
        shell.latest_objective_tree_application_message
    )

    print("PASS: duplicate_apply_is_rejected_without_additional_mutation")
    print()


def test_proposal_detail_formatter_includes_objective_tree_application_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_decomposition_proposal_window_content
    )

    assert "_format_decomposition_objective_tree_application_status" in source

    print("PASS: proposal_detail_formatter_includes_objective_tree_application_status")
    print()


def test_v4_13_4_apply_ui_preserves_runtime_parent_and_topology_boundaries() -> None:
    methods = [
        CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree,
        CrankshaftUIShell._format_decomposition_objective_tree_application_status,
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
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, (
            f"V4.13.4 apply UI should not call runtime/parent/topology boundary: {forbidden}"
        )

    print("PASS: v4_13_4_apply_ui_preserves_runtime_parent_and_topology_boundaries")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.4 APPLY PREVIEW TO OBJECTIVETREE UI TESTS")
    print("=" * 80)
    print()

    test_proposal_review_window_exposes_apply_preview_button()
    test_apply_preview_helper_methods_exist_and_use_v4_12_application_backend()
    test_apply_preview_creates_tree_nodes_only_after_explicit_approval()
    test_created_nodes_preserve_metadata_and_edited_preview_values()
    test_refresh_tree_state_preserves_ui_applied_preview_tree()
    test_application_status_formatting_reports_created_nodes_and_boundary()
    test_apply_preview_missing_preview_or_approval_fails_safely_without_mutation()
    test_duplicate_apply_is_rejected_without_additional_mutation()
    test_proposal_detail_formatter_includes_objective_tree_application_status()
    test_v4_13_4_apply_ui_preserves_runtime_parent_and_topology_boundaries()

    print("=" * 80)
    print("ALL V4.13.4 APPLY PREVIEW TO OBJECTIVETREE UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()