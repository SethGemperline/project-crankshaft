from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.5
# CHILD CARD REVIEW / ACCEPT QUICK ACTIONS TESTS
# ============================================================
#
# Purpose:
# - Add compact Accept / Reject actions to child cards when a generated output
#   is ready for operator decision.
# - Keep the center map as the operator workflow surface.
# - Preserve full review window as fallback/detail view.
#
# Boundary:
# - UI action routing only.
# - Does not write upward metadata.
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
        objective_tree_selection_message="V5.10.5 child card review fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_prompt_context=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="No child output has been generated yet.",
        latest_child_output_regeneration_message="No child output regeneration has been requested yet.",
        latest_child_output_review_message="No child output has been reviewed yet.",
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


def fake_generated_latest_source(child):
    return SimpleNamespace(
        source_id=f"source_{child.objective_node_id}_v5_10_5",
        child_objective_node_id=child.objective_node_id,
        child_label=child.label,
        acceptance_status="generated",
        parent_ready_summary=(
            f"{child.label} generated parent-ready summary for V5.10.5."
        ),
        generated_content=(
            f"{child.label} generated content for V5.10.5 review quick actions."
        ),
    )


def test_child_card_review_quick_action_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.5" in source
    assert "CHILD CARD REVIEW / ACCEPT QUICK ACTIONS" in source
    assert "def _v5_10_child_card_review_action_descriptors" in source
    assert "def _v5_10_run_child_card_review_action" in source

    print("PASS: child_card_review_quick_action_helpers_exist")
    print()


def test_generated_latest_child_gets_accept_reject_descriptors() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_child_output_source = fake_generated_latest_source(protagonist)

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    protagonist_status = next(
        child
        for child in snapshot["child_statuses"]
        if child["child_label"] == "Protagonist"
    )

    descriptors = CrankshaftUIShell._v5_10_child_card_review_action_descriptors(
        shell,
        protagonist_status,
    )

    assert [descriptor["button_text"] for descriptor in descriptors] == [
        "Accept",
        "Reject",
    ]
    assert [descriptor["action_key"] for descriptor in descriptors] == [
        "accept_child_output",
        "reject_child_output",
    ]

    print("PASS: generated_latest_child_gets_accept_reject_descriptors")
    print()


def test_non_latest_child_gets_no_accept_reject_descriptors() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_child_output_source = fake_generated_latest_source(protagonist)

    snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)
    antagonist_status = next(
        child
        for child in snapshot["child_statuses"]
        if child["child_label"] == "Antagonist / Opposition"
    )

    descriptors = CrankshaftUIShell._v5_10_child_card_review_action_descriptors(
        shell,
        antagonist_status,
    )

    assert descriptors == []

    print("PASS: non_latest_child_gets_no_accept_reject_descriptors")
    print()


def test_child_card_review_runner_delegates_to_existing_accept_reject_methods() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_run_child_card_review_action)

    assert "_main_workflow_accept_child_output_for_upward_synthesis" in source
    assert "_main_workflow_reject_child_output_for_upward_synthesis" in source
    assert "RuntimeTask" not in source
    assert "RuntimeTopology" not in source

    print("PASS: child_card_review_runner_delegates_to_existing_accept_reject_methods")
    print()


def test_center_workflow_surface_renders_accept_reject_quick_actions() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_v5_10_center_workflow_surface)

    assert "V5.10.5 Child Card Review / Accept Quick Actions" in source
    assert "_v5_10_child_card_review_action_descriptors" in source
    assert "_v5_10_run_child_card_review_action" in source
    assert "review_button_frame = tk.Frame" in source
    assert "review_button = tk.Button" in source

    print("PASS: center_workflow_surface_renders_accept_reject_quick_actions")
    print()


def main() -> None:
    test_child_card_review_quick_action_helpers_exist()
    test_generated_latest_child_gets_accept_reject_descriptors()
    test_non_latest_child_gets_no_accept_reject_descriptors()
    test_child_card_review_runner_delegates_to_existing_accept_reject_methods()
    test_center_workflow_surface_renders_accept_reject_quick_actions()

    print("=" * 80)
    print("ALL V5.10.5 CHILD CARD REVIEW / ACCEPT QUICK ACTIONS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()