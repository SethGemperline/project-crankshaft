from __future__ import annotations

import inspect
from types import SimpleNamespace

from higher_synthesis import (
    HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
)
from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_ROOT_DRAFT,
    build_map_card_action_state,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    ParentSynthesisArtifact,
    attach_parent_synthesis_artifact_to_objective_node,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.6
# ROOT CARD GATED ROOT DRAFT PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Route the root card Generate Root Draft action to the corrected V5.14.7
#   gated root draft preview builder.
# - Keep the action on the root ObjectiveTree card.
# - Prove the action builds a root draft preview only after all five root
#   workstream parent artifacts are ready.
#
# Boundary:
# - Does not attach root draft.
# - Does not call provider root generation.
# - Does not implement true generated leaf-task architecture.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


DEMO_ROOT_WORKSTREAMS = [
    "Story Foundation",
    "Character System",
    "Plot and Chapter Structure",
    "Setting and World Context",
    "Draft and Review Pipeline",
]


class DummyStatusVar:
    def __init__(self):
        self.value = ""

    def set(self, value):
        self.value = value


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


def make_parent_artifact(node, marker: str) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id=f"v5_15_6_parent_artifact_{marker}",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="Parent Synthesis Artifact",
        title=f"{node.label} — V5.15.6 Parent Artifact",
        integrated_summary=f"{node.label} fixture parent artifact for root preview.",
        accepted_facts=[f"{node.label} parent artifact fact."],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=["Submit upward."],
        source_child_packet_refs=[f"child_output_{marker}_source"],
        operator_approval_ref=f"approval_{marker}",
        created_at="2026-06-02T09:00:00+00:00",
        provider_run_ref=f"provider_run_{marker}",
        metadata={"v5_15_6_fixture": True},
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
        notes="V5.15.6 root card gated preview fixture.",
        attached_at="2026-06-02T09:15:00+00:00",
    )

    assert result.attached is True

    return node, artifact, result


def attach_all_root_workstream_artifacts(tree) -> None:
    for label in DEMO_ROOT_WORKSTREAMS:
        attach_parent_artifact(tree, label)


def make_shell_stub(tree):
    root = find_node_by_label(tree, "Story Outline")

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=root.objective_node_id,
        latest_v5_15_6_gated_root_draft_preview=None,
        latest_v5_15_6_gated_root_draft_preview_message="",
        latest_higher_synthesis_root_draft_preview=None,
        latest_higher_synthesis_root_draft_preview_message="",
        latest_higher_synthesis_generation_message="",
        status_var=DummyStatusVar(),
        last_action_status_var=DummyStatusVar(),
        drawer_lines=[],
    )

    shell._append_drawer_line = lambda message: shell.drawer_lines.append(message)

    return shell


def patch_safe_refreshes():
    original_detail = CrankshaftUIShell._safe_refresh_selected_objective_detail_panel
    original_workflow = CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel
    original_visual = CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = lambda self: None
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = lambda self: None

    return original_detail, original_workflow, original_visual


def restore_safe_refreshes(originals):
    original_detail, original_workflow, original_visual = originals

    CrankshaftUIShell._safe_refresh_selected_objective_detail_panel = original_detail
    CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel = original_workflow
    CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface = original_visual


def patch_selection():
    original_select = CrankshaftUIShell._v5_10_select_objective_node_for_primary_action

    def fake_select(self, node_id, message=""):
        self.selected_objective_node_id = node_id
        self.objective_tree_selection_message = message
        return True

    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = fake_select

    return original_select


def restore_selection(original_select):
    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = original_select


def test_root_card_gated_preview_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_6_generate_gated_root_draft_preview_for_card" in source
    assert "build_higher_synthesis_root_draft_preview_from_v5_14_gate" in source
    assert "Does not attach the root draft" in source
    assert "does not implement true leaves" in source.lower()

    print("PASS: root_card_gated_preview_contract_exists")
    print()


def test_root_card_exposes_generate_root_draft_when_five_of_five_ready() -> None:
    tree = build_default_novel_objective_tree()
    attach_all_root_workstream_artifacts(tree)

    root = find_node_by_label(tree, "Story Outline")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert state.action_key == MAP_CARD_ACTION_GENERATE_ROOT_DRAFT
    assert state.button_text == "Generate Root Draft"
    assert state.action_enabled is True
    assert state.progress_label == "5/5"
    assert state.root_gate_ready is True

    print("PASS: root_card_exposes_generate_root_draft_when_five_of_five_ready")
    print()


def test_root_card_helper_builds_gated_root_draft_preview() -> None:
    tree = build_default_novel_objective_tree()
    attach_all_root_workstream_artifacts(tree)

    shell = make_shell_stub(tree)
    root = find_node_by_label(tree, "Story Outline")

    safe_originals = patch_safe_refreshes()
    original_select = patch_selection()

    try:
        result = (
            CrankshaftUIShell._v5_15_6_generate_gated_root_draft_preview_for_card(
                shell,
                root.objective_node_id,
            )
        )
    finally:
        restore_selection(original_select)
        restore_safe_refreshes(safe_originals)

    assert result is True
    assert shell.latest_v5_15_6_gated_root_draft_preview is not None
    assert shell.latest_higher_synthesis_root_draft_preview is not None

    preview = shell.latest_v5_15_6_gated_root_draft_preview

    assert preview.built is True
    assert preview.status == HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY
    assert preview.ready_for_operator_review is True
    assert preview.root_label == "Story Outline"
    assert len(preview.workstream_sections) == 5
    assert (
        "Generated gated root draft preview for Write a Novel." in (
            shell.latest_v5_15_6_gated_root_draft_preview_message
        )
        or "Generated gated root draft preview for Story Outline." in (
            shell.latest_v5_15_6_gated_root_draft_preview_message
        )
    )
    print("PASS: root_card_helper_builds_gated_root_draft_preview")
    print(shell.latest_v5_15_6_gated_root_draft_preview_message)
    print()


def test_root_card_helper_blocks_when_five_of_five_not_ready() -> None:
    tree = build_default_novel_objective_tree()
    attach_parent_artifact(tree, "Character System")

    shell = make_shell_stub(tree)
    root = find_node_by_label(tree, "Story Outline")

    safe_originals = patch_safe_refreshes()
    original_select = patch_selection()

    try:
        result = (
            CrankshaftUIShell._v5_15_6_generate_gated_root_draft_preview_for_card(
                shell,
                root.objective_node_id,
            )
        )
    finally:
        restore_selection(original_select)
        restore_safe_refreshes(safe_originals)

    assert result is False
    assert shell.latest_v5_15_6_gated_root_draft_preview is not None
    assert shell.latest_v5_15_6_gated_root_draft_preview.built is False
    assert (
        "Could not build V5.14 gated root draft preview for Write a Novel." in (
            shell.latest_higher_synthesis_root_draft_preview_message
        )
        or "Could not build V5.14 gated root draft preview for Story Outline." in (
            shell.latest_higher_synthesis_root_draft_preview_message
        )
    )

    print("PASS: root_card_helper_blocks_when_five_of_five_not_ready")
    print(shell.latest_higher_synthesis_root_draft_preview_message)
    print()


def test_map_card_root_action_routes_to_v5_15_6_helper() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_2_run_map_card_action_for_node
    )

    assert "MAP_CARD_ACTION_GENERATE_ROOT_DRAFT" in source
    assert "_v5_15_6_generate_gated_root_draft_preview_for_card" in source
    assert "_v5_13_11_generate_higher_root_draft_manual_action" not in source

    print("PASS: map_card_root_action_routes_to_v5_15_6_helper")
    print()


def test_v5_15_6_does_not_attach_root_or_create_leaf_tasks() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_6_generate_gated_root_draft_preview_for_card
    )

    forbidden = [
        "attach_higher_synthesis_root_draft_to_objective_node",
        "attach_root",
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "execute_leaf",
        "create_runtime_task",
        "build_runtime_topology_from_cycle",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_6_does_not_attach_root_or_create_leaf_tasks")
    print()


if __name__ == "__main__":
    test_root_card_gated_preview_contract_exists()
    test_root_card_exposes_generate_root_draft_when_five_of_five_ready()
    test_root_card_helper_builds_gated_root_draft_preview()
    test_root_card_helper_blocks_when_five_of_five_not_ready()
    test_map_card_root_action_routes_to_v5_15_6_helper()
    test_v5_15_6_does_not_attach_root_or_create_leaf_tasks()

    print("ALL V5.15.6 ROOT CARD GATED ROOT DRAFT PREVIEW TESTS PASSED")