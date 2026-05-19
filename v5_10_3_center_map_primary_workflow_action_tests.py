from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.3
# CENTER MAP PRIMARY WORKFLOW ACTION TESTS
# ============================================================
#
# Purpose:
# - Add one primary workflow action to the center map surface.
# - Continue removing dependency on side-button piles.
# - Route action through existing UI methods rather than new backend semantics.
#
# Boundary:
# - UI action routing only.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.
# - Does not add autonomous multi-step approval.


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
        objective_tree_selection_message="V5.10.3 center action fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="No child output has been generated yet.",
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


def test_center_primary_action_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.3" in source
    assert "CENTER MAP PRIMARY WORKFLOW ACTION" in source
    assert "def _v5_10_center_primary_action_descriptor" in source
    assert "def _v5_10_run_center_primary_workflow_action" in source

    print("PASS: center_primary_action_helpers_exist")
    print()


def test_center_workflow_surface_renders_single_primary_action_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.3 Center Map Primary Workflow Action" in source
    assert "_v5_10_center_primary_action_descriptor" in source
    assert "_v5_10_run_center_primary_workflow_action" in source
    assert "action_button = tk.Button" in source
    assert "action_descriptor.get(\"button_text\", \"Run\")" in source

    print("PASS: center_workflow_surface_renders_single_primary_action_button")
    print()


def test_primary_action_descriptor_targets_first_missing_child_output() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "generate_missing_child_output"
    assert descriptor["button_text"] == "Generate: Protagonist"
    assert descriptor["target_child_label"] == "Protagonist"
    assert descriptor["target_child_id"]

    print("PASS: primary_action_descriptor_targets_first_missing_child_output")
    print()


def test_primary_action_runner_uses_existing_generation_method() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_run_center_primary_workflow_action)

    assert "generate_child_output_for_selected_objective_node" in source
    assert "write_latest_accepted_child_output_to_upward_source_metadata" in source
    assert "_main_workflow_build_ready_parent_synthesis_draft" in source
    assert "create_runtime_task" not in source
    assert "mutate RuntimeTopology" in source

    print("PASS: primary_action_runner_uses_existing_generation_method")
    print()


def main() -> None:
    test_center_primary_action_helpers_exist()
    test_center_workflow_surface_renders_single_primary_action_button()
    test_primary_action_descriptor_targets_first_missing_child_output()
    test_primary_action_runner_uses_existing_generation_method()

    print("=" * 80)
    print("ALL V5.10.3 CENTER MAP PRIMARY WORKFLOW ACTION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()