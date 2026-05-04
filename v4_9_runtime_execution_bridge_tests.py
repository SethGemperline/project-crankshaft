from __future__ import annotations

import copy

import agent_runtime
from agent_backend import ScriptedCrankshaftBackend

from microcycle import build_demo_microcycle
from objective_tree import build_objective_tree_from_cycle
from runtime_topology import build_runtime_topology_from_cycle

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    apply_operator_review_decision,
    create_runtime_task,
    format_runtime_task,
    format_runtime_task_validation_result,
    validate_runtime_task,
)

from runtime_execution_bridge import (
    execute_runtime_task_with_microcycle,
    format_runtime_execution_bridge_result,
)


# ============================================================
# PROJECT CRANKSHAFT V4.9
# RUNTIME EXECUTION BRIDGE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove RuntimeTask can bridge into the current live Microcycle path.
# - Prove output is captured as a RuntimeExecutionAttempt.
# - Prove an operator checkpoint is created after live execution.
# - Prove Completion is observed/captured, not replaced.
# - Prove Judgment remains read-only/diagnostic.
# - Prove topology-only targets are not accidentally live execution workers.
# - Prove RuntimeTopology is not mutated by bridge execution.
#
# Boundary:
# - No autonomous multi-triad execution.
# - No topology-only agent execution.
# - No routing.
# - No agent spawning.
# - No Completion override.
# - No Judgment control.


def force_scripted_backend() -> None:
    """
    Keep bridge smoke tests fast and deterministic.

    The bridge still runs the real Microcycle path, but it uses the scripted
    backend instead of requiring a local Ollama model during smoke tests.
    """

    agent_runtime.DEFAULT_BACKEND = ScriptedCrankshaftBackend()


def build_cycle_tree_topology():
    cycle = build_demo_microcycle()
    tree = build_objective_tree_from_cycle(cycle)
    topology = build_runtime_topology_from_cycle(
        cycle,
        objective_tree=tree,
    )

    return cycle, tree, topology


def make_task_for_cycle(cycle):
    return create_runtime_task(
        label="V4.9 bridge scoped concept brief pass",
        runtime_target_ref=cycle.triad.triad_id,
        objective_ref=cycle.job.local_objective_field.field_id,
        instructions=(
            "Run one bounded triad pass focused on improving the current concept "
            "brief artifact. Keep the output scoped and checkpoint-ready."
        ),
        scope_notes=(
            "This is a V4.9 bridge test. Do not create new triads, reroute work, "
            "or skip operator review."
        ),
    )


def assert_task_valid(task, topology, *, label: str) -> None:
    result = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert result.is_valid, (
        f"{label}: expected valid task, warnings={result.warning_flags}"
    )

    print(f"PASS: {label}")
    print(format_runtime_task(task))
    print()
    print(format_runtime_task_validation_result(result))
    print()


def test_bridge_executes_current_live_triad_and_creates_checkpoint() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    task = make_task_for_cycle(cycle)

    report_count_before = len(cycle.reports)
    packet_count_before = len(cycle.packets)
    validation_count_before = len(cycle.validations)
    completion_count_before = len(cycle.completion_decisions)

    result = execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Bridge smoke test run.",
    )

    assert result.task_ref == task.task_id
    assert result.runtime_target_ref == cycle.triad.triad_id
    assert result.attempt_ref == task.latest_attempt_ref
    assert result.checkpoint_ref == task.latest_checkpoint_ref

    assert result.reports_created >= 3
    assert result.packets_created >= 3
    assert result.validations_created >= 1
    assert result.completion_decisions_created >= 1

    assert len(cycle.reports) >= report_count_before + 3
    assert len(cycle.packets) >= packet_count_before + 3
    assert len(cycle.validations) >= validation_count_before + 1
    assert len(cycle.completion_decisions) >= completion_count_before + 1

    assert len(task.attempts) == 1
    assert len(task.checkpoints) == 1
    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING

    latest_attempt = task.attempts[-1]

    assert latest_attempt.report_refs
    assert latest_attempt.packet_refs
    assert latest_attempt.completion_decision_ref is not None
    assert "SCOPED RUNTIME EXECUTION CAPTURE" in latest_attempt.output_text

    assert "SCOPED RUNTIME TASK" in cycle.job.last_operator_guidance
    assert task.label in cycle.job.last_operator_guidance

    print("PASS: bridge_executes_current_live_triad_and_creates_checkpoint")
    print(format_runtime_execution_bridge_result(result))
    print()

    assert_task_valid(
        task,
        topology,
        label="bridge_task_valid_after_execution_capture",
    )


def test_operator_can_approve_bridge_checkpoint_after_capture() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    task = make_task_for_cycle(cycle)

    execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Approval smoke test run.",
    )

    decision = apply_operator_review_decision(
        task,
        decision_type=OPERATOR_REVIEW_APPROVE,
        operator_note="Operator approves captured bridge output.",
    )

    assert decision.decision_type == OPERATOR_REVIEW_APPROVE
    assert task.state == RUNTIME_TASK_STATE_COMPLETE
    assert task.accepted_output
    assert "SCOPED RUNTIME EXECUTION CAPTURE" in task.accepted_output

    assert_task_valid(
        task,
        topology,
        label="operator_can_approve_bridge_checkpoint_after_capture",
    )


def test_bridge_rejects_topology_only_target() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()

    topology.add_agent_node(
        node_ref="topology_only_researcher",
        label="Topology Only Researcher",
        role_name="Researcher",
        notes="This node exists only in RuntimeTopology and must not execute in V4.9.",
    )

    task = create_runtime_task(
        label="Invalid topology-only execution task",
        runtime_target_ref="topology_only_researcher",
        objective_ref=cycle.job.local_objective_field.field_id,
        instructions="Attempt to run a topology-only agent. This should fail.",
    )

    validation = validate_runtime_task(
        task,
        runtime_topology=topology,
    )

    assert validation.is_valid, (
        "The target exists structurally, so task validation should pass before "
        "the execution bridge rejects it as non-live."
    )

    try:
        execute_runtime_task_with_microcycle(
            task=task,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="This should not run.",
        )
    except ValueError as exc:
        assert "current live Microcycle triad" in str(exc)
        print("PASS: bridge_rejects_topology_only_target")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected topology-only execution target to be rejected.")


def test_bridge_does_not_mutate_runtime_topology() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    task = make_task_for_cycle(cycle)

    topology_before = copy.deepcopy(topology.to_dict())

    result = execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Topology mutation boundary test.",
    )

    topology_after = topology.to_dict()

    assert topology_after == topology_before, (
        "RuntimeExecutionBridge should not mutate RuntimeTopology."
    )

    assert result.reports_created >= 3
    assert result.packets_created >= 3
    assert result.completion_decisions_created >= 1

    print("PASS: bridge_does_not_mutate_runtime_topology")
    print("RuntimeTopology unchanged before/after bridge execution.")
    print()


def test_bridge_requires_idle_or_active_task() -> None:
    force_scripted_backend()

    cycle, tree, topology = build_cycle_tree_topology()
    task = make_task_for_cycle(cycle)

    execute_runtime_task_with_microcycle(
        task=task,
        cycle=cycle,
        runtime_topology=topology,
        operator_note="Initial bridge run to create review pending state.",
    )

    assert task.state == RUNTIME_TASK_STATE_REVIEW_PENDING

    try:
        execute_runtime_task_with_microcycle(
            task=task,
            cycle=cycle,
            runtime_topology=topology,
            operator_note="This should fail because task is review_pending.",
        )
    except ValueError as exc:
        assert "idle or active" in str(exc)
        print("PASS: bridge_requires_idle_or_active_task")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected review_pending bridge execution to be rejected.")


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.9 RUNTIME EXECUTION BRIDGE SMOKE TESTS")
    print("=" * 80)
    print()

    test_bridge_executes_current_live_triad_and_creates_checkpoint()
    test_operator_can_approve_bridge_checkpoint_after_capture()
    test_bridge_rejects_topology_only_target()
    test_bridge_does_not_mutate_runtime_topology()
    test_bridge_requires_idle_or_active_task()

    print("=" * 80)
    print("ALL V4.9 RUNTIME EXECUTION BRIDGE SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()