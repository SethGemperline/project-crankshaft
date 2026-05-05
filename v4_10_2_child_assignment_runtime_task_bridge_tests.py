from __future__ import annotations

import copy

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    add_child_work_assignment,
    build_parent_orchestration_rollup,
    create_parent_orchestration_unit,
    transition_child_assignment_status,
    validate_parent_orchestration_unit,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
    format_child_assignment_runtime_task_bridge_result,
    mark_child_assignment_active_for_runtime_task,
    mark_child_assignment_review_pending_from_runtime_task,
)

from runtime_task import (
    RUNTIME_TASK_STATE_IDLE,
    validate_runtime_task,
)

from runtime_topology import (
    RUNTIME_TRIAD_STATUS_ACTIVE,
    make_runtime_topology,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.2
# CHILD ASSIGNMENT -> RUNTIME TASK BRIDGE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove a parent child assignment can become a V4.9 RuntimeTask.
# - Prove the RuntimeTask keeps parent/child provenance metadata.
# - Prove creating the task does not execute it.
# - Prove the bridge can validate against RuntimeTopology.
# - Prove RuntimeTopology is not mutated.
# - Prove child assignment state can be prepared for later execution.
#
# Boundary:
# - No Microcycle execution.
# - No execute_runtime_task_with_microcycle call.
# - No task output capture.
# - No operator checkpoint approval.
# - No artifact saving.
# - No multi-triad runtime.
# - No autonomous routing.
# - No UI wiring.


def build_sample_topology():
    topology = make_runtime_topology(label="V4.10.2 Parent Bridge Test Topology")

    topology.add_agent_node(
        node_ref="node_a",
        label="Agent A",
        role_name="Planner / Interpreter",
    )
    topology.add_agent_node(
        node_ref="node_b",
        label="Agent B",
        role_name="Producer / Builder",
    )
    topology.add_agent_node(
        node_ref="node_c",
        label="Agent C",
        role_name="Reviewer / Verifier",
    )

    topology.register_triad_cell(
        triad_ref="triad_001",
        label="Worker Triad 1",
        agent_node_refs=["node_a", "node_b", "node_c"],
        assigned_objective_node_id="objective_local_001",
        status=RUNTIME_TRIAD_STATUS_ACTIVE,
        purpose="Current live worker triad target.",
    )

    return topology


def build_parent_with_children():
    parent = create_parent_orchestration_unit(
        label="Novel Concept Parent Unit",
        parent_objective_ref="objective_write_short_fantasy_novel_concept_package",
        notes="Parent coordinates child assignments; live triad executes child work later.",
    )

    premise = add_child_work_assignment(
        parent,
        label="Create premise and genre definition",
        objective_ref="objective_premise_genre",
        runtime_target_ref="triad_001",
        instructions="Define premise, genre, audience promise, and tonal lane.",
        scope_notes="Keep this to one compact premise/genre pass.",
    )

    protagonist = add_child_work_assignment(
        parent,
        label="Create protagonist profile",
        objective_ref="objective_protagonist_profile",
        runtime_target_ref="triad_001",
        instructions="Create protagonist motivation, weakness, goal, and arc seed.",
        scope_notes="Do not outline the entire book.",
    )

    return parent, premise, protagonist


def assert_parent_valid(parent, *, label: str) -> None:
    validation = validate_parent_orchestration_unit(parent)

    assert validation.is_valid, (
        f"{label}: expected parent valid, warnings={validation.warning_flags}"
    )

    print(f"PASS: {label}")


def test_build_runtime_task_from_child_assignment() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    assert task.task_id
    assert task.label == premise.label
    assert task.runtime_target_ref == premise.runtime_target_ref
    assert task.objective_ref == premise.objective_ref
    assert task.state == RUNTIME_TASK_STATE_IDLE
    assert task.created_by == "parent_orchestration_bridge"

    assert task.metadata["parent_unit_ref"] == parent.parent_unit_id
    assert task.metadata["child_assignment_ref"] == premise.assignment_id

    assert premise.runtime_task_ref == task.task_id
    assert premise.status == CHILD_ASSIGNMENT_STATUS_READY

    assert result.parent_unit_ref == parent.parent_unit_id
    assert result.assignment_ref == premise.assignment_id
    assert result.runtime_task_ref == task.task_id
    assert result.runtime_task_state == RUNTIME_TASK_STATE_IDLE
    assert result.assignment_status_after == CHILD_ASSIGNMENT_STATUS_READY

    task_validation = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert task_validation.is_valid

    assert_parent_valid(parent, label="build_runtime_task_from_child_assignment")

    print(format_child_assignment_runtime_task_bridge_result(result))
    print()


def test_bridge_does_not_execute_runtime_task() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    assert task.state == RUNTIME_TASK_STATE_IDLE
    assert task.attempts == []
    assert task.checkpoints == []
    assert task.review_decisions == []
    assert not task.accepted_output

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.ready_count == 1
    assert rollup.active_count == 0
    assert rollup.review_pending_count == 0
    assert rollup.complete_count == 0

    print("PASS: bridge_does_not_execute_runtime_task")
    print(format_child_assignment_runtime_task_bridge_result(result))
    print()


def test_bridge_preserves_other_child_assignments() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    protagonist_before = copy.deepcopy(protagonist.to_dict())

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    assert protagonist.to_dict() == protagonist_before

    print("PASS: bridge_preserves_other_child_assignments")
    print()


def test_bridge_does_not_mutate_runtime_topology() -> None:
    topology = build_sample_topology()
    topology_before = copy.deepcopy(topology.to_dict())

    parent, premise, protagonist = build_parent_with_children()

    build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    assert topology.to_dict() == topology_before

    print("PASS: bridge_does_not_mutate_runtime_topology")
    print()


def test_can_mark_ready_assignment_active_for_later_execution() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    assignment = mark_child_assignment_active_for_runtime_task(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_ACTIVE
    assert assignment.runtime_task_ref == task.task_id

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.active_count == 1
    assert rollup.ready_count == 0

    assert_parent_valid(parent, label="can_mark_ready_assignment_active_for_later_execution")


def test_can_mark_active_assignment_review_pending_for_later_checkpoint() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
        runtime_topology=topology,
    )

    mark_child_assignment_active_for_runtime_task(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
    )

    assignment = mark_child_assignment_review_pending_from_runtime_task(
        parent_unit=parent,
        assignment_id=premise.assignment_id,
    )

    assert assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING

    rollup = build_parent_orchestration_rollup(parent)

    assert rollup.review_pending_count == 1
    assert rollup.active_count == 0

    assert_parent_valid(
        parent,
        label="can_mark_active_assignment_review_pending_for_later_checkpoint",
    )


def test_bridge_rejects_complete_assignment() -> None:
    topology = build_sample_topology()
    parent, premise, protagonist = build_parent_with_children()

    transition_child_assignment_status(
        parent,
        premise.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready.",
    )
    transition_child_assignment_status(
        parent,
        premise.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active.",
    )
    transition_child_assignment_status(
        parent,
        premise.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending.",
    )
    transition_child_assignment_status(
        parent,
        premise.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete.",
    )

    assert premise.status == CHILD_ASSIGNMENT_STATUS_COMPLETE

    try:
        build_runtime_task_from_child_assignment(
            parent_unit=parent,
            assignment_id=premise.assignment_id,
            runtime_topology=topology,
        )
    except ValueError as exc:
        assert "proposed or ready" in str(exc)
        print("PASS: bridge_rejects_complete_assignment")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected complete child assignment bridge to be rejected.")


def test_bridge_rejects_missing_runtime_target_when_topology_validation_enabled() -> None:
    topology = build_sample_topology()
    parent = create_parent_orchestration_unit(
        label="Broken target parent",
        parent_objective_ref="objective_broken_target_parent",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Broken runtime target assignment",
        objective_ref="objective_broken_target",
        runtime_target_ref="missing_triad",
        instructions="This should fail runtime task validation.",
    )

    try:
        build_runtime_task_from_child_assignment(
            parent_unit=parent,
            assignment_id=assignment.assignment_id,
            runtime_topology=topology,
        )
    except ValueError as exc:
        assert "failed validation" in str(exc)
        print("PASS: bridge_rejects_missing_runtime_target_when_topology_validation_enabled")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected missing runtime target validation to fail.")


def test_bridge_can_build_task_without_topology_validation() -> None:
    parent = create_parent_orchestration_unit(
        label="Structural-only parent",
        parent_objective_ref="objective_structural_only",
    )

    assignment = add_child_work_assignment(
        parent,
        label="Structural-only target assignment",
        objective_ref="objective_structural_child",
        runtime_target_ref="topology_only_future_target",
        instructions=(
            "Build a RuntimeTask structurally without validating against RuntimeTopology."
        ),
    )

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=assignment.assignment_id,
        runtime_topology=None,
    )

    assert task.runtime_target_ref == "topology_only_future_target"
    assert assignment.runtime_task_ref == task.task_id
    assert assignment.status == CHILD_ASSIGNMENT_STATUS_READY
    assert result.task_validation_valid is True
    assert result.task_validation_warnings == []

    print("PASS: bridge_can_build_task_without_topology_validation")
    print(format_child_assignment_runtime_task_bridge_result(result))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.2 CHILD ASSIGNMENT -> RUNTIME TASK BRIDGE SMOKE TESTS")
    print("=" * 80)
    print()

    test_build_runtime_task_from_child_assignment()
    test_bridge_does_not_execute_runtime_task()
    test_bridge_preserves_other_child_assignments()
    test_bridge_does_not_mutate_runtime_topology()
    test_can_mark_ready_assignment_active_for_later_execution()
    test_can_mark_active_assignment_review_pending_for_later_checkpoint()
    test_bridge_rejects_complete_assignment()
    test_bridge_rejects_missing_runtime_target_when_topology_validation_enabled()
    test_bridge_can_build_task_without_topology_validation()

    print("=" * 80)
    print("ALL V4.10.2 CHILD ASSIGNMENT -> RUNTIME TASK BRIDGE SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()