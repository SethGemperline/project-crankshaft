from __future__ import annotations

import inspect

from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_ROOT,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_TERMINAL_CHILD,
    OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM,
    build_ancestor_path,
    calculate_node_depth,
    find_immediate_parent_node_id,
    find_root_node_ids,
    format_objective_agent_node_family_resolution,
    resolve_objective_agent_node_family,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static


# ============================================================
# PROJECT CRANKSHAFT V5.19.1
# GENERIC NODE-FAMILY ROLE RESOLVER TESTS
# ============================================================
#
# What this test proves:
# - Any selected ObjectiveTree node can resolve its local family role.
# - Character System is both parent to its children and child/workstream to
#   the higher/root layer.
# - Terminal children like Protagonist can identify parent and siblings.
#
# Boundary:
# - No UI.
# - No live Ollama/provider call.
# - No packet generation.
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


def test_node_family_resolver_contract_exists() -> None:
    import objective_agent_node_family_resolver

    source = inspect.getsource(objective_agent_node_family_resolver)

    assert (
        OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION
        == "v5_19_1_generic_node_family_role_resolver"
    )
    assert "class ObjectiveAgentNodeFamilyMember" in source
    assert "class ObjectiveAgentNodeFamilyRoleProfile" in source
    assert "class ObjectiveAgentNodeFamilyResolution" in source
    assert "def resolve_objective_agent_node_family" in source
    assert "def format_objective_agent_node_family_resolution" in source

    print("PASS: node_family_resolver_contract_exists")
    print()


def test_character_system_resolves_as_intermediate_workstream_parent_child() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    structure_before = child_ids_snapshot(tree)

    resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=character_system.objective_node_id,
    )

    assert resolution.resolved is True
    assert resolution.selected_node_label == "Character System"
    assert resolution.immediate_child_count == 3
    assert resolution.immediate_parent_node_id
    assert resolution.parent is not None
    assert resolution.sibling_count >= 0
    assert resolution.selected_depth >= 1
    assert resolution.ancestor_count >= 1
    assert resolution.blocking_flags == []

    child_labels = [child.label for child in resolution.children]

    assert child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert resolution.role_profile is not None

    profile = resolution.role_profile

    assert profile.is_root is False
    assert profile.has_parent is True
    assert profile.has_children is True
    assert profile.can_consume_child_packets is True
    assert profile.can_packetize_upward is True
    assert profile.can_receive_downhill_questions is True
    assert profile.can_send_downhill_questions is True

    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in profile.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in profile.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in profile.role_labels
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in profile.role_labels

    assert "immediate" in profile.packet_input_expectation
    assert "child" in profile.packet_input_expectation
    assert "packets" in profile.packet_input_expectation
    assert "upward packet" in profile.packet_output_expectation
    assert "downhill questions" in profile.downhill_question_expectation

    # Important V5.19.1 boundary: family resolution is read-only.
    assert child_ids_snapshot(tree) == structure_before

    print("PASS: character_system_resolves_as_intermediate_workstream_parent_child")
    print(format_objective_agent_node_family_resolution(resolution))
    print()


def test_protagonist_resolves_as_child_with_siblings_and_possible_children() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=protagonist.objective_node_id,
    )

    assert resolution.resolved is True
    assert resolution.selected_node_label == "Protagonist"
    assert resolution.parent is not None
    assert resolution.parent.label == "Character System"
    assert resolution.immediate_parent_node_id == resolution.parent.node_id
    assert resolution.sibling_count == 2
    assert resolution.ancestor_count >= 1

    sibling_labels = {sibling.label for sibling in resolution.siblings}

    assert sibling_labels == {
        "Antagonist / Opposition",
        "Supporting Cast",
    }

    assert resolution.role_profile is not None

    profile = resolution.role_profile

    assert profile.has_parent is True
    assert profile.has_siblings is True
    assert profile.can_packetize_upward is True
    assert profile.can_receive_downhill_questions is True
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_CHILD in profile.role_labels

    if resolution.immediate_child_count > 0:
        assert profile.has_children is True
        assert profile.can_consume_child_packets is True
        assert profile.can_send_downhill_questions is True
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in profile.role_labels
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_INTERMEDIATE in profile.role_labels
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_WORKSTREAM in profile.role_labels
    else:
        assert profile.has_children is False
        assert profile.can_consume_child_packets is False
        assert profile.can_send_downhill_questions is False
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_TERMINAL_CHILD in profile.role_labels
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT not in profile.role_labels

    print("PASS: protagonist_resolves_as_child_with_siblings_and_possible_children")
    print()


def test_root_node_resolves_as_root_parent() -> None:
    tree = build_default_novel_objective_tree_static()
    root_ids = find_root_node_ids(tree)

    assert root_ids

    root_id = root_ids[0]

    resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=root_id,
    )

    assert resolution.resolved is True
    assert resolution.immediate_parent_node_id == ""
    assert resolution.parent is None
    assert resolution.selected_depth == 0
    assert resolution.role_profile is not None

    profile = resolution.role_profile

    assert profile.is_root is True
    assert profile.has_parent is False
    assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_ROOT in profile.role_labels
    assert profile.can_packetize_upward is False
    assert profile.can_receive_downhill_questions is False

    if resolution.immediate_child_count > 0:
        assert profile.has_children is True
        assert profile.can_consume_child_packets is True
        assert OBJECTIVE_AGENT_NODE_FAMILY_ROLE_PARENT in profile.role_labels

    print("PASS: root_node_resolves_as_root_parent")
    print()


def test_parent_depth_and_ancestor_helpers_are_consistent() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    parent_id = find_immediate_parent_node_id(
        tree=tree,
        selected_node_id=protagonist.objective_node_id,
    )

    assert parent_id == character_system.objective_node_id

    character_depth = calculate_node_depth(
        tree=tree,
        selected_node_id=character_system.objective_node_id,
    )
    protagonist_depth = calculate_node_depth(
        tree=tree,
        selected_node_id=protagonist.objective_node_id,
    )

    assert protagonist_depth == character_depth + 1

    ancestors = build_ancestor_path(
        tree=tree,
        selected_node_id=protagonist.objective_node_id,
    )

    assert ancestors
    assert ancestors[-1].node_id == character_system.objective_node_id

    print("PASS: parent_depth_and_ancestor_helpers_are_consistent")
    print()


def test_node_family_resolver_blocks_missing_node() -> None:
    tree = build_default_novel_objective_tree_static()

    resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id="missing_node",
    )

    assert resolution.resolved is False
    assert "selected_node_missing" in resolution.blocking_flags

    print("PASS: node_family_resolver_blocks_missing_node")
    print()


def test_node_family_resolver_blocks_missing_tree() -> None:
    resolution = resolve_objective_agent_node_family(
        tree=None,
        selected_node_id="anything",
    )

    assert resolution.resolved is False
    assert "missing_objective_tree" in resolution.blocking_flags

    print("PASS: node_family_resolver_blocks_missing_tree")
    print()


def test_v5_19_1_preserves_architecture_boundaries() -> None:
    import objective_agent_node_family_resolver

    source = inspect.getsource(objective_agent_node_family_resolver)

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

    print("PASS: v5_19_1_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_node_family_resolver_contract_exists()
    test_character_system_resolves_as_intermediate_workstream_parent_child()
    test_protagonist_resolves_as_child_with_siblings_and_possible_children()
    test_root_node_resolves_as_root_parent()
    test_parent_depth_and_ancestor_helpers_are_consistent()
    test_node_family_resolver_blocks_missing_node()
    test_node_family_resolver_blocks_missing_tree()
    test_v5_19_1_preserves_architecture_boundaries()

    print("ALL V5.19.1 GENERIC NODE-FAMILY ROLE RESOLVER TESTS PASSED")