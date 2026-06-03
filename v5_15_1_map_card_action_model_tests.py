from __future__ import annotations

import inspect

from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_NODE_OUTPUT,
    MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS,
    MAP_CARD_ACTION_GENERATE_ROOT_DRAFT,
    MAP_CARD_ACTION_MODEL_VERSION,
    MAP_CARD_ACTION_READY_UPWARD,
    MAP_CARD_ACTION_WAITING_FOR_CHILDREN,
    MAP_CARD_NODE_KIND_CHILD_OBJECTIVE,
    MAP_CARD_NODE_KIND_PARENT_WORKSTREAM,
    MAP_CARD_NODE_KIND_ROOT,
    build_map_card_action_state,
    build_map_card_action_states_for_tree,
    format_map_card_action_state,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)


# ============================================================
# PROJECT CRANKSHAFT V5.15.1
# MAP CARD ACTION MODEL TESTS
# ============================================================
#
# Purpose:
# - Define one card-level action state per visible ObjectiveTree node.
# - Show simple 0/1, 1/1, 0/3, 3/3, 0/5, 5/5 counters.
# - Prepare the map to own production actions instead of detached bottom
#   workflow-card controls.
#
# Boundary:
# - Contract/model only.
# - No UI button wiring yet.
# - No action execution.
# - No automatic generation/accept/write-upward.
# - No parent artifact building.
# - No root draft generation.
# - No true generated leaf-task architecture.


DEMO_ROOT_WORKSTREAMS = {
    "Story Foundation": [
        "Premise and Genre",
        "Reader Promise and Tone",
        "Theme and Central Question",
    ],
    "Character System": [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ],
    "Plot and Chapter Structure": [
        "Act I Setup",
        "Act II Escalation",
        "Act III Resolution",
        "Continuity Review",
    ],
    "Setting and World Context": [
        "Primary Setting",
        "Rules and Constraints",
        "Key Locations",
    ],
    "Draft and Review Pipeline": [
        "Opening Scene Plan",
        "Chapter Drafting Pass",
        "Revision and Consistency Pass",
    ],
}


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def marker_for_label(label: str) -> str:
    return (
        label.lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
    )


def mark_child_output_accepted(tree, label: str, marker: str):
    node = find_node_by_label(tree, label)

    node.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "source_kind": "accepted_child_output_source",
        "child_output_source_id": f"child_output_{marker}",
        "acceptance_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        "synthesis_ready": True,
        "parent_ready_summary": (
            f"{label} accepted output summary for {marker}."
        ),
        "accepted_facts": [
            f"{label} accepted fact for {marker}.",
        ],
        "accepted_at": "2026-06-02T08:00:00+00:00",
    }

    return node


def mark_workstream_children_ready(tree, workstream_label: str) -> None:
    for child_label in DEMO_ROOT_WORKSTREAMS[workstream_label]:
        mark_child_output_accepted(
            tree,
            child_label,
            marker_for_label(child_label),
        )


def make_parent_artifact(node, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.15.1 Fixture Parent Artifact",
        integrated_summary=(
            f"{node.label} fixture parent artifact for V5.15.1 map action model."
        ),
        accepted_facts=[
            f"{node.label} parent artifact fact for {marker}.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=[
            "Submit this parent artifact upward.",
        ],
        source_child_packet_refs=[
            f"child_output_{marker}_source",
        ],
        operator_approval_ref=f"approval_{marker}",
        created_at="2026-06-02T09:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}",
        metadata={
            "v5_15_1_fixture": True,
        },
    )


def attach_parent_artifact(tree, label: str, marker: str):
    node = find_node_by_label(tree, label)
    artifact = make_parent_artifact(node, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.15.1 map card action fixture.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert result.attached is True

    return node, artifact, result


def attach_all_root_workstream_artifacts(tree) -> None:
    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        attach_parent_artifact(
            tree,
            workstream_label,
            marker_for_label(workstream_label),
        )


def test_map_card_action_model_contract_exists() -> None:
    import map_card_actions

    source = inspect.getsource(map_card_actions)

    assert MAP_CARD_ACTION_MODEL_VERSION == "v5_15_1_map_card_action_model"
    assert "class MapCardActionState" in source
    assert "def build_map_card_action_state" in source
    assert "def build_map_card_action_states_for_tree" in source
    assert "def format_map_card_action_state" in source
    assert "true leaf" in source.lower()
    assert "future" in source.lower()

    print("PASS: map_card_action_model_contract_exists")
    print()


def test_child_objective_card_shows_generate_before_output_ready() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=protagonist.objective_node_id,
    )

    assert state.built is True
    assert state.label == "Protagonist"
    assert state.node_kind == MAP_CARD_NODE_KIND_CHILD_OBJECTIVE
    assert state.progress_label == "0/1"
    assert state.action_key == MAP_CARD_ACTION_GENERATE_NODE_OUTPUT
    assert state.button_text == "Generate"
    assert state.action_enabled is True
    assert state.node_output_ready is False
    assert "not the future true leaf-task system" in state.detail_line

    print("PASS: child_objective_card_shows_generate_before_output_ready")
    print(format_map_card_action_state(state))
    print()


def test_child_objective_card_shows_ready_after_output_written_upward() -> None:
    tree = build_default_novel_objective_tree()
    mark_child_output_accepted(tree, "Protagonist", "protagonist")

    protagonist = find_node_by_label(tree, "Protagonist")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=protagonist.objective_node_id,
    )

    assert state.built is True
    assert state.label == "Protagonist"
    assert state.progress_label == "1/1"
    assert state.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert state.button_text == ""
    assert state.action_enabled is False
    assert state.node_output_ready is True
    assert state.source_refs == ["child_output_protagonist"]

    print("PASS: child_objective_card_shows_ready_after_output_written_upward")
    print(format_map_card_action_state(state))
    print()


def test_parent_card_shows_progress_until_children_ready() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")

    character_system = find_node_by_label(tree, "Character System")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert state.built is True
    assert state.label == "Character System"
    assert state.node_kind == MAP_CARD_NODE_KIND_PARENT_WORKSTREAM
    assert state.progress_label == "2/3"
    assert state.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN
    assert state.button_text == ""
    assert state.action_enabled is False
    assert state.children_complete is False
    assert state.missing_child_labels == ["Supporting Cast"]

    print("PASS: parent_card_shows_progress_until_children_ready")
    print(format_map_card_action_state(state))
    print()


def test_parent_card_shows_generate_parent_when_all_children_ready() -> None:
    tree = build_default_novel_objective_tree()
    mark_workstream_children_ready(tree, "Character System")

    character_system = find_node_by_label(tree, "Character System")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert state.built is True
    assert state.progress_label == "3/3"
    assert state.action_key == MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS
    assert state.button_text == "Generate Parent"
    assert state.action_enabled is True
    assert state.children_complete is True
    assert state.parent_artifact_ready is False
    assert "can generate its parent/workstream artifact" in state.detail_line

    print("PASS: parent_card_shows_generate_parent_when_all_children_ready")
    print(format_map_card_action_state(state))
    print()


def test_parent_card_shows_ready_after_parent_artifact_attached() -> None:
    tree = build_default_novel_objective_tree()
    mark_workstream_children_ready(tree, "Character System")
    attach_parent_artifact(tree, "Character System", "character_system")

    character_system = find_node_by_label(tree, "Character System")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert state.built is True
    assert state.progress_label == "3/3"
    assert state.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert state.button_text == ""
    assert state.action_enabled is False
    assert state.children_complete is True
    assert state.parent_artifact_ready is True
    assert "ready for its parent/root to consume" in state.detail_line

    print("PASS: parent_card_shows_ready_after_parent_artifact_attached")
    print(format_map_card_action_state(state))
    print()


def test_root_card_shows_zero_to_five_progress_until_ready() -> None:
    tree = build_default_novel_objective_tree()
    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")

    root = find_node_by_label(tree, "Write a Novel")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert state.built is True
    assert state.node_kind == MAP_CARD_NODE_KIND_ROOT
    assert state.progress_label == "2/5"
    assert state.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN
    assert state.button_text == ""
    assert state.action_enabled is False
    assert state.root_gate_ready is False
    assert "Plot and Chapter Structure" in state.missing_child_labels
    assert "Setting and World Context" in state.missing_child_labels
    assert "Draft and Review Pipeline" in state.missing_child_labels

    print("PASS: root_card_shows_zero_to_five_progress_until_ready")
    print(format_map_card_action_state(state))
    print()


def test_root_card_shows_generate_root_draft_when_all_five_ready() -> None:
    tree = build_default_novel_objective_tree()
    attach_all_root_workstream_artifacts(tree)

    root = find_node_by_label(tree, "Write a Novel")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert state.built is True
    assert state.node_kind == MAP_CARD_NODE_KIND_ROOT
    assert state.progress_label == "5/5"
    assert state.action_key == MAP_CARD_ACTION_GENERATE_ROOT_DRAFT
    assert state.button_text == "Generate Root Draft"
    assert state.action_enabled is True
    assert state.root_gate_ready is True
    assert state.children_complete is True

    print("PASS: root_card_shows_generate_root_draft_when_all_five_ready")
    print(format_map_card_action_state(state))
    print()


def test_tree_action_state_builder_covers_all_demo_nodes() -> None:
    tree = build_default_novel_objective_tree()

    states = build_map_card_action_states_for_tree(tree=tree)

    assert len(states) == len(tree.nodes_by_id)
    assert all(state.built for state in states)

    labels = [state.label for state in states]

    assert "Write a Novel" in labels
    assert "Story Foundation" in labels
    assert "Character System" in labels
    assert "Protagonist" in labels

    print("PASS: tree_action_state_builder_covers_all_demo_nodes")
    print(f"State count: {len(states)}")
    print()


if __name__ == "__main__":
    test_map_card_action_model_contract_exists()
    test_child_objective_card_shows_generate_before_output_ready()
    test_child_objective_card_shows_ready_after_output_written_upward()
    test_parent_card_shows_progress_until_children_ready()
    test_parent_card_shows_generate_parent_when_all_children_ready()
    test_parent_card_shows_ready_after_parent_artifact_attached()
    test_root_card_shows_zero_to_five_progress_until_ready()
    test_root_card_shows_generate_root_draft_when_all_five_ready()
    test_tree_action_state_builder_covers_all_demo_nodes()

    print("ALL V5.15.1 MAP CARD ACTION MODEL TESTS PASSED")