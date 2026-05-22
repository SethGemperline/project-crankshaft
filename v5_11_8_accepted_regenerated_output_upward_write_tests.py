from __future__ import annotations

import inspect

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)

from ui_shell import CrankshaftUIShell

from v5_11_7_regenerated_child_output_review_tests import (
    prepare_shell_with_regenerated_output,
)


# ============================================================
# PROJECT CRANKSHAFT V5.11.8
# ACCEPTED REGENERATED OUTPUT UPWARD WRITE TESTS
# ============================================================
#
# Purpose:
# - Write accepted regenerated child output upward as current child source.
# - Reuse existing V5.8.4 upward-source metadata bridge.
#
# Boundary:
# - upward-source write only.
# - Does not rebuild parent synthesis.
# - Does not resolve review items automatically.
# - Does not recapture review items.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route through Judgment.


def prepare_shell_with_accepted_regenerated_output():
    shell, protagonist = prepare_shell_with_regenerated_output()

    accepted = CrankshaftUIShell._v5_11_accept_regenerated_child_output_for_review_loop(
        shell
    )

    assert accepted is True
    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    )
    assert shell.latest_child_output_upward_source_bridge_result is None

    return shell, protagonist


def test_upward_write_helpers_exist() -> None:
    source = inspect.getsource(CrankshaftUIShell)

    assert "PROJECT CRANKSHAFT V5.11.8" in source
    assert "ACCEPTED REGENERATED OUTPUT UPWARD WRITE BRIDGE" in source
    assert "def _v5_11_write_accepted_regenerated_child_output_upward_source" in source

    print("PASS: upward_write_helpers_exist")
    print()


def test_accepted_regenerated_output_writes_upward_source() -> None:
    shell, protagonist = prepare_shell_with_accepted_regenerated_output()

    result = (
        CrankshaftUIShell._v5_11_write_accepted_regenerated_child_output_upward_source(
            shell
        )
    )

    bridge_result = shell.latest_child_output_upward_source_bridge_result
    source = shell.latest_child_output_source
    node = shell.objective_tree_state.get_node(protagonist.objective_node_id)

    assert result is True
    assert bridge_result is not None
    assert bridge_result.bridged is True
    assert bridge_result.child_objective_node_id == protagonist.objective_node_id
    assert source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert source.metadata["accepted_for_upward_synthesis"] is True
    assert UPWARD_OUTPUT_SOURCE_METADATA_KEY in node.metadata
    assert CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY in node.metadata
    assert "Parent synthesis has not been rebuilt yet" in (
        shell.latest_child_output_upward_source_bridge_message
    )
    assert shell.latest_parent_synthesis_rebuild_result is None

    print("PASS: accepted_regenerated_output_writes_upward_source")
    print()


def test_upward_write_requires_accepted_regenerated_output() -> None:
    shell, _protagonist = prepare_shell_with_regenerated_output()

    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )

    result = (
        CrankshaftUIShell._v5_11_write_accepted_regenerated_child_output_upward_source(
            shell
        )
    )

    assert result is False
    assert shell.latest_child_output_upward_source_bridge_result is None
    assert "has not been accepted yet" in (
        shell.latest_child_output_upward_source_bridge_message
    )

    print("PASS: upward_write_requires_accepted_regenerated_output")
    print()


def test_upward_write_rejects_rejected_regenerated_output() -> None:
    shell, _protagonist = prepare_shell_with_regenerated_output()

    rejected = CrankshaftUIShell._v5_11_reject_regenerated_child_output_for_review_loop(
        shell
    )

    assert rejected is True
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
    )

    result = (
        CrankshaftUIShell._v5_11_write_accepted_regenerated_child_output_upward_source(
            shell
        )
    )

    assert result is False
    assert shell.latest_child_output_upward_source_bridge_result is None
    assert "has not been accepted yet" in (
        shell.latest_child_output_upward_source_bridge_message
    )

    print("PASS: upward_write_rejects_rejected_regenerated_output")
    print()


def test_review_panel_source_exposes_write_regen_upward_button() -> None:
    source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "V5.11.8 Accepted Regenerated Output Upward Write Bridge" in source
    assert "Write Regen Upward" in source
    assert "V5.11.8 upward write bridge" in source

    print("PASS: review_panel_source_exposes_write_regen_upward_button")
    print()


def test_context_block_shows_upward_write_status() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_format_selected_review_item_context_block
    )

    assert "Upward write: complete for accepted regenerated output." in source
    assert "Upward write: pending for accepted regenerated output." in source
    assert "Available now in V5.11.8" in source
    assert "write accepted regenerated output upward" in source

    print("PASS: context_block_shows_upward_write_status")
    print()


def test_upward_write_preserves_boundaries() -> None:
    source = inspect.getsource(
        CrankshaftUIShell._v5_11_write_accepted_regenerated_child_output_upward_source
    )

    forbidden_calls = [
        "build_parent_synthesis_rebuild_result(",
        "update_parent_synthesis_review_capture_item_status(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "request_ai_decomposition_proposal(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in source, forbidden

    assert "_main_workflow_write_accepted_child_output_upward_source" in source

    print("PASS: upward_write_preserves_boundaries")
    print()


def main() -> None:
    test_upward_write_helpers_exist()
    test_accepted_regenerated_output_writes_upward_source()
    test_upward_write_requires_accepted_regenerated_output()
    test_upward_write_rejects_rejected_regenerated_output()
    test_review_panel_source_exposes_write_regen_upward_button()
    test_context_block_shows_upward_write_status()
    test_upward_write_preserves_boundaries()

    print("=" * 80)
    print("ALL V5.11.8 ACCEPTED REGENERATED OUTPUT UPWARD WRITE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()