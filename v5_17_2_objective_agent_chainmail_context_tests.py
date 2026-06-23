from __future__ import annotations

import inspect

from objective_agent_chainmail_context import (
    DEFAULT_CONTEXT_ALLOWED_DECISIONS,
    OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
    OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_CHILD_OUTPUT,
    OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT,
    build_objective_agent_chainmail_context,
    build_objective_agent_provider_request_from_chainmail_context,
    format_objective_agent_chainmail_context_build_result,
    objective_agent_chainmail_boundary_summary,
)
from objective_agent_higher_bridge import (
    build_and_attach_parent_agent_output_packet_from_registry,
)
from objective_agent_leaf_runtime import (
    build_name_options_leaf_delegation_request,
    delegate_execute_and_consume_leaf_for_agent,
)
from objective_agent_leaf_task import make_objective_agent_leaf_task_registry
from objective_agent_parent_bridge import (
    build_and_attach_child_agent_output_packet_from_registry,
)
from objective_agent_parent_runtime import (
    run_parent_agent_child_packet_cycle,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
    validate_objective_agent_provider_request,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.17.2
# OBJECTIVEAGENT CHAINMAIL CONTEXT TESTS
# ============================================================
#
# Purpose:
# - Prove one ObjectiveAgent can receive provider-ready chainmail context.
# - Prove context includes selected agent, parent, siblings, immediate children,
#   local state, leaf refs, packet readiness, and boundaries.
# - Prove provider requests can be built from context without a live provider.
#
# Boundary:
# - Context/request building only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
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


def prepare_protagonist_leaf_and_packet(tree):
    protagonist = find_node_by_label(tree, "Protagonist")
    agent_registry = make_objective_agent_registry()
    leaf_registry = make_objective_agent_leaf_task_registry()

    request = build_name_options_leaf_delegation_request(
        objective_node_id=protagonist.objective_node_id,
        requested_by="v5_17_2_test",
    )

    agent_registry, leaf_registry, delegation_result = (
        delegate_execute_and_consume_leaf_for_agent(
            tree=tree,
            agent_registry=agent_registry,
            leaf_registry=leaf_registry,
            request=request,
            created_at="2026-06-05T01:00:00+00:00",
            executed_at="2026-06-05T01:01:00+00:00",
            consumed_at="2026-06-05T01:02:00+00:00",
        )
    )

    assert delegation_result.delegated is True

    child_packet, child_attach = build_and_attach_child_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        child_node_id=protagonist.objective_node_id,
        created_at="2026-06-05T01:03:00+00:00",
        attached_at="2026-06-05T01:04:00+00:00",
    )

    assert child_packet.built is True
    assert child_attach.attached is True

    return agent_registry, leaf_registry, protagonist


def prepare_character_system_parent_packet(tree):
    character_system = find_node_by_label(tree, "Character System")
    agent_registry = make_objective_agent_registry()

    for label, marker in [
        ("Protagonist", "10"),
        ("Antagonist / Opposition", "11"),
        ("Supporting Cast", "12"),
    ]:
        node = find_node_by_label(tree, label)
        leaf_registry = make_objective_agent_leaf_task_registry()

        request = build_name_options_leaf_delegation_request(
            objective_node_id=node.objective_node_id,
            requested_by=f"v5_17_2_{marker}",
        )

        agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-05T01:{marker}:00+00:00",
                executed_at=f"2026-06-05T01:{marker}:10+00:00",
                consumed_at=f"2026-06-05T01:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        packet, attach = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-05T01:{marker}:30+00:00",
            attached_at=f"2026-06-05T01:{marker}:40+00:00",
        )

        assert packet.built is True
        assert attach.attached is True

    agent_registry, parent_result = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-05T01:20:00+00:00",
        completed_at="2026-06-05T01:21:00+00:00",
    )

    assert parent_result.ran is True

    packet, attach = build_and_attach_parent_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        created_at="2026-06-05T01:22:00+00:00",
        attached_at="2026-06-05T01:23:00+00:00",
    )

    assert packet.built is True
    assert attach.attached is True

    return agent_registry, character_system


def test_chainmail_context_contract_exists() -> None:
    import objective_agent_chainmail_context

    source = inspect.getsource(objective_agent_chainmail_context)

    assert (
        OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION
        == "v5_17_2_objective_agent_chainmail_context_builder"
    )
    assert "class ObjectiveAgentChainmailNodeRef" in source
    assert "class ObjectiveAgentChainmailContext" in source
    assert "class ObjectiveAgentChainmailContextBuildResult" in source
    assert "def build_objective_agent_chainmail_context" in source
    assert "def build_objective_agent_provider_request_from_chainmail_context" in source

    print("PASS: chainmail_context_contract_exists")
    print()


def test_boundary_summary_preserves_chainmail_rules() -> None:
    summary = objective_agent_chainmail_boundary_summary()
    text = "\n".join(summary)

    assert "local chainmail context" in text
    assert "full ObjectiveTree raw dump" in text
    assert "Parent agents consume immediate child-agent packets" in text
    assert "Higher/root agents consume immediate parent/workstream packets" in text
    assert "No autonomous traversal" in text

    print("PASS: boundary_summary_preserves_chainmail_rules")
    print()


def test_build_protagonist_chainmail_context_with_parent_and_siblings() -> None:
    tree = build_default_novel_objective_tree_static()
    structure_before = child_ids_snapshot(tree)

    agent_registry, leaf_registry, protagonist = prepare_protagonist_leaf_and_packet(tree)

    agent_registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        created_at="2026-06-05T01:30:00+00:00",
        bound_at="2026-06-05T01:31:00+00:00",
    )

    assert result.built is True
    assert result.context is not None
    assert result.objective_node_label == "Protagonist"
    protagonist_children = list(tree.get_children(protagonist.objective_node_id))

    assert result.parent_count == 1
    assert result.sibling_count == 2
    assert result.child_count == len(protagonist_children)
    assert result.direct_leaf_count == 1
    assert result.consumed_leaf_count == 1

    context = result.context

    assert context.objective_node_label == "Protagonist"
    assert context.parent_ref is not None
    assert context.parent_ref.label == "Character System"
    assert [ref.label for ref in context.sibling_refs] == [
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert len(context.child_refs) == len(protagonist_children)
    assert [ref.label for ref in context.child_refs] == [
        child.label
        for child in protagonist_children
    ]
    assert len(context.direct_leaf_task_refs) == 1
    assert len(context.consumed_leaf_task_refs) == 1
    assert context.selected_node_child_packet_ready is True
    assert context.selected_node_parent_packet_ready is False
    assert context.allowed_decision_types == DEFAULT_CONTEXT_ALLOWED_DECISIONS
    assert "full ObjectiveTree" in " ".join(context.boundary_summary)

    state = get_objective_agent_state_for_node(
        agent_registry,
        protagonist.objective_node_id,
    )

    assert state is not None
    assert context.agent_id == state.agent_id
    assert context.latest_agent_artifact_ref == state.latest_agent_artifact_ref

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: build_protagonist_chainmail_context_with_parent_and_siblings")
    print(format_objective_agent_chainmail_context_build_result(result))
    print()


def test_build_parent_chainmail_context_sees_immediate_child_packet_readiness() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    agent_registry, character_system = prepare_character_system_parent_packet(tree)

    agent_registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=agent_registry,
        objective_node_id=character_system.objective_node_id,
        created_at="2026-06-05T01:40:00+00:00",
        bound_at="2026-06-05T01:41:00+00:00",
    )

    assert result.built is True
    assert result.context is not None
    assert result.objective_node_label == "Character System"
    assert result.parent_count == 1
    assert result.child_count == 3

    context = result.context

    assert context.selected_node_parent_packet_ready is True
    assert context.immediate_child_packet_ready_count == 3
    assert context.immediate_child_packet_missing_count == 0
    assert [ref.label for ref in context.child_refs] == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for child_ref in context.child_refs:
        assert child_ref.packet_ready is True
        assert child_ref.packet_kind == OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_CHILD_OUTPUT
        assert child_ref.packet_summary
        assert child_ref.packet_artifact_ref

    print("PASS: build_parent_chainmail_context_sees_immediate_child_packet_readiness")
    print()


def test_build_root_chainmail_context_sees_parent_workstream_packet_readiness() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id
    agent_registry, character_system = prepare_character_system_parent_packet(tree)

    agent_registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=agent_registry,
        objective_node_id=root_id,
        created_at="2026-06-05T01:50:00+00:00",
        bound_at="2026-06-05T01:51:00+00:00",
    )

    assert result.built is True
    assert result.context is not None

    context = result.context
    root_children = list(tree.get_children(root_id))

    assert context.parent_ref is None
    assert context.sibling_refs == []
    assert len(context.child_refs) == len(root_children)
    assert context.immediate_parent_packet_ready_count == 1
    assert context.immediate_parent_packet_missing_count == len(root_children) - 1

    character_ref = [
        ref
        for ref in context.child_refs
        if ref.label == "Character System"
    ][0]

    assert character_ref.packet_ready is True
    assert character_ref.packet_kind == OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT
    assert character_ref.packet_summary
    assert character_ref.packet_artifact_ref

    print("PASS: build_root_chainmail_context_sees_parent_workstream_packet_readiness")
    print()


def test_provider_request_built_from_chainmail_context_validates() -> None:
    tree = build_default_novel_objective_tree_static()
    agent_registry, leaf_registry, protagonist = prepare_protagonist_leaf_and_packet(tree)

    agent_registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=agent_registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=[
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
        ],
        created_at="2026-06-05T02:00:00+00:00",
        bound_at="2026-06-05T02:01:00+00:00",
    )

    assert result.built is True
    assert result.context is not None

    request = build_objective_agent_provider_request_from_chainmail_context(
        context=result.context,
        request_id="v5_17_2_provider_request_protagonist",
        max_calls=1,
        max_steps=1,
        max_tokens=2000,
        temperature=0.2,
    )

    validation = validate_objective_agent_provider_request(request)

    assert request.version == OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION
    assert request.request_id == "v5_17_2_provider_request_protagonist"
    assert request.agent_id == result.context.agent_id
    assert request.objective_node_label == "Protagonist"
    assert request.allowed_decision_types == [
        OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    ]
    assert request.context_payload["context_scope"] == "chainmail_local_context"
    assert "Project Crankshaft" in request.system_prompt
    assert "Protagonist" in request.user_prompt
    assert "Allowed decision types:" in request.user_prompt
    assert validation.is_valid is True

    print("PASS: provider_request_built_from_chainmail_context_validates")
    print()


def test_chainmail_context_blocks_missing_node_without_registry_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id="missing_node",
    )

    assert result.built is False
    assert "objective_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: chainmail_context_blocks_missing_node_without_registry_mutation")
    print()


def test_chainmail_context_rejects_unsupported_allowed_decisions() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    registry, result = build_objective_agent_chainmail_context(
        tree=tree,
        registry=registry,
        objective_node_id=protagonist.objective_node_id,
        allowed_decision_types=["bad_decision"],
        created_at="2026-06-05T02:10:00+00:00",
        bound_at="2026-06-05T02:11:00+00:00",
    )

    assert result.built is False
    assert result.context is not None
    assert "unsupported_allowed_decision_types:bad_decision" in result.blocking_flags

    print("PASS: chainmail_context_rejects_unsupported_allowed_decisions")
    print()


def test_v5_17_2_preserves_architecture_boundaries() -> None:
    import objective_agent_chainmail_context

    source = inspect.getsource(objective_agent_chainmail_context)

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

    print("PASS: v5_17_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_chainmail_context_contract_exists()
    test_boundary_summary_preserves_chainmail_rules()
    test_build_protagonist_chainmail_context_with_parent_and_siblings()
    test_build_parent_chainmail_context_sees_immediate_child_packet_readiness()
    test_build_root_chainmail_context_sees_parent_workstream_packet_readiness()
    test_provider_request_built_from_chainmail_context_validates()
    test_chainmail_context_blocks_missing_node_without_registry_mutation()
    test_chainmail_context_rejects_unsupported_allowed_decisions()
    test_v5_17_2_preserves_architecture_boundaries()

    print("ALL V5.17.2 OBJECTIVEAGENT CHAINMAIL CONTEXT TESTS PASSED")