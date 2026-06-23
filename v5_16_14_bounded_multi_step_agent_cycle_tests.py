from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
)
from objective_agent_bounded_cycle import (
    OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
    ObjectiveAgentBoundedCycleSubstep,
    build_default_bounded_agent_substeps_for_node,
    format_bounded_objective_agent_cycle_result,
    run_bounded_objective_agent_cycle,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.14
# BOUNDED MULTI-STEP AGENT CYCLE TESTS
# ============================================================
#
# Purpose:
# - Prove an ObjectiveAgent can run multiple deterministic substeps in one cycle.
# - Prove cycle budget calls/steps are spent across substeps.
# - Prove budget exhaustion stops later substeps.
# - Prove updated agent state and node metadata record bounded-cycle evidence.
#
# Boundary:
# - Backend deterministic multi-step proof only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No autonomous traversal.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_bounded_cycle_contract_exists() -> None:
    import objective_agent_bounded_cycle

    source = inspect.getsource(objective_agent_bounded_cycle)

    assert (
        OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
        == "v5_16_14_bounded_multi_step_objective_agent_cycle"
    )

    assert "class ObjectiveAgentBoundedCycleSubstep" in source
    assert "class ObjectiveAgentBoundedCycleSubstepResult" in source
    assert "class ObjectiveAgentBoundedCycleResult" in source
    assert "def build_default_bounded_agent_substeps_for_node" in source
    assert "def run_bounded_objective_agent_cycle" in source

    print("PASS: bounded_cycle_contract_exists")
    print()


def test_default_bounded_substeps_have_three_steps() -> None:
    substeps = build_default_bounded_agent_substeps_for_node(
        node_label="Protagonist",
    )

    assert len(substeps) == 3
    assert [step.substep_id for step in substeps] == [
        "inspect_assignment",
        "draft_local_plan",
        "produce_agent_artifact",
    ]

    for substep in substeps:
        assert substep.calls_required == 1
        assert substep.steps_required == 1
        assert "Protagonist" in substep.produced_summary

    print("PASS: default_bounded_substeps_have_three_steps")
    print()


def test_protagonist_agent_runs_three_step_bounded_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = run_bounded_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        cycle_budget=ObjectiveAgentCycleBudget(
            max_calls=3,
            max_steps=3,
            max_tokens=12000,
            max_seconds=90,
        ),
        started_at="2026-06-04T23:55:00+00:00",
        completed_at="2026-06-04T23:56:00+00:00",
    )

    assert result.ran is True
    assert result.version == OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
    assert result.objective_node_label == "Protagonist"
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_READY
    assert result.cycle_index == 1
    assert result.substep_count == 3
    assert result.completed_substep_count == 3
    assert result.budget_calls_used == 3
    assert result.budget_steps_used == 3
    assert len(result.substep_results) == 3
    assert len(result.produced_artifact_refs) == 3
    assert result.context_built is True
    assert result.node_metadata_refreshed is True

    for substep_result in result.substep_results:
        assert substep_result.ran is True
        assert substep_result.budget_allowed is True
        assert substep_result.produced_artifact_ref

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.cycle_index == 1
    assert len(state.cycle_history) == 1
    assert len(state.owned_artifact_refs) == 3
    assert state.latest_agent_artifact_ref == result.produced_artifact_refs[-1]
    assert state.cycle_budget.calls_used == 3
    assert state.cycle_budget.steps_used == 3
    assert state.metadata["bounded_cycle_version"] == (
        OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
    )
    assert state.metadata["substep_count"] == 3
    assert state.metadata["completed_substep_count"] == 3
    assert state.metadata["bounded_cycle_all_substeps_completed"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["agent_status"] == OBJECTIVE_AGENT_STATUS_READY
    assert node_payload["cycle_index"] == 1
    assert node_payload["latest_agent_artifact_ref"] == result.produced_artifact_refs[-1]
    assert node_payload["bounded_cycle_version"] == OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
    assert node_payload["bounded_cycle_substep_count"] == 3
    assert node_payload["bounded_cycle_completed_substep_count"] == 3
    assert node_payload["bounded_cycle_calls_used"] == 3
    assert node_payload["bounded_cycle_steps_used"] == 3

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: protagonist_agent_runs_three_step_bounded_cycle")
    print(format_bounded_objective_agent_cycle_result(result))
    print()


def test_bounded_cycle_budget_exhaustion_stops_later_substeps() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    substeps = [
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="first",
            label="First step",
            instruction="Run first step.",
            produced_summary="First step summary.",
        ),
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="second",
            label="Second step",
            instruction="Run second step.",
            produced_summary="Second step summary.",
        ),
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="third",
            label="Third step",
            instruction="Run third step.",
            produced_summary="Third step summary.",
        ),
    ]

    registry, result = run_bounded_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        substeps=substeps,
        cycle_budget=ObjectiveAgentCycleBudget(
            max_calls=2,
            max_steps=2,
        ),
        started_at="2026-06-04T23:57:00+00:00",
        completed_at="2026-06-04T23:58:00+00:00",
    )

    assert result.ran is False
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    assert result.substep_count == 3
    assert result.completed_substep_count == 2
    assert result.budget_calls_used == 2
    assert result.budget_steps_used == 2
    assert len(result.substep_results) == 3
    assert result.substep_results[0].ran is True
    assert result.substep_results[1].ran is True
    assert result.substep_results[2].ran is False
    assert result.substep_results[2].budget_allowed is False
    assert "max_calls_exhausted" in result.substep_results[2].blocking_flags
    assert "max_steps_exhausted" in result.substep_results[2].blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.cycle_index == 1
    assert len(state.owned_artifact_refs) == 2
    assert state.cycle_budget.stop_reason == (
        OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    )
    assert state.metadata["completed_substep_count"] == 2
    assert state.metadata["bounded_cycle_all_substeps_completed"] is False

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: bounded_cycle_budget_exhaustion_stops_later_substeps")
    print(format_bounded_objective_agent_cycle_result(result))
    print()


def test_bounded_cycle_can_create_future_leaf_refs_without_executing_leaf() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    registry = make_objective_agent_registry()

    substeps = [
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="plan_leaf",
            label="Plan future leaf",
            instruction="Create a future leaf ref but do not execute it.",
            produced_summary="Planned a future leaf task.",
            created_leaf_ref="future_leaf_ref_from_bounded_cycle_v5_16_14",
        ),
    ]

    registry, result = run_bounded_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        substeps=substeps,
        cycle_budget=ObjectiveAgentCycleBudget(max_calls=1, max_steps=1),
        started_at="2026-06-04T23:59:00+00:00",
        completed_at="2026-06-05T00:00:00+00:00",
    )

    assert result.ran is True
    assert result.created_leaf_refs == [
        "future_leaf_ref_from_bounded_cycle_v5_16_14"
    ]

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert "future_leaf_ref_from_bounded_cycle_v5_16_14" in state.leaf_task_refs
    assert state.consumed_leaf_task_refs == []

    print("PASS: bounded_cycle_can_create_future_leaf_refs_without_executing_leaf")
    print()


def test_v5_16_14_preserves_architecture_boundaries() -> None:
    import objective_agent_bounded_cycle

    source = inspect.getsource(objective_agent_bounded_cycle)

    forbidden = [
        "from runtime_task import",
        "import runtime_task",
        "from runtime_topology import",
        "import runtime_topology",
        "RuntimeTask(",
        "RuntimeTopology(",
        "request_ai_decomposition_proposal",
        "request_grounded_node_ai_collaboration_turn",
        "OllamaAIDecompositionClient",
        "tk.",
        "messagebox",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "generate_higher_synthesis_root_draft_from_packet(",
        "build_parent_workstream_synthesis_artifact_from_immediate_sources(",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_14_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_bounded_cycle_contract_exists()
    test_default_bounded_substeps_have_three_steps()
    test_protagonist_agent_runs_three_step_bounded_cycle()
    test_bounded_cycle_budget_exhaustion_stops_later_substeps()
    test_bounded_cycle_can_create_future_leaf_refs_without_executing_leaf()
    test_v5_16_14_preserves_architecture_boundaries()

    print("ALL V5.16.14 BOUNDED MULTI-STEP AGENT CYCLE TESTS PASSED")