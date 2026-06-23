from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_bounded_cycle import OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
from objective_agent_chain_demo import OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
from objective_agent_v5_16_freeze import (
    OBJECTIVE_AGENT_V5_16_FREEZE_VERSION,
    build_objective_agent_v5_16_module_inventory,
    format_objective_agent_v5_16_freeze_report,
    objective_agent_v5_16_boundary_summary,
    run_objective_agent_v5_16_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.15
# OBJECTIVEAGENT FOUNDATION FREEZE TESTS
# ============================================================
#
# Purpose:
# - Prove the V5.16 ObjectiveAgent foundation has a freeze validation report.
# - Prove the end-to-end chain demo and bounded multi-step cycle both run.
# - Prove V5.16 module/version inventory is present for handoff clarity.
# - Prove architecture boundaries remain preserved.
#
# Boundary:
# - Validation/report only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No old synthesis artifact attachment.


def child_ids_snapshot(tree) -> dict[str, list[str]]:
    return {
        node_id: list(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def test_v5_16_freeze_contract_exists() -> None:
    import objective_agent_v5_16_freeze

    source = inspect.getsource(objective_agent_v5_16_freeze)

    assert (
        OBJECTIVE_AGENT_V5_16_FREEZE_VERSION
        == "v5_16_15_objective_agent_foundation_freeze_validation"
    )
    assert "class ObjectiveAgentV516ModuleRecord" in source
    assert "class ObjectiveAgentV516FreezeReport" in source
    assert "def build_objective_agent_v5_16_module_inventory" in source
    assert "def run_objective_agent_v5_16_freeze_validation" in source
    assert "def format_objective_agent_v5_16_freeze_report" in source

    print("PASS: v5_16_freeze_contract_exists")
    print()


def test_v5_16_module_inventory_lists_core_components() -> None:
    inventory = build_objective_agent_v5_16_module_inventory()

    versions = [item.version for item in inventory]
    modules = [item.module_name for item in inventory]

    assert len(inventory) >= 15
    assert "objective_agent.py" in modules
    assert "objective_agent_registry.py" in modules
    assert "objective_agent_runtime.py" in modules
    assert "objective_agent_leaf_task.py" in modules
    assert "objective_agent_parent_runtime.py" in modules
    assert "objective_agent_higher_runtime.py" in modules
    assert "objective_agent_chain_demo.py" in modules
    assert "objective_agent_bounded_cycle.py" in modules

    assert OBJECTIVE_AGENT_CHAIN_DEMO_VERSION in versions
    assert OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION in versions

    print("PASS: v5_16_module_inventory_lists_core_components")
    print()


def test_boundary_summary_states_major_preserved_boundaries() -> None:
    summary = objective_agent_v5_16_boundary_summary()
    text = "\n".join(summary)

    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "Leaf tasks are direct ObjectiveAgent-owned records" in text
    assert "Parent agents consume immediate child-agent packets" in text
    assert "Higher/root agents consume immediate parent/workstream packets" in text

    print("PASS: boundary_summary_states_major_preserved_boundaries")
    print()


def test_v5_16_freeze_validation_runs_chain_demo_and_bounded_cycle() -> None:
    tree = build_default_novel_objective_tree_static()
    structure_before = child_ids_snapshot(tree)

    report = run_objective_agent_v5_16_freeze_validation(
        tree=tree,
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_16_FREEZE_VERSION
    assert report.chain_demo_ran is True
    assert report.chain_demo_root_artifact_ref.startswith("higher_agent_artifact_")
    assert report.bounded_cycle_ran is True
    assert report.bounded_cycle_node_label == "Protagonist"
    assert report.bounded_cycle_artifact_count == 3
    assert report.bounded_cycle_substeps_completed == 3
    assert report.bounded_cycle_substeps_total == 3
    assert report.module_count >= 15
    assert report.blocking_flags == []

    root_payload = tree.get_node(tree.root_objective_node_id).metadata[
        OBJECTIVE_AGENT_METADATA_KEY
    ]

    assert root_payload["chain_demo_version"] == OBJECTIVE_AGENT_CHAIN_DEMO_VERSION
    assert root_payload["chain_demo_root_artifact_ref"] == (
        report.chain_demo_root_artifact_ref
    )

    protagonist = find_node_by_label(tree, "Protagonist")
    protagonist_payload = protagonist.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert protagonist_payload["bounded_cycle_version"] == (
        OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
    )
    assert protagonist_payload["bounded_cycle_substep_count"] == 3
    assert protagonist_payload["bounded_cycle_completed_substep_count"] == 3

    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_16_freeze_validation_runs_chain_demo_and_bounded_cycle")
    print(format_objective_agent_v5_16_freeze_report(report))
    print()


def test_v5_16_freeze_validation_blocks_missing_tree() -> None:
    report = run_objective_agent_v5_16_freeze_validation(
        tree=None,
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.chain_demo_ran is False
    assert report.bounded_cycle_ran is False
    assert report.module_count >= 15

    print("PASS: v5_16_freeze_validation_blocks_missing_tree")
    print()


def test_v5_16_15_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_16_freeze

    source = inspect.getsource(objective_agent_v5_16_freeze)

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

    print("PASS: v5_16_15_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_16_freeze_contract_exists()
    test_v5_16_module_inventory_lists_core_components()
    test_boundary_summary_states_major_preserved_boundaries()
    test_v5_16_freeze_validation_runs_chain_demo_and_bounded_cycle()
    test_v5_16_freeze_validation_blocks_missing_tree()
    test_v5_16_15_preserves_architecture_boundaries()

    print("ALL V5.16.15 OBJECTIVEAGENT FOUNDATION FREEZE TESTS PASSED")