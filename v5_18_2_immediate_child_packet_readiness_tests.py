from __future__ import annotations

import inspect

from objective_agent_child_readiness import (
    OBJECTIVE_AGENT_CHILD_READINESS_STATUS_MISSING_PACKET,
    OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY,
    OBJECTIVE_AGENT_CHILD_READINESS_VERSION,
    build_immediate_child_packet_readiness_report,
    build_immediate_child_readiness_record,
    build_parent_consumption_summary_from_child_records,
    format_immediate_child_packet_readiness_report,
)
from objective_agent_multi_child_runner import (
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_policy_packet_bridge import (
    OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
)
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.2
# IMMEDIATE CHILD PACKET READINESS TESTS
# ============================================================
#
# What this test proves:
# - A parent can inspect immediate child packet readiness.
# - Character System can see Protagonist, Antagonist / Opposition, and
#   Supporting Cast as ready after V5.18.1 child packet preparation.
# - Parent consumption still does not run here.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent consumption yet.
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


def test_child_readiness_contract_exists() -> None:
    import objective_agent_child_readiness

    source = inspect.getsource(objective_agent_child_readiness)

    assert (
        OBJECTIVE_AGENT_CHILD_READINESS_VERSION
        == "v5_18_2_immediate_child_packet_readiness_aggregator"
    )
    assert "class ObjectiveAgentImmediateChildReadinessRecord" in source
    assert "class ObjectiveAgentImmediateChildReadinessReport" in source
    assert "def build_immediate_child_readiness_record" in source
    assert "def build_immediate_child_packet_readiness_report" in source
    assert "def format_immediate_child_packet_readiness_report" in source

    print("PASS: child_readiness_contract_exists")
    print()


def test_readiness_report_detects_missing_child_packets_before_runner() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    report = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        built_at="2026-06-05T06:20:00+00:00",
    )

    assert report.built is True
    assert report.parent_node_label == "Character System"
    assert report.immediate_child_count == 3
    assert report.ready_child_count == 0
    assert report.missing_child_count == 3
    assert report.blocked_child_count == 0
    assert report.unknown_child_count == 0
    assert report.all_children_ready is False
    assert report.parent_consumption_ready is False
    assert len(report.missing_child_node_ids) == 3
    assert report.ready_child_node_ids == []
    assert report.blocking_flags

    for record in report.child_records:
        assert record.has_packet is False
        assert record.packet_ready is False
        assert record.trusted_packet is False
        assert record.readiness_status == (
            OBJECTIVE_AGENT_CHILD_READINESS_STATUS_MISSING_PACKET
        )
        assert "child_missing_packet" in record.blocking_flags

    print("PASS: readiness_report_detects_missing_child_packets_before_runner")
    print()


def test_readiness_report_after_multi_child_runner_marks_all_children_ready() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, run_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_2_prepare_children",
        started_at="2026-06-05T06:21:00+00:00",
        completed_at="2026-06-05T06:22:00+00:00",
    )

    assert run_report.ran is True

    readiness = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        built_at="2026-06-05T06:23:00+00:00",
    )

    assert readiness.built is True
    assert readiness.version == OBJECTIVE_AGENT_CHILD_READINESS_VERSION
    assert readiness.parent_node_label == "Character System"
    assert readiness.immediate_child_count == 3
    assert readiness.ready_child_count == 3
    assert readiness.missing_child_count == 0
    assert readiness.blocked_child_count == 0
    assert readiness.unknown_child_count == 0
    assert readiness.all_children_ready is True
    assert readiness.parent_consumption_ready is True
    assert readiness.registry_valid is True
    assert readiness.registry_state_count == 3
    assert readiness.blocking_flags == []
    assert len(readiness.ready_child_node_ids) == 3
    assert set(readiness.ready_child_node_ids) == set(
        character_system.child_objective_node_ids
    )

    labels = [record.child_node_label for record in readiness.child_records]

    assert labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    for record in readiness.child_records:
        assert record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY
        assert record.has_packet is True
        assert record.packet_ready is True
        assert record.trusted_packet is True
        assert record.packet_id
        assert record.parent_ready_summary
        assert record.latest_agent_artifact_ref
        assert record.agent_state_present is True
        assert record.agent_id
        assert record.agent_cycle_index == 1
        assert record.policy_packet_bridge_version == (
            OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
        )
        assert record.policy_packet_attached is True

    assert "Character System has 3 ready immediate child packet(s)." in (
        readiness.parent_consumption_summary
    )
    assert "Protagonist" in readiness.parent_consumption_summary
    assert "Antagonist / Opposition" in readiness.parent_consumption_summary
    assert "Supporting Cast" in readiness.parent_consumption_summary

    # Important V5.18.2 boundary: readiness scanning does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: readiness_report_after_multi_child_runner_marks_all_children_ready")
    print(format_immediate_child_packet_readiness_report(readiness))
    print()


def test_child_readiness_record_preserves_packet_summary() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist_id = character_system.child_objective_node_ids[0]

    registry = make_objective_agent_registry()

    registry, run_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_2_record_preserve",
    )

    assert run_report.ran is True

    record = build_immediate_child_readiness_record(
        tree=tree,
        registry=registry,
        child_node_id=protagonist_id,
    )

    assert record.child_node_label == "Protagonist"
    assert record.readiness_status == OBJECTIVE_AGENT_CHILD_READINESS_STATUS_READY
    assert record.packet_id
    assert record.parent_ready_summary
    assert record.latest_agent_artifact_ref
    assert record.agent_state_present is True
    assert record.policy_packet_bridge_version == (
        OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    )

    print("PASS: child_readiness_record_preserves_packet_summary")
    print()


def test_parent_consumption_summary_uses_ready_records_only() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, run_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_18_2_summary_ready_records",
    )

    assert run_report.ran is True

    readiness = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
    )

    summary = build_parent_consumption_summary_from_child_records(
        parent_node_label="Character System",
        child_records=readiness.child_records,
    )

    assert "Character System has 3 ready immediate child packet(s)." in summary
    assert "Protagonist" in summary
    assert "Antagonist / Opposition" in summary
    assert "Supporting Cast" in summary
    assert "Latest artifact:" in summary

    print("PASS: parent_consumption_summary_uses_ready_records_only")
    print()


def test_child_readiness_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    report = build_immediate_child_packet_readiness_report(
        tree=tree,
        registry=registry,
        parent_node_id="missing_parent",
    )

    assert report.built is False
    assert "parent_node_missing" in report.blocking_flags

    print("PASS: child_readiness_blocks_missing_parent_node")
    print()


def test_child_readiness_blocks_parent_with_no_immediate_children() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    registry = make_objective_agent_registry()

    original_children = list(protagonist.child_objective_node_ids)
    protagonist.child_objective_node_ids = []

    try:
        report = build_immediate_child_packet_readiness_report(
            tree=tree,
            registry=registry,
            parent_node_id=protagonist.objective_node_id,
        )

        assert report.built is False
        assert "parent_has_no_immediate_children" in report.blocking_flags

    finally:
        protagonist.child_objective_node_ids = original_children

    print("PASS: child_readiness_blocks_parent_with_no_immediate_children")
    print()


def test_v5_18_2_preserves_architecture_boundaries() -> None:
    import objective_agent_child_readiness

    source = inspect.getsource(objective_agent_child_readiness)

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

    print("PASS: v5_18_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_child_readiness_contract_exists()
    test_readiness_report_detects_missing_child_packets_before_runner()
    test_readiness_report_after_multi_child_runner_marks_all_children_ready()
    test_child_readiness_record_preserves_packet_summary()
    test_parent_consumption_summary_uses_ready_records_only()
    test_child_readiness_blocks_missing_parent_node()
    test_child_readiness_blocks_parent_with_no_immediate_children()
    test_v5_18_2_preserves_architecture_boundaries()

    print("ALL V5.18.2 IMMEDIATE CHILD PACKET READINESS TESTS PASSED")