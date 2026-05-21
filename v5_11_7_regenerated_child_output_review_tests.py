from __future__ import annotations

import inspect

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
)

from ui_shell import CrankshaftUIShell

from v5_11_6_targeted_feedback_regeneration_tests import (
    prepare_shell_with_loaded_feedback,
    make_shell_stub,
    find_node_by_label,
)

from objective_tree_demo_templates import build_default_novel_objective_tree


# ============================================================
# PROJECT CRANKSHAFT V5.11.7
# REGENERATED CHILD OUTPUT REVIEW TESTS
# ============================================================
#
# Purpose:
# - Let operator review, accept, or reject child output regenerated from
#   targeted review feedback.
# - Reuse existing V5.8.3 review/accept/reject methods.
#
# Boundary:
# - review/acceptance state only.
# - Does not write upward-source metadata.
# - Does not rebuild parent synthesis.
# - Does not resolve review items automatically.
# - Does not recapture review items.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


def prepare_shell_with_regenerated_output():
    shell, protagonist = prepare_shell_with_loaded_feedback()

    regenerated = CrankshaftUIShell._v5_11_regenerate_child_output_from_loaded_feedback(
        shell
    )

    assert regenerated is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )

    return shell, protagonist


def test_regenerated_review_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.7" in source
    assert "REGENERATED CHILD OUTPUT REVIEW / ACCEPTANCE BRIDGE" in source
    assert "def _v5_11_latest_regenerated_child_output_matches_loaded_feedback" in source
    assert "def _v5_11_open_regenerated_child_output_review" in source
    assert "def _v5_11_accept_regenerated_child_output_for_review_loop" in source
    assert "def _v5_11_reject_regenerated_child_output_for_review_loop" in source

    print("PASS: regenerated_review_helpers_exist")
    print()


def test_accept_regenerated_child_output_keeps_upward_write_pending() -> None:
    shell, protagonist = prepare_shell_with_regenerated_output()

    result = CrankshaftUIShell._v5_11_accept_regenerated_child_output_for_review_loop(
        shell
    )

    source = shell.latest_child_output_source

    assert result is True
    assert source is not None
    assert source.child_label == "Protagonist"
    assert source.child_objective_node_id == protagonist.objective_node_id
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert source.metadata["accepted_for_upward_synthesis"] is True
    assert source.metadata["upward_source_metadata_written"] is False
    assert shell.latest_child_output_upward_source_bridge_result is None
    assert "Upward write has not run yet" in shell.latest_child_output_review_message

    print("PASS: accept_regenerated_child_output_keeps_upward_write_pending")
    print()


def test_reject_regenerated_child_output_keeps_review_item_available() -> None:
    shell, _protagonist = prepare_shell_with_regenerated_output()

    result = CrankshaftUIShell._v5_11_reject_regenerated_child_output_for_review_loop(
        shell
    )

    source = shell.latest_child_output_source

    assert result is True
    assert source is not None
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
    assert source.metadata["accepted_for_upward_synthesis"] is False
    assert shell.latest_child_output_upward_source_bridge_result is None
    assert "Review item remains available" in shell.latest_child_output_review_message

    print("PASS: reject_regenerated_child_output_keeps_review_item_available")
    print()


def test_open_regenerated_review_requires_matching_output() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._v5_11_open_regenerated_child_output_review(shell)

    assert result is False
    assert "No targeted review feedback has been loaded yet" in (
        shell.latest_child_output_review_message
    )

    print("PASS: open_regenerated_review_requires_matching_output")
    print()


def test_match_helper_rejects_wrong_child_output() -> None:
    shell, _protagonist = prepare_shell_with_regenerated_output()

    # Simulate stale/latest output belonging to a different child.
    shell.latest_child_output_source = shell.latest_child_output_source.__class__(
        **{
            **shell.latest_child_output_source.__dict__,
            "child_label": "Antagonist / Opposition",
        }
    )

    matches, message = (
        CrankshaftUIShell._v5_11_latest_regenerated_child_output_matches_loaded_feedback(
            shell
        )
    )

    assert matches is False
    assert "does not match loaded feedback target" in message

    print("PASS: match_helper_rejects_wrong_child_output")
    print()


def test_review_panel_source_exposes_regenerated_review_buttons() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.7 Regenerated Child Output Review / Acceptance Bridge" in source
    assert "Review Regen" in source
    assert "Accept Regen" in source
    assert "Reject Regen" in source
    assert "V5.11.7 regenerated output review" in source

    print("PASS: review_panel_source_exposes_regenerated_review_buttons")
    print()


def test_context_block_shows_regenerated_review_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Regenerated output review: accepted; upward write not run yet." in source
    assert "Regenerated output review: awaiting operator acceptance." in source
    assert "Available now in V5.11.7" in source
    assert "review / accept / reject regenerated child output" in source

    print("PASS: context_block_shows_regenerated_review_status")
    print()


def test_regenerated_review_preserves_boundaries() -> None:
    methods = [
        CrankshaftUIShell._v5_11_open_regenerated_child_output_review,
        CrankshaftUIShell._v5_11_accept_regenerated_child_output_for_review_loop,
        CrankshaftUIShell._v5_11_reject_regenerated_child_output_for_review_loop,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "update_parent_synthesis_review_capture_item_status(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    assert "_main_workflow_accept_child_output_for_upward_synthesis" in combined
    assert "_main_workflow_reject_child_output_for_upward_synthesis" in combined

    print("PASS: regenerated_review_preserves_boundaries")
    print()


def main() -> None:
    test_regenerated_review_helpers_exist()
    test_accept_regenerated_child_output_keeps_upward_write_pending()
    test_reject_regenerated_child_output_keeps_review_item_available()
    test_open_regenerated_review_requires_matching_output()
    test_match_helper_rejects_wrong_child_output()
    test_review_panel_source_exposes_regenerated_review_buttons()
    test_context_block_shows_regenerated_review_status()
    test_regenerated_review_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.7 REGENERATED CHILD OUTPUT REVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()