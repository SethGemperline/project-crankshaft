from __future__ import annotations

import inspect
from types import SimpleNamespace

from map_card_actions import MAP_CARD_ACTION_GENERATE_NODE_OUTPUT
from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.15.3
# ONE-CLICK GENERATE / ACCEPT / WRITE-UPWARD TESTS
# ============================================================
#
# Purpose:
# - Collapse Generate -> Accept -> Write upward into one map-card action.
# - Keep the action on the owning node card.
# - Preserve the boundary that this is still prototype node output automation,
#   not true generated leaf-task architecture.
#
# Boundary:
# - No parent synthesis automation.
# - No root synthesis automation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No true generated leaf task system.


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


def make_shell_stub(tree, selected_label: str):
    selected = find_node_by_label(tree, selected_label)

    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected.objective_node_id,
        latest_child_output_source=None,
        latest_child_output_generation_message="",
        latest_child_output_review_message="",
        latest_child_output_upward_source_bridge_result=None,
        latest_child_output_upward_source_bridge_message="",
        latest_v5_15_3_one_click_child_output_message="",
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


def patch_one_click_dependencies():
    originals = {
        "select": CrankshaftUIShell._v5_10_select_objective_node_for_primary_action,
        "generate": CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node,
        "accept": CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis,
        "write": CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source,
    }

    def fake_select(self, node_id, message=""):
        self.selected_objective_node_id = node_id
        self.objective_tree_selection_message = message
        return True

    def fake_generate(self):
        tree = self.objective_tree_state
        node = tree.get_node(self.selected_objective_node_id)

        self.latest_child_output_source = SimpleNamespace(
            source_id=f"generated_{node.objective_node_id}",
            child_objective_node_id=node.objective_node_id,
            child_label=node.label,
            acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
        )
        self.latest_child_output_generation_message = (
            f"Generated child output for {node.label}."
        )
        return True

    def fake_accept(self):
        source = self.latest_child_output_source

        self.latest_child_output_source = SimpleNamespace(
            source_id=source.source_id,
            child_objective_node_id=source.child_objective_node_id,
            child_label=source.child_label,
            acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        )
        self.latest_child_output_review_message = (
            f"Accepted child output for {source.child_label}."
        )
        return True

    def fake_write(self):
        source = self.latest_child_output_source
        tree = self.objective_tree_state
        node = tree.get_node(source.child_objective_node_id)

        node.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
            "source_kind": "accepted_child_output_source",
            "child_output_source_id": source.source_id,
            "child_objective_node_id": source.child_objective_node_id,
            "child_label": source.child_label,
            "acceptance_status": source.acceptance_status,
            "synthesis_ready": True,
            "parent_ready_summary": (
                f"{source.child_label} one-click generated output is ready."
            ),
            "accepted_at": "2026-06-02T08:00:00+00:00",
        }

        self.latest_child_output_upward_source_bridge_result = SimpleNamespace(
            bridged=True,
            child_objective_node_id=source.child_objective_node_id,
            message=f"Wrote {source.child_label} upward.",
        )
        self.latest_child_output_upward_source_bridge_message = (
            f"Wrote {source.child_label} upward."
        )
        return True

    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = fake_select
    CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node = fake_generate
    CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis = fake_accept
    CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source = fake_write

    return originals


def restore_one_click_dependencies(originals):
    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action = originals["select"]
    CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node = originals["generate"]
    CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis = originals["accept"]
    CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source = originals["write"]


def test_one_click_generate_accept_write_contract_exists() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "_v5_15_3_generate_accept_write_node_output_for_card" in source
    assert "_main_workflow_generate_child_output_for_selected_node" in source
    assert "_main_workflow_accept_child_output_for_upward_synthesis" in source
    assert "_main_workflow_write_accepted_child_output_upward_source" in source
    assert "This is not the future true leaf-task system" in source

    print("PASS: one_click_generate_accept_write_contract_exists")
    print()


def test_one_click_helper_generates_accepts_and_writes_upward() -> None:
    tree = build_default_novel_objective_tree()
    shell = make_shell_stub(tree, "Protagonist")

    protagonist = find_node_by_label(tree, "Protagonist")

    safe_originals = patch_safe_refreshes()
    dependency_originals = patch_one_click_dependencies()

    try:
        result = (
            CrankshaftUIShell._v5_15_3_generate_accept_write_node_output_for_card(
                shell,
                protagonist.objective_node_id,
            )
        )
    finally:
        restore_one_click_dependencies(dependency_originals)
        restore_safe_refreshes(safe_originals)

    assert result is True
    assert shell.latest_child_output_source is not None
    assert (
        shell.latest_child_output_source.acceptance_status
        == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    )
    assert shell.latest_child_output_upward_source_bridge_result is not None
    assert shell.latest_child_output_upward_source_bridge_result.bridged is True
    assert "Generated, accepted, and wrote output upward for Protagonist." in (
        shell.latest_v5_15_3_one_click_child_output_message
    )

    metadata = protagonist.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY]

    assert metadata["source_kind"] == "accepted_child_output_source"
    assert metadata["child_label"] == "Protagonist"
    assert metadata["acceptance_status"] == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert metadata["synthesis_ready"] is True

    print("PASS: one_click_helper_generates_accepts_and_writes_upward")
    print(shell.latest_v5_15_3_one_click_child_output_message)
    print()


def test_map_card_generate_action_routes_to_one_click_helper() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_2_run_map_card_action_for_node
    )

    assert "MAP_CARD_ACTION_GENERATE_NODE_OUTPUT" in source
    assert "_v5_15_3_generate_accept_write_node_output_for_card" in source

    print("PASS: map_card_generate_action_routes_to_one_click_helper")
    print()


def test_v5_15_3_does_not_claim_true_leaf_task_system() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_15_3_generate_accept_write_node_output_for_card
    )

    forbidden = [
        "create_leaf_task",
        "spawn_leaf",
        "LeafTask(",
        "leaf_execution",
        "execute_leaf",
    ]

    for text in forbidden:
        assert text not in source, text

    print("PASS: v5_15_3_does_not_claim_true_leaf_task_system")
    print()


if __name__ == "__main__":
    test_one_click_generate_accept_write_contract_exists()
    test_one_click_helper_generates_accepts_and_writes_upward()
    test_map_card_generate_action_routes_to_one_click_helper()
    test_v5_15_3_does_not_claim_true_leaf_task_system()

    print("ALL V5.15.3 ONE-CLICK GENERATE / ACCEPT / WRITE-UPWARD TESTS PASSED")