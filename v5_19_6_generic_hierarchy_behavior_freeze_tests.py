from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_any_node_child_readiness import (
    OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION,
)
from objective_agent_any_node_parent_consumption import (
    OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION,
)
from objective_agent_any_node_upward_packet import (
    OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION,
)
from objective_agent_multi_role_transition import (
    OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION,
)
from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_v5_19_freeze import (
    OBJECTIVE_AGENT_V5_19_FREEZE_VERSION,
    build_objective_agent_v5_19_module_inventory,
    format_objective_agent_v5_19_freeze_report,
    objective_agent_v5_19_boundary_summary,
    run_objective_agent_v5_19_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.6
# GENERIC HIERARCHY BEHAVIOR FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.19 has a complete generic hierarchy behavior freeze validator.
# - Character System is only the demo target; the behavior pattern is generic.
# - The selected intermediate node resolves family, consumes children, and
#   packetizes upward through any-node wrappers.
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


def test_v5_19_freeze_contract_exists() -> None:
    import objective_agent_v5_19_freeze

    source = inspect.getsource(objective_agent_v5_19_freeze)

    assert (
        OBJECTIVE_AGENT_V5_19_FREEZE_VERSION
        == "v5_19_6_generic_hierarchy_behavior_freeze"
    )
    assert "class ObjectiveAgentV519ModuleRecord" in source
    assert "class ObjectiveAgentV519FreezeReport" in source
    assert "def build_objective_agent_v5_19_module_inventory" in source
    assert "def run_objective_agent_v5_19_freeze_validation" in source
    assert "def format_objective_agent_v5_19_freeze_report" in source

    print("PASS: v5_19_freeze_contract_exists")
    print()


def test_v5_19_module_inventory_lists_generic_hierarchy_components() -> None:
    inventory = build_objective_agent_v5_19_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]

    assert len(inventory) == 5
    assert "V5.19.1" in labels
    assert "V5.19.5" in labels
    assert "objective_agent_node_family_resolver.py" in modules
    assert "objective_agent_any_node_child_readiness.py" in modules
    assert "objective_agent_any_node_parent_consumption.py" in modules
    assert "objective_agent_any_node_upward_packet.py" in modules
    assert "objective_agent_multi_role_transition.py" in modules

    print("PASS: v5_19_module_inventory_lists_generic_hierarchy_components")
    print()


def test_v5_19_boundary_summary_states_generic_hierarchy_rules() -> None:
    summary = objective_agent_v5_19_boundary_summary()
    text = "\n".join(summary)

    assert "generalizes V5.18" in text
    assert "role is relational" in text
    assert "parent relative to its immediate children" in text
    assert "child/workstream relative to its immediate parent" in text
    assert "consume child packets and packetize upward" in text
    assert "immediate family only" in text
    assert "does not scrape grandchildren" in text
    assert "does not gather raw descendant leaf task internals" in text
    assert "No higher/root consumption" in text
    assert "No live AI/provider call" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_19_boundary_summary_states_generic_hierarchy_rules")
    print()


def test_v5_19_freeze_validation_runs_generic_hierarchy_behavior() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry, report = run_objective_agent_v5_19_freeze_validation(
        tree=tree,
        selected_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_19_FREEZE_VERSION
    assert report.selected_node_label == "Character System"
    assert report.selected_node_id == character_system.objective_node_id

    assert report.node_family_resolver_present is True
    assert report.any_node_child_readiness_present is True
    assert report.any_node_parent_consumption_present is True
    assert report.any_node_upward_packet_present is True
    assert report.multi_role_transition_present is True

    assert report.family_resolved is True
    assert report.selected_depth >= 1
    assert report.immediate_parent_node_id
    assert report.immediate_child_count == 3
    assert report.sibling_count >= 0

    assert report.resolved_as_parent is True
    assert report.resolved_as_child is True
    assert report.resolved_as_intermediate is True
    assert report.resolved_as_workstream is True

    assert report.can_consume_child_packets is True
    assert report.can_packetize_upward is True
    assert report.can_receive_downhill_questions is True
    assert report.can_send_downhill_questions is True

    assert report.multi_role_transition_passed is True
    assert report.child_packets_prepared is True
    assert report.trusted_child_packet_count == 3
    assert report.parent_consumption_ran is True
    assert report.consumed_child_packet_count == 3
    assert report.upward_packet_bridged is True
    assert report.upward_packet_id
    assert report.upward_packet_visible_on_node is True
    assert report.node_metadata_refreshed is True
    assert report.registry_valid is True
    assert report.registry_state_count == 4
    assert report.module_count == 5
    assert report.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == report.upward_packet_id

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["v5_19_freeze_version"] == (
        OBJECTIVE_AGENT_V5_19_FREEZE_VERSION
    )
    assert node_payload["v5_19_freeze_validated"] is True
    assert node_payload["node_family_resolver_version"] == (
        OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
    )
    assert node_payload["any_node_child_readiness_version"] == (
        OBJECTIVE_AGENT_ANY_NODE_CHILD_READINESS_VERSION
    )
    assert node_payload["any_node_parent_consumption_version"] == (
        OBJECTIVE_AGENT_ANY_NODE_PARENT_CONSUMPTION_VERSION
    )
    assert node_payload["any_node_upward_packet_version"] == (
        OBJECTIVE_AGENT_ANY_NODE_UPWARD_PACKET_VERSION
    )
    assert node_payload["multi_role_transition_version"] == (
        OBJECTIVE_AGENT_MULTI_ROLE_TRANSITION_VERSION
    )
    assert node_payload["v5_19_family_resolved"] is True
    assert node_payload["v5_19_resolved_as_parent"] is True
    assert node_payload["v5_19_resolved_as_child"] is True
    assert node_payload["v5_19_resolved_as_intermediate"] is True
    assert node_payload["v5_19_resolved_as_workstream"] is True
    assert node_payload["v5_19_multi_role_transition_passed"] is True
    assert node_payload["v5_19_upward_packet_bridged"] is True
    assert node_payload["v5_19_upward_packet_id"] == report.upward_packet_id

    assert report.family_resolution is not None
    assert report.multi_role_transition_report is not None
    assert report.multi_role_transition_report.passed is True

    # Important V5.19.6 boundary: generic hierarchy freeze does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_19_freeze_validation_runs_generic_hierarchy_behavior")
    print(format_objective_agent_v5_19_freeze_report(report))
    print()


def test_v5_19_freeze_validation_blocks_missing_tree() -> None:
    registry, report = run_objective_agent_v5_19_freeze_validation(
        tree=None,
        selected_node_label="Character System",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_19_freeze_validation_blocks_missing_tree")
    print()


def test_v5_19_freeze_validation_blocks_missing_selected_node() -> None:
    tree = build_default_novel_objective_tree_static()

    registry, report = run_objective_agent_v5_19_freeze_validation(
        tree=tree,
        selected_node_label="Missing Node",
    )

    assert report.passed is False
    assert "selected_node_missing" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_19_freeze_validation_blocks_missing_selected_node")
    print()


def test_v5_19_6_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_19_freeze

    source = inspect.getsource(objective_agent_v5_19_freeze)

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

    print("PASS: v5_19_6_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_19_freeze_contract_exists()
    test_v5_19_module_inventory_lists_generic_hierarchy_components()
    test_v5_19_boundary_summary_states_generic_hierarchy_rules()
    test_v5_19_freeze_validation_runs_generic_hierarchy_behavior()
    test_v5_19_freeze_validation_blocks_missing_tree()
    test_v5_19_freeze_validation_blocks_missing_selected_node()
    test_v5_19_6_preserves_architecture_boundaries()

    print("ALL V5.19.6 GENERIC HIERARCHY BEHAVIOR FREEZE TESTS PASSED")