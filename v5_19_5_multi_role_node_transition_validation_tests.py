from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_multi_role_transition import (
    OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
    format_multi_role_transition_report,
    run_multi_role_node_transition_validation,
    run_multi_role_node_transition_validation_by_label,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_registry import make_objective_agent_registry
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.5
# MULTI-ROLE NODE TRANSITION VALIDATION TESTS
# ============================================================
#
# What this test proves:
# - A single selected node can transition through multiple local hierarchy roles.
# - Character System can behave as:
#     parent to Protagonist / Antagonist / Supporting Cast
#     child/workstream relative to Story Outline
# - Generic V5.19 family/readiness/consumption/upward packet flow works together.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No higher/root consumption.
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


def test_multi_role_transition_contract_exists() -> None:
    import objective_agent_multi_role_transition

    source = inspect.getsource(objective_agent_multi_role_transition)

    assert (
        OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
        == "v5_19_5_multi_role_node_transition_validation"
    )
    assert "class ObjectiveAgentMultiRoleTransitionReport" in source
    assert "def run_multi_role_node_transition_validation" in source
    assert "def run_multi_role_node_transition_validation_by_label" in source
    assert "def format_multi_role_transition_report" in source

    print("PASS: multi_role_transition_contract_exists")
    print()


def test_character_system_passes_multi_role_transition_validation() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry = make_objective_agent_registry()

    registry, report = run_multi_role_node_transition_validation(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        request_id_prefix="v5_19_5_character_multi_role",
        started_at="2026-06-05T09:00:00+00:00",
        completed_at="2026-06-05T09:01:00+00:00",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
    assert report.selected_node_label == "Character System"
    assert report.selected_node_id == character_system.objective_node_id
    assert report.selected_depth >= 1
    assert report.immediate_parent_node_id
    assert report.immediate_child_count == 3

    assert report.resolved_as_parent is True
    assert report.resolved_as_child is True
    assert report.resolved_as_intermediate is True
    assert report.resolved_as_workstream is True

    assert report.can_consume_child_packets is True
    assert report.can_packetize_upward is True

    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in report.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in report.role_labels

    assert report.child_packets_prepared is True
    assert report.trusted_child_packet_count == 3
    assert report.any_node_readiness_built is True
    assert report.any_node_parent_consumption_ready is True
    assert report.any_node_parent_consumption_ran is True
    assert report.consumed_child_packet_count == 3
    assert report.parent_artifact_ref
    assert report.parent_packet_ready_summary
    assert report.upward_packet_bridged is True
    assert report.upward_packet_id
    assert report.upward_packet_summary
    assert report.upward_packet_visible_on_node is True
    assert report.node_metadata_refreshed is True
    assert report.registry_valid is True
    assert report.registry_state_count == 4
    assert report.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == report.upward_packet_id
    assert packet.parent_ready_summary == report.upward_packet_summary

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["multi_role_transition_version"] == (
        OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
    )
    assert node_payload["multi_role_transition_validated"] is True
    assert node_payload["multi_role_resolved_as_parent"] is True
    assert node_payload["multi_role_resolved_as_child"] is True
    assert node_payload["multi_role_resolved_as_intermediate"] is True
    assert node_payload["multi_role_resolved_as_workstream"] is True
    assert node_payload["multi_role_child_packets_prepared"] is True
    assert node_payload["multi_role_parent_consumption_ran"] is True
    assert node_payload["multi_role_upward_packet_bridged"] is True
    assert node_payload["multi_role_upward_packet_id"] == report.upward_packet_id

    assert report.family_resolution is not None
    assert report.multi_child_report is not None
    assert report.any_node_readiness_report is not None
    assert report.any_node_parent_consumption_report is not None
    assert report.any_node_upward_packet_report is not None

    # Important V5.19.5 boundary: multi-role validation does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_passes_multi_role_transition_validation")
    print(format_multi_role_transition_report(report))
    print()


def test_multi_role_transition_by_label_works_for_character_system() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_multi_role_node_transition_validation_by_label(
        tree=tree,
        registry=registry,
        selected_node_label="Character System",
        request_id_prefix="v5_19_5_by_label",
        started_at="2026-06-05T09:02:00+00:00",
        completed_at="2026-06-05T09:03:00+00:00",
    )

    assert report.passed is True
    assert report.selected_node_label == "Character System"
    assert report.upward_packet_bridged is True
    assert report.consumed_child_packet_count == 3

    print("PASS: multi_role_transition_by_label_works_for_character_system")
    print()


def test_multi_role_transition_blocks_terminal_child() -> None:
    tree = build_default_novel_objective_tree_static()
    supporting_cast = find_node_by_label(tree, "Supporting Cast")
    registry = make_objective_agent_registry()

    original_children = list(supporting_cast.child_objective_node_ids)
    supporting_cast.child_objective_node_ids = []

    try:
        registry, report = run_multi_role_node_transition_validation(
            tree=tree,
            registry=registry,
            selected_node_id=supporting_cast.objective_node_id,
            request_id_prefix="v5_19_5_terminal_child",
        )

        assert report.passed is False
        assert report.resolved_as_child is True
        assert report.resolved_as_parent is False
        assert report.can_packetize_upward is True
        assert report.can_consume_child_packets is False
        assert report.blocking_flags
        assert any("missing_required_role" in flag for flag in report.blocking_flags)

    finally:
        supporting_cast.child_objective_node_ids = original_children

    print("PASS: multi_role_transition_blocks_terminal_child")
    print()


def test_multi_role_transition_blocks_root_node() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    registry, report = run_multi_role_node_transition_validation(
        tree=tree,
        registry=registry,
        selected_node_id=story_outline.objective_node_id,
        request_id_prefix="v5_19_5_root_node",
    )

    assert report.passed is False
    assert report.resolved_as_parent is True
    assert report.resolved_as_child is False
    assert report.can_consume_child_packets is True
    assert report.can_packetize_upward is False
    assert report.blocking_flags
    assert any("missing_required_role" in flag for flag in report.blocking_flags)

    print("PASS: multi_role_transition_blocks_root_node")
    print()


def test_multi_role_transition_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_multi_role_node_transition_validation(
        tree=tree,
        registry=registry,
        selected_node_id="missing_node",
    )

    assert report.passed is False
    assert "selected_node_missing" in report.blocking_flags

    print("PASS: multi_role_transition_blocks_missing_node")
    print()


def test_multi_role_transition_blocks_missing_label() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, report = run_multi_role_node_transition_validation_by_label(
        tree=tree,
        registry=registry,
        selected_node_label="Missing Label",
    )

    assert report.passed is False
    assert "selected_node_label_missing" in report.blocking_flags

    print("PASS: multi_role_transition_blocks_missing_label")
    print()


def test_v5_19_5_preserves_architecture_boundaries() -> None:
    import objective_agent_multi_role_transition

    source = inspect.getsource(objective_agent_multi_role_transition)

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

    print("PASS: v5_19_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_multi_role_transition_contract_exists()
    test_character_system_passes_multi_role_transition_validation()
    test_multi_role_transition_by_label_works_for_character_system()
    test_multi_role_transition_blocks_terminal_child()
    test_multi_role_transition_blocks_root_node()
    test_multi_role_transition_blocks_missing_node()
    test_multi_role_transition_blocks_missing_label()
    test_v5_19_5_preserves_architecture_boundaries()

    print("ALL V5.19.5 MULTI-ROLE NODE TRANSITION VALIDATION TESTS PASSED")