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
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY,
    PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS,
    add_child_work_assignment,
    build_parent_orchestration_rollup,
    create_parent_orchestration_unit,
    format_child_result_summary,
    format_parent_orchestration_rollup,
    format_parent_orchestration_validation_result,
    validate_parent_orchestration_unit,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
    complete_child_assignment_from_approved_runtime_task,
    execute_child_assignment_with_microcycle,
    format_child_assignment_runtime_execution_result,
)

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
)

from runtime_task_output_persistence import save_accepted_runtime_task_output


# ============================================================
# PROJECT CRANKSHAFT V4.10.3
# CHILD ASSIGNMENT LIVE TRIAD EXECUTION SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove one parent child assignment can run through the current live triad.
# - Prove output capture moves the child assignment to review_pending.
# - Prove operator-approved RuntimeTask output can complete the child assignment.
# - Prove accepted output artifact path can be attached upward.
# - Prove parent rollup updates after child completion.
#
# Boundary:
# - Current live triad only.
# - No multi-triad execution.
# - No topology-only target execution.
# - No autonomous routing.
# - No automatic task approval.
# - No ObjectiveTree mutation.
# - No RuntimeTopology mutation.
# - No UI wiring.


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


def build_parent_with_one_live_child(cycle):
    parent = create_parent_orchestration_unit(
        label="Novel Concept Parent Unit",
        parent_objective_ref="objective_write_short_fantasy_novel_concept_package",
        notes="Parent coordinates child assignments; current live triad executes one child at a time.",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Create premise and genre definition",
        objective_ref=cycle.job.local_objective_field.field_id,
        runtime_target_ref=cycle.triad.triad_id,
        instructions=(
            "Create a compact premise and genre definition for the current concept package. "
            "Keep it short, reviewable, and parent-rollup friendly."
        ),
        scope_notes=(
            "V4.10.3 live triad execution test. Do not expand into multi-triad orchestration."
        ),
    )

    return parent, assignment


def assert_parent_valid(parent, *, label: str) -> None:
    validation = validate_parent_orchestration_unit(parent)

    assert validation.is_valid, (
        f"{label}: expected parent orchestration valid, warnings={validation.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_parent_orchestration_validation_result(validation))
    print()


def test_execute_child_assignment_through_live_triad_creates_checkpoint() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    task, result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Run one child assignment through live triad.",
        create_checkpoint=True,
    )

    assert assignment.runtime_task_ref == task.task_id
    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert len(task.attempts) == 1
    assert len(task.checkpoints) == 1
    assert task.latest_attempt_ref == result.runtime_attempt_ref
    assert task.latest_checkpoint_ref == result.runtime_checkpoint_ref

    assert result.assignment_status_before == CHILD_ASSIGNMENT_STATUS_PROPOSED
    assert result.assignment_status_after == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
    assert result.reports_created >= 3
    assert result.packets_created >= 3
    assert result.validations_created >= 1
    assert result.completion_decisions_created >= 1

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.review_pending_count == 1
    assert rollup.complete_count == 0
    assert rollup.recommended_next_operator_action == (
        PARENT_ROLLUP_ACTION_REVIEW_PENDING_OUTPUTS
    )

    assert_parent_valid(
        parent,
        label="execute_child_assignment_through_live_triad_creates_checkpoint",
    )

    print(format_child_assignment_runtime_execution_result(result))
    print(format_parent_orchestration_rollup(rollup))
    print()


def test_approved_runtime_task_completes_child_assignment_and_updates_rollup() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    task, execution_result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Run child assignment for approval test.",
        create_checkpoint=True,
    )

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Approved child assignment output for parent rollup.",
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    with tempfile.TemporaryDirectory() as temp_dir:
        save_result = save_accepted_runtime_task_output(
            task,
            output_dir=temp_dir,
        )

        assert Path(save_result.file_path).exists()

        summary = complete_child_assignment_from_approved_runtime_task(
            parent_unit=parent,
            assignment_id=assignment.assignment_id,
            runtime_task=task,
            artifact_path=save_result.file_path,
            summary_text=(
                "Premise and genre child assignment accepted and saved for parent rollup."
            ),
            metadata={
                "test": "approved_runtime_task_completes_child_assignment_and_updates_rollup",
            },
        )

        assert assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
        assert assignment.accepted_output_artifact_path == save_result.file_path
        assert assignment.result_summary_ref == summary.result_summary_id
        assert summary.runtime_task_ref == task.task_id
        assert summary.artifact_path == save_result.file_path
        assert "accepted" in summary.summary_text.lower()

        rollup = build_parent_orchestration_rollup(parent)

        assert rollup.complete_count == 1
        assert rollup.review_pending_count == 0
        assert rollup.recommended_next_operator_action == (
            PARENT_ROLLUP_ACTION_PARENT_REVIEW_READY
        )
        assert rollup.child_summaries[0].artifact_path == save_result.file_path

        assert_parent_valid(
            parent,
            label="approved_runtime_task_completes_child_assignment_and_updates_rollup",
        )

        print(format_child_result_summary(summary))
        print(format_parent_orchestration_rollup(rollup))
        print()


def test_child_assignment_execution_does_not_auto_approve() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    task, result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="This should stop at review pending.",
        create_checkpoint=True,
    )

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert not task.accepted_output
    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
    assert len(parent.child_result_summaries) == 0

    print("PASS: child_assignment_execution_does_not_auto_approve")
    print(format_child_assignment_runtime_execution_result(result))
    print()


def test_cannot_complete_child_from_unapproved_runtime_task() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    task, result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Leave unapproved.",
        create_checkpoint=True,
    )

    try:
        complete_child_assignment_from_approved_runtime_task(
            parent_unit=parent,
            assignment_id=assignment.assignment_id,
            runtime_task=task,
            artifact_path="runtime_task_outputs/should_not_exist.md",
        )
    except ValueError as exc:
        assert "approved/complete RuntimeTask" in str(exc)
        print("PASS: cannot_complete_child_from_unapproved_runtime_task")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected unapproved RuntimeTask child completion to fail.")


def test_execute_child_assignment_rejects_topology_only_target() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()

    topology.add_agent_node(
        node_ref="topology_only_planner",
        label="Topology Only Planner",
        role_name="Planner",
        notes="Exists structurally but is not the live Microcycle triad.",
    )

    parent = create_parent_orchestration_unit(
        label="Topology Only Parent",
        parent_objective_ref="objective_topology_only_parent",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Attempt topology-only child execution",
        objective_ref=cycle.job.local_objective_field.field_id,
        runtime_target_ref="topology_only_planner",
        instructions="This should not execute in V4.10.3.",
    )

    try:
        execute_child_assignment_with_microcycle(
            parent_unit=parent,
            assignment_id=assignment.assignment_id,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="This should fail.",
            create_checkpoint=True,
        )
    except ValueError as exc:
        assert "current live Microcycle triad" in str(exc)
        print("PASS: execute_child_assignment_rejects_topology_only_target")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected topology-only child execution target to fail.")


def test_child_assignment_execution_does_not_mutate_runtime_topology_or_objective_tree() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    topology_before = copy.deepcopy(topology.to_dict())
    tree_before = copy.deepcopy(tree.to_dict())

    task, result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Mutation boundary test.",
        create_checkpoint=True,
    )

    assert topology.to_dict() == topology_before
    assert tree.to_dict() == tree_before

    print("PASS: child_assignment_execution_does_not_mutate_runtime_topology_or_objective_tree")
    print(format_child_assignment_runtime_execution_result(result))
    print()


def test_can_execute_prebuilt_runtime_task_from_child_assignment() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    parent, assignment = build_parent_with_one_live_child(cycle)

    task, build_result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        runtime_topology=topology,
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_READY
    assert assignment.runtime_task_ref == task.task_id

    task_after, execution_result = execute_child_assignment_with_microcycle(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        cycle=cycle,
        runtime_topology=topology,
        runtime_task=task,
        operator_note="Execute prebuilt RuntimeTask.",
        create_checkpoint=True,
    )

    assert task_after is task
    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert execution_result.runtime_task_ref == task.task_id

    print("PASS: can_execute_prebuilt_runtime_task_from_child_assignment")
    print(format_child_assignment_runtime_execution_result(execution_result))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.3 CHILD ASSIGNMENT LIVE TRIAD EXECUTION SMOKE TESTS")
    print("=" * 80)
    print()

    test_execute_child_assignment_through_live_triad_creates_checkpoint()
    test_approved_runtime_task_completes_child_assignment_and_updates_rollup()
    test_child_assignment_execution_does_not_auto_approve()
    test_cannot_complete_child_from_unapproved_runtime_task()
    test_execute_child_assignment_rejects_topology_only_target()
    test_child_assignment_execution_does_not_mutate_runtime_topology_or_objective_tree()
    test_can_execute_prebuilt_runtime_task_from_child_assignment()

    print("=" * 80)
    print("ALL V4.10.3 CHILD ASSIGNMENT LIVE TRIAD EXECUTION SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()