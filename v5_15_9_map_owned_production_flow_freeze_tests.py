from __future__ import annotations

import inspect

from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_NODE_OUTPUT,
    MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS,
    MAP_CARD_ACTION_GENERATE_ROOT_DRAFT,
    MAP_CARD_ACTION_OPEN_ROOT_PREVIEW,
    MAP_CARD_ACTION_READY_UPWARD,
    MAP_CARD_ACTION_WAITING_FOR_CHILDREN,
    MAP_CARD_ACTION_MODEL_VERSION,
    MAP_CARD_PROGRESS_COUNTER_VERSION,
    build_map_card_action_state,
    build_map_card_progress_counter,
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
# PROJECT CRANKSHAFT V5.15.9
# MAP-OWNED PRODUCTION FLOW FREEZE TESTS
# ============================================================
#
# Purpose:
# - Freeze/check the V5.15 map-owned production flow after V5.15.1-V5.15.8.
# - Prove card-owned actions, simple progress counters, one-click child output,
#   one-click parent artifact attachment, gated root preview, preview display,
#   and legacy bottom workflow demotion are all present together.
#
# Boundary:
# - Validation/freeze only.
# - No new execution behavior.
# - No true generated leaf-task architecture.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Judgment routing/control.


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


def mark_all_workstream_children_ready(tree) -> None:
    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        mark_workstream_children_ready(tree, workstream_label)


def make_parent_artifact(node, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"v5_15_9_parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.15.9 Parent Artifact",
        integrated_summary=f"{node.label} fixture parent artifact.",
        accepted_facts=[
            f"{node.label} parent artifact fact.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=[
            "Submit upward.",
        ],
        source_child_packet_refs=[
            f"child_output_{marker}_source",
        ],
        operator_approval_ref=f"approval_{marker}",
        created_at="2026-06-02T09:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}",
        metadata={
            "v5_15_9_fixture": True,
        },
    )


def attach_parent_artifact(tree, label: str):
    node = find_node_by_label(tree, label)
    marker = marker_for_label(label)
    artifact = make_parent_artifact(node, marker)

    result = attach_parent_synthesis_artifact_to_objective_node(
        tree=tree,
        objective_node_id=node.objective_node_id,
        artifact=artifact,
        operator_approval_ref=f"attach_{marker}",
        notes="V5.15.9 map-owned production flow freeze fixture.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert result.attached is True

    return node, artifact, result


def attach_all_root_workstream_artifacts(tree) -> None:
    for workstream_label in DEMO_ROOT_WORKSTREAMS:
        attach_parent_artifact(tree, workstream_label)


def test_v5_15_versions_exist() -> None:
    assert MAP_CARD_ACTION_MODEL_VERSION == "v5_15_1_map_card_action_model"
    assert MAP_CARD_PROGRESS_COUNTER_VERSION == "v5_15_4_parent_root_progress_counters"

    print("PASS: v5_15_versions_exist")
    print()


def test_map_owned_action_constants_exist() -> None:
    assert MAP_CARD_ACTION_GENERATE_NODE_OUTPUT == "generate_node_output"
    assert MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS == "generate_parent_synthesis"
    assert MAP_CARD_ACTION_GENERATE_ROOT_DRAFT == "generate_root_draft"
    assert MAP_CARD_ACTION_OPEN_ROOT_PREVIEW == "open_root_preview"
    assert MAP_CARD_ACTION_READY_UPWARD == "ready_upward"
    assert MAP_CARD_ACTION_WAITING_FOR_CHILDREN == "waiting_for_children"

    print("PASS: map_owned_action_constants_exist")
    print()


def test_demo_progress_model_matches_map_owned_flow() -> None:
    tree = build_default_novel_objective_tree()

    protagonist = find_node_by_label(tree, "Protagonist")
    character_system = find_node_by_label(tree, "Character System")
    root = find_node_by_label(tree, "Write a Novel")

    protagonist_before = build_map_card_action_state(
        tree=tree,
        objective_node_id=protagonist.objective_node_id,
    )
    assert protagonist_before.progress_label == "0/1"
    assert protagonist_before.action_key == MAP_CARD_ACTION_GENERATE_NODE_OUTPUT

    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")

    character_partial = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )
    assert character_partial.progress_label == "2/3"
    assert character_partial.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN
    assert "Supporting Cast" in character_partial.missing_child_labels

    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")

    character_ready = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )
    assert character_ready.progress_label == "3/3"
    assert character_ready.action_key == MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS
    assert character_ready.button_text == "Generate Parent"

    attach_parent_artifact(tree, "Character System")

    character_done = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )
    assert character_done.progress_label == "3/3"
    assert character_done.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert character_done.subline == "Parent ready for root."

    root_partial = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )
    assert root_partial.progress_label == "1/5"
    assert root_partial.action_key == MAP_CARD_ACTION_WAITING_FOR_CHILDREN

    attach_all_root_workstream_artifacts(tree)

    root_ready = build_map_card_progress_counter(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )
    assert root_ready.progress_label == "5/5"
    assert root_ready.action_key == MAP_CARD_ACTION_GENERATE_ROOT_DRAFT
    assert root_ready.button_text == "Generate Root Draft"

    print("PASS: demo_progress_model_matches_map_owned_flow")
    print()


def test_ui_shell_contains_v5_15_map_owned_helpers() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    required = [
        "_v5_15_2_map_card_action_state_for_node_id",
        "_v5_15_2_run_map_card_action_for_node",
        "_v5_15_3_generate_accept_write_node_output_for_card",
        "_v5_15_4_map_card_progress_counter_for_node_id",
        "_v5_15_5_generate_attach_parent_artifact_for_card",
        "_v5_15_6_generate_gated_root_draft_preview_for_card",
        "_v5_15_7_open_root_preview_display_window",
        "_v5_15_8_legacy_bottom_workflow_enabled",
        "_v5_15_8_toggle_legacy_bottom_workflow_surface",
    ]

    for item in required:
        assert item in source, item

    print("PASS: ui_shell_contains_v5_15_map_owned_helpers")
    print()


def test_visual_card_is_primary_action_surface() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_objective_tree_visual_card)

    assert "_v5_15_4_map_card_progress_counter_for_node_id" in source
    assert "tk.Button" in source
    assert "_v5_15_2_run_map_card_action_for_node" in source
    assert "Open Root Preview" in source
    assert "_v5_15_7_open_root_preview_display_window" in source

    print("PASS: visual_card_is_primary_action_surface")
    print()


def test_legacy_bottom_workflow_is_gated_not_deleted() -> None:
    render_source = inspect.getsource(
        CrankshaftUIShell._render_objective_tree_card_map_surface
    )
    shell_source = inspect.getsource(CrankshaftUIShell)

    assert "def _render_v5_10_center_workflow_surface" in shell_source
    assert "_v5_15_8_legacy_bottom_workflow_enabled" in render_source
    assert "Show Legacy Workflow" in render_source
    assert "_render_v5_10_center_workflow_surface" in render_source

    gate_index = render_source.find("_v5_15_8_legacy_bottom_workflow_enabled")
    render_index = render_source.find("_render_v5_10_center_workflow_surface")

    assert gate_index != -1
    assert render_index != -1
    assert gate_index < render_index

    print("PASS: legacy_bottom_workflow_is_gated_not_deleted")
    print()


def test_v5_15_9_preserves_future_leaf_boundary() -> None:
    ui_source = inspect.getsource(CrankshaftUIShell)
    map_source = inspect.getsource(__import__("map_card_actions"))

    combined = ui_source + "\n" + map_source

    forbidden = [
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "leaf_execution",
        "execute_leaf",
    ]

    for text in forbidden:
        assert text not in combined, text

    assert "true leaf" in combined.lower()
    assert "future" in combined.lower()

    print("PASS: v5_15_9_preserves_future_leaf_boundary")
    print()


def test_v5_15_9_preserves_runtime_and_judgment_boundaries() -> None:
    checked_functions = [
        CrankshaftUIShell._v5_15_3_generate_accept_write_node_output_for_card,
        CrankshaftUIShell._v5_15_5_generate_attach_parent_artifact_for_card,
        CrankshaftUIShell._v5_15_6_generate_gated_root_draft_preview_for_card,
        CrankshaftUIShell._v5_15_7_open_root_preview_display_window,
        CrankshaftUIShell._v5_15_8_toggle_legacy_bottom_workflow_surface,
    ]

    combined = "\n".join(
        inspect.getsource(function)
        for function in checked_functions
    )

    forbidden = [
        "create_runtime_task",
        "execute_runtime_task",
        "build_runtime_topology_from_cycle",
        "RuntimeTopology(",
        "Judgment",
        "judgment",
        "completion_override",
    ]

    for text in forbidden:
        assert text not in combined, text

    print("PASS: v5_15_9_preserves_runtime_and_judgment_boundaries")
    print()


if __name__ == "__main__":
    test_v5_15_versions_exist()
    test_map_owned_action_constants_exist()
    test_demo_progress_model_matches_map_owned_flow()
    test_ui_shell_contains_v5_15_map_owned_helpers()
    test_visual_card_is_primary_action_surface()
    test_legacy_bottom_workflow_is_gated_not_deleted()
    test_v5_15_9_preserves_future_leaf_boundary()
    test_v5_15_9_preserves_runtime_and_judgment_boundaries()

    print("ALL V5.15.9 MAP-OWNED PRODUCTION FLOW FREEZE TESTS PASSED")