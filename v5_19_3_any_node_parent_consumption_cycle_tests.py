from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_STATUS_READY
from objective_agent_any_node_parent_consumption import (
    OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
    format_any_node_parent_consumption_report,
    run_any_node_parent_consumption_cycle,
)
from objective_agent_multi_child_runner import (
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.3
# ANY-NODE PARENT CONSUMPTION CYCLE TESTS
# ============================================================
#
# What this test proves:
# - Any selected node with ready immediate child packets can run parent
#   consumption through generic V5.19 readiness.
# - Character System can still consume its child packets through this generic
#   any-node wrapper.
# - A selected node that is not ready blocks cleanly.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No upward packet bridge in this slice.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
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


def test_any_node_parent_consumption_contract_exists() -> None:
    import objective_agent_any_node_parent_consumption

    source = inspect.getsource(objective_agent_any_node_parent_consumption)

    assert (
        OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
        == "v5_19_3_any_node_parent_consumption_cycle"
    )
    assert "class ObjectiveAgentAnyNodeParentConsumptionReport" in source
    assert "def run_any_node_parent_consumption_cycle" in source
    assert "def format_any_node_parent_consumption_report" in source

    print("PASS: any_node_parent_consumption_contract_exists")
    print()


def test_character_system_any_node_parent_consumption_runs_after_child_packets_ready() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, child_run = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_19_3_character_children",
        started_at="2026-06-05T08:20:00+00:00",
        completed_at="2026-06-05T08:21:00+00:00",
    )

    assert child_run.ran is True

    registry, report = run_any_node_parent_consumption_cycle(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id="v5_19_3_character_any_node_consumption",
        started_at="2026-06-05T08:22:00+00:00",
        completed_at="2026-06-05T08:23:00+00:00",
    )

    assert report.ran is True
    assert report.version == OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
    assert report.selected_node_label == "Character System"
    assert report.family_resolved is True
    assert report.node_has_children is True
    assert report.node_can_consume_child_packets is True
    assert report.node_can_packetize_upward is True
    assert report.readiness_built is True
    assert report.any_node_parent_consumption_ready is True
    assert report.immediate_child_count == 3
    assert report.ready_child_count == 3
    assert report.parent_consumption_cycle_ran is True
    assert report.consumed_child_packet_count == 3
    assert len(report.consumed_child_packet_ids) == 3
    assert len(report.consumed_child_node_ids) == 3
    assert report.latest_parent_artifact_ref
    assert report.parent_state_summary
    assert report.parent_packet_ready_summary
    assert report.registry_valid is True
    assert report.blocking_flags == []

    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in report.role_labels

    assert report.any_node_readiness_report is not None
    assert report.parent_consumption_result is not None
    assert report.parent_consumption_result.ran is True

    state = get_objective_agent_state_for_node(
        registry,
        character_system.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_READY
    assert state.latest_agent_artifact_ref == report.latest_parent_artifact_ref
    assert state.metadata["parent_consumed_child_packet_count"] == 3

    # Important V5.19.3 boundary: any-node consumption does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_any_node_parent_consumption_runs_after_child_packets_ready")
    print(format_any_node_parent_consumption_report(report))
    print()


def test_any_node_parent_consumption_can_prepare_missing_child_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, report = run_any_node_parent_consumption_cycle(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id="v5_19_3_prepare_missing_children",
        prepare_missing_child_packets=True,
        started_at="2026-06-05T08:24:00+00:00",
        completed_at="2026-06-05T08:25:00+00:00",
    )

    assert report.ran is True
    assert report.parent_consumption_cycle_ran is True
    assert report.consumed_child_packet_count == 3
    assert report.latest_parent_artifact_ref
    assert report.registry_state_count == 4

    print("PASS: any_node_parent_consumption_can_prepare_missing_child_packets")
    print()


def test_any_node_parent_consumption_blocks_when_child_packets_missing() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, report = run_any_node_parent_consumption_cycle(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id="v5_19_3_missing_child_packets",
        started_at="2026-06-05T08:26:00+00:00",
        completed_at="2026-06-05T08:27:00+00:00",
    )

    assert report.ran is False
    assert report.family_resolved is True
    assert report.node_has_children is True
    assert report.readiness_built is True
    assert report.any_node_parent_consumption_ready is False
    assert report.parent_consumption_cycle_ran is False
    assert report.blocking_flags
    assert any("child_missing_packet" in flag for flag in report.blocking_flags)

    print("PASS: any_node_parent_consumption_blocks_when_child_packets_missing")
    print()


def test_any_node_parent_consumption_blocks_node_without_children() -> None:
    tree = build_default_novel_objective_tree_static()
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    registry = make_objective_agent_registry()

    original_children = list(supporting_cast.child_objective_node_ids)
    supporting_cast.child_objective_node_ids = []

    try:
        registry, report = run_any_node_parent_consumption_cycle(
            tree=tree,
            registry=registry,
            selected_node_id=supporting_cast.objective_node_id,
            request_id="v5_19_3_no_children",
        )

        assert report.ran is False
        assert report.family_resolved is True
        assert report.node_has_children is False
        assert "selected_node_has_no_immediate_children" in report.blocking_flags

    finally:
        supporting_cast.child_objective_node_ids = original_children

    print("PASS: any_node_parent_consumption_blocks_node_without_children")
    print()


def test_any_node_parent_consumption_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_any_node_parent_consumption_cycle(
        tree=tree,
        registry=registry,
        selected_node_id="missing_node",
    )

    assert report.ran is False
    assert report.family_resolved is False
    assert "selected_node_missing" in report.blocking_flags

    print("PASS: any_node_parent_consumption_blocks_missing_node")
    print()


def test_v5_19_3_preserves_architecture_boundaries() -> None:
    import objective_agent_any_node_parent_consumption

    source = inspect.getsource(objective_agent_any_node_parent_consumption)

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
        "run_parent_agent_child_packet_cycle(",
        "cosine_similarity",
        "from embedding",
        "import embedding",
        "get_embedding",
        "build_embedding",
        "import requests",
        "from requests",
        "requests.get(",
        "requests.post(",
        "requests.request(",
        "urllib",
        "httpx",
        "aiohttp",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_19_3_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_any_node_parent_consumption_contract_exists()
    test_character_system_any_node_parent_consumption_runs_after_child_packets_ready()
    test_any_node_parent_consumption_can_prepare_missing_child_packets()
    test_any_node_parent_consumption_blocks_when_child_packets_missing()
    test_any_node_parent_consumption_blocks_node_without_children()
    test_any_node_parent_consumption_blocks_missing_node()
    test_v5_19_3_preserves_architecture_boundaries()

    print("ALL V5.19.3 ANY-NODE PARENT CONSUMPTION CYCLE TESTS PASSED")