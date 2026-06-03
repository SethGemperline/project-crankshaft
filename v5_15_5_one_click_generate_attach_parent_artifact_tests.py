from __future__ import annotations

import inspect
from types import SimpleNamespace

from map_card_actions import (
    MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS,
    MAP_CARD_ACTION_READY_UPWARD,
    build_map_card_action_state,
)
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    ParentSynthesisArtifact,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.5
# ONE-CLICK GENERATE PARENT / ATTACH UPWARD TESTS
# ============================================================
#
# Purpose:
# - Collapse Generate Parent -> Attach Parent Artifact into one map-card action.
# - Keep the action on the owning parent/workstream card.
# - Make parent completion immediately update root progress.
#
# Boundary:
# - No root draft automation.
# - No true generated leaf-task architecture.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Judgment routing/control.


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


def mark_character_system_children_ready(tree) -> None:
    mark_child_output_accepted(tree, "Protagonist", "protagonist")
    mark_child_output_accepted(tree, "Antagonist / Opposition", "antagonist")
    mark_child_output_accepted(tree, "Supporting Cast", "supporting_cast")


def make_parent_artifact(node) -> ParentSynthesisArtifact:
    return ParentSynthesisArtifact(
        artifact_id="v5_15_5_character_system_parent_artifact",
        owner_objective_node_id=node.objective_node_id,
        artifact_type="V5.14 Parent/Workstream Synthesis Artifact",
        title="Character System — V5.15.5 Parent Artifact",
        integrated_summary=(
            "Character System integrates Protagonist, Antagonist / Opposition, "
            "and Supporting Cast."
        ),
        accepted_facts=[
            "Character System parent artifact fact.",
        ],
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=["Submit upward."],
        source_child_packet_refs=[
            "child_output_protagonist",
            "child_output_antagonist",
            "child_output_supporting_cast",
        ],
        operator_approval_ref="operator_pending_v5_15_5",
        created_at="2026-06-02T09:00:00+00:00",
        provider_run_ref="v5_15_5_test_fixture",
        metadata={
            "level_synthesis_version": (
                "v5_14_3_parent_workstream_synthesis_artifact_builder"
            ),
            "v5_15_5_fixture": True,
        },
    )


def make_shell_stub(tree, selected_label: str):
    selected = find_node_by_label(tree, selected_label)

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected.objective_node_id,
        latest_level_synthesis_parent_artifact_build_result=None,
        latest_level_synthesis_parent_artifact_build_message="",
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message="",
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_artifact_attachment_message="",
        latest_v5_15_5_one_click_parent_artifact_message="",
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


def patch_parent_generation_dependencies():
    originals = {
        "select": CrankshaftUIShell._v5_10_select_objective_node_for_primary_action,
        "build": CrankshaftUIShell._main_workflow_build_level_parent_synthesis_artifact,
    }

    def fake_select(self, node_id, message=""):
        self.selected_objective_node_id = node_id
        self.objective_tree_selection_message = message
        return True

    def fake_build(self):
        tree = self.objective_tree_state
        node = tree.get_node(self.selected_objective_node_id)
        artifact = make_parent_artifact(node)

        self.latest_parent_synthesis_artifact = artifact
        self.latest_parent_synthesis_artifact_message = (
            f"Built parent artifact for {node.label}."
        )
        self.latest_level_synthesis_parent_artifact_build_message = (
            f"Built parent artifact for {node.label}."
        )
        self.latest_level_synthesis_parent_artifact_build_result = SimpleNamespace(
            built=True,
            artifact=artifact,
            message=f"Built parent artifact for {node.label}.",
        )
        return True

    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = fake_select
    CrankshaftUIShell._main_workflow_build_level_parent_synthesis_artifact = fake_build

    return originals


def restore_parent_generation_dependencies(originals):
    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = originals["select"]
    CrankshaftUIShell._main_workflow_build_level_parent_synthesis_artifact = originals["build"]


def test_one_click_parent_generate_attach_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_5_generate_attach_parent_artifact_for_card" in source
    assert "_main_workflow_build_level_parent_synthesis_artifact" in source
    assert "attach_parent_synthesis_artifact_to_objective_node" in source
    assert "This is not the future true leaf-task system" in source

    print("PASS: one_click_parent_generate_attach_contract_exists")
    print()


def test_parent_card_starts_with_generate_parent_action() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    character_system = find_node_by_label(tree, "Character System")

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert state.action_key == MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS
    assert state.button_text == "Generate Parent"
    assert state.action_enabled is True
    assert state.progress_label == "3/3"

    print("PASS: parent_card_starts_with_generate_parent_action")
    print()


def test_one_click_parent_helper_builds_and_attaches_artifact() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree, "Character System")
    character_system = find_node_by_label(tree, "Character System")

    safe_originals = patch_safe_refreshes()
    dependency_originals = patch_parent_generation_dependencies()

    try:
        result = (
            CrankshaftUIShell._v5_15_5_generate_attach_parent_artifact_for_card(
                shell,
                character_system.objective_node_id,
            )
        )
    finally:
        restore_parent_generation_dependencies(dependency_originals)
        restore_safe_refreshes(safe_originals)

    assert result is True
    assert shell.latest_parent_synthesis_artifact is not None
    assert shell.latest_parent_synthesis_artifact_attachment_result is not None
    assert shell.latest_parent_synthesis_artifact_attachment_result.attached is True
    assert "Generated and attached parent artifact for Character System." in (
        shell.latest_v5_15_5_one_click_parent_artifact_message
    )

    assert PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY in character_system.metadata

    latest_payload = character_system.metadata[
        PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY
    ]

    assert latest_payload["artifact_id"] == "v5_15_5_character_system_parent_artifact"
    assert latest_payload["operator_approval_ref"] == (
        f"v5_15_5_auto_attach_parent_{character_system.objective_node_id}"
    )

    print("PASS: one_click_parent_helper_builds_and_attaches_artifact")
    print(shell.latest_v5_15_5_one_click_parent_artifact_message)
    print()


def test_parent_card_becomes_ready_after_one_click_attach() -> None:
    tree = build_default_novel_objective_tree()
    mark_character_system_children_ready(tree)

    shell = make_shell_stub(tree, "Character System")
    character_system = find_node_by_label(tree, "Character System")

    safe_originals = patch_safe_refreshes()
    dependency_originals = patch_parent_generation_dependencies()

    try:
        result = (
            CrankshaftUIShell._v5_15_5_generate_attach_parent_artifact_for_card(
                shell,
                character_system.objective_node_id,
            )
        )
    finally:
        restore_parent_generation_dependencies(dependency_originals)
        restore_safe_refreshes(safe_originals)

    assert result is True

    state = build_map_card_action_state(
        tree=tree,
        objective_node_id=character_system.objective_node_id,
    )

    assert state.action_key == MAP_CARD_ACTION_READY_UPWARD
    assert state.button_text == ""
    assert state.action_enabled is False
    assert state.parent_artifact_ready is True
    assert state.progress_label == "3/3"

    root = find_node_by_label(tree, "Write a Novel")

    root_state = build_map_card_action_state(
        tree=tree,
        objective_node_id=root.objective_node_id,
    )

    assert root_state.progress_label == "1/5"
    assert "Character System" not in root_state.missing_child_labels

    print("PASS: parent_card_becomes_ready_after_one_click_attach")
    print()


def test_map_card_parent_action_routes_to_one_click_parent_helper() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_2_run_map_card_action_for_node
    )

    assert "MAP_CARD_ACTION_GENERATE_PARENT_SYNTHESIS" in source
    assert "_v5_15_5_generate_attach_parent_artifact_for_card" in source

    print("PASS: map_card_parent_action_routes_to_one_click_parent_helper")
    print()


def test_v5_15_5_does_not_generate_root_or_true_leaf_tasks() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_5_generate_attach_parent_artifact_for_card
    )

    forbidden = [
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "leaf_execution",
        "execute_leaf",
        "_v5_13_11_generate_higher_root_draft_manual_action",
        "build_higher_synthesis_root_draft_preview_from_v5_14_gate",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_5_does_not_generate_root_or_true_leaf_tasks")
    print()


if __name__ == "__main__":
    test_one_click_parent_generate_attach_contract_exists()
    test_parent_card_starts_with_generate_parent_action()
    test_one_click_parent_helper_builds_and_attaches_artifact()
    test_parent_card_becomes_ready_after_one_click_attach()
    test_map_card_parent_action_routes_to_one_click_parent_helper()
    test_v5_15_5_does_not_generate_root_or_true_leaf_tasks()

    print("ALL V5.15.5 ONE-CLICK GENERATE / ATTACH PARENT ARTIFACT TESTS PASSED")