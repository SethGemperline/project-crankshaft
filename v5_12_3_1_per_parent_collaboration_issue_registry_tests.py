from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree
from upward_synthesis import (
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.3.1
# PER-PARENT COLLABORATION ISSUE REGISTRY FOUNDATION TESTS
# ============================================================
#
# Purpose:
# - Preserve captured review-question state by owning parent/workstream.
# - Prove switching the latest active capture does not erase sibling
#   workstream question visibility.
# - Restore a selected parent's registered capture into the existing V5.11
#   Review / Collaboration detail panel on demand.
#
# Boundary:
# - state/display persistence only.
# - No AI/provider calls.
# - No approved guidance writeback.
# - No ObjectiveTree structural mutation.
# - No RuntimeTasks.
# - No RuntimeTopology mutation.
# - No regeneration or synthesis behavior changes.


def find_node_by_label(tree, label: str):
    matches = [
        node
        for node in tree.nodes_by_id.values()
        if node.label == label
    ]

    assert matches, f"Missing node label: {label}"
    return matches[0]


def make_shell_stub(*, tree, selected_objective_node_id):
    return SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        latest_child_output_source=None,
        latest_parent_synthesis_review_capture_result=None,
        latest_parent_synthesis_review_capture_message=(
            "No parent synthesis review items captured."
        ),
        objective_tree_collaboration_issue_registry={},
        objective_tree_collaboration_issue_registry_message=(
            "No registry capture stored."
        ),
    )


def fake_parent_capture(parent_node, child_prompts: list[str], artifact_suffix: str):
    review_items = [
        SimpleNamespace(
            review_item_id=f"{artifact_suffix}_item_{index}",
            status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            question_or_prompt=prompt,
            target_type="unresolved",
            target_node_id="",
            target_label="",
        )
        for index, prompt in enumerate(child_prompts, start=1)
    ]

    return SimpleNamespace(
        captured=True,
        objective_node_id=parent_node.objective_node_id,
        objective_node_label=parent_node.label,
        artifact_id=f"artifact_{artifact_suffix}",
        operator_capture_ref=f"capture_{artifact_suffix}",
        review_item_count=len(review_items),
        open_item_count=len(review_items),
        review_items=review_items,
        message=f"Captured {len(review_items)} review item(s) for {parent_node.label}.",
    )


def prepare_two_parent_registry_shell():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    plot_structure = find_node_by_label(tree, "Plot and Chapter Structure")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    character_capture = fake_parent_capture(
        character_system,
        [
            "Protagonist: What is her personal stake?",
            "Antagonist / Opposition: What pressure does the antagonist apply?",
            "Supporting Cast: Who knows the hidden fact?",
        ],
        "character_system",
    )
    plot_capture = fake_parent_capture(
        plot_structure,
        [
            "Act I Setup: What starts the investigation?",
            "Act II Escalation: What reverses the protagonist's plan?",
            "Act III Resolution: What resolves the core conflict?",
            "Continuity Review: What thread must carry across acts?",
        ],
        "plot_structure",
    )

    return shell, character_system, plot_structure, character_capture, plot_capture


def test_registry_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.12.3.1" in source
    assert "PER-PARENT COLLABORATION ISSUE REGISTRY FOUNDATION" in source
    assert "def _v5_12_3_1_collaboration_issue_registry" in source
    assert "def _v5_12_3_1_store_latest_review_capture_for_parent" in source
    assert "def _v5_12_3_1_registered_review_capture_for_parent" in source
    assert "def _v5_12_3_1_activate_registered_review_capture_for_parent" in source
    assert "def _v5_12_3_1_remove_registered_review_capture_for_parent" in source

    print("PASS: registry_helpers_exist")
    print()


def test_registry_preserves_two_parent_capture_sets() -> None:
    (
        shell,
        character_system,
        plot_structure,
        character_capture,
        plot_capture,
    ) = prepare_two_parent_registry_shell()

    shell.latest_parent_synthesis_review_capture_result = character_capture
    stored_character = (
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(
            shell
        )
    )

    shell.latest_parent_synthesis_review_capture_result = plot_capture
    stored_plot = (
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(
            shell
        )
    )

    registry = shell.objective_tree_collaboration_issue_registry

    assert stored_character is True
    assert stored_plot is True
    assert len(registry) == 2
    assert registry[character_system.objective_node_id] is character_capture
    assert registry[plot_structure.objective_node_id] is plot_capture

    print("PASS: registry_preserves_two_parent_capture_sets")
    print()


def test_center_map_snapshot_uses_selected_parent_registry_not_latest_only() -> None:
    (
        shell,
        character_system,
        plot_structure,
        character_capture,
        plot_capture,
    ) = prepare_two_parent_registry_shell()

    shell.latest_parent_synthesis_review_capture_result = character_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    shell.latest_parent_synthesis_review_capture_result = plot_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    # Latest active capture is Plot, but selected Character System should still
    # display Character System's registered question set.
    shell.selected_objective_node_id = character_system.objective_node_id
    character_snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)

    assert character_snapshot["review_counts"]["captured"] is True
    assert character_snapshot["review_counts"]["total"] == 3
    assert character_snapshot["node_question_counts"]["active_total"] == 3
    assert character_snapshot["node_question_counts"]["mapped_to_children"] == 3

    shell.selected_objective_node_id = plot_structure.objective_node_id
    plot_snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(shell)

    assert plot_snapshot["review_counts"]["captured"] is True
    assert plot_snapshot["review_counts"]["total"] == 4
    assert plot_snapshot["node_question_counts"]["active_total"] == 4
    assert plot_snapshot["node_question_counts"]["mapped_to_children"] == 4

    print("PASS: center_map_snapshot_uses_selected_parent_registry_not_latest_only")
    print()


def test_registered_capture_can_be_reactivated_for_detail_panel() -> None:
    (
        shell,
        character_system,
        _plot_structure,
        character_capture,
        plot_capture,
    ) = prepare_two_parent_registry_shell()

    shell.latest_parent_synthesis_review_capture_result = character_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    shell.latest_parent_synthesis_review_capture_result = plot_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    activated = (
        CrankshaftUIShell._v5_12_3_1_activate_registered_review_capture_for_parent(
            shell,
            character_system.objective_node_id,
        )
    )

    assert activated is True
    assert (
        shell.latest_parent_synthesis_review_capture_result.objective_node_id
        == character_system.objective_node_id
    )
    assert shell.latest_parent_synthesis_review_capture_result.review_item_count == 3

    print("PASS: registered_capture_can_be_reactivated_for_detail_panel")
    print()


def test_removing_one_parent_capture_preserves_sibling_capture() -> None:
    (
        shell,
        character_system,
        plot_structure,
        character_capture,
        plot_capture,
    ) = prepare_two_parent_registry_shell()

    shell.latest_parent_synthesis_review_capture_result = character_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    shell.latest_parent_synthesis_review_capture_result = plot_capture
    CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(shell)

    removed = (
        CrankshaftUIShell._v5_12_3_1_remove_registered_review_capture_for_parent(
            shell,
            character_system.objective_node_id,
        )
    )

    registry = shell.objective_tree_collaboration_issue_registry

    assert removed is True
    assert character_system.objective_node_id not in registry
    assert plot_structure.objective_node_id in registry

    print("PASS: removing_one_parent_capture_preserves_sibling_capture")
    print()


def test_capture_and_rebuild_paths_wire_registry_persistence_and_invalidation() -> None:
    capture_source = inspect.getsource(
        CrankshaftUIShell.capture_review_items_for_latest_parent_synthesis_artifact
    )
    rebuild_source = inspect.getsource(
        CrankshaftUIShell.rebuild_parent_synthesis_draft_from_revised_outputs
    )
    review_open_source = inspect.getsource(
        CrankshaftUIShell.open_v5_11_review_collaboration_panel_from_center_map
    )
    descriptor_source = inspect.getsource(
        CrankshaftUIShell._v5_10_center_primary_action_descriptor
    )

    assert "_v5_12_3_1_store_latest_review_capture_for_parent" in capture_source
    assert "_v5_12_3_1_remove_registered_review_capture_for_parent" in rebuild_source
    assert "_v5_12_3_1_activate_registered_review_capture_for_parent" in review_open_source

    assert descriptor_source.index("if review_captured:") < descriptor_source.index(
        "if not artifact_matches_parent and not artifact_attached:"
    )

    print("PASS: capture_and_rebuild_paths_wire_registry_persistence_and_invalidation")
    print()


def test_registry_helpers_preserve_state_display_only_boundary() -> None:
    methods = [
        CrankshaftUIShell._v5_12_3_1_collaboration_issue_registry,
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent,
        CrankshaftUIShell._v5_12_3_1_registered_review_capture_for_parent,
        CrankshaftUIShell._v5_12_3_1_activate_registered_review_capture_for_parent,
        CrankshaftUIShell._v5_12_3_1_remove_registered_review_capture_for_parent,
    ]

    source = "\n".join(inspect.getsource(method) for method in methods)

    forbidden = [
        "approve_collaboration_guidance(",
        "begin_maintenance_collaboration_session(",
        "request_ai_decomposition_proposal(",
        "generate_child_output_for_selected_objective_node(",
        "build_parent_synthesis_rebuild_result(",
        "write_child_output_source_to_upward_source_metadata(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for item in forbidden:
        assert item not in source, item

    print("PASS: registry_helpers_preserve_state_display_only_boundary")
    print()


def main() -> None:
    test_registry_helpers_exist()
    test_registry_preserves_two_parent_capture_sets()
    test_center_map_snapshot_uses_selected_parent_registry_not_latest_only()
    test_registered_capture_can_be_reactivated_for_detail_panel()
    test_removing_one_parent_capture_preserves_sibling_capture()
    test_capture_and_rebuild_paths_wire_registry_persistence_and_invalidation()
    test_registry_helpers_preserve_state_display_only_boundary()

    print("=" * 80)
    print("ALL V5.12.3.1 PER-PARENT COLLABORATION ISSUE REGISTRY TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()