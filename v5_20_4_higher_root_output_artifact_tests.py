from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
)
from objective_agent_any_node_upward_packet import run_any_node_upward_packet_bridge
from objective_agent_higher_consumption_cycle import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED,
    run_higher_root_workstream_consumption_cycle,
)
from objective_agent_registry import (
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)
from objective_agent_root_output import (
    OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT,
    OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
    apply_root_output_artifact_to_agent_state,
    build_deterministic_root_output_artifact_from_state,
    build_root_output_artifact_for_higher_node,
    format_root_output_build_result,
    state_has_higher_consumption_ready_for_root_output,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.20.4
# HIGHER / ROOT OUTPUT ARTIFACT TESTS
# ============================================================
#
# What this test proves:
# - A higher/root node with consumed workstream state can build a deterministic
#   root output artifact.
# - Story Outline can receive Character System workstream information and turn
#   its consumed state into a root output artifact.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No actual file export.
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


def prepare_story_outline_consumed_state():
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_4_character_system_workstream_packet",
        started_at="2026-06-05T10:40:00+00:00",
        completed_at="2026-06-05T10:41:00+00:00",
    )

    assert upward_report.bridged is True

    registry, higher_result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_4_story_outline_higher_consumption",
        started_at="2026-06-05T10:42:00+00:00",
        completed_at="2026-06-05T10:43:00+00:00",
    )

    assert higher_result.ran is True

    return tree, registry, story_outline, character_system, upward_report, higher_result


def test_root_output_contract_exists() -> None:
    import objective_agent_root_output

    source = inspect.getsource(objective_agent_root_output)

    assert (
        OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
        == "v5_20_4_higher_root_output_artifact"
    )
    assert "class ObjectiveAgentRootOutputArtifact" in source
    assert "class ObjectiveAgentRootOutputBuildResult" in source
    assert "def state_has_higher_consumption_ready_for_root_output" in source
    assert "def build_root_output_artifact_for_higher_node" in source
    assert "def format_root_output_build_result" in source

    print("PASS: root_output_contract_exists")
    print()


def test_state_ready_detector_requires_higher_consumption_state() -> None:
    tree, registry, story_outline, character_system, upward_report, higher_result = (
        prepare_story_outline_consumed_state()
    )

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None
    assert state.metadata["higher_consumption_status"] == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
    )
    assert state_has_higher_consumption_ready_for_root_output(state) is True

    print("PASS: state_ready_detector_requires_higher_consumption_state")
    print()


def test_story_outline_builds_root_output_artifact_from_consumed_state() -> None:
    tree, registry, story_outline, character_system, upward_report, higher_result = (
        prepare_story_outline_consumed_state()
    )
    structure_before = child_ids_snapshot(tree)

    registry, result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id=story_outline.objective_node_id,
        started_at="2026-06-05T10:44:00+00:00",
        completed_at="2026-06-05T10:45:00+00:00",
    )

    assert result.built is True
    assert result.version == OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
    assert result.root_node_label == "Story Outline"
    assert result.agent_status == OBJECTIVE_AGENT_STATUS_READY
    assert result.higher_consumption_present is True
    assert result.higher_consumption_status == (
        OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
    )
    assert result.higher_output_ready_summary
    assert result.output_artifact_ref
    assert result.output_title == "Story Outline deterministic root output artifact"
    assert result.output_summary
    assert result.source_higher_artifact_ref == higher_result.latest_higher_artifact_ref
    assert result.source_workstream_packet_count == 1
    assert result.source_workstream_packet_ids == [upward_report.upward_packet_id]
    assert result.source_workstream_labels == ["Character System"]
    assert result.state_updated is True
    assert result.node_metadata_refreshed is True
    assert result.registry_valid is True
    assert result.blocking_flags == []

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None
    assert state.metadata["root_output_version"] == OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
    assert state.metadata["root_output_status"] == OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT
    assert state.metadata["root_output_artifact_ref"] == result.output_artifact_ref
    assert state.metadata["root_output_source_workstream_packet_count"] == 1
    assert state.metadata["root_output_source_workstream_labels"] == [
        "Character System"
    ]
    assert state.metadata["does_not_export_file_yet"] is True
    assert state.metadata["does_not_create_runtime_task"] is True
    assert state.metadata["does_not_mutate_runtime_topology"] is True
    assert state.metadata["does_not_scrape_grandchildren"] is True
    assert state.metadata["does_not_gather_raw_leaf_internals"] is True

    node_payload = story_outline.metadata[OBJECTIVE_AGENT_METADATA_KEY]

    assert node_payload["root_output_version"] == OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
    assert node_payload["root_output_status"] == OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT
    assert node_payload["root_output_artifact_ref"] == result.output_artifact_ref
    assert node_payload["root_output_source_workstream_packet_count"] == 1

    assert result.output_artifact is not None
    assert result.updated_state is not None
    assert "Character System" in result.output_artifact.text
    assert "Deterministic root output" in result.output_artifact.text

    # Important V5.20.4 boundary: root output build does not change structure.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: story_outline_builds_root_output_artifact_from_consumed_state")
    print(format_root_output_build_result(result))
    print()


def test_root_output_can_run_consumption_first_when_ready_workstream_exists() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    character_system = find_node_by_label(tree, "Character System")
    registry = make_objective_agent_registry()

    registry, upward_report = run_any_node_upward_packet_bridge(
        tree=tree,
        registry=registry,
        selected_node_id=character_system.objective_node_id,
        run_consumption_if_missing=True,
        prepare_missing_child_packets=True,
        request_id="v5_20_4_inline_ready_workstream",
    )

    assert upward_report.bridged is True

    registry, result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id=story_outline.objective_node_id,
        run_consumption_if_missing=True,
        request_id="v5_20_4_inline_consumption_then_output",
    )

    assert result.built is True
    assert result.consumption_cycle_result is not None
    assert result.consumption_cycle_result.ran is True
    assert result.output_artifact_ref
    assert result.source_workstream_packet_count == 1

    print("PASS: root_output_can_run_consumption_first_when_ready_workstream_exists")
    print()


def test_deterministic_root_output_artifact_preserves_source_fields() -> None:
    tree, registry, story_outline, character_system, upward_report, higher_result = (
        prepare_story_outline_consumed_state()
    )

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None

    artifact = build_deterministic_root_output_artifact_from_state(
        tree=tree,
        root_node_id=story_outline.objective_node_id,
        state=state,
        created_at="2026-06-05T10:46:00+00:00",
    )

    assert artifact.artifact_ref
    assert artifact.title == "Story Outline deterministic root output artifact"
    assert artifact.source_higher_artifact_ref == higher_result.latest_higher_artifact_ref
    assert artifact.source_workstream_packet_ids == [upward_report.upward_packet_id]
    assert artifact.source_workstream_labels == ["Character System"]
    assert artifact.output_kind == "deterministic_root_output"
    assert "Root Node: Story Outline" in artifact.text
    assert "Consumed workstreams: Character System" in artifact.text

    print("PASS: deterministic_root_output_artifact_preserves_source_fields")
    print()


def test_root_output_blocks_without_higher_consumption_state() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    registry, result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id=story_outline.objective_node_id,
    )

    assert result.built is False
    assert "missing_root_agent_state" in result.blocking_flags

    print("PASS: root_output_blocks_without_higher_consumption_state")
    print()


def test_root_output_blocks_state_not_ready_for_output() -> None:
    tree = build_default_novel_objective_tree_static()
    story_outline = find_node_by_label(tree, "Story Outline")
    registry = make_objective_agent_registry()

    # Create a blocked Story Outline state by attempting higher/root consumption
    # before any workstream packet exists.
    registry, higher_result = run_higher_root_workstream_consumption_cycle(
        tree=tree,
        registry=registry,
        higher_node_id=story_outline.objective_node_id,
        request_id="v5_20_4_blocked_higher_setup",
    )

    assert higher_result.ran is False

    registry, result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id=story_outline.objective_node_id,
    )

    assert result.built is False
    assert "higher_consumption_not_ready_for_root_output" in result.blocking_flags

    state = get_objective_agent_state_for_node(
        registry,
        story_outline.objective_node_id,
    )

    assert state is not None
    assert state.status == OBJECTIVE_AGENT_STATUS_BLOCKED

    print("PASS: root_output_blocks_state_not_ready_for_output")
    print()


def test_root_output_blocks_missing_root_node() -> None:
    tree = build_default_novel_objective_tree_static()
    registry = make_objective_agent_registry()

    registry, result = build_root_output_artifact_for_higher_node(
        tree=tree,
        registry=registry,
        root_node_id="missing_root_node",
    )

    assert result.built is False
    assert "root_node_missing" in result.blocking_flags
    assert registry.states_by_node_id == {}

    print("PASS: root_output_blocks_missing_root_node")
    print()


def test_v5_20_4_preserves_architecture_boundaries() -> None:
    import objective_agent_root_output

    source = inspect.getsource(objective_agent_root_output)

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

    print("PASS: v5_20_4_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_root_output_contract_exists()
    test_state_ready_detector_requires_higher_consumption_state()
    test_story_outline_builds_root_output_artifact_from_consumed_state()
    test_root_output_can_run_consumption_first_when_ready_workstream_exists()
    test_deterministic_root_output_artifact_preserves_source_fields()
    test_root_output_blocks_without_higher_consumption_state()
    test_root_output_blocks_state_not_ready_for_output()
    test_root_output_blocks_missing_root_node()
    test_v5_20_4_preserves_architecture_boundaries()

    print("ALL V5.20.4 HIGHER / ROOT OUTPUT ARTIFACT TESTS PASSED")