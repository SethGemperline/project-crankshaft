from __future__ import annotations

import inspect

from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_NODE_OUTPUT,
    MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS,
    MAP_CARD_ACTION_GENERATE_ROOT_DRAFT,
    MAP_CARD_ACTION_READY_UPWARD,
    MAP_CARD_ACTION_WAITING_FOR_CHILDREN,
    MAP_CARD_NODE_KIND_CHILD_OBJECTIVE,
    MAP_CARD_NODE_KIND_PARENT_WORKSTREAM,
    MAP_CARD_NODE_KIND_ROOT,
    MAP_CARD_PROGRESS_COUNTER_VERSION,
    build_map_card_progress_counter,
    format_map_card_progress_counter,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    ParentSynthesisArtifact,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.4
# PARENT / ROOT PROGRESS COUNTERS TESTS
# ============================================================
#
# Purpose:
# - Make parent/root cards show simple counts like 0/3, 2/3, 3/3, 1/5, 5/5.
# - Keep map card language operator-facing and low-jargon.
# - Preserve map-owned production flow without implementing true leaf systems.
#
# Boundary:
# - Display/model only.
# - No action execution.
# - No generation.
# - No parent synthesis.
# - No root synthesis.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.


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
        "parent_ready_summary": f"{label} accepted output summary for {marker}.",
        "accepted_facts": [f"{label} accepted fact for {marker}."],
        "accepted_at": "2026-06-02T08:00:00+00:00",
    }

    return node


def mark_workstream_children_ready(tree, workstream_label: str) -> None:
    for child_label in DEMO_ROOT_WORKSTREAMS[workstream_label]:
        mark_child_output_accepted(tree, child_label, marker_for_label(child_label))


def make_parent_artifact(node, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.15.4 Parent Artifact",
        integrated_summary=f"{node.label} fixture parent artifact.",
        accepted_facts=[f"{node.label} parent artifact fact."],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=["Submit upward."],
        source_child_packet_refs=[f"child_output_{marker}_source"],
        operator_approval_ref=f"approval_{marker}",
        created_at="2026-06-02T09:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}",
        metadata={"v5_15_4_fixture": True},
    )


def attach_parent_artifact(tree, label: str, marker: str):
    node = find_node_by_label(tree, label)
    artifact = make_parent_artifact(node, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.15.4 progress counter fixture.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert result.attached is True
    return node, artifact, result


def attach_all_root_workstream_artifacts(tree) -> None:
    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        attach_parent_artifact(tree, workstream_label, marker_for_label(workstream_label))


def test_progress_counter_contract_exists() -> None:
    import map_card_actions

    source = inspect.getsource(map_card_actions)

    assert MAP_CARD_PROGRESS_COUNTER_VERSION == "v5_15_4_parent_root_progress_counters"
    assert "class MapCardProgressCounter" in source
    assert "def build_map_card_progress_counter" in source
    assert "def format_map_card_progress_counter" in source

    print("PASS: progress_counter_contract_exists")
    print()


def test_child_counter_before_and_after_output_ready() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    before = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=protagonist.objective_node_id,
    )

    assert before.built is True
    assert before.node_kind == MAP_CARD_NODE_KIND_CHILD_OBJECTIVE
    assert before.progress_label == "0/1"
    assert before.headline == "0/1 ready"
    assert before.subline == "Ready to generate."
    assert before.action_key == MAP_CARD_ACTION_GENERATE_NODE_OUTPUT
    assert before.button_text == "Generate"
    assert before.action_enabled is True

    mark_child_output_accepted(tree, "Protagonist", "protagonist")

    after = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=protagonist.objective_node_id,
    )

    assert after.progress_label == "1/1"
    assert after.headline == "1/1 ready"
    assert after.subline == "Sent upward."
    assert after.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert after.button_text == ""
    assert after.action_enabled is False
    assert after.complete is True

    print("PASS: child_counter_before_and_after_output_ready")
    print(format_map_card_progress_counter(before))
    print(format_map_card_progress_counter(after))
    print()


def test_parent_counter_waiting_and_generate_ready() -> None:
    tree = build_default_novel_objective_tree()

    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")

    character_system = find_node_by_label(tree, "Character System")

    waiting = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert waiting.node_kind == MAP_CARD_NODE_KIND_PARENT_WORKSTREAM
    assert waiting.progress_label == "2/3"
    assert waiting.headline == "2/3 ready"
    assert waiting.subline == "Waiting for children."
    assert waiting.waiting_line == "Waiting on: Supporting Cast"
    assert waiting.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN
    assert waiting.action_enabled is False

    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")

    ready = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert ready.progress_label == "3/3"
    assert ready.headline == "3/3 ready"
    assert ready.subline == "Parent can be generated."
    assert ready.action_key == MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS
    assert ready.button_text == "Generate Parent"
    assert ready.action_enabled is True
    assert ready.ready is True

    print("PASS: parent_counter_waiting_and_generate_ready")
    print(format_map_card_progress_counter(waiting))
    print(format_map_card_progress_counter(ready))
    print()


def test_parent_counter_after_parent_artifact_ready() -> None:
    tree = build_default_novel_objective_tree()

    mark_workstream_children_ready(tree, "Character System")
    attach_parent_artifact(tree, "Character System", "character_system")

    character_system = find_node_by_label(tree, "Character System")

    counter = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert counter.progress_label == "3/3"
    assert counter.headline == "3/3 ready"
    assert counter.subline == "Parent ready for root."
    assert counter.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert counter.action_enabled is False
    assert counter.complete is True

    print("PASS: parent_counter_after_parent_artifact_ready")
    print(format_map_card_progress_counter(counter))
    print()


def test_root_counter_waiting_and_generate_ready() -> None:
    tree = build_default_novel_objective_tree()

    attach_parent_artifact(tree, "Story Foundation", "story_foundation")
    attach_parent_artifact(tree, "Character System", "character_system")

    root = find_node_by_label(tree, "Story Outline")

    waiting = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert waiting.node_kind == MAP_CARD_NODE_KIND_ROOT
    assert waiting.progress_label == "2/5"
    assert waiting.headline == "2/5 ready"
    assert waiting.subline == "Waiting for workstreams."
    assert waiting.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN
    assert waiting.action_enabled is False
    assert "Plot and Chapter Structure" in waiting.missing_child_labels
    assert "Setting and World Context" in waiting.missing_child_labels
    assert "Draft and Review Pipeline" in waiting.missing_child_labels

    attach_all_root_workstream_artifacts(tree)

    ready = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert ready.progress_label == "5/5"
    assert ready.headline == "5/5 ready"
    assert ready.subline == "Root draft can be generated."
    assert ready.action_key == MAP_CARD_ACTION_GENERATE_ROOT_DRAFT
    assert ready.button_text == "Generate Root Draft"
    assert ready.action_enabled is True
    assert ready.ready is True

    print("PASS: root_counter_waiting_and_generate_ready")
    print(format_map_card_progress_counter(waiting))
    print(format_map_card_progress_counter(ready))
    print()


def test_ui_card_builder_uses_progress_counter_surface() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_v5_15_4_map_card_progress_counter_for_node_id" in source
    assert "progress_counter" in source
    assert (
        "waiting_line" in source
        or "_v5_15_12_compact_card_progress_line" in source
    )
    assert (
        "action_card_line" in source
        or "_v5_15_12_compact_card_progress_line" in source
    )
    assert "action_button_text" in source

    print("PASS: ui_card_builder_uses_progress_counter_surface")
    print()


if __name__ == "__main__":
    test_progress_counter_contract_exists()
    test_child_counter_before_and_after_output_ready()
    test_parent_counter_waiting_and_generate_ready()
    test_parent_counter_after_parent_artifact_ready()
    test_root_counter_waiting_and_generate_ready()
    test_ui_card_builder_uses_progress_counter_surface()

    print("ALL V5.15.4 PARENT / ROOT PROGRESS COUNTER TESTS PASSED")