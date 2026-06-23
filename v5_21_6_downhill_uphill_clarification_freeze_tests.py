from __future__ import annotations

import inspect

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_downhill_answer import OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
)
from objective_agent_downhill_question import OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
)
from objective_agent_v5_21_freeze import (
    OBJECTIVE_AGENT_V5_21_FREEZE_VERSION,
    build_objective_agent_v5_21_module_inventory,
    format_objective_agent_v5_21_freeze_report,
    objective_agent_v5_21_boundary_summary,
    run_objective_agent_v5_21_freeze_validation,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.21.6
# DOWNHILL / UPHILL CLARIFICATION FREEZE TESTS
# ============================================================
#
# What this test proves:
# - V5.21 has a complete single-hop clarification loop:
#     parent asks downhill ->
#     child receives question ->
#     child prepares answer context ->
#     child answers uphill ->
#     parent consumes answer.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No recursive question propagation.
# - No automated leaf spawning from questions.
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


def test_v5_21_freeze_contract_exists() -> None:
    import objective_agent_v5_21_freeze

    source = inspect.getsource(objective_agent_v5_21_freeze)

    assert (
        OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
        == "v5_21_6_downhill_uphill_clarification_freeze"
    )
    assert "class ObjectiveAgentV521ModuleRecord" in source
    assert "class ObjectiveAgentV521FreezeReport" in source
    assert "def build_objective_agent_v5_21_module_inventory" in source
    assert "def run_objective_agent_v5_21_freeze_validation" in source
    assert "def format_objective_agent_v5_21_freeze_report" in source

    print("PASS: v5_21_freeze_contract_exists")
    print()


def test_v5_21_module_inventory_lists_clarification_components() -> None:
    inventory = build_objective_agent_v5_21_module_inventory()

    modules = [item.module_name for item in inventory]
    labels = [item.slice_label for item in inventory]

    assert len(inventory) == 5
    assert "V5.21.1" in labels
    assert "V5.21.5" in labels
    assert "objective_agent_downhill_question.py" in modules
    assert "objective_agent_downhill_question_router.py" in modules
    assert "objective_agent_downhill_question_intake.py" in modules
    assert "objective_agent_downhill_answer.py" in modules
    assert "objective_agent_downhill_answer_consumption.py" in modules

    print("PASS: v5_21_module_inventory_lists_clarification_components")
    print()


def test_v5_21_boundary_summary_states_single_hop_rules() -> None:
    summary = objective_agent_v5_21_boundary_summary()
    text = "\n".join(summary)

    assert "complete downhill/uphill clarification loop" in text
    assert "Questions move down" in text
    assert "Answers move up" in text
    assert "single-hop generic clarification loop" in text
    assert "immediate child" in text
    assert "does not recursively propagate questions" in text
    assert "does not spawn leaf tasks" in text
    assert "No live AI/provider call" in text
    assert "No RuntimeTask creation" in text
    assert "No RuntimeTopology mutation" in text
    assert "No ObjectiveTree structural mutation" in text
    assert "No Artificial Judgment" in text

    print("PASS: v5_21_boundary_summary_states_single_hop_rules")
    print()


def test_v5_21_freeze_validation_runs_complete_clarification_loop() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    registry, report = run_objective_agent_v5_21_freeze_validation(
        tree=tree,
        parent_node_label="Story Outline",
        child_node_label="Character System",
    )

    assert report.passed is True
    assert report.version == OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
    assert report.parent_node_label == "Story Outline"
    assert report.parent_node_id == story_outline.objective_node_id
    assert report.child_node_label == "Character System"
    assert report.child_node_id == character_system.objective_node_id

    assert report.downhill_question_contract_present is True
    assert report.downhill_question_router_present is True
    assert report.child_question_intake_present is True
    assert report.child_answer_packet_present is True
    assert report.parent_answer_consumption_present is True

    assert report.question_built is True
    assert report.question_routed is True
    assert report.question_id == "v5_21_6_freeze_downhill_question"

    assert report.child_intake_applied is True
    assert report.child_answer_context_ready is True

    assert report.child_answer_packet_built is True
    assert report.answer_packet_id == "v5_21_6_freeze_uphill_answer_packet"
    assert report.answer_direction == "uphill"

    assert report.parent_answer_consumed is True
    assert report.consumed_answer_count == 1

    assert report.parent_node_metadata_refreshed is True
    assert report.child_node_metadata_refreshed is True
    assert report.clarification_loop_completed is True

    assert report.registry_valid is True
    assert report.registry_state_count >= 2
    assert report.module_count == 5
    assert report.blocking_flags == []

    parent_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]
    child_payload = character_system.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert parent_payload["v5_21_freeze_version"] == (
        OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
    )
    assert parent_payload["v5_21_freeze_validated"] is True
    assert parent_payload["downhill_question_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
    )
    assert parent_payload["downhill_question_router_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
    )
    assert parent_payload["downhill_question_intake_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
    )
    assert parent_payload["downhill_answer_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
    )
    assert parent_payload["downhill_answer_consumption_version"] == (
        OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
    )
    assert parent_payload["v5_21_question_built"] is True
    assert parent_payload["v5_21_question_routed"] is True
    assert parent_payload["v5_21_child_intake_applied"] is True
    assert parent_payload["v5_21_child_answer_packet_built"] is True
    assert parent_payload["v5_21_parent_answer_consumed"] is True
    assert parent_payload["v5_21_clarification_loop_completed"] is True
    assert parent_payload["v5_21_question_id"] == report.question_id
    assert parent_payload["v5_21_answer_packet_id"] == report.answer_packet_id

    assert child_payload["v5_21_freeze_version"] == (
        OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
    )
    assert child_payload["v5_21_freeze_validated"] is True
    assert child_payload["v5_21_question_received"] is True
    assert child_payload["v5_21_child_intake_applied"] is True
    assert child_payload["v5_21_child_answer_packet_built"] is True
    assert child_payload["v5_21_answer_consumed_by_parent"] is True
    assert child_payload["v5_21_question_id"] == report.question_id
    assert child_payload["v5_21_answer_packet_id"] == report.answer_packet_id

    assert report.question_build_result is not None
    assert report.question_route_result is not None
    assert report.child_intake_result is not None
    assert report.child_answer_result is not None
    assert report.parent_consumption_result is not None

    # Important V5.21.6 boundary: freeze validation does not change tree structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: v5_21_freeze_validation_runs_complete_clarification_loop")
    print(format_objective_agent_v5_21_freeze_report(report))
    print()


def test_v5_21_freeze_validation_blocks_missing_tree() -> None:
    registry, report = run_objective_agent_v5_21_freeze_validation(
        tree=None,
        parent_node_label="Story Outline",
        child_node_label="Character System",
    )

    assert report.passed is False
    assert "missing_objective_tree" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_21_freeze_validation_blocks_missing_tree")
    print()


def test_v5_21_freeze_validation_blocks_missing_parent_node() -> None:
    tree = build_default_novel_objective_tree_static()

    registry, report = run_objective_agent_v5_21_freeze_validation(
        tree=tree,
        parent_node_label="Missing Parent",
        child_node_label="Character System",
    )

    assert report.passed is False
    assert "parent_node_label_missing" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_21_freeze_validation_blocks_missing_parent_node")
    print()


def test_v5_21_freeze_validation_blocks_missing_child_node() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")

    registry, report = run_objective_agent_v5_21_freeze_validation(
        tree=tree,
        parent_node_label="Story Outline",
        child_node_label="Missing Child",
    )

    assert report.passed is False
    assert report.parent_node_id == story_outline.objective_node_id
    assert "child_node_label_missing" in report.blocking_flags
    assert report.module_count == 5
    assert registry.states_by_node_id == {}

    print("PASS: v5_21_freeze_validation_blocks_missing_child_node")
    print()


def test_v5_21_6_preserves_architecture_boundaries() -> None:
    import objective_agent_v5_21_freeze

    source = inspect.getsource(objective_agent_v5_21_freeze)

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

    print("PASS: v5_21_6_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_v5_21_freeze_contract_exists()
    test_v5_21_module_inventory_lists_clarification_components()
    test_v5_21_boundary_summary_states_single_hop_rules()
    test_v5_21_freeze_validation_runs_complete_clarification_loop()
    test_v5_21_freeze_validation_blocks_missing_tree()
    test_v5_21_freeze_validation_blocks_missing_parent_node()
    test_v5_21_freeze_validation_blocks_missing_child_node()
    test_v5_21_6_preserves_architecture_boundaries()

    print("ALL V5.21.6 DOWNHILL / UPHILL CLARIFICATION FREEZE TESTS PASSED")