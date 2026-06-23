from __future__ import annotations

import inspect

from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
)
from objective_agent_leaf_need_plan import OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION
from objective_agent_mixed_question_handling_plan import (
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
)
from objective_agent_v5_22_freeze import (
    OBJECTIVE_AGENT_V5_22_FREEZE_VERSION,
    build_objective_agent_v5_22_module_inventory,
    format_objective_agent_v5_22_freeze_report,
    objective_agent_v5_22_boundary_summary,
    run_objective_agent_v5_22_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.22.5
# RECURSIVE CLARIFICATION FOUNDATION FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.22 has a complete non-executing planning foundation for recursive
#   clarification / seed-tree growth.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No recursive execution.
# - No planned question routing.
# - No leaf task creation.
# - No leaf task execution.
# - No human prompt UI.
# - No answer generation.
# - No answer consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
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


def test_v5_22_freeze_contract_exists() -> None:
    import objective_agent_v5_22_freeze

    source = inspect.getsource(objective_agent_v5_22_freeze)

    assert (
        OBJECTIVE_AGENT_V5_22_FREEZE_VERSION
        == "v5_22_5_recursive_clarification_foundation_freeze"
    )
    assert "class ObjectiveAgentV522ModuleRecord" in source
    assert "class ObjectiveAgentV522FreezeReport" in source
    assert "def build_objective_agent_v5_22_module_inventory" in source
    assert "def run_objective_agent_v5_22_freeze_validation" in source
    assert "def format_objective_agent_v5_22_freeze_report" in source

    print("PASS: v5_22_freeze_contract_exists")
    print()


def test_v5_22_module_inventory_lists_recursive_foundation_components() -> None:
    inventory = build_objective_agent_v5_22_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]
    versions = [item.version for item in inventory]

    assert len(inventory) == 4
    assert "V5.22.1" in labels
    assert "V5.22.4" in labels
    assert "objective_agent_question_response_strategy.py" in modules
    assert "objective_agent_downhill_propagation_plan.py" in modules
    assert "objective_agent_leaf_need_plan.py" in modules
    assert "objective_agent_mixed_question_handling_plan.py" in modules
    assert OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION in versions
    assert OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION in versions
    assert OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION in versions
    assert OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION in versions

    print("PASS: v5_22_module_inventory_lists_recursive_foundation_components")
    print()


def test_v5_22_boundary_summary_states_planning_only_rules() -> None:
    summary = objective_agent_v5_22_boundary_summary()
    text = "\n".join(summary)

    assert "recursive clarification foundation as planning only" in text
    assert "choose how to respond" in text
    assert "plan immediate-child questions" in text
    assert "plan local leaf work" in text
    assert "plan human input" in text
    assert "combine multiple prerequisite branches" in text
    assert "does not recursively execute" in text
    assert "does not route planned child questions" in text
    assert "does not create real leaf task records" in text
    assert "does not execute leaf tasks" in text
    assert "does not ask the human through UI" in text
    assert "No live AI/provider call" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_22_boundary_summary_states_planning_only_rules")
    print()


def test_v5_22_freeze_validation_runs_recursive_foundation_planning_stack() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry, report = run_objective_agent_v5_22_freeze_validation(
        tree=tree,
        parent_node_label="Story Outline",
        target_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_22_FREEZE_VERSION
    assert report.parent_node_label == "Story Outline"
    assert report.parent_node_id == story_outline.objective_node_id
    assert report.target_node_label == "Character System"
    assert report.target_node_id == character_system.objective_node_id

    assert report.strategy_contract_present is True
    assert report.propagation_plan_present is True
    assert report.leaf_need_plan_present is True
    assert report.mixed_plan_present is True

    assert report.strategy_decision_count == 5
    assert report.strategy_answer_from_state_built is True
    assert report.strategy_ask_child_built is True
    assert report.strategy_spawn_leaf_built is True
    assert report.strategy_ask_human_built is True
    assert report.strategy_block_needs_context_built is True

    assert report.propagation_plan_built is True
    assert report.planned_child_question_count == 3

    assert report.leaf_need_plan_built is True
    assert report.planned_leaf_need_count == 1

    assert report.mixed_plan_built is True
    assert report.mixed_prerequisite_count == 3
    assert report.mixed_child_question_count == 3
    assert report.mixed_leaf_need_count == 1
    assert report.mixed_human_input_count == 1

    assert report.recursive_foundation_ready is True
    assert report.registry_valid is True
    assert report.registry_state_count >= 1
    assert report.module_count == 4
    assert report.blocking_flags == []

    assert report.answer_strategy_result is not None
    assert report.ask_child_strategy_result is not None
    assert report.spawn_leaf_strategy_result is not None
    assert report.ask_human_strategy_result is not None
    assert report.block_strategy_result is not None
    assert report.propagation_plan_result is not None
    assert report.leaf_need_plan_result is not None
    assert report.mixed_plan_result is not None

    assert report.answer_strategy_result.built is True
    assert report.ask_child_strategy_result.built is True
    assert report.spawn_leaf_strategy_result.built is True
    assert report.ask_human_strategy_result.built is True

    # The block strategy is expected to be blocked, but its decision is still
    # validated as part of the strategy menu.
    assert report.block_strategy_result.built is False
    assert report.block_strategy_result.decision == "block_needs_context"

    # Important V5.22.5 boundary: freeze validation does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_22_freeze_validation_runs_recursive_foundation_planning_stack")
    print(format_objective_agent_v5_22_freeze_report(report))
    print()


def test_v5_22_freeze_validation_blocks_missing_tree() -> None:
    registry, report = run_objective_agent_v5_22_freeze_validation(
        tree=None,
        parent_node_label="Story Outline",
        target_node_label="Character System",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_22_freeze_validation_blocks_missing_tree")
    print()


def test_v5_22_freeze_validation_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()

    registry, report = run_objective_agent_v5_22_freeze_validation(
        tree=tree,
        parent_node_label="Missing Parent",
        target_node_label="Character System",
    )

    assert report.passed is False
    assert "parent_node_label_missing" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_22_freeze_validation_blocks_missing_parent_node")
    print()


def test_v5_22_freeze_validation_blocks_missing_target_node() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")

    registry, report = run_objective_agent_v5_22_freeze_validation(
        tree=tree,
        parent_node_label="Story Outline",
        target_node_label="Missing Target",
    )

    assert report.passed is False
    assert report.parent_node_id == story_outline.objective_node_id
    assert "target_node_label_missing" in report.blocking_flags
    assert report.module_count == 4
    assert registry.states_by_node_id == {}

    print("PASS: v5_22_freeze_validation_blocks_missing_target_node")
    print()


def test_v5_22_5_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_22_freeze

    source = inspect.getsource(objective_agent_v5_22_freeze)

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
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "execute_and_update_objective_agent_leaf_task",
        "run_parent_agent_child_packet_cycle(",
        "run_higher_root_workstream_consumption_cycle(",
        "build_root_output_artifact_for_higher_node(",
        "build_downhill_answer_packet_for_target_agent(",
        "consume_downhill_answer_packet_at_parent(",
        "route_downhill_question_packet_to_target_agent(",
        "realize_agent_chosen_leaf_request(",
        "execute_agent_chosen_leaf_request(",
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

    print("PASS: v5_22_5_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_22_freeze_contract_exists()
    test_v5_22_module_inventory_lists_recursive_foundation_components()
    test_v5_22_boundary_summary_states_planning_only_rules()
    test_v5_22_freeze_validation_runs_recursive_foundation_planning_stack()
    test_v5_22_freeze_validation_blocks_missing_tree()
    test_v5_22_freeze_validation_blocks_missing_parent_node()
    test_v5_22_freeze_validation_blocks_missing_target_node()
    test_v5_22_5_preserves_architecture_boundaries()

    print("ALL V5.22.5 RECURSIVE CLARIFICATION FOUNDATION FREEZE TESTS PASSED")