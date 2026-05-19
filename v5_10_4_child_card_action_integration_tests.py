from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.4
# CHILD CARD ACTION INTEGRATION TESTS
# ============================================================
#
# Purpose:
# - Move child-specific workflow actions onto child cards.
# - Keep center card map as the operator surface.
# - Avoid reintroducing side-button clutter.
#
# Boundary:
# - UI action routing only.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.
# - Does not add autonomous approval.


class FakeStatusVar:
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


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.10.4 child card action fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="No child output has been generated yet.",
        latest_child_output_regeneration_message="No child output regeneration has been requested yet.",
        latest_child_output_upward_source_bridge_message=(
            "No accepted child output has been bridged into upward-source metadata yet."
        ),
        latest_accepted_output_parent_synthesis_message=(
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def test_child_card_action_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.4" in source
    assert "CHILD CARD ACTION INTEGRATION" in source
    assert "def _v5_10_child_card_action_descriptor" in source
    assert "def _v5_10_run_child_card_workflow_action" in source

    print("PASS: child_card_action_helpers_exist")
    print()


def test_child_card_descriptor_generates_missing_output() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    protagonist = next(
        child
        for child in snapshot["child_statuses"]
        if child["child_label"] == "Protagonist"
    )

    descriptor = CrankshaftUIShell._v5_10_child_card_action_descriptor(
        shell,
        protagonist,
    )

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "generate_child_output"
    assert descriptor["button_text"] == "Generate"
    assert descriptor["target_child_label"] == "Protagonist"

    print("PASS: child_card_descriptor_generates_missing_output")
    print()


def test_child_card_runner_routes_through_existing_methods() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_run_child_card_workflow_action)

    assert "generate_child_output_for_selected_objective_node" in source
    assert "regenerate_child_output_for_selected_objective_node" in source
    assert "open_child_output_review_window" in source
    assert "write_latest_accepted_child_output_to_upward_source_metadata" in source
    assert "RuntimeTask" not in source
    assert "RuntimeTopology" not in source

    print("PASS: child_card_runner_routes_through_existing_methods")
    print()


def test_center_workflow_surface_renders_child_action_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.4 Child Card Action Integration" in source
    assert "_v5_10_child_card_action_descriptor" in source
    assert "_v5_10_run_child_card_workflow_action" in source
    assert "child_button = tk.Button" in source

    print("PASS: center_workflow_surface_renders_child_action_button")
    print()


def main() -> None:
    test_child_card_action_helpers_exist()
    test_child_card_descriptor_generates_missing_output()
    test_child_card_runner_routes_through_existing_methods()
    test_center_workflow_surface_renders_child_action_button()

    print("=" * 80)
    print("ALL V5.10.4 CHILD CARD ACTION INTEGRATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()