from __future__ import annotations

import inspect

from objective_agent_leaf_request_bridge import (
    OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
    format_objective_agent_leaf_request_realization_result,
    realize_leaf_request_drafts_for_agent_state,
    run_objective_agent_leaf_request_realization,
)
from objective_agent_leaf_task import (
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    ObjectiveAgentLeafRequestDraft,
)
from objective_agent_registry import (
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.6
# AGENT-CHOSEN LEAF REQUEST REALIZATION TESTS
# ============================================================
#
# Purpose:
# - Prove provider-requested leaf drafts can become real pending leaf tasks.
# - Prove policy gate is required before creating leaf task records.
# - Prove created leaf refs attach to the owning ObjectiveAgent state.
# - Prove leaf tasks are not executed.
#
# Boundary:
# - Leaf request realization only.
# - Default provider path remains deterministic/local.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No packet creation.
# - No parent/root synthesis generation.
# - No autonomous traversal.
# - No Judgment routing/control.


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


def test_leaf_request_bridge_contract_exists() -> None:
    import objective_agent_leaf_request_bridge

    source = inspect.getsource(objective_agent_leaf_request_bridge)

    assert (
        OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
        == "v5_17_6_agent_chosen_leaf_request_realization"
    )
    assert "class ObjectiveAgentRealizedLeafRequest" in source
    assert "class ObjectiveAgentLeafRequestRealizationResult" in source
    assert "def realize_leaf_request_drafts_for_agent_state" in source
    assert "def run_objective_agent_leaf_request_realization" in source

    print("PASS: leaf_request_bridge_contract_exists")
    print()


def test_realize_leaf_request_drafts_for_agent_state_creates_pending_leaf_task_refs() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        agent_id="agent_protagonist_v5_17_6_direct_realization",
        bind_to_node_metadata=True,
        created_at="2026-06-05T03:50:00+00:00",
        bound_at="2026-06-05T03:51:00+00:00",
    )

    assert binding.bound is True

    state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert state is not None

    drafts = [
        ObjectiveAgentLeafRequestDraft(
            label="Draft protagonist wound options",
            instruction="Create three possible wound options for the protagonist.",
            expected_artifact_type="Wound Options",
            reason="Agent needs focused support options.",
        )
    ]

    updated_state, leaf_registry, realized = realize_leaf_request_drafts_for_agent_state(
        agent_state=state,
        leaf_registry=leaf_registry,
        leaf_request_drafts=drafts,
        created_at="2026-06-05T03:52:00+00:00",
    )

    assert len(realized) == 1
    assert realized[0].leaf_registered is True
    assert realized[0].leaf_ref_attached is True
    assert realized[0].leaf_task_id in updated_state.leaf_task_refs
    assert realized[0].leaf_task_id in leaf_registry.leaf_tasks_by_id

    leaf_task = get_objective_agent_leaf_task(
        leaf_registry,
        realized[0].leaf_task_id,
    )

    assert leaf_task is not None
    assert leaf_task.status
    assert leaf_task.produced_artifact_ref == ""
    assert leaf_task.owner_agent_id == state.agent_id
    assert leaf_task.label == "Draft protagonist wound options"
    assert leaf_task.instruction.startswith("Create three possible wound options")
    assert leaf_task.expected_artifact_type == "Wound Options"
    assert leaf_task.produced_artifact_ref == ""

    print("PASS: realize_leaf_request_drafts_for_agent_state_creates_pending_leaf_task_refs")
    print()


def test_leaf_request_realization_runs_behavior_policy_and_creates_leaf_task() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    agent_registry, leaf_registry, result = run_objective_agent_leaf_request_realization(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        objective_node_id=protagonist.objective_node_id,
        request_id="v5_17_6_leaf_realization",
        request_note="Please test leaf behavior.",
        started_at="2026-06-05T04:00:00+00:00",
        completed_at="2026-06-05T04:01:00+00:00",
    )

    assert result.realized is True
    assert result.version == OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
    assert result.objective_node_label == "Protagonist"
    assert result.behavior_cycle_ran is True
    assert result.policy_allowed is True
    assert result.provider_decision_type == "request_leaf_task"
    assert result.provider_next_action == "create_leaf"
    assert result.requested_leaf_count == 1
    assert result.realized_leaf_count == 1
    assert result.leaf_registry_task_count == 1
    assert len(result.created_leaf_task_ids) == 1
    assert result.node_metadata_refreshed is True

    leaf_task_id = result.created_leaf_task_ids[0]
    leaf_task = get_objective_agent_leaf_task(leaf_registry, leaf_task_id)

    assert leaf_task is not None
    assert leaf_task.status
    assert leaf_task.produced_artifact_ref == ""
    assert leaf_task.produced_artifact_ref == ""

    state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert leaf_task_id in state.leaf_task_refs
    assert state.metadata["leaf_request_bridge_version"] == (
        OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
    )
    assert state.metadata["requested_leaf_count"] == 1
    assert state.metadata["realized_leaf_count"] == 1
    assert state.metadata["realized_leaf_task_ids"] == [leaf_task_id]
    assert state.metadata["does_not_execute_leaf_task"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True

    node_payload = protagonist.metadata["v5_16_objective_agent"]

    assert node_payload["leaf_request_bridge_version"] == (
        OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
    )
    assert node_payload["requested_leaf_count"] == 1
    assert node_payload["realized_leaf_count"] == 1
    assert node_payload["realized_leaf_task_ids"] == [leaf_task_id]

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: leaf_request_realization_runs_behavior_policy_and_creates_leaf_task")
    print(format_objective_agent_leaf_request_realization_result(result))
    print()


def test_leaf_request_realization_appends_to_existing_leaf_registry() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    agent_registry, leaf_registry, first = run_objective_agent_leaf_request_realization(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        objective_node_id=protagonist.objective_node_id,
        request_id="v5_17_6_first_leaf_realization",
        request_note="Please test leaf behavior.",
        started_at="2026-06-05T04:02:00+00:00",
        completed_at="2026-06-05T04:03:00+00:00",
    )

    assert first.realized is True
    assert first.leaf_registry_task_count == 1

    agent_registry, leaf_registry, second = run_objective_agent_leaf_request_realization(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        objective_node_id=protagonist.objective_node_id,
        request_id="v5_17_6_second_leaf_realization",
        request_note="Please test leaf behavior.",
        started_at="2026-06-05T04:04:00+00:00",
        completed_at="2026-06-05T04:05:00+00:00",
    )

    assert second.realized is True
    assert second.leaf_registry_task_count == 2
    assert len(leaf_registry.leaf_tasks_by_id) == 2

    state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert len(state.leaf_task_refs) >= 2

    for leaf_task_id in second.created_leaf_task_ids:
        assert leaf_task_id in leaf_registry.leaf_tasks_by_id

    print("PASS: leaf_request_realization_appends_to_existing_leaf_registry")
    print()


def test_leaf_request_realization_blocks_non_leaf_provider_decision() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    def artifact_adapter(request):
        from objective_agent_provider_contract import (
            ObjectiveAgentSelfCheck,
            build_objective_agent_structured_result,
            build_provider_response_from_structured_result,
        )

        structured = build_objective_agent_structured_result(
            decision_type=OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            artifact_title="Wrong decision",
            artifact_summary="This should not be accepted by leaf realization.",
            artifact_text="Artifact body.",
            confidence=0.8,
            next_recommended_action="save_state",
            self_check=ObjectiveAgentSelfCheck(
                matches_assignment=True,
                respects_parent_objective=True,
                sufficient_for_next_step=True,
            ),
        )

        return build_provider_response_from_structured_result(
            request_id=request.request_id,
            provider_profile=request.provider_profile,
            structured_result=structured,
            raw_text="artifact decision",
        )

    agent_registry, leaf_registry, result = run_objective_agent_leaf_request_realization(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        objective_node_id=protagonist.objective_node_id,
        adapter=artifact_adapter,
        request_id="v5_17_6_non_leaf_decision",
        started_at="2026-06-05T04:06:00+00:00",
        completed_at="2026-06-05T04:07:00+00:00",
    )

    assert result.realized is False
    assert "provider_decision_not_leaf_request" in result.blocking_flags
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: leaf_request_realization_blocks_non_leaf_provider_decision")
    print()


def test_leaf_request_realization_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()

    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    agent_registry, leaf_registry, result = run_objective_agent_leaf_request_realization(
        tree=tree,
        agent_registry=agent_registry,
        leaf_registry=leaf_registry,
        objective_node_id="missing_node",
    )

    assert result.realized is False
    assert "objective_node_missing" in result.blocking_flags
    assert agent_registry.states_by_node_id == {}
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: leaf_request_realization_blocks_missing_node")
    print()


def test_v5_17_6_preserves_architecture_boundaries() -> None:
    import objective_agent_leaf_request_bridge

    source = inspect.getsource(objective_agent_leaf_request_bridge)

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
        "execute_and_update_objective_agent_leaf_task",
        "requests.",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_17_6_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_leaf_request_bridge_contract_exists()
    test_realize_leaf_request_drafts_for_agent_state_creates_pending_leaf_task_refs()
    test_leaf_request_realization_runs_behavior_policy_and_creates_leaf_task()
    test_leaf_request_realization_appends_to_existing_leaf_registry()
    test_leaf_request_realization_blocks_non_leaf_provider_decision()
    test_leaf_request_realization_blocks_missing_node()
    test_v5_17_6_preserves_architecture_boundaries()

    print("ALL V5.17.6 AGENT-CHOSEN LEAF REQUEST REALIZATION TESTS PASSED")