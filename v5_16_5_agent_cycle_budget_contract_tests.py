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
from objective_agent_cycle_budget import (
    OBJECTIVE_AGENT_BUDGET_STATUS_EXHAUSTED,
    OBJECTIVE_AGENT_BUDGET_STATUS_READY,
    OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
    format_objective_agent_cycle_budget,
    normalize_objective_agent_cycle_budget,
    objective_agent_cycle_budget_can_continue,
    objective_agent_cycle_budget_calls_remaining,
    objective_agent_cycle_budget_steps_remaining,
    spend_objective_agent_cycle_budget,
    validate_objective_agent_cycle_budget,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_agent_runtime import (
    activate_single_objective_agent_cycle,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.5
# AGENT CYCLE BUDGET CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveAgentCycleBudget is now enforceable and inspectable.
# - Prove calls_used, steps_used, stop_reason, remaining calls, and remaining
#   steps are tracked.
# - Prove runtime activation records budget use after one provider-shaped step.
# - Prove exhausted budget blocks activation before provider work.
#
# Boundary:
# - Budget contract/runtime enforcement only.
# - No live AI/provider network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent-agent synthesis.
# - No autonomous tree traversal.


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


def test_cycle_budget_contract_exists() -> None:
    import objective_agent_cycle_budget

    source = inspect.getsource(objective_agent_cycle_budget)

    assert (
        OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION
        == "v5_16_5_agent_cycle_budget_contract"
    )
    assert "class ObjectiveAgentCycleBudgetValidationResult" in source
    assert "class ObjectiveAgentCycleBudgetUseResult" in source
    assert "def normalize_objective_agent_cycle_budget" in source
    assert "def spend_objective_agent_cycle_budget" in source
    assert "def validate_objective_agent_cycle_budget" in source

    print("PASS: cycle_budget_contract_exists")
    print()


def test_default_budget_normalizes_to_one_call_one_step() -> None:
    budget = normalize_objective_agent_cycle_budget(None)

    assert budget.max_calls == 1
    assert budget.max_steps == 1
    assert budget.max_tokens == 0
    assert budget.max_seconds == 0
    assert budget.calls_used == 0
    assert budget.steps_used == 0

    validation = validate_objective_agent_cycle_budget(budget)

    assert validation.is_valid is True
    assert validation.can_continue is True
    assert validation.budget_status == OBJECTIVE_AGENT_BUDGET_STATUS_READY
    assert validation.calls_remaining == 1
    assert validation.steps_remaining == 1

    print("PASS: default_budget_normalizes_to_one_call_one_step")
    print(format_objective_agent_cycle_budget(budget))
    print()


def test_budget_spend_tracks_calls_steps_and_stop_reason() -> None:
    budget = ObjectiveAgentCycleBudget(
        max_calls=3,
        max_steps=4,
        max_tokens=10000,
        max_seconds=60,
    )

    result = spend_objective_agent_cycle_budget(
        budget,
        calls=1,
        steps=2,
        success_stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
    )

    assert result.allowed is True
    assert result.budget_after.calls_used == 1
    assert result.budget_after.steps_used == 2
    assert result.budget_after.stop_reason == OBJECTIVE_AGENT_STOP_REASON_READY
    assert result.calls_remaining == 2
    assert result.steps_remaining == 2

    assert objective_agent_cycle_budget_calls_remaining(result.budget_after) == 2
    assert objective_agent_cycle_budget_steps_remaining(result.budget_after) == 2
    assert objective_agent_cycle_budget_can_continue(result.budget_after) is True

    print("PASS: budget_spend_tracks_calls_steps_and_stop_reason")
    print(format_objective_agent_cycle_budget(result.budget_after))
    print()


def test_budget_exhaustion_blocks_requested_action() -> None:
    budget = ObjectiveAgentCycleBudget(
        max_calls=1,
        max_steps=1,
        calls_used=1,
        steps_used=0,
    )

    result = spend_objective_agent_cycle_budget(
        budget,
        calls=1,
        steps=1,
    )

    assert result.allowed is False
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    assert result.budget_after.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    assert "max_calls_exhausted" in result.blocking_flags

    validation = validate_objective_agent_cycle_budget(result.budget_after)

    assert validation.can_continue is False
    assert validation.budget_status == OBJECTIVE_AGENT_BUDGET_STATUS_EXHAUSTED

    print("PASS: budget_exhaustion_blocks_requested_action")
    print(format_objective_agent_cycle_budget(result.budget_after))
    print()


def test_runtime_activation_records_budget_use_after_one_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        cycle_budget=ObjectiveAgentCycleBudget(
            max_calls=2,
            max_steps=3,
            max_tokens=12000,
            max_seconds=90,
        ),
        started_at="2026-06-04T14:00:00+00:00",
        completed_at="2026-06-04T14:01:00+00:00",
    )

    assert result.activated is True
    assert result.status_after == OBJECTIVE_AGENT_STATUS_READY

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.cycle_budget.max_calls == 2
    assert state.cycle_budget.max_steps == 3
    assert state.cycle_budget.calls_used == 1
    assert state.cycle_budget.steps_used == 1
    assert state.cycle_budget.max_tokens == 12000
    assert state.cycle_budget.max_seconds == 90
    assert state.cycle_budget.stop_reason == OBJECTIVE_AGENT_STOP_REASON_READY

    assert state.metadata["cycle_budget_version"] == OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION
    assert state.metadata["cycle_budget"]["calls_used"] == 1
    assert state.metadata["cycle_budget"]["steps_used"] == 1
    assert state.metadata["budget_use_result"]["allowed"] is True

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: runtime_activation_records_budget_use_after_one_cycle")
    print(format_objective_agent_cycle_budget(state.cycle_budget))
    print()


def test_runtime_activation_blocks_when_budget_exhausted_before_provider() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    provider_was_called = {"value": False}

    def provider_that_must_not_run(context, state, budget):
        provider_was_called["value"] = True
        return "This provider should not run."

    exhausted_budget = ObjectiveAgentCycleBudget(
        max_calls=1,
        max_steps=1,
        calls_used=1,
        steps_used=0,
    )

    registry, result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        provider=provider_that_must_not_run,
        cycle_budget=exhausted_budget,
        started_at="2026-06-04T14:10:00+00:00",
        completed_at="2026-06-04T14:11:00+00:00",
    )

    assert provider_was_called["value"] is False
    assert result.activated is False
    assert result.status_after == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert result.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    assert "max_calls_exhausted" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert state.cycle_budget.calls_used == 1
    assert state.cycle_budget.stop_reason == OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    assert state.metadata["budget_blocked_before_provider"] is True

    payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert payload["agent_status"] == OBJECTIVE_AGENT_STATUS_BLOCKED
    assert payload["cycle_index"] == 1

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: runtime_activation_blocks_when_budget_exhausted_before_provider")
    print()


def test_v5_16_5_runtime_imports_budget_helpers() -> None:
    import objective_agent_runtime

    source = inspect.getsource(objective_agent_runtime)

    assert "from objective_agent_cycle_budget import" in source
    assert "normalize_objective_agent_cycle_budget" in source
    assert "spend_objective_agent_cycle_budget" in source
    assert "validate_objective_agent_cycle_budget" in source
    assert "cycle_budget_version" in source
    assert "budget_use_result" in source

    print("PASS: v5_16_5_runtime_imports_budget_helpers")
    print()


def test_v5_16_5_preserves_architecture_boundaries() -> None:
    import objective_agent_cycle_budget
    import objective_agent_runtime

    source = (
        inspect.getsource(objective_agent_cycle_budget)
        + "\n"
        + inspect.getsource(objective_agent_runtime)
    )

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
        "execute_leaf",
        "spawn_leaf",
        "create_leaf_task(",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_cycle_budget_contract_exists()
    test_default_budget_normalizes_to_one_call_one_step()
    test_budget_spend_tracks_calls_steps_and_stop_reason()
    test_budget_exhaustion_blocks_requested_action()
    test_runtime_activation_records_budget_use_after_one_cycle()
    test_runtime_activation_blocks_when_budget_exhausted_before_provider()
    test_v5_16_5_runtime_imports_budget_helpers()
    test_v5_16_5_preserves_architecture_boundaries()

    print("ALL V5.16.5 AGENT CYCLE BUDGET CONTRACT TESTS PASSED")