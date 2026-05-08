from __future__ import annotations

import copy
from types import SimpleNamespace

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from objective_decomposer import (
    build_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)

from parent_dependency import (
    build_parent_dependency_plan,
    get_child_assignment_dependency_refs,
)

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    validate_parent_orchestration_unit,
)

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.11
# EDITED PROPOSAL APPROVAL BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove edited proposal child fields become live ChildWorkAssignments.
# - Prove edited labels, descriptions, instructions, artifact targets,
#   scope notes, context notes, and dependencies survive approval.
# - Prove edited dependency labels resolve to assignment dependency refs.
# - Prove forming parent assignments still creates no RuntimeTasks and
#   does not mutate ObjectiveTree or RuntimeTopology.
#
# Boundary:
# - No RuntimeTask creation.
# - No child execution.
# - No parent synthesis.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No recursive objective-tree editor.


class FakeEntry:
    def __init__(self, value: str) -> None:
        self.value = value

    def get(self) -> str:
        return self.value


class FakeText:
    def __init__(self, value: str) -> None:
        self.value = value

    def get(self, start: str, end: str) -> str:
        return self.value


def build_sample_proposal():
    return build_objective_decomposition_proposal(
        objective_label="Create a tabletop taco fusion game concept",
        objective_description=(
            "Create a compact tabletop game concept about taco-fusion cooking, "
            "resource management, and silly chef rivalries."
        ),
        artifact_target="Taco fusion game concept package",
        constraints=(
            "Keep it lightweight, playable as a prototype, funny, and easy to explain. "
            "Do not expand into a full commercial board game production plan."
        ),
        notes="V4.11.11 edited proposal bridge test.",
    )


def attach_editable_proposal_helpers(shell):
    shell._split_dependency_editor_text = (
        lambda value: CrankshaftUIShell._split_dependency_editor_text(
            shell,
            value,
        )
    )

    shell._read_decomposition_editor_widget = (
        lambda widget: CrankshaftUIShell._read_decomposition_editor_widget(
            shell,
            widget,
        )
    )

    shell._sync_decomposition_proposal_edits_from_widgets = (
        lambda: CrankshaftUIShell._sync_decomposition_proposal_edits_from_widgets(
            shell,
        )
    )

    shell._apply_decomposition_proposal_editor_values = (
        lambda values: CrankshaftUIShell._apply_decomposition_proposal_editor_values(
            shell,
            values,
        )
    )

    return shell


def make_shell_stub_with_editor_widgets():
    proposal = build_sample_proposal()

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]
    third_child = proposal.proposed_children[2]

    shell = SimpleNamespace(
        latest_decomposition_proposal=proposal,
        latest_decomposition_proposal_validation=validate_decomposition_proposal_model(
            proposal
        ),
        latest_decomposition_parent_approval_result=None,
        decomposition_child_editor_widgets={
            first_child.proposed_child_id: {
                "label": FakeEntry("Edited Taco Requirements"),
                "artifact_target": FakeEntry("Edited taco requirements artifact"),
                "dependencies": FakeEntry(""),
                "description": FakeText("Edited first child description."),
                "instructions": FakeText("Edited first child instructions."),
                "scope_notes": FakeText("Edited first child scope notes."),
                "context_policy_notes": FakeText("Edited first child context notes."),
            },
            second_child.proposed_child_id: {
                "label": FakeEntry("Edited Taco Mechanics"),
                "artifact_target": FakeEntry("Edited taco mechanics artifact"),
                "dependencies": FakeEntry("Edited Taco Requirements"),
                "description": FakeText("Edited second child description."),
                "instructions": FakeText("Edited second child instructions."),
                "scope_notes": FakeText("Edited second child scope notes."),
                "context_policy_notes": FakeText("Edited second child context notes."),
            },
            third_child.proposed_child_id: {
                "label": FakeEntry("Edited Taco Review"),
                "artifact_target": FakeEntry("Edited taco review artifact"),
                "dependencies": FakeEntry("Edited Taco Mechanics"),
                "description": FakeText("Edited third child description."),
                "instructions": FakeText("Edited third child instructions."),
                "scope_notes": FakeText("Edited third child scope notes."),
                "context_policy_notes": FakeText("Edited third child context notes."),
            },
        },
        parent_orchestration_unit=None,
        latest_parent_rollup=None,
        latest_parent_dependency_plan=None,
        selected_child_assignment_ref=None,
        runtime_tasks=[],
        active_runtime_task=None,
        _append_drawer_line=lambda message: None,
        refresh_decomposition_proposal_window=lambda: None,
        open_parent_orchestration_window=lambda: None,
        refresh_views=lambda message: None,
    )

    return attach_editable_proposal_helpers(shell)


def assignment_by_label(parent, label: str):
    matches = [
        assignment
        for assignment in parent.child_assignments
        if assignment.label == label
    ]

    assert matches, f"Missing assignment label: {label}"

    return matches[0]


def test_bridge_uses_edited_child_fields_from_proposal() -> None:
    proposal = build_sample_proposal()

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    first_child.label = "Edited Taco Requirements"
    first_child.description = "Edited first child description."
    first_child.instructions = "Edited first child instructions."
    first_child.suggested_artifact_target = "Edited taco requirements artifact"
    first_child.scope_notes = "Edited first child scope notes."
    first_child.context_policy_notes = "Edited first child context notes."

    second_child.label = "Edited Taco Mechanics"
    second_child.description = "Edited second child description."
    second_child.instructions = "Edited second child instructions."
    second_child.suggested_artifact_target = "Edited taco mechanics artifact"
    second_child.scope_notes = "Edited second child scope notes."
    second_child.context_policy_notes = "Edited second child context notes."
    second_child.suggested_dependency_refs = [first_child.proposed_child_id]

    proposal.dependency_plan.records[1].depends_on_child_refs = [
        first_child.proposed_child_id
    ]

    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, validation.warning_flags

    result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.11.11 edited bridge direct proposal test.",
    )

    parent = result.parent_unit

    assert parent is not None

    first_assignment = assignment_by_label(parent, "Edited Taco Requirements")
    second_assignment = assignment_by_label(parent, "Edited Taco Mechanics")

    assert first_assignment.instructions == "Edited first child instructions."
    assert first_assignment.scope_notes == "Edited first child scope notes."
    assert first_assignment.metadata["suggested_artifact_target"] == (
        "Edited taco requirements artifact"
    )
    assert first_assignment.metadata["context_policy_notes"] == (
        "Edited first child context notes."
    )
    assert first_assignment.metadata["label_at_assignment_creation"] == (
        "Edited Taco Requirements"
    )
    assert first_assignment.metadata["description_at_assignment_creation"] == (
        "Edited first child description."
    )
    assert first_assignment.metadata["instructions_at_assignment_creation"] == (
        "Edited first child instructions."
    )
    assert first_assignment.metadata["scope_notes_at_assignment_creation"] == (
        "Edited first child scope notes."
    )

    assert second_assignment.instructions == "Edited second child instructions."
    assert second_assignment.scope_notes == "Edited second child scope notes."
    assert second_assignment.metadata["suggested_artifact_target"] == (
        "Edited taco mechanics artifact"
    )
    assert second_assignment.metadata["label_at_assignment_creation"] == (
        "Edited Taco Mechanics"
    )

    print("PASS: bridge_uses_edited_child_fields_from_proposal")
    print()


def test_ui_form_parent_assignments_syncs_editor_widgets_before_bridge() -> None:
    shell = make_shell_stub_with_editor_widgets()

    CrankshaftUIShell.approve_current_decomposition_proposal_into_parent_assignments(
        shell
    )

    parent = shell.parent_orchestration_unit

    assert parent is not None
    assert shell.latest_decomposition_parent_approval_result is not None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    first_assignment = assignment_by_label(parent, "Edited Taco Requirements")
    second_assignment = assignment_by_label(parent, "Edited Taco Mechanics")
    third_assignment = assignment_by_label(parent, "Edited Taco Review")

    assert first_assignment.instructions == "Edited first child instructions."
    assert first_assignment.scope_notes == "Edited first child scope notes."
    assert first_assignment.metadata["suggested_artifact_target"] == (
        "Edited taco requirements artifact"
    )

    assert second_assignment.instructions == "Edited second child instructions."
    assert second_assignment.scope_notes == "Edited second child scope notes."
    assert second_assignment.metadata["suggested_artifact_target"] == (
        "Edited taco mechanics artifact"
    )

    assert third_assignment.instructions == "Edited third child instructions."
    assert third_assignment.scope_notes == "Edited third child scope notes."
    assert third_assignment.metadata["suggested_artifact_target"] == (
        "Edited taco review artifact"
    )

    dependency_plan = build_parent_dependency_plan(parent)

    assert dependency_plan.dependency_cycles == []
    assert first_assignment.status == CHILD_ASSIGNMENT_STATUS_READY
    assert second_assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED
    assert third_assignment.status == CHILD_ASSIGNMENT_STATUS_PROPOSED

    second_dependencies = get_child_assignment_dependency_refs(second_assignment)
    third_dependencies = get_child_assignment_dependency_refs(third_assignment)

    assert second_dependencies == [first_assignment.assignment_id]
    assert third_dependencies == [second_assignment.assignment_id]

    print("PASS: ui_form_parent_assignments_syncs_editor_widgets_before_bridge")
    print()


def test_edited_proposal_approval_does_not_mutate_tree_or_topology() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create a tabletop taco fusion game concept",
        objective_description=(
            "Create a compact tabletop game concept with taco-fusion mechanics."
        ),
        artifact_target="Taco fusion game concept package",
        constraints="Keep it lightweight and prototype-sized.",
    )

    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    proposal = build_sample_proposal()
    proposal.proposed_children[0].label = "Edited No Mutation Child"
    proposal.proposed_children[0].instructions = "Edited no mutation instructions."

    result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref="triad_001",
        operator_note="V4.11.11 no mutation test.",
    )

    assert result.parent_unit is not None
    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    print("PASS: edited_proposal_approval_does_not_mutate_tree_or_topology")
    print()


def test_edited_proposal_parent_validation_remains_valid() -> None:
    shell = make_shell_stub_with_editor_widgets()

    CrankshaftUIShell.approve_current_decomposition_proposal_into_parent_assignments(
        shell
    )

    parent = shell.parent_orchestration_unit

    assert parent is not None

    validation = validate_parent_orchestration_unit(parent)

    assert validation.is_valid, validation.warning_flags

    assert len(parent.child_assignments) == len(
        shell.latest_decomposition_proposal.proposed_children
    )

    print("PASS: edited_proposal_parent_validation_remains_valid")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.11 EDITED PROPOSAL APPROVAL BRIDGE TESTS")
    print("=" * 80)
    print()

    test_bridge_uses_edited_child_fields_from_proposal()
    test_ui_form_parent_assignments_syncs_editor_widgets_before_bridge()
    test_edited_proposal_approval_does_not_mutate_tree_or_topology()
    test_edited_proposal_parent_validation_remains_valid()

    print("=" * 80)
    print("ALL V4.11.11 EDITED PROPOSAL APPROVAL BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()