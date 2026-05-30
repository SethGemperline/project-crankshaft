from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    accept_child_output_source_for_upward_synthesis,
    build_child_output_source_from_generated_content,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.10.6
# CENTER MAP PARENT DRAFT / ATTACH LOOP TESTS
# ============================================================
#
# Purpose:
# - Continue the center-map workflow after child outputs are ready.
# - Move parent draft / attach / review-capture actions onto the selected
#   parent/workstream center action.
# - Keep using existing parent synthesis UI methods.
#
# Boundary:
# - UI action routing only.
# - Does not create new backend execution semantics.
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
        objective_tree_selection_message="V5.10.6 parent loop fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_child_output_prompt_context=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message=(
            "No parent synthesis artifact draft has been generated yet."
        ),
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_artifact_attachment_message=(
            "No parent synthesis artifact has been attached yet."
        ),
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items have been captured yet."
        ),
        latest_parent_synthesis_rebuild_count=0,
        latest_child_output_generation_message="No child output has been generated yet.",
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


def build_accepted_source_for_child(child, parent, *, marker: str):
    return accept_child_output_source_for_upward_synthesis(
        build_child_output_source_from_generated_content(
            child_objective_node_id=child.objective_node_id,
            parent_objective_node_id=parent.objective_node_id,
            child_label=child.label,
            child_structural_role="child_objective",
            objective_answered=f"Generate accepted child output for {child.label}.",
            generated_content=(
                f"{child.label} {marker} generated accepted child output for V5.10.6."
            ),
            parent_ready_summary=(
                f"{child.label} {marker} accepted parent-ready summary for V5.10.6."
            ),
            key_decisions=[
                f"{child.label} {marker} supplies one concrete decision."
            ],
            assumptions=[],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[],
            provider_name="fake_child_output_provider",
            provider_run_ref=f"provider_run_{child.objective_node_id}_{marker}_v5_10_6",
            generation_prompt_ref=f"prompt_{child.objective_node_id}_{marker}_v5_10_6",
        ),
        operator_acceptance_ref=(
            f"operator_acceptance_{child.objective_node_id}_{marker}_v5_10_6"
        ),
        accepted_at="2026-05-19T05:30:00+00:00",
    )


def bridge_all_children(tree, parent):
    for child in tree.get_children(parent.objective_node_id):
        source = build_accepted_source_for_child(
            child,
            parent,
            marker="ready",
        )

        result = write_child_output_source_to_upward_source_metadata(
            tree=tree,
            child_objective_node_id=child.objective_node_id,
            source=source,
            operator_bridge_ref=(
                f"operator_bridge_{child.objective_node_id}_ready_v5_10_6"
            ),
            notes="V5.10.6 parent loop fixture.",
        )

        assert result.bridged, result.blocking_flags


def test_parent_loop_descriptor_marks_v5_10_6() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_center_primary_action_descriptor)

    assert "V5.10.6 Center Map Parent Draft / Attach Loop" in source
    assert "build_parent_draft" in source
    assert "attach_parent_draft" in source
    assert "workstream_artifact_ready_for_higher_synthesis" in source

    print("PASS: parent_loop_descriptor_marks_v5_10_6")
    print()


def test_parent_ready_descriptor_builds_parent_draft_first() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    bridge_all_children(tree, character_system)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "build_parent_draft"
    assert descriptor["button_text"] == "Build Parent Draft"

    print("PASS: parent_ready_descriptor_builds_parent_draft_first")
    print()


def test_parent_draft_descriptor_next_attaches_artifact() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    bridge_all_children(tree, character_system)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_artifact = SimpleNamespace(
        owner_objective_node_id=character_system.objective_node_id,
        artifact_id="artifact_character_system_v5_10_6",
    )

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is True
    assert descriptor["action_key"] == "attach_parent_draft"
    assert descriptor["button_text"] == "Attach Parent Draft"

    print("PASS: parent_draft_descriptor_next_attaches_artifact")
    print()


def test_attached_parent_descriptor_is_ready_for_higher_synthesis_without_forced_review() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    bridge_all_children(tree, character_system)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )
    shell.latest_parent_synthesis_artifact_attachment_result = SimpleNamespace(
        attached=True,
        objective_node_id=character_system.objective_node_id,
    )

    descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(shell)

    assert descriptor["enabled"] is False
    assert (
        descriptor["action_key"]
        == "workstream_artifact_ready_for_higher_synthesis"
    )
    assert descriptor["button_text"] == "Ready for Higher Synthesis"
    assert "does not force review-question capture" in descriptor["message"]

    print(
        "PASS: attached_parent_descriptor_is_ready_for_higher_synthesis_without_forced_review"
    )
    print()


def test_parent_loop_runner_delegates_to_existing_parent_methods() -> None:
    source = inspect.getsource(CrankshaftUIShell._v5_10_run_center_primary_workflow_action)

    assert "_main_workflow_build_ready_parent_synthesis_draft" in source
    assert "_main_workflow_attach_parent_synthesis_artifact" in source
    assert "_main_workflow_capture_parent_synthesis_review_items" in source
    assert "open_parent_synthesis_packet_preview_window" in source
    assert "create_runtime_task" not in source
    assert "mutate RuntimeTopology" in source

    print("PASS: parent_loop_runner_delegates_to_existing_parent_methods")
    print()


def main() -> None:
    test_parent_loop_descriptor_marks_v5_10_6()
    test_parent_ready_descriptor_builds_parent_draft_first()
    test_parent_draft_descriptor_next_attaches_artifact()
    test_attached_parent_descriptor_is_ready_for_higher_synthesis_without_forced_review()
    test_parent_loop_runner_delegates_to_existing_parent_methods()

    print("=" * 80)
    print("ALL V5.10.6 CENTER MAP PARENT DRAFT / ATTACH LOOP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()