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

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
)

from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.13.7
# INSPECTOR DETAIL / ARTIFACT / JUDGMENT READINESS UI TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveTree Inspector surfaces compact detail summary.
# - Prove linked artifact refs and assignment summaries are visible.
# - Prove future Judgment-ready references are visible.
#
# Boundary:
# - No real tkinter window creation in tests.
# - No ObjectiveTree mutation from inspection.
# - No ParentOrchestration mutation from inspection.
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
        notes="V4.13.7 inspector detail UI test.",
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
        latest_decomposition_proposal_validation=None,
        latest_decomposition_parent_approval_result=None,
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
        latest_selected_node_decomposition_result=None,
        latest_selected_node_decomposition_message=(
            "No selected-node sub-decomposition proposal has been generated yet."
        ),
        parent_orchestration_unit=None,
        drawer_lines=[],
        refresh_count=0,
        inspector_refresh_count=0,
        hierarchy_refresh_count=0,
        parent_refresh_count=0,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    def refresh_decomposition_proposal_window():
        shell.refresh_count += 1

    def _refresh_objective_tree_inspector_window():
        shell.inspector_refresh_count += 1

    def _refresh_objective_hierarchy_window():
        shell.hierarchy_refresh_count += 1

    def _refresh_parent_orchestration_window():
        shell.parent_refresh_count += 1

    shell._append_drawer_line = _append_drawer_line
    shell.refresh_decomposition_proposal_window = refresh_decomposition_proposal_window
    shell._refresh_objective_tree_inspector_window = (
        _refresh_objective_tree_inspector_window
    )
    shell._refresh_objective_hierarchy_window = _refresh_objective_hierarchy_window
    shell._refresh_parent_orchestration_window = _refresh_parent_orchestration_window

    return shell


def build_linked_shell_fixture_with_artifact():
    tree, root = build_sample_tree()
    proposal = build_sample_edited_proposal()

    shell = make_shell_stub(
        tree=tree,
        proposal=proposal,
    )

    CrankshaftUIShell.preview_current_decomposition_proposal_as_objective_tree(shell)

    CrankshaftUIShell.apply_current_objective_tree_preview_to_objective_tree(
        shell,
        operator_approval_ref="operator_approval_v4_13_7_tree_apply",
    )

    parent_approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.13.7 test parent assignments.",
    )

    shell.latest_decomposition_parent_approval_result = parent_approval_result
    shell.parent_orchestration_unit = parent_approval_result.parent_unit

    CrankshaftUIShell.link_current_objective_tree_to_parent_assignments(shell)

    result = shell.latest_objective_tree_linkage_result

    first_node_ref = next(iter(result.objective_node_to_assignment_refs_map))
    first_assignment_ref = result.objective_node_to_assignment_refs_map[first_node_ref][0]

    assignment = next(
        assignment
        for assignment in shell.parent_orchestration_unit.child_assignments
        if assignment.assignment_id == first_assignment_ref
    )

    assignment.result_summary_ref = "child_result_summary_v4_13_7"
    assignment.runtime_task_ref = "runtime_task_v4_13_7"
    assignment.accepted_output_artifact_path = (
        "runtime_task_outputs/v4_13_7_exhibit_goals.md"
    )

    node = tree.get_node(first_node_ref)
    metadata = node.metadata[OBJECTIVE_TREE_METADATA_KEY]
    metadata["linked_artifact_refs"] = [
        assignment.accepted_output_artifact_path
    ]
    metadata["judgment_metadata_notes"] = (
        "V4.13.7 test Judgment readiness note. Visibility only."
    )

    shell.selected_objective_node_id = first_node_ref

    return shell, tree, root, first_node_ref, assignment.assignment_id


def test_inspector_detail_helper_exists_and_is_read_only() -> None:
    assert hasattr(
        CrankshaftUIShell,
        "_format_objective_tree_inspector_detail_summary",
    )

    source = inspect.getsource(
        CrankshaftUIShell._format_objective_tree_inspector_detail_summary
    )

    assert "V4.13.7 compact inspector detail summary" in source
    assert "inspect_objective_tree_node" in source
    assert "Does not mutate ObjectiveTree" in source
    assert "Does not create RuntimeTasks" in source
    assert "Does not mutate RuntimeTopology" in source
    assert "Does not redraw the map" in source

    print("PASS: inspector_detail_helper_exists_and_is_read_only")
    print()


def test_inspector_detail_summary_reports_artifacts_assignments_and_judgment_refs() -> None:
    shell, tree, root, first_node_ref, first_assignment_ref = (
        build_linked_shell_fixture_with_artifact()
    )

    text = CrankshaftUIShell._format_objective_tree_inspector_detail_summary(
        shell,
        tree,
        first_node_ref,
    )

    assert "V4.13.7 INSPECTOR DETAIL SUMMARY" in text
    assert "LINK / ARTIFACT SUMMARY" in text
    assert "LINKED ASSIGNMENT SUMMARIES" in text
    assert "FUTURE JUDGMENT READINESS" in text

    assert first_node_ref in text
    assert first_assignment_ref in text
    assert "runtime_task_outputs/v4_13_7_exhibit_goals.md" in text
    assert "child_result_summary_v4_13_7" in text
    assert "runtime_task_v4_13_7" in text
    assert "Judgment Control: none" in text
    assert "V4.13.7 test Judgment readiness note" in text

    print("PASS: inspector_detail_summary_reports_artifacts_assignments_and_judgment_refs")
    print(text)
    print()


def test_full_inspector_output_includes_v4_13_7_detail_summary() -> None:
    shell, tree, root, first_node_ref, first_assignment_ref = (
        build_linked_shell_fixture_with_artifact()
    )

    text = CrankshaftUIShell._format_objective_tree_inspector_window(shell)

    assert "V4.13.7 INSPECTOR DETAIL SUMMARY" in text
    assert "LINKED ASSIGNMENT SUMMARIES" in text
    assert "FUTURE JUDGMENT READINESS" in text
    assert "runtime_task_outputs/v4_13_7_exhibit_goals.md" in text
    assert first_assignment_ref in text

    print("PASS: full_inspector_output_includes_v4_13_7_detail_summary")
    print()


def test_inspector_detail_summary_is_read_only_for_tree_and_parent() -> None:
    shell, tree, root, first_node_ref, first_assignment_ref = (
        build_linked_shell_fixture_with_artifact()
    )

    tree_before = copy.deepcopy(tree.to_dict())
    parent_before = copy.deepcopy(shell.parent_orchestration_unit.to_dict())

    text = CrankshaftUIShell._format_objective_tree_inspector_detail_summary(
        shell,
        tree,
        first_node_ref,
    )

    assert "V4.13.7 INSPECTOR DETAIL SUMMARY" in text
    assert tree.to_dict() == tree_before
    assert shell.parent_orchestration_unit.to_dict() == parent_before

    tree_validation = validate_objective_tree(tree)

    assert tree_validation.is_valid, tree_validation.warning_flags

    print("PASS: inspector_detail_summary_is_read_only_for_tree_and_parent")
    print()


def test_inspector_detail_summary_handles_missing_target_safely() -> None:
    tree, root = build_sample_tree()
    shell = make_shell_stub(tree=tree)

    text = CrankshaftUIShell._format_objective_tree_inspector_detail_summary(
        shell,
        tree,
        "missing_objective_node",
    )

    assert "V4.13.7 INSPECTOR DETAIL SUMMARY" in text
    assert "Unable to build inspector detail summary" in text
    assert "Boundary: read-only error reporting only." in text

    print("PASS: inspector_detail_summary_handles_missing_target_safely")
    print()


def test_v4_13_7_inspector_detail_preserves_runtime_topology_and_mutation_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._format_objective_tree_inspector_detail_summary
    )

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
        assert forbidden not in source, (
            f"V4.13.7 inspector detail should not call runtime/tree mutation boundary: {forbidden}"
        )

    print("PASS: v4_13_7_inspector_detail_preserves_runtime_topology_and_mutation_boundaries")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.13.7 INSPECTOR DETAIL / ARTIFACT / JUDGMENT READINESS UI TESTS")
    print("=" * 80)
    print()

    test_inspector_detail_helper_exists_and_is_read_only()
    test_inspector_detail_summary_reports_artifacts_assignments_and_judgment_refs()
    test_full_inspector_output_includes_v4_13_7_detail_summary()
    test_inspector_detail_summary_is_read_only_for_tree_and_parent()
    test_inspector_detail_summary_handles_missing_target_safely()
    test_v4_13_7_inspector_detail_preserves_runtime_topology_and_mutation_boundaries()

    print("=" * 80)
    print("ALL V4.13.7 INSPECTOR DETAIL / ARTIFACT / JUDGMENT READINESS UI TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()