from __future__ import annotations

import inspect

from objective_agent_any_node_child_readiness import (
    OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
    build_any_node_child_readiness_report,
    format_any_node_child_readiness_report,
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
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.2
# ANY-NODE CHILD READINESS SCANNER TESTS
# ============================================================
#
# What this test proves:
# - Any selected node with children can run child-packet readiness through the
#   generic V5.19.1 family resolver.
# - Character System can still scan its child packet readiness.
# - Story Outline can be treated as a generic higher/root-ish parent with
#   immediate workstream children, even before those workstream packets exist.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No packet generation in the scanner itself.
# - No parent consumption.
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


def test_any_node_child_readiness_contract_exists() -> None:
    import objective_agent_any_node_child_readiness

    source = inspect.getsource(objective_agent_any_node_child_readiness)

    assert (
        OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
        == "v5_19_2_any_node_child_readiness_scanner"
    )
    assert "class ObjectiveAgentAnyNodeChildReadinessReport" in source
    assert "def build_any_node_child_readiness_report" in source
    assert "def format_any_node_child_readiness_report" in source

    print("PASS: any_node_child_readiness_contract_exists")
    print()


def test_character_system_any_node_readiness_ready_after_child_packets() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, run_report = run_trusted_packet_bridge_for_immediate_children(
        tree=tree,
        registry=registry,
        parent_node_id=character_system.objective_node_id,
        request_id_prefix="v5_19_2_character_children",
        started_at="2026-06-05T08:00:00+00:00",
        completed_at="2026-06-05T08:01:00+00:00",
    )

    assert run_report.ran is True

    report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        built_at="2026-06-05T08:02:00+00:00",
    )

    assert report.built is True
    assert report.version == OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
    assert report.selected_node_label == "Character System"
    assert report.family_resolved is True
    assert report.node_has_children is True
    assert report.node_can_consume_child_packets is True
    assert report.node_can_packetize_upward is True
    assert report.immediate_child_count == 3
    assert report.ready_child_count == 3
    assert report.missing_child_count == 0
    assert report.blocked_child_count == 0
    assert report.unknown_child_count == 0
    assert report.all_children_ready is True
    assert report.any_node_parent_consumption_ready is True
    assert report.registry_valid is True
    assert report.registry_state_count == 3
    assert report.blocking_flags == []

    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in report.role_labels

    assert report.family_resolution is not None
    assert report.child_readiness_report is not None
    assert report.child_readiness_report.parent_consumption_ready is True

    assert set(report.ready_child_node_ids) == set(
        character_system.child_objective_node_ids
    )

    # Important V5.19.2 boundary: readiness scanning is read-only.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_any_node_readiness_ready_after_child_packets")
    print(format_any_node_child_readiness_report(report))
    print()


def test_character_system_any_node_readiness_detects_missing_packets_before_runner() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        built_at="2026-06-05T08:03:00+00:00",
    )

    assert report.built is True
    assert report.family_resolved is True
    assert report.node_has_children is True
    assert report.node_can_consume_child_packets is True
    assert report.immediate_child_count == 3
    assert report.ready_child_count == 0
    assert report.missing_child_count == 3
    assert report.all_children_ready is False
    assert report.any_node_parent_consumption_ready is False
    assert len(report.missing_child_node_ids) == 3
    assert report.blocking_flags
    assert any("child_missing_packet" in flag for flag in report.blocking_flags)

    print("PASS: character_system_any_node_readiness_detects_missing_packets_before_runner")
    print()


def test_story_outline_any_node_readiness_scans_workstream_children() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id=story_outline.objective_node_id,
        built_at="2026-06-05T08:04:00+00:00",
    )

    assert report.built is True
    assert report.selected_node_label == "Story Outline"
    assert report.family_resolved is True
    assert report.node_has_children is True
    assert report.node_can_consume_child_packets is True
    assert report.immediate_child_count >= 1
    assert report.ready_child_count == 0
    assert report.missing_child_count == report.immediate_child_count
    assert report.any_node_parent_consumption_ready is False
    assert report.child_readiness_report is not None
    assert len(report.missing_child_node_ids) == report.immediate_child_count

    print("PASS: story_outline_any_node_readiness_scans_workstream_children")
    print()


def test_any_node_child_readiness_blocks_node_without_children() -> None:
    tree = build_default_novel_objective_tree_static()
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    registry = make_objective_agent_registry()

    # Supporting Cast is expected to be no-child in the current demo. If the demo
    # later grows children under it, temporarily clear only this selected node.
    original_children = list(supporting_cast.child_objective_node_ids)
    supporting_cast.child_objective_node_ids = []

    try:
        report = build_any_node_child_readiness_report(
            tree=tree,
            registry=registry,
            selected_node_id=supporting_cast.objective_node_id,
            built_at="2026-06-05T08:05:00+00:00",
        )

        assert report.built is False
        assert report.family_resolved is True
        assert report.node_has_children is False
        assert "selected_node_has_no_immediate_children" in report.blocking_flags

    finally:
        supporting_cast.child_objective_node_ids = original_children

    print("PASS: any_node_child_readiness_blocks_node_without_children")
    print()


def test_any_node_child_readiness_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    report = build_any_node_child_readiness_report(
        tree=tree,
        registry=registry,
        selected_node_id="missing_node",
    )

    assert report.built is False
    assert report.family_resolved is False
    assert "selected_node_missing" in report.blocking_flags

    print("PASS: any_node_child_readiness_blocks_missing_node")
    print()


def test_any_node_child_readiness_blocks_missing_tree() -> None:
    registry = make_objective_agent_registry()

    report = build_any_node_child_readiness_report(
        tree=None,
        registry=registry,
        selected_node_id="anything",
    )

    assert report.built is False
    assert report.family_resolved is False
    assert "missing_objective_tree" in report.blocking_flags

    print("PASS: any_node_child_readiness_blocks_missing_tree")
    print()


def test_v5_19_2_preserves_architecture_boundaries() -> None:
    import objective_agent_any_node_child_readiness

    source = inspect.getsource(objective_agent_any_node_child_readiness)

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

    print("PASS: v5_19_2_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_any_node_child_readiness_contract_exists()
    test_character_system_any_node_readiness_ready_after_child_packets()
    test_character_system_any_node_readiness_detects_missing_packets_before_runner()
    test_story_outline_any_node_readiness_scans_workstream_children()
    test_any_node_child_readiness_blocks_node_without_children()
    test_any_node_child_readiness_blocks_missing_node()
    test_any_node_child_readiness_blocks_missing_tree()
    test_v5_19_2_preserves_architecture_boundaries()

    print("ALL V5.19.2 ANY-NODE CHILD READINESS SCANNER TESTS PASSED")