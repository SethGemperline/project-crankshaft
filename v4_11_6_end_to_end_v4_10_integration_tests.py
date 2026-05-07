from __future__ import annotations

import copy
import tempfile
from pathlib import Path

import agent_runtime
from agent_backend import ScriptedCrankshaftBackend

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from objective_decomposer import (
    build_objective_decomposition_proposal_from_cycle,
    format_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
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


# ============================================================
# PROJECT CRANKSHAFT V4.11.6
# END-TO-END V4.10 INTEGRATION TESTS
# ============================================================
#
# Purpose:
# - Prove V4.11 proposal-generated parent assignments can flow through
#   the existing V4.10 parent orchestration execution path.
# - Prove child execution, approval, saving, completion, dependency promotion,
#   parent synthesis, parent synthesis approval, and parent artifact attachment
#   work together.
#
# Boundary:
# - Current live triad only.
# - No multi-triad runtime.
# - No autonomous execution.
# - No automatic proposal approval.
# - No automatic child approval.
# - No parent synthesis self-approval.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No center map redraw.


FORBIDDEN_DEFAULT_LEAK_TERMS = [
    "project crankshaft one-page concept brief",
    "crankshaft concept brief draft",
    "crankshaft metaphor",
    "investor-facing overview of project crankshaft",
]

FORBIDDEN_OLD_STORY_TERMS = [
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

    found_default = [
        term
        for term in FORBIDDEN_DEFAULT_LEAK_TERMS
        if term in lowered
    ]

    found_story = [
        term
        for term in FORBIDDEN_OLD_STORY_TERMS
        if term in lowered
    ]

    assert not found_default, (
        f"{label}: found old default Project Crankshaft leakage: {found_default}\n\n{text}"
    )

    assert not found_story, (
        f"{label}: found old story/canon leakage: {found_story}\n\n{text}"
    )


def build_waterslide_cycle_tree_topology():
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Build a Backyard Waterslide Concept",
        objective_description=(
            "Create a practical backyard waterslide concept for a family summer project. "
            "Include requirements, site constraints, safety constraints, materials, "
            "concept design, and review criteria."
        ),
        artifact_target="Backyard waterslide concept plan",
        constraints=(
            "Constraints / must-haves / scope limits:\n"
            "Keep it realistic, temporary, low-cost, and safe.\n\n"
            "Avoid / exclusions:\n"
            "Do not design a commercial waterpark or unsafe ramp.\n\n"
            "Operator notes / audience / intended use:\n"
            "This is for a family summer project comparison."
        ),
    )

    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    return cycle, tree, topology


def build_and_approve_waterslide_parent(cycle):
    proposal = build_objective_decomposition_proposal_from_cycle(
        cycle,
        notes="V4.11.6 end-to-end integration proposal.",
    )

    proposal_validation = validate_decomposition_proposal_model(proposal)

    assert proposal_validation.is_valid, proposal_validation.warning_flags

    proposal_text = format_objective_decomposition_proposal(proposal)

    assert "Requirements and Success Criteria" in proposal_text
    assert "Safety Constraints and Risk Controls" in proposal_text
    assert "Protagonist Profile" not in proposal_text
    assert "Antagonist / Central Opposition" not in proposal_text

    assert_no_forbidden_terms(
        proposal_text,
        label="build_and_approve_waterslide_parent.proposal_text",
    )

    approval_result = approve_decomposition_proposal_into_parent_assignments(
        proposal=proposal,
        runtime_target_ref=cycle.triad.triad_id,
        operator_note="V4.11.6 operator approved proposal into parent assignments.",
    )

    parent = approval_result.parent_unit

    assert parent is not None
    assert approval_result.created_child_count == len(proposal.proposed_children)
    assert approval_result.ready_child_count >= 1
    assert proposal.proposal_status == "approved_parent_assignments_created"

    parent_validation = validate_parent_orchestration_unit(parent)

    assert parent_validation.is_valid, parent_validation.warning_flags

    return proposal, parent, approval_result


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
        operator_note="V4.11.6 end-to-end child execution.",
        create_checkpoint=True,
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert not task.accepted_output

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="V4.11.6 approved child output.",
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
            "source": "v4_11_6_end_to_end_integration_test",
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


def test_v4_11_6_waterslide_proposal_to_parent_execution_to_synthesis() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_waterslide_cycle_tree_topology()

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())

    proposal, parent, approval_result = build_and_approve_waterslide_parent(cycle)

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    with tempfile.TemporaryDirectory() as temp_dir:
        first_child = run_approve_save_complete_next_ready_child(
            parent=parent,
            cycle=cycle,
            topology=topology,
            output_dir=temp_dir,
            summary_text=(
                "Accepted requirements summary: define family-scale backyard "
                "waterslide goals, constraints, and success criteria."
            ),
        )

        first_assignment = first_child[0]

        assert first_assignment.label == "Requirements and Success Criteria"

        plan_after_first = build_parent_dependency_plan(parent)

        assert plan_after_first.dependency_cycles == []
        assert plan_after_first.ready_assignment_refs, (
            "Expected dependent children to become ready after first child completion."
        )

        second_child = run_approve_save_complete_next_ready_child(
            parent=parent,
            cycle=cycle,
            topology=topology,
            output_dir=temp_dir,
            summary_text=(
                "Accepted site summary: identify space assumptions, slope, drainage, "
                "water access, setup/removal constraints, and operator unknowns."
            ),
        )

        second_assignment = second_child[0]

        assert second_assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
        assert second_assignment.label != first_assignment.label

        rollup = build_parent_orchestration_rollup(parent)

        assert rollup.complete_count >= 2
        assert len(parent.child_result_summaries) >= 2

        synthesis_task, synthesis_build_result = build_runtime_task_from_parent_synthesis(
            parent_unit=parent,
            runtime_target_ref=cycle.triad.triad_id,
            runtime_topology=topology,
            synthesis_goal=(
                "Create a parent-level backyard waterslide concept artifact from "
                "accepted child summaries."
            ),
        )

        assert is_parent_synthesis_runtime_task(synthesis_task)
        assert synthesis_task.state != RUNTIME_TASK_STATE_COMPLETE
        assert synthesis_build_result.source_child_count >= 2

        synthesis_execution_result = execute_runtime_task_with_microcycle(
            task=synthesis_task,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="V4.11.6 run parent synthesis.",
        )

        assert synthesis_task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
        assert not synthesis_task.accepted_output

        apply_operator_review_decision(
            synthesis_task,
            decision_type=OPERATOR_REVIEW_APPROVE,
            operator_note="V4.11.6 approved parent synthesis output.",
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
                "source": "v4_11_6_end_to_end_integration_test",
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

        assert "waterslide" in synthesis_text.lower() or "water slide" in synthesis_text.lower()
        assert "Requirements and Success Criteria" in synthesis_text
        assert "Site and Space Constraints" in synthesis_text

        assert_no_forbidden_terms(
            synthesis_text,
            label="v4_11_6_waterslide_synthesis_text",
        )

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    parent_validation = validate_parent_orchestration_unit(parent)

    assert parent_validation.is_valid, parent_validation.warning_flags

    print("PASS: v4_11_6_waterslide_proposal_to_parent_execution_to_synthesis")
    print(format_decomposition_parent_approval_result(approval_result))
    print(format_child_assignment_runtime_execution_result(first_child[2]))
    print(format_child_assignment_runtime_execution_result(second_child[2]))
    print(format_parent_orchestration_rollup(rollup))
    print(format_parent_synthesis_runtime_task_build_result(synthesis_build_result))
    print(format_runtime_execution_bridge_result(synthesis_execution_result))
    print()


def test_v4_11_6_proposal_parent_flow_does_not_auto_execute_or_auto_approve() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_waterslide_cycle_tree_topology()

    proposal, parent, approval_result = build_and_approve_waterslide_parent(cycle)

    assert parent.child_assignments
    assert len(parent.child_result_summaries) == 0

    for assignment in parent.child_assignments:
        assert assignment.runtime_task_ref is None
        assert not assignment.accepted_output_artifact_path
        assert assignment.result_summary_ref is None

    assert "latest_parent_synthesis_artifact_path" not in parent.metadata
    assert "latest_parent_synthesis_output_attached" not in parent.metadata

    print("PASS: proposal_parent_flow_does_not_auto_execute_or_auto_approve")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.6 END-TO-END V4.10 INTEGRATION TESTS")
    print("=" * 80)
    print()

    test_v4_11_6_waterslide_proposal_to_parent_execution_to_synthesis()
    test_v4_11_6_proposal_parent_flow_does_not_auto_execute_or_auto_approve()

    print("=" * 80)
    print("ALL V4.11.6 END-TO-END V4.10 INTEGRATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()