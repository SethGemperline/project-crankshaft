from __future__ import annotations

import inspect

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_ROLE_CHILD,
    build_objective_agent_metadata_ref_payload,
    build_objective_agent_state_for_node,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_KIND_ONE_SHOT,
    OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION,
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
    ObjectiveAgentLeafTask,
    attach_leaf_task_ref_to_agent_state,
    build_objective_agent_leaf_task_for_agent,
    format_objective_agent_leaf_task,
    format_objective_agent_leaf_task_registry_summary,
    get_direct_leaf_tasks_for_agent,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
    register_objective_agent_leaf_task,
    validate_objective_agent_leaf_task,
    validate_objective_agent_leaf_task_registry,
)
from objective_tree_demo_templates import build_default_novel_objective_tree_static

# ============================================================
# PROJECT CRANKSHAFT V5.16.6
# OBJECTIVE AGENT LEAF TASK CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Prove ObjectiveAgent one-shot leaf task records exist.
# - Prove a leaf task is owned directly by one ObjectiveAgent.
# - Prove a leaf task ref can attach to ObjectiveAgentState without mutating
#   ObjectiveTree structure.
# - Prove parent agents do not inherit descendant child-agent leaf counts.
#
# Boundary:
# - Leaf task contract/registry only.
# - No live AI/provider calls.
# - No leaf execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No parent-agent synthesis.
# - No autonomous traversal.
# - No UI changes.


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


def test_leaf_task_contract_exists() -> None:
    import objective_agent_leaf_task

    source = inspect.getsource(objective_agent_leaf_task)

    assert (
        OBJECTIVE_AGENT_LEAF_TASK_VERSION
        == "v5_16_6_objective_agent_leaf_task_contract"
    )

    assert (
        OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION
        == "v5_16_6_objective_agent_leaf_task_registry"
    )

    assert "class ObjectiveAgentLeafTask" in source
    assert "class ObjectiveAgentLeafTaskRegistry" in source
    assert "def build_objective_agent_leaf_task_for_agent" in source
    assert "def attach_leaf_task_ref_to_agent_state" in source
    assert "def validate_objective_agent_leaf_task_registry" in source

    print("PASS: leaf_task_contract_exists")
    print()


def test_build_protagonist_name_options_leaf_task() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_protagonist_leaf_contract_v5_16_6",
        created_at="2026-06-04T15:00:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_protagonist_name_options_v5_16_6",
        label="Generate protagonist name options",
        instruction=(
            "Generate a short list of protagonist name options with one-line "
            "tone notes. Do not decide the final character arc."
        ),
        expected_artifact_type="Name Options",
        created_at="2026-06-04T15:01:00+00:00",
    )

    assert isinstance(leaf_task, ObjectiveAgentLeafTask)
    assert leaf_task.version == OBJECTIVE_AGENT_LEAF_TASK_VERSION
    assert leaf_task.leaf_task_id == "leaf_task_protagonist_name_options_v5_16_6"
    assert leaf_task.owner_agent_id == agent_state.agent_id
    assert leaf_task.owner_node_id == protagonist.objective_node_id
    assert leaf_task.owner_node_label == "Protagonist"
    assert leaf_task.leaf_kind == OBJECTIVE_AGENT_LEAF_KIND_ONE_SHOT
    assert leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED
    assert leaf_task.source_cycle_index == 0
    assert leaf_task.expected_artifact_type == "Name Options"

    validation = validate_objective_agent_leaf_task(leaf_task)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: build_protagonist_name_options_leaf_task")
    print(format_objective_agent_leaf_task(leaf_task))
    print()


def test_register_leaf_task_and_fetch_direct_owner_tasks() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_leaf_registry_v5_16_6",
        created_at="2026-06-04T15:05:00+00:00",
    )

    registry = make_objective_agent_leaf_task_registry()

    first = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_name_options_v5_16_6",
        label="Generate protagonist name options",
        instruction="Generate possible protagonist names.",
        expected_artifact_type="Name Options",
        created_at="2026-06-04T15:06:00+00:00",
    )
    second = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_wound_options_v5_16_6",
        label="Generate wound options",
        instruction="Generate possible internal wound options.",
        expected_artifact_type="Wound Options",
        created_at="2026-06-04T15:07:00+00:00",
    )

    registry = register_objective_agent_leaf_task(
        registry=registry,
        leaf_task=first,
    )
    registry = register_objective_agent_leaf_task(
        registry=registry,
        leaf_task=second,
    )

    validation = validate_objective_agent_leaf_task_registry(registry)

    assert validation.is_valid is True
    assert validation.leaf_task_count == 2
    assert validation.owner_count == 1

    fetched = get_objective_agent_leaf_task(
        registry,
        "leaf_task_name_options_v5_16_6",
    )

    assert fetched is not None
    assert fetched.label == "Generate protagonist name options"

    direct_tasks = get_direct_leaf_tasks_for_agent(
        registry,
        "agent_leaf_registry_v5_16_6",
    )

    assert [task.leaf_task_id for task in direct_tasks] == [
        "leaf_task_name_options_v5_16_6",
        "leaf_task_wound_options_v5_16_6",
    ]

    print("PASS: register_leaf_task_and_fetch_direct_owner_tasks")
    print(format_objective_agent_leaf_task_registry_summary(registry))
    print()


def test_attach_leaf_task_ref_to_agent_state_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    structure_before = child_ids_snapshot(tree)
    metadata_before = dict(protagonist.metadata)

    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_attach_leaf_v5_16_6",
        created_at="2026-06-04T15:10:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_attach_ref_v5_16_6",
        label="Generate protagonist name options",
        instruction="Generate possible protagonist names.",
        expected_artifact_type="Name Options",
        created_at="2026-06-04T15:11:00+00:00",
    )

    updated_state, result = attach_leaf_task_ref_to_agent_state(
        agent_state=agent_state,
        leaf_task=leaf_task,
        updated_at="2026-06-04T15:12:00+00:00",
    )

    assert result.attached is True
    assert result.direct_leaf_count == 1
    assert result.leaf_task_id == "leaf_task_attach_ref_v5_16_6"
    assert updated_state.leaf_task_refs == ["leaf_task_attach_ref_v5_16_6"]
    assert updated_state.consumed_leaf_task_refs == []
    assert updated_state.metadata["direct_leaf_task_count"] == 1
    assert updated_state.metadata["leaf_tasks_are_direct_owner_only"] is True

    # V5.16.6 updates ObjectiveAgentState only. It does not mutate ObjectiveTree.
    assert child_ids_snapshot(tree) == structure_before
    assert protagonist.metadata == metadata_before

    print("PASS: attach_leaf_task_ref_to_agent_state_without_tree_mutation")
    print(result.to_dict())
    print()


def test_agent_metadata_payload_counts_direct_leaf_refs_only() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")

    agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_metadata_leaf_count_v5_16_6",
        created_at="2026-06-04T15:15:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        leaf_task_id="leaf_task_metadata_count_v5_16_6",
        label="Generate protagonist name options",
        instruction="Generate possible protagonist names.",
        expected_artifact_type="Name Options",
        created_at="2026-06-04T15:16:00+00:00",
    )

    updated_state, result = attach_leaf_task_ref_to_agent_state(
        agent_state=agent_state,
        leaf_task=leaf_task,
        updated_at="2026-06-04T15:17:00+00:00",
    )

    assert result.attached is True

    payload = build_objective_agent_metadata_ref_payload(updated_state)

    assert payload["direct_leaf_count"] == 1
    assert payload["consumed_leaf_count"] == 0
    assert payload["agent_id"] == "agent_metadata_leaf_count_v5_16_6"

    print("PASS: agent_metadata_payload_counts_direct_leaf_refs_only")
    print(payload)
    print()


def test_parent_agent_does_not_inherit_child_agent_leaf_refs() -> None:
    tree = build_default_novel_objective_tree_static()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    parent_agent_state = build_objective_agent_state_for_node(
        node=character_system,
        agent_id="agent_character_system_leaf_boundary_v5_16_6",
        created_at="2026-06-04T15:20:00+00:00",
    )

    child_agent_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_protagonist_leaf_boundary_v5_16_6",
        created_at="2026-06-04T15:21:00+00:00",
    )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=child_agent_state,
        leaf_task_id="leaf_task_child_only_v5_16_6",
        label="Generate protagonist name options",
        instruction="Generate possible protagonist names.",
        expected_artifact_type="Name Options",
        created_at="2026-06-04T15:22:00+00:00",
    )

    updated_child_state, result = attach_leaf_task_ref_to_agent_state(
        agent_state=child_agent_state,
        leaf_task=leaf_task,
        updated_at="2026-06-04T15:23:00+00:00",
    )

    assert result.attached is True
    assert updated_child_state.leaf_task_refs == ["leaf_task_child_only_v5_16_6"]

    # Important V5.16 rule: parent card/state should not show sum of descendant leaves.
    assert parent_agent_state.leaf_task_refs == []

    parent_payload = build_objective_agent_metadata_ref_payload(parent_agent_state)
    child_payload = build_objective_agent_metadata_ref_payload(updated_child_state)

    assert parent_payload["direct_leaf_count"] == 0
    assert child_payload["direct_leaf_count"] == 1

    print("PASS: parent_agent_does_not_inherit_child_agent_leaf_refs")
    print()


def test_invalid_leaf_owner_mismatch_blocks_attachment() -> None:
    tree = build_default_novel_objective_tree_static()
    protagonist = find_node_by_label(tree, "Protagonist")
    antagonist = find_node_by_label(tree, "Antagonist / Opposition")

    protagonist_state = build_objective_agent_state_for_node(
        node=protagonist,
        agent_id="agent_protagonist_mismatch_v5_16_6",
        created_at="2026-06-04T15:30:00+00:00",
    )

    antagonist_state = build_objective_agent_state_for_node(
        node=antagonist,
        agent_id="agent_antagonist_mismatch_v5_16_6",
        created_at="2026-06-04T15:31:00+00:00",
    )

    antagonist_leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=antagonist_state,
        leaf_task_id="leaf_task_wrong_owner_v5_16_6",
        label="Generate antagonist pressure options",
        instruction="Generate antagonist pressure options.",
        expected_artifact_type="Pressure Options",
        created_at="2026-06-04T15:32:00+00:00",
    )

    updated_state, result = attach_leaf_task_ref_to_agent_state(
        agent_state=protagonist_state,
        leaf_task=antagonist_leaf_task,
        updated_at="2026-06-04T15:33:00+00:00",
    )

    assert result.attached is False
    assert "leaf_owner_agent_mismatch" in result.blocking_flags
    assert "leaf_owner_node_mismatch" in result.blocking_flags
    assert updated_state is protagonist_state
    assert updated_state.leaf_task_refs == []

    print("PASS: invalid_leaf_owner_mismatch_blocks_attachment")
    print()


def test_v5_16_6_preserves_architecture_boundaries() -> None:
    import objective_agent_leaf_task

    source = inspect.getsource(objective_agent_leaf_task)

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
        "execute_leaf(",
        "spawn_leaf(",
        "create_leaf_task(",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_16_6_preserves_architecture_boundaries")
    print()


if __name__ == "__main__":
    test_leaf_task_contract_exists()
    test_build_protagonist_name_options_leaf_task()
    test_register_leaf_task_and_fetch_direct_owner_tasks()
    test_attach_leaf_task_ref_to_agent_state_without_tree_mutation()
    test_agent_metadata_payload_counts_direct_leaf_refs_only()
    test_parent_agent_does_not_inherit_child_agent_leaf_refs()
    test_invalid_leaf_owner_mismatch_blocks_attachment()
    test_v5_16_6_preserves_architecture_boundaries()

    print("ALL V5.16.6 OBJECTIVE AGENT LEAF TASK CONTRACT TESTS PASSED")