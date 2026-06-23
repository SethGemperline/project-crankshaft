from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_leaf_request_bridge import OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_policy_packet_bridge import OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
from objective_agent_v5_17_freeze import (
    OBJECTIVE_AGENT_V5_17_FREEZE_VERSION,
    build_objective_agent_v5_17_module_inventory,
    format_objective_agent_v5_17_freeze_report,
    objective_agent_v5_17_boundary_summary,
    run_objective_agent_v5_17_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.17.10
# OBJECTIVEAGENT BEHAVIOR INTELLIGENCE FREEZE TESTS
# ============================================================
#
# Purpose:
# - Prove V5.17 behavior intelligence stack has a freeze validation report.
# - Prove provider-neutral behavior can realize a leaf request.
# - Prove trusted provider behavior can become a parent-readable child packet.
# - Prove V5.17 remains backend-only and local/deterministic by default.
#
# Boundary:
# - Freeze/readiness validation only.
# - No live AI/provider calls.
# - No network calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent agent execution.
# - No parent/root synthesis generation.
# - No autonomous traversal.
# - No Artificial Judgment routing/control.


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


def test_v5_17_freeze_contract_exists() -> None:
    import objective_agent_v5_17_freeze

    source = inspect.getsource(objective_agent_v5_17_freeze)

    assert (
        OBJECTIVE_AGENT_V5_17_FREEZE_VERSION
        == "v5_17_10_objective_agent_behavior_intelligence_freeze_validation"
    )
    assert "class ObjectiveAgentV517ModuleRecord" in source
    assert "class ObjectiveAgentV517FreezeReport" in source
    assert "def build_objective_agent_v5_17_module_inventory" in source
    assert "def run_objective_agent_v5_17_freeze_validation" in source
    assert "def format_objective_agent_v5_17_freeze_report" in source

    print("PASS: v5_17_freeze_contract_exists")
    print()


def test_v5_17_module_inventory_lists_behavior_intelligence_components() -> None:
    inventory = build_objective_agent_v5_17_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]

    assert len(inventory) == 9
    assert "V5.17.1" in labels
    assert "V5.17.9" in labels
    assert "objective_agent_provider_contract.py" in modules
    assert "objective_agent_chainmail_context.py" in modules
    assert "objective_agent_provider_runtime.py" in modules
    assert "objective_agent_behavior_cycle.py" in modules
    assert "objective_agent_decision_policy.py" in modules
    assert "objective_agent_leaf_request_bridge.py" in modules
    assert "objective_agent_self_check.py" in modules
    assert "objective_agent_policy_checked_cycle.py" in modules
    assert "objective_agent_policy_packet_bridge.py" in modules

    print("PASS: v5_17_module_inventory_lists_behavior_intelligence_components")
    print()


def test_v5_17_boundary_summary_states_backend_only_local_first_rules() -> None:
    summary = objective_agent_v5_17_boundary_summary()
    text = "\n".join(summary)

    assert "provider-neutral contracts" in text
    assert "deterministic/local provider behavior" in text
    assert "No live AI/provider call" in text
    assert "No network call" in text
    assert "advisory until self-check and policy gates pass" in text
    assert "pending leaf records but are not executed" in text
    assert "Trusted child packets are attached" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_17_boundary_summary_states_backend_only_local_first_rules")
    print()


def test_v5_17_freeze_validation_realizes_leaf_and_bridges_trusted_packet() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)

    agent_registry, leaf_registry, report = run_objective_agent_v5_17_freeze_validation(
        tree=tree,
        target_node_label="Protagonist",
    )

    print(format_objective_agent_v5_17_freeze_report(report))
    print()

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_17_FREEZE_VERSION
    assert report.target_node_label == "Protagonist"
    assert report.target_node_id == protagonist.objective_node_id

    assert report.provider_contract_present is True
    assert report.chainmail_context_present is True
    assert report.provider_runtime_present is True
    assert report.behavior_cycle_present is True
    assert report.decision_policy_present is True
    assert report.leaf_request_bridge_present is True
    assert report.self_check_present is True
    assert report.policy_checked_cycle_present is True
    assert report.policy_packet_bridge_present is True

    assert report.leaf_request_realized is True
    assert report.realized_leaf_count == 1
    assert report.leaf_registry_task_count == 1
    assert report.trusted_child_packet_bridged is True
    assert report.child_packet_id
    assert report.child_packet_parent_ready_summary
    assert report.latest_packet_visible_on_node is True
    assert report.node_metadata_refreshed is True
    assert report.registry_valid is True
    assert report.registry_state_count >= 1
    assert report.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(protagonist)

    assert packet is not None
    assert packet.packet_id == report.child_packet_id
    assert packet.parent_ready_summary == report.child_packet_parent_ready_summary

    node_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["leaf_request_bridge_version"] == (
        OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
    )
    assert node_payload["policy_packet_bridge_version"] == (
        OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
    )
    assert node_payload["policy_packet_id"] == report.child_packet_id

    assert len(agent_registry.states_by_node_id) >= 1
    assert len(leaf_registry.leaf_tasks_by_id) == 1

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_17_freeze_validation_realizes_leaf_and_bridges_trusted_packet")
    print(format_objective_agent_v5_17_freeze_report(report))
    print()


def test_v5_17_freeze_validation_blocks_missing_tree() -> None:
    agent_registry, leaf_registry, report = run_objective_agent_v5_17_freeze_validation(
        tree=None,
        target_node_label="Protagonist",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 9
    assert agent_registry.states_by_node_id == {}
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: v5_17_freeze_validation_blocks_missing_tree")
    print()


def test_v5_17_freeze_validation_blocks_missing_target_node() -> None:
    tree = build_default_novel_objective_tree_static()

    agent_registry, leaf_registry, report = run_objective_agent_v5_17_freeze_validation(
        tree=tree,
        target_node_label="Missing Node",
    )

    assert report.passed is False
    assert "target_node_missing" in report.blocking_flags
    assert agent_registry.states_by_node_id == {}
    assert leaf_registry.leaf_tasks_by_id == {}

    print("PASS: v5_17_freeze_validation_blocks_missing_target_node")
    print()


def test_v5_17_10_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_17_freeze

    source = inspect.getsource(objective_agent_v5_17_freeze)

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

    print("PASS: v5_17_10_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_17_freeze_contract_exists()
    test_v5_17_module_inventory_lists_behavior_intelligence_components()
    test_v5_17_boundary_summary_states_backend_only_local_first_rules()
    test_v5_17_freeze_validation_realizes_leaf_and_bridges_trusted_packet()
    test_v5_17_freeze_validation_blocks_missing_tree()
    test_v5_17_freeze_validation_blocks_missing_target_node()
    test_v5_17_10_preserves_architecture_boundaries()

    print("ALL V5.17.10 OBJECTIVEAGENT BEHAVIOR INTELLIGENCE FREEZE TESTS PASSED")