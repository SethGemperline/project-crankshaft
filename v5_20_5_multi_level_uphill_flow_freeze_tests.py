from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_higher_consumption import OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
from objective_agent_higher_consumption_cycle import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
)
from objective_agent_parent_bridge import latest_child_agent_output_packet_from_node
from objective_agent_root_output import OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
from objective_agent_v5_20_freeze import (
    OBJECTIVE_AGENT_V5_20_FREEZE_VERSION,
    build_objective_agent_v5_20_module_inventory,
    format_objective_agent_v5_20_freeze_report,
    objective_agent_v5_20_boundary_summary,
    run_objective_agent_v5_20_freeze_validation,
)
from objective_agent_workstream_readiness import OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.20.5
# MULTI-LEVEL UPHILL FLOW FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.20 has a complete multi-level uphill freeze validator.
# - Character System can become a workstream packet for Story Outline.
# - Story Outline can consume that workstream packet and build root output.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No final file export.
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


def test_v5_20_freeze_contract_exists() -> None:
    import objective_agent_v5_20_freeze

    source = inspect.getsource(objective_agent_v5_20_freeze)

    assert (
        OBJECTIVE_AGENT_V5_20_FREEZE_VERSION
        == "v5_20_5_multi_level_uphill_flow_freeze"
    )
    assert "class ObjectiveAgentV520ModuleRecord" in source
    assert "class ObjectiveAgentV520FreezeReport" in source
    assert "def build_objective_agent_v5_20_module_inventory" in source
    assert "def run_objective_agent_v5_20_freeze_validation" in source
    assert "def format_objective_agent_v5_20_freeze_report" in source

    print("PASS: v5_20_freeze_contract_exists")
    print()


def test_v5_20_module_inventory_lists_multi_level_components() -> None:
    inventory = build_objective_agent_v5_20_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]

    assert len(inventory) == 4
    assert "V5.20.1" in labels
    assert "V5.20.4" in labels
    assert "objective_agent_workstream_readiness.py" in modules
    assert "objective_agent_higher_consumption.py" in modules
    assert "objective_agent_higher_consumption_cycle.py" in modules
    assert "objective_agent_root_output.py" in modules

    print("PASS: v5_20_module_inventory_lists_multi_level_components")
    print()


def test_v5_20_boundary_summary_states_multi_level_uphill_rules() -> None:
    summary = objective_agent_v5_20_boundary_summary()
    text = "\n".join(summary)

    assert "multi-level information uphill" in text
    assert "Lower child agents feed an intermediate workstream node" in text
    assert "packetizes upward for its immediate parent" in text
    assert "higher/root node consumes immediate workstream packets only" in text
    assert "deterministic root output artifact" in text
    assert "does not scrape grandchildren" in text
    assert "does not gather raw descendant leaf task internals" in text
    assert "does not globally flood context" in text
    assert "No final file export" in text
    assert "No live AI/provider call" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_20_boundary_summary_states_multi_level_uphill_rules")
    print()


def test_v5_20_freeze_validation_runs_complete_multi_level_uphill_flow() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry, report = run_objective_agent_v5_20_freeze_validation(
        tree=tree,
        higher_node_label="Story Outline",
        workstream_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_20_FREEZE_VERSION
    assert report.higher_node_label == "Story Outline"
    assert report.higher_node_id == story_outline.objective_node_id
    assert report.workstream_node_label == "Character System"
    assert report.workstream_node_id == character_system.objective_node_id

    assert report.workstream_readiness_present is True
    assert report.higher_consumption_contract_present is True
    assert report.higher_consumption_cycle_present is True
    assert report.root_output_present is True

    assert report.workstream_packet_bridged is True
    assert report.workstream_packet_id
    assert report.workstream_packet_visible_on_workstream_node is True

    assert report.readiness_report_built is True
    assert report.immediate_workstream_count >= 1
    assert report.ready_workstream_count == 1
    assert report.higher_consumption_ready is True

    assert report.higher_context_built is True
    assert report.higher_context_workstream_input_count == 1

    assert report.higher_consumption_ran is True
    assert report.consumed_workstream_packet_count == 1
    assert report.consumed_workstream_packet_ids == [report.workstream_packet_id]
    assert report.higher_artifact_ref
    assert report.higher_output_ready_summary

    assert report.root_output_built is True
    assert report.root_output_artifact_ref
    assert report.root_output_summary
    assert report.root_output_source_workstream_packet_count == 1
    assert report.root_output_source_workstream_labels == ["Character System"]

    assert report.node_metadata_refreshed is True
    assert report.registry_valid is True
    assert report.registry_state_count >= 5
    assert report.module_count == 4
    assert report.blocking_flags == []

    packet = latest_child_agent_output_packet_from_node(character_system)

    assert packet is not None
    assert packet.packet_id == report.workstream_packet_id

    node_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["v5_20_freeze_version"] == (
        OBJECTIVE_AGENT_V5_20_FREEZE_VERSION
    )
    assert node_payload["v5_20_freeze_validated"] is True
    assert node_payload["workstream_readiness_version"] == (
        OBJECTIVE_AGENT_WORKSTREAM_READINESS_VERSION
    )
    assert node_payload["higher_consumption_version"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
    )
    assert node_payload["higher_consumption_cycle_version"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
    )
    assert node_payload["root_output_version"] == OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
    assert node_payload["v5_20_workstream_packet_bridged"] is True
    assert node_payload["v5_20_workstream_packet_id"] == report.workstream_packet_id
    assert node_payload["v5_20_readiness_report_built"] is True
    assert node_payload["v5_20_higher_context_built"] is True
    assert node_payload["v5_20_higher_consumption_ran"] is True
    assert node_payload["v5_20_root_output_built"] is True
    assert node_payload["v5_20_root_output_artifact_ref"] == (
        report.root_output_artifact_ref
    )

    assert report.workstream_packet_report is not None
    assert report.workstream_readiness_report is not None
    assert report.higher_context is not None
    assert report.higher_consumption_result is not None
    assert report.root_output_result is not None

    # Important V5.20.5 boundary: freeze validation does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_20_freeze_validation_runs_complete_multi_level_uphill_flow")
    print(format_objective_agent_v5_20_freeze_report(report))
    print()


def test_v5_20_freeze_validation_blocks_missing_tree() -> None:
    registry, report = run_objective_agent_v5_20_freeze_validation(
        tree=None,
        higher_node_label="Story Outline",
        workstream_node_label="Character System",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_20_freeze_validation_blocks_missing_tree")
    print()


def test_v5_20_freeze_validation_blocks_missing_higher_node() -> None:
    tree = build_default_novel_objective_tree_static()

    registry, report = run_objective_agent_v5_20_freeze_validation(
        tree=tree,
        higher_node_label="Missing Higher Node",
        workstream_node_label="Character System",
    )

    assert report.passed is False
    assert "higher_node_label_missing" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_20_freeze_validation_blocks_missing_higher_node")
    print()


def test_v5_20_freeze_validation_blocks_missing_workstream_node() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")

    registry, report = run_objective_agent_v5_20_freeze_validation(
        tree=tree,
        higher_node_label="Story Outline",
        workstream_node_label="Missing Workstream Node",
    )

    assert report.passed is False
    assert report.higher_node_id == story_outline.objective_node_id
    assert "workstream_node_label_missing" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_20_freeze_validation_blocks_missing_workstream_node")
    print()


def test_v5_20_5_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_20_freeze

    source = inspect.getsource(objective_agent_v5_20_freeze)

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

    print("PASS: v5_20_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_20_freeze_contract_exists()
    test_v5_20_module_inventory_lists_multi_level_components()
    test_v5_20_boundary_summary_states_multi_level_uphill_rules()
    test_v5_20_freeze_validation_runs_complete_multi_level_uphill_flow()
    test_v5_20_freeze_validation_blocks_missing_tree()
    test_v5_20_freeze_validation_blocks_missing_higher_node()
    test_v5_20_freeze_validation_blocks_missing_workstream_node()
    test_v5_20_5_preserves_architecture_boundaries()

    print("ALL V5.20.5 MULTI-LEVEL UPHILL FLOW FREEZE TESTS PASSED")