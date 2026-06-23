from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_child_readiness import OBJECTIVE_AGENT_CHILD_READINESS_VERSION
from objective_agent_multi_child_runner import OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_parent_consumption import OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
from objective_agent_parent_consumption_cycle import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
)
from objective_agent_parent_packet_bridge import (
    OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION,
)
from objective_agent_v5_18_freeze import (
    OBJECTIVE_AGENT_V5_18_FREEZE_VERSION,
    build_objective_agent_v5_18_module_inventory,
    format_objective_agent_v5_18_freeze_report,
    objective_agent_v5_18_boundary_summary,
    run_objective_agent_v5_18_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.18.6
# LOCAL FAMILY FLOW FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.18 has a complete local-family freeze validator.
# - Character System children produce trusted packets.
# - Character System scans readiness, builds context, consumes packets,
#   and becomes an upward-visible workstream packet.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No higher/root consumption yet.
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


def test_v5_18_freeze_contract_exists() -> None:
    import objective_agent_v5_18_freeze

    source = inspect.getsource(objective_agent_v5_18_freeze)

    assert (
        OBJECTIVE_AGENT_V5_18_FREEZE_VERSION
        == "v5_18_6_local_family_flow_freeze_validation"
    )
    assert "class ObjectiveAgentV518ModuleRecord" in source
    assert "class ObjectiveAgentV518FreezeReport" in source
    assert "def build_objective_agent_v5_18_module_inventory" in source
    assert "def run_objective_agent_v5_18_freeze_validation" in source
    assert "def format_objective_agent_v5_18_freeze_report" in source

    print("PASS: v5_18_freeze_contract_exists")
    print()


def test_v5_18_module_inventory_lists_local_family_components() -> None:
    inventory = build_objective_agent_v5_18_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]

    assert len(inventory) == 5
    assert "V5.18.1" in labels
    assert "V5.18.5" in labels
    assert "objective_agent_multi_child_runner.py" in modules
    assert "objective_agent_child_readiness.py" in modules
    assert "objective_agent_parent_consumption.py" in modules
    assert "objective_agent_parent_consumption_cycle.py" in modules
    assert "objective_agent_parent_packet_bridge.py" in modules

    print("PASS: v5_18_module_inventory_lists_local_family_components")
    print()


def test_v5_18_boundary_summary_states_local_family_rules() -> None:
    summary = objective_agent_v5_18_boundary_summary()
    text = "\n".join(summary)

    assert "complete local family unit" in text
    assert "Immediate children produce trusted packets" in text
    assert "parent consumes immediate child packets only" in text
    assert "does not scrape grandchildren" in text
    assert "does not gather raw descendant leaf task internals" in text
    assert "workstream child" in text
    assert "No higher/root consumption" in text
    assert "No live AI/provider call" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_18_boundary_summary_states_local_family_rules")
    print()


def test_v5_18_freeze_validation_runs_complete_character_system_family_flow() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry, report = run_objective_agent_v5_18_freeze_validation(
        tree=tree,
        parent_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_18_FREEZE_VERSION
    assert report.parent_node_label == "Character System"
    assert report.parent_node_id == character_system.objective_node_id

    assert report.multi_child_runner_present is True
    assert report.child_readiness_present is True
    assert report.parent_consumption_contract_present is True
    assert report.parent_consumption_cycle_present is True
    assert report.parent_packet_bridge_present is True

    assert report.immediate_child_count == 3
    assert report.child_packets_ready is True
    assert report.trusted_child_packet_count == 3
    assert report.readiness_report_built is True
    assert report.parent_consumption_ready is True
    assert report.parent_context_built is True
    assert report.parent_context_child_input_count == 3
    assert report.parent_consumption_ran is True
    assert report.parent_consumed_child_packet_count == 3
    assert report.parent_artifact_ref
    assert report.parent_packet_ready_summary
    assert report.parent_workstream_packet_bridged is True
    assert report.parent_workstream_packet_id
    assert report.parent_workstream_packet_summary
    assert report.parent_workstream_packet_visible_on_node is True
    assert report.node_metadata_refreshed is True
    assert report.registry_valid is True
    assert report.registry_state_count == 4
    assert report.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == report.parent_workstream_packet_id
    assert packet.parent_ready_summary == report.parent_workstream_packet_summary

    node_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["v5_18_freeze_version"] == OBJECTIVE_AGENT_V5_18_FREEZE_VERSION
    assert node_payload["v5_18_freeze_validated"] is True
    assert node_payload["multi_child_runner_version"] == (
        OBJECTIVE_AGENT_MULTI_CHILD_RUNNER_VERSION
    )
    assert node_payload["child_readiness_version"] == (
        OBJECTIVE_AGENT_CHILD_READINESS_VERSION
    )
    assert node_payload["parent_consumption_version"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
    )
    assert node_payload["parent_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
    )
    assert node_payload["parent_packet_bridge_version"] == (
        OBJECTIVE_AGENT_PARENT_PACKET_BRIDGE_VERSION
    )
    assert node_payload["v5_18_child_packets_ready"] is True
    assert node_payload["v5_18_parent_consumption_ready"] is True
    assert node_payload["v5_18_parent_context_built"] is True
    assert node_payload["v5_18_parent_consumption_ran"] is True
    assert node_payload["v5_18_parent_packet_bridged"] is True
    assert node_payload["v5_18_parent_workstream_packet_id"] == (
        report.parent_workstream_packet_id
    )

    assert report.multi_child_report is not None
    assert report.readiness_report is not None
    assert report.parent_context is not None
    assert report.parent_consumption_result is not None
    assert report.parent_packet_bridge_result is not None

    # Important V5.18.6 boundary: local family flow does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_18_freeze_validation_runs_complete_character_system_family_flow")
    print(format_objective_agent_v5_18_freeze_report(report))
    print()


def test_v5_18_freeze_validation_blocks_missing_tree() -> None:
    registry, report = run_objective_agent_v5_18_freeze_validation(
        tree=None,
        parent_node_label="Character System",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_18_freeze_validation_blocks_missing_tree")
    print()


def test_v5_18_freeze_validation_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()

    registry, report = run_objective_agent_v5_18_freeze_validation(
        tree=tree,
        parent_node_label="Missing Parent",
    )

    assert report.passed is False
    assert "parent_node_missing" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_18_freeze_validation_blocks_missing_parent_node")
    print()


def test_v5_18_6_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_18_freeze

    source = inspect.getsource(objective_agent_v5_18_freeze)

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

    print("PASS: v5_18_6_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_18_freeze_contract_exists()
    test_v5_18_module_inventory_lists_local_family_components()
    test_v5_18_boundary_summary_states_local_family_rules()
    test_v5_18_freeze_validation_runs_complete_character_system_family_flow()
    test_v5_18_freeze_validation_blocks_missing_tree()
    test_v5_18_freeze_validation_blocks_missing_parent_node()
    test_v5_18_6_preserves_architecture_boundaries()

    print("ALL V5.18.6 LOCAL FAMILY FLOW FREEZE TESTS PASSED")