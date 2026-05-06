from __future__ import annotations

import copy
import tempfile
from pathlib import Path

import agent_runtime
from agent_backend import ScriptedCrankshaftBackend

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    add_child_work_assignment,
    attach_output_artifact_path_to_child_assignment,
    attach_runtime_task_ref_to_child_assignment,
    create_parent_orchestration_unit,
    record_child_result_summary,
    transition_child_assignment_status,
)

from parent_synthesis import (
    attach_parent_synthesis_artifact_to_parent,
    build_runtime_task_from_parent_synthesis,
    is_parent_synthesis_runtime_task,
)

from runtime_execution_bridge import (
    execute_runtime_task_with_microcycle,
    format_runtime_execution_bridge_result,
)

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_IDLE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
    create_runtime_checkpoint,
    create_runtime_task,
    record_runtime_execution_attempt,
    start_runtime_task,
)

from runtime_task_output_persistence import save_accepted_runtime_task_output


# ============================================================
# PROJECT CRANKSHAFT V4.10.11
# PARENT SYNTHESIS OPERATOR FLOW TESTS
# ============================================================
#
# Purpose:
# - Prove parent synthesis can follow the explicit operator flow:
#   Build -> Run -> Approve -> Save/Attach parent artifact.
# - Prove parent synthesis uses existing RuntimeTask execution/review/persistence.
# - Prove parent synthesis does not auto-approve itself.
# - Prove saved parent synthesis artifact refs attach back to the parent unit.
# - Prove child-level and parent-level flows remain separate.
#
# Boundary:
# - Current live triad only.
# - No multi-triad runtime.
# - No autonomous execution.
# - No automatic parent approval.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No child result summary creation from parent synthesis.


def force_scripted_backend() -> None:
    agent_runtime.DEFAULT_BACKEND = ScriptedCrankshaftBackend()


def build_cycle_tree_topology():
    cycle = build_demo_microcycle()
    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    return cycle, tree, topology


def build_parent(cycle):
    return create_parent_orchestration_unit(
        label="Implementation Planning Parent Unit",
        parent_objective_ref=cycle.job.root_objective_field.field_id,
        notes=(
            "Coordinate accepted implementation planning child summaries into "
            "one parent-level planning artifact."
        ),
    )


def add_child(parent, label: str, objective_ref: str, runtime_target_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref=runtime_target_ref,
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.11 parent synthesis operator flow test child.",
    )


def complete_child_with_summary(parent, assignment, *, summary_text: str):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready for V4.10.11 parent synthesis test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for V4.10.11 parent synthesis test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for V4.10.11 parent synthesis test completion.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref=f"runtime_task_{assignment.assignment_id[-8:]}",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=f"runtime_task_outputs/{assignment.assignment_id}.md",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete for V4.10.11 parent synthesis test.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=assignment.accepted_output_artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def build_parent_with_completed_neutral_children(cycle):
    parent = build_parent(cycle)

    scope_child = add_child(
        parent,
        label="Define implementation scope",
        objective_ref="objective_define_implementation_scope",
        runtime_target_ref=cycle.triad.triad_id,
    )

    risk_child = add_child(
        parent,
        label="Review implementation risks",
        objective_ref="objective_review_implementation_risks",
        runtime_target_ref=cycle.triad.triad_id,
    )

    complete_child_with_summary(
        parent,
        scope_child,
        summary_text=(
            "Accepted scope summary: first pass should define the smallest useful "
            "implementation slice, constraints, and handoff expectations."
        ),
    )

    complete_child_with_summary(
        parent,
        risk_child,
        summary_text=(
            "Accepted risk summary: unresolved decisions should be listed before "
            "operator approval of the final parent artifact."
        ),
    )

    return parent, {
        "scope": scope_child,
        "risk": risk_child,
    }


def test_parent_synthesis_operator_flow_build_run_approve_save_attach() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, children = build_parent_with_completed_neutral_children(cycle)

    tree_before = copy.deepcopy(tree.to_dict())
    topology_before = copy.deepcopy(topology.to_dict())
    child_result_count_before = len(parent.child_result_summaries)

    task, build_result = build_runtime_task_from_parent_synthesis(
        parent_unit=parent,
        runtime_target_ref=cycle.triad.triad_id,
        runtime_topology=topology,
        synthesis_goal="Create a neutral parent implementation planning artifact.",
    )

    assert task.state == RUNTIME_TASK_STATE_IDLE
    assert task.created_by == "parent_synthesis"
    assert is_parent_synthesis_runtime_task(task)
    assert task.metadata["parent_unit_ref"] == parent.parent_unit_id
    assert task.metadata["parent_synthesis_source_child_count"] == 2
    assert parent.metadata["latest_parent_synthesis_task_ref"] == task.task_id

    bridge_result = execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Run parent synthesis task through existing scoped runtime bridge.",
    )

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert task.latest_checkpoint_ref == bridge_result.checkpoint_ref
    assert task.latest_attempt_ref == bridge_result.attempt_ref
    assert not task.accepted_output

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Approved parent synthesis output.",
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    with tempfile.TemporaryDirectory() as temp_dir:
        save_result = save_accepted_runtime_task_output(
            task,
            output_dir=temp_dir,
        )

        assert save_result.saved
        assert Path(save_result.file_path).exists()

        attach_parent_synthesis_artifact_to_parent(
            parent_unit=parent,
            runtime_task=task,
            artifact_path=save_result.file_path,
            artifact_id=save_result.artifact_id,
            metadata={
                "test": "parent_synthesis_operator_flow_build_run_approve_save_attach",
            },
        )

        assert parent.metadata["latest_parent_synthesis_approved_task_ref"] == task.task_id
        assert parent.metadata["latest_parent_synthesis_artifact_path"] == save_result.file_path
        assert parent.metadata["latest_parent_synthesis_artifact_id"] == save_result.artifact_id
        assert parent.metadata["latest_parent_synthesis_output_attached"] is True

    assert len(parent.child_result_summaries) == child_result_count_before
    assert all(
        assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
        for assignment in parent.child_assignments
    )

    assert tree.to_dict() == tree_before
    assert topology.to_dict() == topology_before

    print("PASS: parent_synthesis_operator_flow_build_run_approve_save_attach")
    print(format_runtime_execution_bridge_result(bridge_result))
    print()


def test_parent_synthesis_execution_does_not_auto_approve_or_attach() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, children = build_parent_with_completed_neutral_children(cycle)

    task, build_result = build_runtime_task_from_parent_synthesis(
        parent_unit=parent,
        runtime_target_ref=cycle.triad.triad_id,
        runtime_topology=topology,
    )

    execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Do not approve this task yet.",
    )

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert not task.accepted_output
    assert "latest_parent_synthesis_artifact_path" not in parent.metadata
    assert "latest_parent_synthesis_output_attached" not in parent.metadata

    print("PASS: parent_synthesis_execution_does_not_auto_approve_or_attach")
    print()


def test_cannot_attach_parent_synthesis_artifact_from_normal_runtime_task() -> None:
    parent = create_parent_orchestration_unit(
        label="Normal Task Parent",
        parent_objective_ref="objective_normal_task_parent",
    )

    task = create_runtime_task(
        label="Normal scoped task",
        runtime_target_ref="triad_001",
        objective_ref="objective_normal_task",
        instructions="This is not a parent synthesis task.",
    )

    start_runtime_task(task)
    record_runtime_execution_attempt(
        task,
        output_text="Normal task accepted output.",
    )
    create_runtime_checkpoint(task)
    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert not is_parent_synthesis_runtime_task(task)

    try:
        attach_parent_synthesis_artifact_to_parent(
            parent_unit=parent,
            runtime_task=task,
            artifact_path="runtime_task_outputs/normal_task.md",
        )
    except ValueError as exc:
        assert "non-parent-synthesis RuntimeTask" in str(exc)
        print("PASS: cannot_attach_parent_synthesis_artifact_from_normal_runtime_task")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected non-parent-synthesis artifact attachment to fail.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.11 PARENT SYNTHESIS OPERATOR FLOW TESTS")
    print("=" * 80)
    print()

    test_parent_synthesis_operator_flow_build_run_approve_save_attach()
    test_parent_synthesis_execution_does_not_auto_approve_or_attach()
    test_cannot_attach_parent_synthesis_artifact_from_normal_runtime_task()

    print("=" * 80)
    print("ALL V4.10.11 PARENT SYNTHESIS OPERATOR FLOW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()