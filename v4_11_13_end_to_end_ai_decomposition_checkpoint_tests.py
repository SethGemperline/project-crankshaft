from __future__ import annotations

import copy
import json
import tempfile
from pathlib import Path
from types import SimpleNamespace

import agent_runtime
from agent_backend import ScriptedCrankshaftBackend

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from ai_decomposition_adapter import (
    AIObjectiveDecompositionInputBundle,
    build_ai_decomposition_input_from_cycle,
    format_ai_decomposition_adapter_result,
    request_ai_decomposition_proposal,
)

from decomposition_parent_bridge import (
    approve_decomposition_proposal_into_parent_assignments,
    format_decomposition_parent_approval_result,
)

from parent_dependency import (
    build_parent_dependency_plan,
    promote_dependency_ready_child_assignments,
    select_next_dependency_ready_child_assignment,
)

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    build_parent_orchestration_rollup,
    format_parent_orchestration_rollup,
    validate_parent_orchestration_unit,
)

from parent_orchestration_bridge import (
    complete_child_assignment_from_approved_runtime_task,
    execute_child_assignment_with_microcycle,
    format_child_assignment_runtime_execution_result,
)

from parent_synthesis import (
    attach_parent_synthesis_artifact_to_parent,
    build_runtime_task_from_parent_synthesis,
    format_parent_synthesis_runtime_task_build_result,
    is_parent_synthesis_runtime_task,
)

from runtime_execution_bridge import (
    execute_runtime_task_with_microcycle,
    format_runtime_execution_bridge_result,
)

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
)

from runtime_task_output_persistence import (
    save_accepted_runtime_task_output,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.13
# END-TO-END AI DECOMPOSITION CHECKPOINT TESTS
# ============================================================
#
# Purpose:
# - Prove the redesigned V4.11 path works as an operator workflow:
#   objective -> AI proposal -> edit proposal -> form parent assignments
#   -> run children -> parent synthesis -> save/attach parent artifact.
#
# Boundary:
# - No real model call in smoke tests.
# - No autonomous proposal approval.
# - No autonomous child execution.
# - No automatic child approval.
# - No parent synthesis self-approval.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No multi-triad runtime.
# - No center map redraw.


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


FORBIDDEN_STALE_TERMS = [
    "project crankshaft one-page concept brief",
    "crankshaft concept brief draft",
    "crankshaft metaphor",
    "investor-facing overview of project crankshaft",
    "lost key",
    "memory key",
    "hidden histories",
    "rival houses",
    "archive-city",
    "grand archive",
    "house mourn",
    "mournshroud",
    "kaelen",
    "vareth",
    "veyra",
    "echo-memory",
]


def force_scripted_backend() -> None:
    agent_runtime.DEFAULT_BACKEND = ScriptedCrankshaftBackend()


def assert_no_forbidden_terms(text: str, *, label: str) -> None:
    lowered = text.lower()

    found = [
        term
        for term in FORBIDDEN_STALE_TERMS
        if term in lowered
    ]

    assert not found, (
        f"{label}: found stale/default leakage: {found}\n\n{text}"
    )


def fake_ai_decomposition_response_provider(prompt: str, schema: dict) -> str:
    assert "Design a tiny mobile museum exhibit for extinct snack foods" in prompt
    assert "children" in schema["properties"]

    return json.dumps(
        {
            "children": [
                {
                    "label": "Audience and Exhibit Goals",
                    "description": (
                        "Define the intended visitors, tone, exhibit purpose, "
                        "learning goal, humor level, and success criteria."
                    ),
                    "instructions": (
                        "Create an audience and exhibit-goals brief for the tiny "
                        "mobile museum exhibit."
                    ),
                    "artifact_target": "Audience and exhibit goals brief",
                    "scope_notes": (
                        "Do not design the full exhibit yet. Establish purpose, "
                        "visitor expectations, and success criteria."
                    ),
                    "dependencies": [],
                    "rationale": (
                        "The exhibit needs a clear audience and goal before station "
                        "concepts or visitor flow are designed."
                    ),
                    "suggested_order": 1,
                },
                {
                    "label": "Exhibit Station Concepts",
                    "description": (
                        "Propose compact exhibit stations for extinct snack foods, "
                        "including object labels, playful interpretation, and "
                        "hands-on or visual elements."
                    ),
                    "instructions": (
                        "Create several mobile exhibit station concepts using the "
                        "accepted audience/goals brief."
                    ),
                    "artifact_target": "Exhibit station concept list",
                    "scope_notes": (
                        "Stay concept-level. Do not source real artifacts or produce "
                        "a full museum installation plan."
                    ),
                    "dependencies": ["Audience and Exhibit Goals"],
                    "rationale": (
                        "Station concepts should depend on the agreed visitor goal "
                        "and tone."
                    ),
                    "suggested_order": 2,
                },
                {
                    "label": "Visitor Flow and Practical Setup Review",
                    "description": (
                        "Review the exhibit concepts for portable layout, timing, "
                        "visitor flow, setup constraints, safety, and missing decisions."
                    ),
                    "instructions": (
                        "Review the proposed mobile exhibit for practical setup, "
                        "visitor flow, risk, and next-step decisions."
                    ),
                    "artifact_target": "Visitor flow and setup review",
                    "scope_notes": (
                        "Recommend follow-up decisions without approving production "
                        "or inventing unavailable venue details."
                    ),
                    "dependencies": ["Exhibit Station Concepts"],
                    "rationale": (
                        "The parent needs a review child before synthesis."
                    ),
                    "suggested_order": 3,
                },
            ],
            "context_policy": (
                "Use the parent objective, accepted dependency summaries, selected "
                "sibling summaries, and explicit constraints. Do not use unrelated branches."
            ),
            "revision_policy": (
                "Review recommendations require operator approval and should not "
                "overwrite accepted parent canon automatically."
            ),
            "assumptions": [
                "The operator wants a concept package, not a full fabrication plan.",
                "The exhibit should be small enough to move between event spaces.",
            ],
            "open_questions": [
                "What venue size should the mobile exhibit assume?",
                "Should the tone be more educational, more comedic, or balanced?",
            ],
            "recommended_scope_limits": [
                "Keep the checkpoint at concept-package level.",
            ],
        }
    )


def build_cycle_tree_topology_for_ai_checkpoint():
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Design a tiny mobile museum exhibit for extinct snack foods",
        objective_description=(
            "Create a compact concept package for a tiny mobile museum exhibit "
            "about discontinued and extinct snack foods. Include visitor goals, "
            "exhibit station ideas, setup constraints, and a practical review."
        ),
        artifact_target="Tiny mobile extinct-snack museum concept package",
        constraints=(
            "Constraints / must-haves / scope limits:\n"
            "Keep it portable, low-cost, funny, family-friendly, and concept-level.\n\n"
            "Avoid / exclusions:\n"
            "Do not design a full permanent museum installation or expensive fabrication plan.\n\n"
            "Operator notes / audience / intended use:\n"
            "This is for testing AI-driven arbitrary objective decomposition."
        ),
    )

    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    return cycle, tree, topology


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


def apply_operator_edit_to_ai_proposal(proposal):
    shell = attach_editable_proposal_helpers(
        SimpleNamespace(
            latest_decomposition_proposal=proposal,
            latest_decomposition_proposal_validation=None,
        )
    )

    first_child = proposal.proposed_children[0]
    second_child = proposal.proposed_children[1]

    CrankshaftUIShell._apply_decomposition_proposal_editor_values(
        shell,
        {
            first_child.proposed_child_id: {
                "label": "Edited Audience and Exhibit Goals",
                "description": (
                    "Edited audience brief description for the mobile extinct-snack exhibit."
                ),
                "instructions": (
                    "Edited instructions: define visitor, tone, goal, success criteria, "
                    "and exhibit promise."
                ),
                "artifact_target": "Edited audience-goals artifact",
                "scope_notes": (
                    "Edited scope: do not design stations yet; define audience and purpose."
                ),
                "context_policy_notes": "Edited context: use only parent objective and operator constraints.",
                "dependencies": "",
            },
            second_child.proposed_child_id: {
                "label": "Edited Snack Station Concepts",
                "description": (
                    "Edited station concept description for discontinued snack exhibits."
                ),
                "instructions": (
                    "Edited instructions: propose compact, funny, family-friendly station concepts."
                ),
                "artifact_target": "Edited station concept artifact",
                "scope_notes": (
                    "Edited scope: concept stations only, not fabrication plans."
                ),
                "context_policy_notes": "Edited context: use accepted audience-goals summary.",
                "dependencies": "Edited Audience and Exhibit Goals",
            },
        },
    )

    return proposal


def run_approve_save_complete_next_ready_child(
    *,
    parent,
    cycle,
    topology,
    output_dir: str,
    summary_text: str,
):
    assignment = select_next_dependency_ready_child_assignment(
        parent_unit=parent
    )

    assert assignment is not None, "Expected a dependency-ready child assignment."

    task, execution_result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="V4.11.13 end-to-end AI decomposition child execution.",
        create_checkpoint=True,
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert not task.accepted_output

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="V4.11.13 approved child output.",
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    save_result = save_accepted_runtime_task_output(
        task,
        output_dir=output_dir,
    )

    assert save_result.saved
    assert Path(save_result.file_path).exists()

    summary = complete_child_assignment_from_approved_runtime_task(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        runtime_task=task,
        artifact_path=save_result.file_path,
        summary_text=summary_text,
        metadata={
            "source": "v4_11_13_end_to_end_ai_decomposition_checkpoint",
        },
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
    assert assignment.result_summary_ref == summary.result_summary_id
    assert assignment.accepted_output_artifact_path == save_result.file_path
    assert summary.runtime_task_ref == task.task_id
    assert summary.artifact_path == save_result.file_path

    promoted = promote_dependency_ready_child_assignments(
        parent_unit=parent
    )

    return assignment, task, execution_result, save_result, summary, promoted


def test_v4_11_13_ai_decomposition_edit_parent_execution_synthesis_path() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology_for_ai_checkpoint()

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    input_bundle = build_ai_decomposition_input_from_cycle(
        cycle,
        audience_notes="Family-friendly pop-up visitors.",
        avoid_notes="Avoid permanent museum construction and expensive fabrication.",
        operator_notes="Use this as the V4.11.13 arbitrary AI decomposition checkpoint.",
    )

    ai_result = request_ai_decomposition_proposal(
        input_bundle=input_bundle,
        response_provider=fake_ai_decomposition_response_provider,
        allow_deterministic_fallback=False,
        notes="V4.11.13 end-to-end fake AI proposal.",
    )

    assert ai_result.is_usable(), format_ai_decomposition_adapter_result(ai_result)
    assert ai_result.proposal is not None
    assert ai_result.used_fallback is False
    assert ai_result.proposal.created_by == "ai_decomposition_adapter_v4_11_9"
    assert ai_result.repair_report is not None

    proposal = ai_result.proposal

    original_labels = {
        child.label
        for child in proposal.proposed_children
    }

    assert "Audience and Exhibit Goals" in original_labels
    assert "Exhibit Station Concepts" in original_labels
    assert "Visitor Flow and Practical Setup Review" in original_labels

    assert not original_labels.intersection(OLD_TEMPLATE_LABELS), (
        f"AI proposal should not be forced into old deterministic templates: "
        f"{sorted(original_labels.intersection(OLD_TEMPLATE_LABELS))}"
    )

    proposal = apply_operator_edit_to_ai_proposal(proposal)

    edited_labels = {
        child.label
        for child in proposal.proposed_children
    }

    assert "Edited Audience and Exhibit Goals" in edited_labels
    assert "Edited Snack Station Concepts" in edited_labels

    approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref=cycle.triad.triad_id,
        operator_note="V4.11.13 operator formed parent assignments from edited AI proposal.",
    )

    parent = approval_result.parent_unit

    assert parent is not None
    assert approval_result.created_child_count == len(proposal.proposed_children)
    assert proposal.proposal_status == "approved_parent_assignments_created"

    parent_validation = validate_parent_orchestration_unit(parent)

    assert parent_validation.is_valid, parent_validation.warning_flags

    live_labels = {
        assignment.label
        for assignment in parent.child_assignments
    }

    assert "Edited Audience and Exhibit Goals" in live_labels
    assert "Edited Snack Station Concepts" in live_labels

    first_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Audience and Exhibit Goals"
    )

    second_assignment = next(
        assignment
        for assignment in parent.child_assignments
        if assignment.label == "Edited Snack Station Concepts"
    )

    assert first_assignment.instructions.startswith("Edited instructions")
    assert first_assignment.metadata["suggested_artifact_target"] == (
        "Edited audience-goals artifact"
    )
    assert second_assignment.metadata["suggested_artifact_target"] == (
        "Edited station concept artifact"
    )

    parent_dependency_plan = build_parent_dependency_plan(parent)

    assert parent_dependency_plan.dependency_cycles == []
    assert parent_dependency_plan.ready_assignment_refs

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    with tempfile.TemporaryDirectory() as temp_dir:
        first_child = run_approve_save_complete_next_ready_child(
            parent=parent,
            cycle=cycle,
            topology=topology,
            output_dir=temp_dir,
            summary_text=(
                "Accepted edited audience-goals summary: define family-friendly "
                "visitor, tone, exhibit purpose, and success criteria."
            ),
        )

        assert first_child[0].label == "Edited Audience and Exhibit Goals"

        plan_after_first = build_parent_dependency_plan(parent)

        assert plan_after_first.dependency_cycles == []
        assert plan_after_first.ready_assignment_refs, (
            "Expected edited dependent child to become ready after first child completion."
        )

        second_child = run_approve_save_complete_next_ready_child(
            parent=parent,
            cycle=cycle,
            topology=topology,
            output_dir=temp_dir,
            summary_text=(
                "Accepted edited station summary: propose compact snack exhibit "
                "stations using the accepted audience-goals brief."
            ),
        )

        assert second_child[0].label == "Edited Snack Station Concepts"

        rollup = build_parent_orchestration_rollup(parent)

        assert rollup.complete_count >= 2
        assert len(parent.child_result_summaries) >= 2

        synthesis_task, synthesis_build_result = build_runtime_task_from_parent_synthesis(
            parent_unit=parent,
            runtime_target_ref=cycle.triad.triad_id,
            runtime_topology=topology,
            synthesis_goal=(
                "Create a parent-level concept package for a tiny mobile museum "
                "exhibit about extinct snack foods from accepted child summaries."
            ),
        )

        assert is_parent_synthesis_runtime_task(synthesis_task)
        assert synthesis_task.state != RUNTIME_TASK_STATE_COMPLETE
        assert synthesis_build_result.source_child_count >= 2

        synthesis_execution_result = execute_runtime_task_with_microcycle(
            task=synthesis_task,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="V4.11.13 run parent synthesis from edited AI decomposition.",
        )

        assert synthesis_task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
        assert not synthesis_task.accepted_output

        apply_operator_review_decision(
            synthesis_task,
            decision_type=OPERATOR_REVIEW_APPROVE,
            operator_note="V4.11.13 approved parent synthesis output.",
        )

        assert synthesis_task.state == RUNTIME_TASK_STATE_COMPLETE
        assert synthesis_task.accepted_output

        synthesis_save_result = save_accepted_runtime_task_output(
            synthesis_task,
            output_dir=temp_dir,
        )

        assert synthesis_save_result.saved
        assert Path(synthesis_save_result.file_path).exists()

        attach_parent_synthesis_artifact_to_parent(
            parent_unit=parent,
            runtime_task=synthesis_task,
            artifact_path=synthesis_save_result.file_path,
            artifact_id=synthesis_save_result.artifact_id,
            metadata={
                "source": "v4_11_13_end_to_end_ai_decomposition_checkpoint",
            },
        )

        assert (
            parent.metadata["latest_parent_synthesis_approved_task_ref"]
            == synthesis_task.task_id
        )
        assert (
            parent.metadata["latest_parent_synthesis_artifact_path"]
            == synthesis_save_result.file_path
        )
        assert parent.metadata["latest_parent_synthesis_output_attached"] is True

        synthesis_text = "\n".join(
            [
                synthesis_task.label,
                synthesis_task.instructions,
                synthesis_task.accepted_output,
                str(synthesis_task.metadata),
                str(parent.metadata),
            ]
        )

        assert "snack" in synthesis_text.lower()
        assert "museum" in synthesis_text.lower()
        assert "Edited Audience and Exhibit Goals" in synthesis_text
        assert "Edited Snack Station Concepts" in synthesis_text

        assert_no_forbidden_terms(
            synthesis_text,
            label="v4_11_13_ai_synthesis_text",
        )

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    parent_validation = validate_parent_orchestration_unit(parent)

    assert parent_validation.is_valid, parent_validation.warning_flags

    print("PASS: v4_11_13_ai_decomposition_edit_parent_execution_synthesis_path")
    print(format_ai_decomposition_adapter_result(ai_result))
    print(format_decomposition_parent_approval_result(approval_result))
    print(format_child_assignment_runtime_execution_result(first_child[2]))
    print(format_child_assignment_runtime_execution_result(second_child[2]))
    print(format_parent_orchestration_rollup(rollup))
    print(format_parent_synthesis_runtime_task_build_result(synthesis_build_result))
    print(format_runtime_execution_bridge_result(synthesis_execution_result))
    print()


def test_v4_11_13_ai_decomposition_path_does_not_auto_execute_or_auto_approve() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology_for_ai_checkpoint()

    input_bundle = build_ai_decomposition_input_from_cycle(cycle)

    ai_result = request_ai_decomposition_proposal(
        input_bundle=input_bundle,
        response_provider=fake_ai_decomposition_response_provider,
        allow_deterministic_fallback=False,
        notes="V4.11.13 no auto-execution check.",
    )

    assert ai_result.is_usable()

    proposal = apply_operator_edit_to_ai_proposal(ai_result.proposal)

    approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref=cycle.triad.triad_id,
        operator_note="V4.11.13 formed parent assignments only.",
    )

    parent = approval_result.parent_unit

    assert parent is not None
    assert parent.child_assignments
    assert len(parent.child_result_summaries) == 0

    for assignment in parent.child_assignments:
        assert assignment.runtime_task_ref is None
        assert not assignment.accepted_output_artifact_path
        assert assignment.result_summary_ref is None

    assert "latest_parent_synthesis_artifact_path" not in parent.metadata
    assert "latest_parent_synthesis_output_attached" not in parent.metadata

    print("PASS: ai_decomposition_path_does_not_auto_execute_or_auto_approve")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.13 END-TO-END AI DECOMPOSITION CHECKPOINT TESTS")
    print("=" * 80)
    print()

    test_v4_11_13_ai_decomposition_edit_parent_execution_synthesis_path()
    test_v4_11_13_ai_decomposition_path_does_not_auto_execute_or_auto_approve()

    print("=" * 80)
    print("ALL V4.11.13 END-TO-END AI DECOMPOSITION CHECKPOINT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()