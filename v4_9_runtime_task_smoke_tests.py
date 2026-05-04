from __future__ import annotations

from runtime_topology import (
    RUNTIME_TRIAD_STATUS_ACTIVE,
    make_runtime_topology,
)

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    OPERATOR_REVIEW_BLOCK,
    OPERATOR_REVIEW_FOLLOW_UP,
    OPERATOR_REVIEW_REVISE,
    RUNTIME_TASK_STATE_ACTIVE,
    RUNTIME_TASK_STATE_BLOCKED,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_IDLE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
    create_runtime_checkpoint,
    create_runtime_task,
    format_runtime_task,
    format_runtime_task_validation_result,
    record_runtime_execution_attempt,
    start_runtime_task,
    validate_runtime_task,
)


# ============================================================
# PROJECT CRANKSHAFT V4.9
# RUNTIME TASK SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove scoped runtime tasks can be created.
# - Prove task target validation can read RuntimeTopology.
# - Prove idle -> active -> review_pending -> complete.
# - Prove invalid transitions are rejected.
# - Prove execution attempts are captured without live orchestration.
# - Prove operator checkpoint review decisions are explicit.
#
# Boundary:
# - No Microcycle execution bridge yet.
# - No autonomous multi-triad runtime.
# - No routing.
# - No agent spawning.
# - No Completion replacement.
# - No Judgment control.


def build_sample_runtime_topology():
    topology = make_runtime_topology(label="V4.9 Runtime Task Test Topology")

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
        purpose="Controlled single-triad scoped task target.",
    )

    return topology


def make_sample_task():
    return create_runtime_task(
        label="Draft one prototype scene outline",
        runtime_target_ref="triad_001",
        objective_ref="objective_local_001",
        instructions=(
            "Create one compact scene outline with goal, conflict, beat order, "
            "and a clear handoff note for review."
        ),
        scope_notes=(
            "V4.9 task should stay small. Do not write a whole chapter or book."
        ),
    )


def assert_task_valid(task, topology, *, label: str) -> None:
    result = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert result.is_valid, (
        f"{label}: expected valid runtime task, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_runtime_task(task))
    print()
    print(format_runtime_task_validation_result(result))
    print()


def test_create_runtime_task_and_validate_target() -> None:
    topology = build_sample_runtime_topology()
    task = make_sample_task()

    assert task.task_id
    assert task.label == "Draft one prototype scene outline"
    assert task.runtime_target_ref == "triad_001"
    assert task.objective_ref == "objective_local_001"
    assert task.state == RUNTIME_TASK_STATE_IDLE

    assert_task_valid(
        task,
        topology,
        label="create_runtime_task_and_validate_target",
    )


def test_invalid_runtime_target_is_caught() -> None:
    topology = build_sample_runtime_topology()

    task = create_runtime_task(
        label="Broken target test",
        runtime_target_ref="missing_runtime_target",
        objective_ref="objective_local_001",
        instructions="This task intentionally points at a missing runtime target.",
    )

    result = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert not result.is_valid
    assert "runtime_target_missing" in result.warning_flags

    print("PASS: invalid_runtime_target_is_caught")
    print(format_runtime_task_validation_result(result))
    print()


def test_runtime_task_approve_lifecycle() -> None:
    topology = build_sample_runtime_topology()
    task = make_sample_task()

    start_runtime_task(
        task,
        operator_note="Operator starts the scoped task.",
    )

    assert task.state == RUNTIME_TASK_STATE_ACTIVE

    attempt = record_runtime_execution_attempt(
        task,
        output_text=(
            "Scene Outline: The protagonist enters the ruined watchtower, "
            "discovers a blocked stairwell, finds a scratched warning symbol, "
            "and chooses whether to continue or retreat."
        ),
        output_summary="One compact prototype scene outline.",
        source_runtime_ref="triad_001",
        cycle_id="cycle_v4_9_smoke",
        report_refs=["report_a", "report_b", "report_c"],
        packet_refs=["packet_a", "packet_b", "packet_c"],
    )

    assert attempt.task_ref == task.task_id
    assert attempt.attempt_index == 1
    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING

    checkpoint = create_runtime_checkpoint(task)

    assert checkpoint.task_ref == task.task_id
    assert checkpoint.attempt_ref == attempt.attempt_id
    assert task.latest_checkpoint_ref == checkpoint.checkpoint_id

    decision = apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Approved for prototype use.",
    )

    assert decision.decision_type == OPERATOR_REVIEW_APPROVE
    assert decision.state_before == RUNTIME_TASK_STATE_REVIEW_PENDING
    assert decision.state_after == RUNTIME_TASK_STATE_COMPLETE
    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    assert_task_valid(
        task,
        topology,
        label="runtime_task_approve_lifecycle",
    )


def test_invalid_transition_from_complete_is_rejected() -> None:
    task = make_sample_task()

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="Completed attempt output.",
    )

    create_runtime_checkpoint(task)

    apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
    )

    assert task.state == RUNTIME_TASK_STATE_COMPLETE

    try:
        start_runtime_task(task)
    except ValueError as exc:
        assert "Invalid runtime task transition" in str(exc)
        print("PASS: invalid_transition_from_complete_is_rejected")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected complete -> active transition to be rejected.")


def test_runtime_task_revise_returns_to_active() -> None:
    topology = build_sample_runtime_topology()
    task = make_sample_task()

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="Draft scene outline is too broad and needs a tighter conflict beat.",
    )

    create_runtime_checkpoint(task)

    decision = apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_REVISE,
        operator_note="Revise by narrowing to one conflict beat.",
    )

    assert decision.decision_type == OPERATOR_REVIEW_REVISE
    assert task.state == RUNTIME_TASK_STATE_ACTIVE
    assert len(task.review_decisions) == 1

    assert_task_valid(
        task,
        topology,
        label="runtime_task_revise_returns_to_active",
    )


def test_runtime_task_block_moves_to_blocked() -> None:
    topology = build_sample_runtime_topology()
    task = make_sample_task()

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="The task cannot proceed because the required setting details are missing.",
    )

    create_runtime_checkpoint(task)

    decision = apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_BLOCK,
        operator_note="Blocked until operator provides setting constraints.",
    )

    assert decision.decision_type == OPERATOR_REVIEW_BLOCK
    assert task.state == RUNTIME_TASK_STATE_BLOCKED
    assert "setting constraints" in task.blocked_reason

    assert_task_valid(
        task,
        topology,
        label="runtime_task_block_moves_to_blocked",
    )


def test_runtime_task_follow_up_records_manual_follow_up_request() -> None:
    topology = build_sample_runtime_topology()
    task = make_sample_task()

    start_runtime_task(task)

    record_runtime_execution_attempt(
        task,
        output_text="Scene outline created. A follow-up continuity review would be useful.",
    )

    create_runtime_checkpoint(task)

    decision = apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_FOLLOW_UP,
        operator_note="Accept this task and create a manual follow-up review task.",
        follow_up_label="Review scene outline for continuity",
        follow_up_instructions=(
            "Review the accepted scene outline against the current story constraints."
        ),
    )

    assert decision.decision_type == OPERATOR_REVIEW_FOLLOW_UP
    assert decision.follow_up_label == "Review scene outline for continuity"
    assert "story constraints" in decision.follow_up_instructions
    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output

    assert_task_valid(
        task,
        topology,
        label="runtime_task_follow_up_records_manual_follow_up_request",
    )


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.9 RUNTIME TASK SMOKE TESTS")
    print("=" * 80)
    print()

    test_create_runtime_task_and_validate_target()
    test_invalid_runtime_target_is_caught()
    test_runtime_task_approve_lifecycle()
    test_invalid_transition_from_complete_is_rejected()
    test_runtime_task_revise_returns_to_active()
    test_runtime_task_block_moves_to_blocked()
    test_runtime_task_follow_up_records_manual_follow_up_request()

    print("=" * 80)
    print("ALL V4.9 RUNTIME TASK SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()