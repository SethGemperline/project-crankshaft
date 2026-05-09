from __future__ import annotations

import copy
import json
from types import SimpleNamespace

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.14
# AI DECOMPOSITION UI WIRING TESTS
# ============================================================
#
# Purpose:
# - Prove UI proposal generation can call ai_decomposition_adapter.py.
# - Prove fake AI output populates the existing editable proposal state.
# - Prove malformed AI output uses visible deterministic fallback.
# - Prove edited AI proposal values still flow into parent assignments.
# - Prove proposal generation does not mutate parent state, ObjectiveTree,
#   RuntimeTopology, or RuntimeTasks.
#
# Boundary:
# - No real model call.
# - No RuntimeTask creation during proposal generation.
# - No ParentOrchestrationUnit creation during proposal generation.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No child execution.
# - No autonomous approval.


OLD_TEMPLATE_LABELS = {
    "Premise and Genre Definition",
    "Protagonist Profile",
    "Antagonist / Central Opposition",
    "Setting Seed",
    "Plot Spine / Act Structure",
    "Opening Scene or First Chapter Outline",
    "Continuity Review",
    "Requirements and Success Criteria",
    "Site and Space Constraints",
    "Safety Constraints and Risk Controls",
    "Materials and Setup Plan",
    "Concept Design",
    "Review and Next Steps",
    "Core Gameplay Loop",
    "World and Content Scope",
    "Systems and Mechanics",
    "Prototype Review Criteria",
}


def fake_snack_museum_ai_provider(prompt: str, schema: dict) -> str:
    assert "Design a tiny mobile museum exhibit for extinct snack foods" in prompt
    assert "children" in schema["properties"]

    return json.dumps(
        {
            "children": [
                {
                    "label": "Exhibit Goals and Visitor Promise",
                    "description": (
                        "Define the visitor, tone, educational purpose, humor level, "
                        "and success criteria for the mobile extinct-snack exhibit."
                    ),
                    "instructions": (
                        "Create the exhibit goals and visitor-promise brief."
                    ),
                    "artifact_target": "Exhibit goals and visitor promise brief",
                    "scope_notes": (
                        "Do not design stations yet. Define audience, purpose, and tone."
                    ),
                    "dependencies": [],
                    "rationale": "The exhibit needs a clear promise before station design.",
                    "suggested_order": 1,
                },
                {
                    "label": "Snack Display Module Concepts",
                    "description": (
                        "Propose compact display modules for extinct snack foods, "
                        "including interpretive labels, props, and playful visitor moments."
                    ),
                    "instructions": (
                        "Create snack display module concepts based on the accepted exhibit goals."
                    ),
                    "artifact_target": "Snack display module concept list",
                    "scope_notes": (
                        "Stay concept-level. Do not create fabrication plans."
                    ),
                    "dependencies": ["Exhibit Goals and Visitor Promise"],
                    "rationale": "Modules depend on the exhibit tone and audience promise.",
                    "suggested_order": 2,
                },
                {
                    "label": "Portable Setup and Safety Review",
                    "description": (
                        "Review footprint, visitor flow, budget assumptions, safety, "
                        "setup/tear-down, and missing decisions."
                    ),
                    "instructions": (
                        "Review the mobile exhibit concept for practical setup and risks."
                    ),
                    "artifact_target": "Portable setup and safety review",
                    "scope_notes": (
                        "Surface risks and open questions without approving production."
                    ),
                    "dependencies": ["Snack Display Module Concepts"],
                    "rationale": "The parent needs a review child before synthesis.",
                    "suggested_order": 3,
                },
            ],
            "context_policy": (
                "Use parent objective, accepted dependency summaries, selected sibling summaries, "
                "and explicit constraints."
            ),
            "revision_policy": (
                "Revision recommendations require operator approval."
            ),
            "assumptions": [
                "The operator wants a concept package, not fabrication instructions."
            ],
            "open_questions": [
                "What venue size should be assumed?"
            ],
            "recommended_scope_limits": [
                "Keep the result concept-level and low-budget."
            ],
        }
    )


def malformed_ai_provider(prompt: str, schema: dict) -> str:
    return "This is malformed AI output and is not JSON."


def build_snack_museum_cycle():
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_description=(
            "Create a compact exhibit concept package about discontinued snack foods. "
            "Include visitor goals, display modules, physical footprint, and setup review."
        ),
        artifact_target="Tiny extinct-snack museum exhibit concept package",
        constraints=(
            "Constraints / must-haves / scope limits:\n"
            "Small physical footprint, low budget, educational but funny.\n\n"
            "Avoid / exclusions:\n"
            "Do not make it a restaurant, product launch, or novel.\n\n"
            "Operator notes / audience / intended use:\n"
            "Families and school groups."
        ),
    )

    return cycle


def make_shell_stub(*, provider):
    return SimpleNamespace(
        cycle=build_snack_museum_cycle(),
        ai_decomposition_response_provider=provider,
        ai_decomposition_allow_deterministic_fallback=True,
        latest_ai_decomposition_adapter_result=None,
        latest_decomposition_proposal_source="none",
        latest_decomposition_proposal_source_message="none",
        latest_decomposition_proposal=None,
        latest_decomposition_proposal_validation=None,
        latest_decomposition_parent_approval_result=None,
        decomposition_child_editor_widgets={},
        parent_orchestration_unit=None,
        latest_parent_rollup=None,
        latest_parent_dependency_plan=None,
        selected_child_assignment_ref=None,
        runtime_tasks=[],
        active_runtime_task=None,
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
        open_decomposition_proposal_window=lambda: None,
        refresh_decomposition_proposal_window=lambda: None,
        open_parent_orchestration_window=lambda: None,
        refresh_views=lambda message: None,
    )


def attach_editable_proposal_helpers(shell):
    shell._split_dependency_editor_text = (
        lambda value: CrankshaftUIShell._split_dependency_editor_text(
            shell,
            value,
        )
    )

    shell._apply_decomposition_proposal_editor_values = (
        lambda values: CrankshaftUIShell._apply_decomposition_proposal_editor_values(
            shell,
            values,
        )
    )

    return shell


def child_labels(proposal) -> set[str]:
    return {
        child.label
        for child in proposal.proposed_children
    }


def test_ui_propose_child_assignments_uses_ai_adapter_with_fake_provider() -> None:
    shell = make_shell_stub(provider=fake_snack_museum_ai_provider)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    proposal = shell.latest_decomposition_proposal
    validation = shell.latest_decomposition_proposal_validation

    assert proposal is not None
    assert validation is not None
    assert validation.is_valid
    assert shell.latest_ai_decomposition_adapter_result is not None
    assert shell.latest_ai_decomposition_adapter_result.used_fallback is False
    assert shell.latest_decomposition_proposal_source == "ai_adapter"
    assert "AI decomposition proposal generated." in (
        shell.latest_decomposition_proposal_source_message
    )

    labels = child_labels(proposal)

    assert "Exhibit Goals and Visitor Promise" in labels
    assert "Snack Display Module Concepts" in labels
    assert "Portable Setup and Safety Review" in labels

    assert not labels.intersection(OLD_TEMPLATE_LABELS), (
        f"AI proposal should not be forced into old deterministic templates: "
        f"{sorted(labels.intersection(OLD_TEMPLATE_LABELS))}"
    )

    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: ui_propose_child_assignments_uses_ai_adapter_with_fake_provider")
    print()


def test_ai_generated_proposal_populates_editable_review_surface_state() -> None:
    shell = make_shell_stub(provider=fake_snack_museum_ai_provider)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    proposal = shell.latest_decomposition_proposal

    assert proposal is not None
    assert proposal.proposed_children
    assert proposal.created_by == "ai_decomposition_adapter_v4_11_9"

    window_source = inspect_open_decomposition_window_source()

    assert "Editable Proposed Children" in window_source
    assert 'text="Save Proposal Edits"' in window_source
    assert 'text="Form Parent Assignments"' in window_source

    print("PASS: ai_generated_proposal_populates_editable_review_surface_state")
    print()


def inspect_open_decomposition_window_source() -> str:
    import inspect

    return inspect.getsource(CrankshaftUIShell.open_decomposition_proposal_window)


def test_ai_failure_uses_visible_deterministic_fallback() -> None:
    shell = make_shell_stub(provider=malformed_ai_provider)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    proposal = shell.latest_decomposition_proposal
    validation = shell.latest_decomposition_proposal_validation

    assert proposal is not None
    assert validation is not None
    assert validation.is_valid
    assert shell.latest_ai_decomposition_adapter_result is not None
    assert shell.latest_ai_decomposition_adapter_result.used_fallback is True
    assert shell.latest_decomposition_proposal_source == "ai_adapter_deterministic_fallback"
    assert (
        "AI decomposition unavailable or invalid. Using deterministic fallback proposal."
        in shell.latest_decomposition_proposal_source_message
    )
    assert proposal.created_by == "deterministic_fallback_after_ai_decomposition_error"

    source_status = CrankshaftUIShell._format_decomposition_proposal_source_status(
        shell
    )

    assert "Used Fallback: True" in source_status or "AI Used Fallback: True" in source_status
    assert "deterministic fallback" in source_status.lower()

    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: ai_failure_uses_visible_deterministic_fallback")
    print()


def test_no_provider_uses_visible_deterministic_fallback() -> None:
    shell = make_shell_stub(provider=None)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    assert shell.latest_decomposition_proposal is not None
    assert shell.latest_decomposition_proposal_validation is not None
    assert shell.latest_decomposition_proposal_validation.is_valid
    assert shell.latest_ai_decomposition_adapter_result is None
    assert shell.latest_decomposition_proposal_source == "deterministic_fallback"
    assert (
        "No AI decomposition provider configured. Using deterministic fallback proposal."
        in shell.latest_decomposition_proposal_source_message
    )

    print("PASS: no_provider_uses_visible_deterministic_fallback")
    print()


def test_form_parent_assignments_uses_edited_ai_proposal_values() -> None:
    shell = attach_editable_proposal_helpers(
        make_shell_stub(provider=fake_snack_museum_ai_provider)
    )

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    proposal = shell.latest_decomposition_proposal
    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    CrankshaftUIShell._apply_decomposition_proposal_editor_values(
        shell,
        {
            first_child.proposed_child_id: {
                "label": "Edited Snack Museum Goals",
                "description": "Edited exhibit goals description.",
                "instructions": "Edited exhibit goals instructions.",
                "artifact_target": "Edited goals artifact",
                "scope_notes": "Edited goals scope notes.",
                "context_policy_notes": "Edited goals context notes.",
                "dependencies": "",
            },
            second_child.proposed_child_id: {
                "label": "Edited Snack Module Concepts",
                "description": "Edited module concepts description.",
                "instructions": "Edited module concepts instructions.",
                "artifact_target": "Edited module artifact",
                "scope_notes": "Edited module scope notes.",
                "context_policy_notes": "Edited module context notes.",
                "dependencies": "Edited Snack Museum Goals",
            },
        },
    )

    CrankshaftUIShell.approve_current_decomposition_proposal_into_parent_assignments(
        shell
    )

    parent = shell.parent_orchestration_unit

    assert parent is not None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    live_labels = {
        assignment.label
        for assignment in parent.child_assignments
    }

    assert "Edited Snack Museum Goals" in live_labels
    assert "Edited Snack Module Concepts" in live_labels

    edited_goal_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Snack Museum Goals"
    )

    edited_module_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Snack Module Concepts"
    )

    assert edited_goal_assignment.instructions == "Edited exhibit goals instructions."
    assert edited_goal_assignment.scope_notes == "Edited goals scope notes."
    assert edited_goal_assignment.metadata["suggested_artifact_target"] == (
        "Edited goals artifact"
    )

    assert edited_module_assignment.instructions == "Edited module concepts instructions."
    assert edited_module_assignment.scope_notes == "Edited module scope notes."
    assert edited_module_assignment.metadata["suggested_artifact_target"] == (
        "Edited module artifact"
    )

    print("PASS: form_parent_assignments_uses_edited_ai_proposal_values")
    print()


def test_proposal_generation_does_not_mutate_parent_tree_topology_or_runtime_tasks() -> None:
    shell = make_shell_stub(provider=fake_snack_museum_ai_provider)

    tree = build_objective_tree_from_cycle(shell.cycle)
    topology = build_runtime_topology_from_cycle(
        shell.cycle,
        objective_tree=tree,
    )

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)

    assert shell.latest_decomposition_proposal is not None
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    print("PASS: proposal_generation_does_not_mutate_parent_tree_topology_or_runtime_tasks")
    print()


def test_mark_preview_and_reject_still_do_not_create_parent_assignments() -> None:
    shell = make_shell_stub(provider=fake_snack_museum_ai_provider)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)
    CrankshaftUIShell.approve_current_decomposition_proposal_preview(shell)

    assert shell.latest_decomposition_proposal.proposal_status == "approved_preview_only"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    shell = make_shell_stub(provider=fake_snack_museum_ai_provider)

    CrankshaftUIShell.build_decomposition_proposal_for_current_job(shell)
    CrankshaftUIShell.reject_current_decomposition_proposal(shell)

    assert shell.latest_decomposition_proposal.proposal_status == "rejected"
    assert shell.parent_orchestration_unit is None
    assert shell.runtime_tasks == []
    assert shell.active_runtime_task is None

    print("PASS: mark_preview_and_reject_still_do_not_create_parent_assignments")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.14 AI DECOMPOSITION UI WIRING TESTS")
    print("=" * 80)
    print()

    test_ui_propose_child_assignments_uses_ai_adapter_with_fake_provider()
    test_ai_generated_proposal_populates_editable_review_surface_state()
    test_ai_failure_uses_visible_deterministic_fallback()
    test_no_provider_uses_visible_deterministic_fallback()
    test_form_parent_assignments_uses_edited_ai_proposal_values()
    test_proposal_generation_does_not_mutate_parent_tree_topology_or_runtime_tasks()
    test_mark_preview_and_reject_still_do_not_create_parent_assignments()

    print("=" * 80)
    print("ALL V4.11.14 AI DECOMPOSITION UI WIRING TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()