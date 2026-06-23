from __future__ import annotations

from dataclasses import replace
import inspect

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_READY,
    build_objective_agent_state_for_node,
    objective_agent_state_with_cycle_record,
)
from objective_agent_higher_bridge import (
    OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION,
    OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_MISSING,
    OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY,
    OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY,
    attach_parent_agent_output_packet_to_node_metadata,
    build_and_attach_parent_agent_output_packet_from_registry,
    build_higher_agent_input_report,
    build_parent_agent_output_packet_from_state,
    format_higher_agent_input_report,
    format_parent_agent_output_packet,
    latest_parent_agent_output_packet_from_node,
    validate_parent_agent_output_packet,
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
from objective_agent_registry import (
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.11
# PARENT-AGENT OUTPUT PACKET / HIGHER BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove completed parent/workstream ObjectiveAgent state can become a
#   higher/root-ready packet.
# - Prove parent/workstream packet metadata attaches to the existing node.
# - Prove root/higher input report gathers immediate parent/workstream packets.
# - Prove root/higher input report remains blocked until all immediate
#   parent/workstream packets are ready.
# - Preserve rule: higher/root consumes parent-agent packets, not raw
#   grandchildren, raw leaf tasks, or old synthesis artifacts.
#
# Boundary:
# - Packet/metadata/readiness bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution in this module.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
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


def prepare_character_system_parent_agent_state(tree):
    character_system = find_node_by_label(tree, "Character System")
    agent_registry = make_objective_agent_registry()

    for label, marker in [
        ("Protagonist", "00"),
        ("Antagonist / Opposition", "01"),
        ("Supporting Cast", "02"),
    ]:
        node = find_node_by_label(tree, label)
        leaf_registry = make_objective_agent_leaf_task_registry()

        request = build_name_options_leaf_delegation_request(
            objective_node_id=node.objective_node_id,
            requested_by=f"v5_16_11_{marker}",
        )

        agent_registry, leaf_registry, delegation_result = (
            delegate_execute_and_consume_leaf_for_agent(
                tree=tree,
                agent_registry=agent_registry,
                leaf_registry=leaf_registry,
                request=request,
                created_at=f"2026-06-04T20:{marker}:00+00:00",
                executed_at=f"2026-06-04T20:{marker}:10+00:00",
                consumed_at=f"2026-06-04T20:{marker}:20+00:00",
            )
        )

        assert delegation_result.delegated is True

        packet, attach_result = build_and_attach_child_agent_output_packet_from_registry(
            tree=tree,
            registry=agent_registry,
            child_node_id=node.objective_node_id,
            created_at=f"2026-06-04T20:{marker}:30+00:00",
            attached_at=f"2026-06-04T20:{marker}:40+00:00",
        )

        assert packet.built is True
        assert attach_result.attached is True

    agent_registry, parent_result = run_parent_agent_child_packet_cycle(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        started_at="2026-06-04T20:10:00+00:00",
        completed_at="2026-06-04T20:11:00+00:00",
    )

    assert parent_result.ran is True

    parent_state = get_objective_agent_state_for_node(
        agent_registry,
        character_system.objective_node_id,
    )

    assert parent_state is not None

    return agent_registry, character_system, parent_state


def make_synthetic_ready_workstream_state(tree, node, agent_id: str):
    state = build_objective_agent_state_for_node(
        node=node,
        agent_id=agent_id,
        created_at="2026-06-04T20:30:00+00:00",
    )

    artifact_ref = f"parent_agent_artifact_{node.objective_node_id}_synthetic_v5_16_11"

    state = objective_agent_state_with_cycle_record(
        state,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason="ready",
        cycle_note=f"{node.label} synthetic parent/workstream packet proof.",
        produced_artifact_refs=[artifact_ref],
        started_at="2026-06-04T20:31:00+00:00",
        completed_at="2026-06-04T20:32:00+00:00",
    )

    state = replace(
        state,
        local_state_summary=(
            f"{node.label} synthetic parent/workstream agent summary for "
            "higher/root input readiness proof."
        ),
        latest_agent_artifact_ref=artifact_ref,
        metadata={
            **dict(state.metadata),
            "consumed_child_packet_count": 1,
            "consumed_child_labels": [f"{node.label} placeholder child packet"],
            "consumed_child_artifact_refs": [
                f"child_agent_artifact_{node.objective_node_id}_synthetic"
            ],
            "synthetic_v5_16_11_readiness_fixture": True,
        },
    )

    return state


def test_higher_bridge_contract_exists() -> None:
    import objective_agent_higher_bridge

    source = inspect.getsource(objective_agent_higher_bridge)

    assert (
        OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION
        == "v5_16_11_parent_agent_output_packet_higher_input_bridge"
    )

    assert "class ObjectiveAgentParentOutputPacket" in source
    assert "class ObjectiveAgentHigherInputReport" in source
    assert "def build_parent_agent_output_packet_from_state" in source
    assert "def attach_parent_agent_output_packet_to_node_metadata" in source
    assert "def build_higher_agent_input_report" in source

    print("PASS: higher_bridge_contract_exists")
    print()


def test_build_parent_output_packet_from_character_system_state() -> None:
    tree = build_default_novel_objective_tree_static()
    agent_registry, character_system, parent_state = (
        prepare_character_system_parent_agent_state(tree)
    )

    packet = build_parent_agent_output_packet_from_state(
        agent_state=parent_state,
        created_at="2026-06-04T20:12:00+00:00",
    )

    assert packet.built is True
    assert packet.version == OBJECTIVE_AGENT_HIGHER_BRIDGE_VERSION
    assert packet.parent_agent_id == parent_state.agent_id
    assert packet.parent_node_id == character_system.objective_node_id
    assert packet.parent_node_label == "Character System"
    assert packet.higher_node_id == parent_state.parent_node_id
    assert packet.cycle_index == parent_state.cycle_index
    assert packet.latest_parent_agent_artifact_ref == (
        parent_state.latest_agent_artifact_ref
    )
    assert packet.consumed_child_packet_count == 3
    assert packet.consumed_child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert "Consumed child-agent packets from:" in packet.higher_ready_summary
    assert packet.metadata["higher_consumes_parent_agent_packet_not_raw_grandchildren"] is True
    assert packet.metadata["does_not_call_old_parent_synthesis"] is True

    assert validate_parent_agent_output_packet(packet) is True

    print("PASS: build_parent_output_packet_from_character_system_state")
    print(format_parent_agent_output_packet(packet))
    print()


def test_attach_parent_output_packet_to_workstream_node_metadata() -> None:
    tree = build_default_novel_objective_tree_static()
    structure_before = child_ids_snapshot(tree)

    agent_registry, character_system, parent_state = (
        prepare_character_system_parent_agent_state(tree)
    )

    packet = build_parent_agent_output_packet_from_state(
        agent_state=parent_state,
        created_at="2026-06-04T20:15:00+00:00",
    )

    result = attach_parent_agent_output_packet_to_node_metadata(
        tree=tree,
        parent_node_id=character_system.objective_node_id,
        packet=packet,
        attached_at="2026-06-04T20:16:00+00:00",
    )

    assert result.attached is True
    assert result.parent_node_label == "Character System"
    assert result.packet_id == packet.packet_id
    assert result.attached_packet_count == 1

    assert OBJECTIVE_AGENT_PARENT_PACKET_METADATA_KEY in character_system.metadata

    reloaded = latest_parent_agent_output_packet_from_node(character_system)

    assert reloaded is not None
    assert reloaded.packet_id == packet.packet_id
    assert reloaded.latest_parent_agent_artifact_ref == (
        packet.latest_parent_agent_artifact_ref
    )
    assert validate_parent_agent_output_packet(reloaded) is True

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: attach_parent_output_packet_to_workstream_node_metadata")
    print(result.to_dict())
    print()


def test_root_input_report_missing_until_all_workstreams_have_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id

    agent_registry, character_system, parent_state = (
        prepare_character_system_parent_agent_state(tree)
    )

    packet, attach_result = build_and_attach_parent_agent_output_packet_from_registry(
        tree=tree,
        registry=agent_registry,
        parent_node_id=character_system.objective_node_id,
        created_at="2026-06-04T20:20:00+00:00",
        attached_at="2026-06-04T20:21:00+00:00",
    )

    assert packet.built is True
    assert attach_result.attached is True

    report = build_higher_agent_input_report(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
    )

    root_children = list(tree.get_children(root_id))

    assert report.built is True
    assert report.higher_node_id == root_id
    assert report.immediate_parent_count == len(root_children)
    assert report.ready_parent_packet_count == 1
    assert report.missing_parent_packet_count == len(root_children) - 1
    assert report.ready_for_higher_agent_cycle is False
    assert report.higher_input_status == OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_MISSING
    assert "Character System" in report.ready_parent_labels
    assert report.missing_parent_labels

    print("PASS: root_input_report_missing_until_all_workstreams_have_packets")
    print(format_higher_agent_input_report(report))
    print()


def test_root_input_report_ready_when_all_immediate_workstreams_have_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    root_id = tree.root_objective_node_id
    structure_before = child_ids_snapshot(tree)

    agent_registry, character_system, parent_state = (
        prepare_character_system_parent_agent_state(tree)
    )

    root_children = list(tree.get_children(root_id))

    for child in root_children:
        child_label = child.label

        if child.objective_node_id == character_system.objective_node_id:
            packet, attach_result = build_and_attach_parent_agent_output_packet_from_registry(
                tree=tree,
                registry=agent_registry,
                parent_node_id=child.objective_node_id,
                created_at="2026-06-04T20:35:00+00:00",
                attached_at="2026-06-04T20:36:00+00:00",
            )
        else:
            synthetic_state = make_synthetic_ready_workstream_state(
                tree,
                child,
                f"agent_{child.objective_node_id}_synthetic_v5_16_11",
            )
            agent_registry = update_objective_agent_state_in_registry(
                registry=agent_registry,
                state=synthetic_state,
            )

            packet, attach_result = build_and_attach_parent_agent_output_packet_from_registry(
                tree=tree,
                registry=agent_registry,
                parent_node_id=child.objective_node_id,
                created_at="2026-06-04T20:37:00+00:00",
                attached_at="2026-06-04T20:38:00+00:00",
            )

        assert packet.built is True, child_label
        assert attach_result.attached is True, child_label

    agent_registry, root_binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=root_id,
        agent_id="agent_root_v5_16_11_higher_input",
        bind_to_node_metadata=True,
        created_at="2026-06-04T20:40:00+00:00",
        bound_at="2026-06-04T20:41:00+00:00",
    )

    assert root_binding.bound is True

    report = build_higher_agent_input_report(
        tree=tree,
        registry=agent_registry,
        higher_node_id=root_id,
    )

    assert report.built is True
    assert report.higher_agent_id == "agent_root_v5_16_11_higher_input"
    assert report.immediate_parent_count == len(root_children)
    assert report.ready_parent_packet_count == len(root_children)
    assert report.missing_parent_packet_count == 0
    assert report.ready_for_higher_agent_cycle is True
    assert report.higher_input_status == OBJECTIVE_AGENT_HIGHER_INPUT_STATUS_READY
    assert report.missing_parent_labels == []
    assert len(report.parent_packets) == len(root_children)

    ready_labels = [child.label for child in root_children]
    assert report.ready_parent_labels == ready_labels

    for packet in report.parent_packets:
        assert packet.latest_parent_agent_artifact_ref
        assert packet.higher_ready_summary
        assert packet.consumed_child_packet_count > 0

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: root_input_report_ready_when_all_immediate_workstreams_have_packets")
    print(format_higher_agent_input_report(report))
    print()


def test_parent_packet_blocks_when_parent_state_lacks_artifact() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")

    agent_registry = make_objective_agent_registry()

    agent_registry, binding = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=character_system.objective_node_id,
        agent_id="agent_character_system_missing_artifact_v5_16_11",
        bind_to_node_metadata=True,
        created_at="2026-06-04T20:50:00+00:00",
        bound_at="2026-06-04T20:51:00+00:00",
    )

    assert binding.bound is True

    state = get_objective_agent_state_for_node(
        agent_registry,
        character_system.objective_node_id,
    )

    assert state is not None

    packet = build_parent_agent_output_packet_from_state(
        agent_state=state,
        created_at="2026-06-04T20:52:00+00:00",
    )

    assert packet.built is False
    assert "missing_parent_local_state_summary" in packet.blocking_flags
    assert "missing_latest_parent_agent_artifact_ref" in packet.blocking_flags
    assert "missing_parent_agent_cycle_history" in packet.blocking_flags
    assert "missing_consumed_child_packet_count" in packet.blocking_flags
    assert validate_parent_agent_output_packet(packet) is False

    result = attach_parent_agent_output_packet_to_node_metadata(
        tree=tree,
        parent_node_id=character_system.objective_node_id,
        packet=packet,
        attached_at="2026-06-04T20:53:00+00:00",
    )

    assert result.attached is False
    assert "parent_packet_not_ready" in result.blocking_flags or result.blocking_flags

    print("PASS: parent_packet_blocks_when_parent_state_lacks_artifact")
    print(format_parent_agent_output_packet(packet))
    print()


def test_v5_16_11_preserves_architecture_boundaries() -> None:
    import objective_agent_higher_bridge

    source = inspect.getsource(objective_agent_higher_bridge)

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

    print("PASS: v5_16_11_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_higher_bridge_contract_exists()
    test_build_parent_output_packet_from_character_system_state()
    test_attach_parent_output_packet_to_workstream_node_metadata()
    test_root_input_report_missing_until_all_workstreams_have_packets()
    test_root_input_report_ready_when_all_immediate_workstreams_have_packets()
    test_parent_packet_blocks_when_parent_state_lacks_artifact()
    test_v5_16_11_preserves_architecture_boundaries()

    print("ALL V5.16.11 PARENT-AGENT OUTPUT PACKET / HIGHER BRIDGE TESTS PASSED")