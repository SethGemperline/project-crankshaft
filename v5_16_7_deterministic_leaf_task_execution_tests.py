from __future__ import annotations

import inspect

from objective_agent import (
    build_objective_agent_metadata_ref_payload,
    build_objective_agent_state_for_node,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_ARTIFACT_KIND_RESULT,
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_EXECUTOR_DETERMINISTIC,
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
    attach_leaf_task_ref_to_agent_state,
    build_objective_agent_leaf_task_for_agent,
    consume_completed_leaf_task_result_into_agent_state,
    deterministic_execute_objective_agent_leaf_task,
    execute_and_update_objective_agent_leaf_task,
    format_objective_agent_leaf_execution_result,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
    register_objective_agent_leaf_task,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.7
# DETERMINISTIC LEAF TASK EXECUTION TESTS
# ============================================================
#
# Purpose:
# - Prove a one-shot leaf task can execute deterministically.
# - Prove execution produces a leaf artifact/result ref.
# - Prove the completed leaf task can be stored back into the leaf registry.
# - Prove the owning ObjectiveAgent can consume the completed leaf result.
#
# Boundary:
# - Deterministic leaf execution/result contract only.
# - No live AI/provider calls.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No parent-agent synthesis.
# - No autonomous traversal.
# - No UI changes.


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


def build_protagonist_agent_and_leaf():
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_protagonist_leaf_exec_v5_16_7",
        created_at="2026-06-04T16:00:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_protagonist_name_options_v5_16_7",
        label="Generate protagonist name options",
        instruction=(
            "Generate a short list of protagonist name options with tone notes."
        ),
        expected_artifact_type="Name Options",
        created_at="2026-06-04T16:01:00+00:00",
    )

    agent_state, attach_result = attach_leaf_task_ref_to_agent_state(
        agent_state=agent_state,
        leaf_task=leaf_task,
        updated_at="2026-06-04T16:02:00+00:00",
    )

    assert attach_result.attached is True

    return tree, protagonist, agent_state, leaf_task


def test_leaf_execution_contract_exists() -> None:
    import objective_agent_leaf_task

    source = inspect.getsource(objective_agent_leaf_task)

    assert (
        OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
        == "v5_16_7_deterministic_leaf_task_execution"
    )
    assert "class ObjectiveAgentLeafTaskExecutionResult" in source
    assert "class ObjectiveAgentLeafConsumptionResult" in source
    assert "def deterministic_execute_objective_agent_leaf_task" in source
    assert "def apply_leaf_task_execution_result" in source
    assert "def consume_completed_leaf_task_result_into_agent_state" in source

    print("PASS: leaf_execution_contract_exists")
    print()


def test_deterministic_leaf_execution_produces_name_options_artifact() -> None:
    tree, protagonist, agent_state, leaf_task = build_protagonist_agent_and_leaf()
    structure_before = child_ids_snapshot(tree)
    metadata_before = dict(protagonist.metadata)

    result = deterministic_execute_objective_agent_leaf_task(
        leaf_task=leaf_task,
        executed_at="2026-06-04T16:03:00+00:00",
    )

    assert result.executed is True
    assert result.version == OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
    assert result.executor_ref == OBJECTIVE_AGENT_LEAF_EXECUTOR_DETERMINISTIC
    assert result.artifact_kind == OBJECTIVE_AGENT_LEAF_ARTIFACT_KIND_RESULT
    assert result.artifact_ref == (
        "leaf_artifact_leaf_task_protagonist_name_options_v5_16_7"
    )
    assert result.status_after == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert "Mara Vale" in result.produced_content
    assert "Sera Voss" in result.produced_content

    assert child_ids_snapshot(tree) == structure_before
    assert protagonist.metadata == metadata_before

    print("PASS: deterministic_leaf_execution_produces_name_options_artifact")
    print(format_objective_agent_leaf_execution_result(result))
    print()


def test_execute_and_update_registered_leaf_task() -> None:
    tree, protagonist, agent_state, leaf_task = build_protagonist_agent_and_leaf()

    registry = make_objective_agent_leaf_task_registry()
    registry = register_objective_agent_leaf_task(
        registry=registry,
        leaf_task=leaf_task,
    )

    registry, result = execute_and_update_objective_agent_leaf_task(
        registry=registry,
        leaf_task_id="leaf_task_protagonist_name_options_v5_16_7",
        executed_at="2026-06-04T16:10:00+00:00",
    )

    assert result.executed is True

    completed_task = get_objective_agent_leaf_task(
        registry,
        "leaf_task_protagonist_name_options_v5_16_7",
    )

    assert completed_task is not None
    assert completed_task.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE
    assert completed_task.produced_artifact_ref == result.artifact_ref
    assert completed_task.produced_summary == result.produced_summary
    assert completed_task.metadata["leaf_execution_version"] == (
        OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
    )
    assert completed_task.metadata["does_not_create_runtime_task"] is True

    print("PASS: execute_and_update_registered_leaf_task")
    print()


def test_agent_consumes_completed_leaf_result() -> None:
    tree, protagonist, agent_state, leaf_task = build_protagonist_agent_and_leaf()
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_leaf_task_registry()
    registry = register_objective_agent_leaf_task(
        registry=registry,
        leaf_task=leaf_task,
    )
    registry, execution_result = execute_and_update_objective_agent_leaf_task(
        registry=registry,
        leaf_task_id=leaf_task.leaf_task_id,
        executed_at="2026-06-04T16:20:00+00:00",
    )

    assert execution_result.executed is True

    completed_task = get_objective_agent_leaf_task(
        registry,
        leaf_task.leaf_task_id,
    )

    assert completed_task is not None

    updated_agent_state, consume_result = (
        consume_completed_leaf_task_result_into_agent_state(
            agent_state=agent_state,
            leaf_task=completed_task,
            consumed_at="2026-06-04T16:21:00+00:00",
        )
    )

    assert consume_result.consumed is True
    assert consume_result.artifact_ref == completed_task.produced_artifact_ref
    assert consume_result.consumed_leaf_count == 1
    assert completed_task.leaf_task_id in updated_agent_state.consumed_leaf_task_refs
    assert completed_task.produced_artifact_ref in updated_agent_state.owned_artifact_refs
    assert updated_agent_state.latest_agent_artifact_ref == (
        completed_task.produced_artifact_ref
    )
    assert "consumed leaf task" in updated_agent_state.local_state_summary

    payload = build_objective_agent_metadata_ref_payload(updated_agent_state)

    assert payload["direct_leaf_count"] == 1
    assert payload["consumed_leaf_count"] == 1
    assert payload["latest_agent_artifact_ref"] == completed_task.produced_artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: agent_consumes_completed_leaf_result")
    print(consume_result.to_dict())
    print()


def test_agent_cannot_consume_unattached_leaf_result() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_unattached_consume_v5_16_7",
        created_at="2026-06-04T16:30:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_unattached_v5_16_7",
        label="Generate protagonist name options",
        instruction="Generate possible protagonist names.",
        expected_artifact_type="Name Options",
        created_at="2026-06-04T16:31:00+00:00",
    )

    execution_result = deterministic_execute_objective_agent_leaf_task(
        leaf_task=leaf_task,
        executed_at="2026-06-04T16:32:00+00:00",
    )

    from objective_agent_leaf_task import apply_leaf_task_execution_result

    completed_task = apply_leaf_task_execution_result(
        leaf_task=leaf_task,
        execution_result=execution_result,
    )

    updated_state, consume_result = (
        consume_completed_leaf_task_result_into_agent_state(
            agent_state=agent_state,
            leaf_task=completed_task,
            consumed_at="2026-06-04T16:33:00+00:00",
        )
    )

    assert consume_result.consumed is False
    assert "leaf_task_not_attached_to_agent_state" in consume_result.blocking_flags
    assert updated_state is agent_state
    assert updated_state.consumed_leaf_task_refs == []

    print("PASS: agent_cannot_consume_unattached_leaf_result")
    print()


def test_v5_16_7_preserves_architecture_boundaries() -> None:
    import objective_agent_leaf_task

    source = inspect.getsource(objective_agent_leaf_task)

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

    print("PASS: v5_16_7_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_leaf_execution_contract_exists()
    test_deterministic_leaf_execution_produces_name_options_artifact()
    test_execute_and_update_registered_leaf_task()
    test_agent_consumes_completed_leaf_result()
    test_agent_cannot_consume_unattached_leaf_result()
    test_v5_16_7_preserves_architecture_boundaries()

    print("ALL V5.16.7 DETERMINISTIC LEAF TASK EXECUTION TESTS PASSED")