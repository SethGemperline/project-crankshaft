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
# PROJECT CRANKSHAFT V5.10.1
# CENTER MAP WORKFLOW OWNERSHIP TESTS
# ============================================================
#
# Purpose:
# - Start the corrected V5.10 center-map reset.
# - Prove the selected-path/card map surface owns workflow visibility.
# - Prove selected parent/workstream child-output state is available from
#   center-map helpers, not the right Workflow State panel.
#
# Boundary:
# - UI/read-only display state only.
# - No AI call.
# - No generation.
# - No acceptance action.
# - No synthesis execution.
# - No review resolution.
# - No ObjectiveTree shape mutation except test fixture metadata bridge.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Judgment routing.
# - No global memory flooding.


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
        objective_tree_selection_message="V5.10.1 center map workflow fixture.",
        latest_child_output_source=None,
        latest_child_output_quality_validation_result=None,
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_attachment_result=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_rebuild_count=0,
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
                f"{child.label} {marker} generated accepted child output for Character System. "
                f"This material should be visible from the center map workflow surface."
            ),
            parent_ready_summary=(
                f"{child.label} {marker} accepted parent-ready summary for Character System synthesis."
            ),
            key_decisions=[
                f"{child.label} {marker} supplies one concrete Character System decision."
            ],
            assumptions=[
                f"{child.label} {marker} assumption supports parent integration."
            ],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[
                f"{child.label} {marker} reusable context for parent synthesis."
            ],
            provider_name="fake_child_output_provider",
            provider_run_ref=f"provider_run_{child.objective_node_id}_{marker}_v5_10_1",
            generation_prompt_ref=f"prompt_{child.objective_node_id}_{marker}_v5_10_1",
        ),
        operator_acceptance_ref=(
            f"operator_acceptance_{child.objective_node_id}_{marker}_v5_10_1"
        ),
        accepted_at="2026-05-18T04:30:00+00:00",
    )


def bridge_all_character_system_children(tree, character_system):
    for child in tree.get_children(character_system.objective_node_id):
        source = build_accepted_source_for_child(
            child,
            character_system,
            marker="ready",
        )

        result = write_child_output_source_to_upward_source_metadata(
            tree=tree,
            child_objective_node_id=child.objective_node_id,
            source=source,
            operator_bridge_ref=(
                f"operator_bridge_{child.objective_node_id}_ready_v5_10_1"
            ),
            notes="V5.10.1 center map workflow fixture.",
        )

        assert result.bridged, result.blocking_flags


def test_center_map_workflow_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.10.1" in source
    assert "CENTER MAP WORKFLOW OWNERSHIP" in source
    assert "def _v5_10_center_workflow_snapshot" in source
    assert "def _render_v5_10_center_workflow_surface" in source
    assert "def _format_v5_10_center_workflow_snapshot" in source
    assert "V5.10.2.2 Compact Center Workflow Surface" in source

    print("PASS: center_map_workflow_helpers_exist")
    print()


def test_card_map_renderer_owns_v5_10_workflow_surface() -> None:
    source = inspect.getsource(CrankshaftUIShell._render_objective_tree_card_map_surface)

    assert (
        "V5.10.1 Center Map Workflow Ownership" in source
        or "V5.15.10.3 stable card-map render surface" in source
    )
    assert "_render_v5_10_center_workflow_surface" in source
    assert "_format_objective_tree_workflow_state_panel" not in source

    print("PASS: card_map_renderer_owns_v5_10_workflow_surface")
    print()


def test_center_workflow_snapshot_detects_missing_child_outputs() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    text = CrankshaftUIShell._format_v5_10_center_workflow_snapshot(shell)

    assert "V5.10.1 CENTER MAP WORKFLOW OWNERSHIP" in text
    assert "Selected workstream: Character System" in text
    assert "Phase: Generate child outputs" in text
    assert "0/3 generated" in text
    assert "0/3 accepted" in text
    assert "0/3 written upward" in text

    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "Supporting Cast" in text
    assert "Upward source: not written" in text

    print("PASS: center_workflow_snapshot_detects_missing_child_outputs")
    print()


def test_center_workflow_snapshot_detects_parent_synthesis_ready() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    bridge_all_character_system_children(tree, character_system)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    text = CrankshaftUIShell._format_v5_10_center_workflow_snapshot(shell)

    assert "V5.10.1 CENTER MAP WORKFLOW OWNERSHIP" in text
    assert "Selected workstream: Character System" in text
    assert "Phase: Parent synthesis ready" in text
    assert "3/3 generated" in text
    assert "3/3 accepted" in text
    assert "3/3 written upward" in text
    assert "Next: Build parent draft from accepted child outputs." in text

    assert "Protagonist" in text
    assert "Antagonist / Opposition" in text
    assert "Supporting Cast" in text
    assert "Upward source: written upward" in text

    print("PASS: center_workflow_snapshot_detects_parent_synthesis_ready")
    print()


def main() -> None:
    test_center_map_workflow_helpers_exist()
    test_card_map_renderer_owns_v5_10_workflow_surface()
    test_center_workflow_snapshot_detects_missing_child_outputs()
    test_center_workflow_snapshot_detects_parent_synthesis_ready()

    print("=" * 80)
    print("ALL V5.10.1 CENTER MAP WORKFLOW OWNERSHIP TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()