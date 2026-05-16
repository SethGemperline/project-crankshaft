from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_SOURCE_METADATA_KEY,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    ChildOutputUpwardSourceBridgeResult,
    child_output_source_is_synthesis_ready,
    format_child_output_upward_source_bridge_result,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.4
# ACCEPTED OUTPUT -> UPWARD SOURCE BRIDGE TESTS
# ============================================================
#
# Purpose:
# - Prove accepted child output can be written into ObjectiveTree node metadata.
# - Prove V5.7 upward synthesis reader sees accepted child output source.
# - Prove parent synthesis packet uses accepted child output instead of scaffold.
#
# Boundary:
# - Bridge only.
# - Requires accepted child output.
# - Mutates only selected child ObjectiveTreeNode.metadata.
# - No AI call.
# - No parent synthesis execution.
# - No ObjectiveTree node creation.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No artifact attachment.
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


def make_shell_stub(*, tree, selected_objective_node_id, provider=None):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.8.4 accepted output bridge fixture.",
        child_output_generation_provider=provider,
        ai_decomposition_response_provider=None,
        latest_child_output_source=None,
        latest_child_output_generation_message=(
            "No child output has been generated yet."
        ),
        latest_child_output_generation_raw_text="",
        latest_child_output_review_message=(
            "No child output has been reviewed yet."
        ),
        latest_child_output_upward_source_bridge_result=None,
        latest_child_output_upward_source_bridge_message=(
            "No accepted child output has been bridged into upward-source metadata yet."
        ),
        child_output_review_window=None,
        child_output_review_text=None,
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        drawer_lines=[],
        status_var=FakeStatusVar(),
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        objective_tree_visual_skeleton_text=None,
        objective_tree_card_map_canvas=None,
        objective_tree_card_map_frame=None,
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def fake_child_output_provider(prompt: str, schema: dict) -> str:
    assert "PROJECT CRANKSHAFT V5.8.2" in prompt
    assert "Protagonist" in prompt
    assert "Character System" in prompt

    return json.dumps(
        {
            "objective_answered": (
                "Generate a protagonist component for the Character System workstream."
            ),
            "generated_content": (
                "Mara is a courier whose brother vanished after entering the city archive. "
                "Her role is to test whether loyalty can mature into judgment instead "
                "of collapsing into obedience."
            ),
            "parent_ready_summary": (
                "Mara gives the Character System a protagonist arc about loyalty, "
                "verification, and independent judgment."
            ),
            "key_decisions": [
                "External goal: recover missing brother.",
                "Internal pressure: loyalty versus verification.",
            ],
            "assumptions": [
                "The city archive is a major setting anchor.",
            ],
            "open_questions": [
                "Does Mara know why her brother entered the archive?",
            ],
            "conflicts_or_risks": [
                "Risk: loyalty theme may become repetitive without distinct scene pressure.",
            ],
            "reusable_context": [
                "Use Mara's loyalty pressure in antagonist scenes.",
            ],
            "provider_run_ref": "fake_provider_run_protagonist_v5_8_4",
            "generation_prompt_ref": "fake_prompt_protagonist_v5_8_4",
        }
    )


def build_shell_with_accepted_protagonist_output():
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    assert CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(
        shell
    )
    assert CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
        shell
    )

    assert shell.latest_child_output_source is not None
    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    )
    assert child_output_source_is_synthesis_ready(shell.latest_child_output_source)

    return shell, tree, protagonist


def test_bridge_version_exists() -> None:
    assert (
        CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION
        == "v5_8_4_accepted_output_upward_source_bridge"
    )

    print("PASS: bridge_version_exists")
    print()


def test_write_accepted_child_output_to_upward_source_metadata() -> None:
    shell, tree, protagonist = build_shell_with_accepted_protagonist_output()
    tree_before = copy.deepcopy(tree.to_dict())

    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=protagonist.objective_node_id,
        source=shell.latest_child_output_source,
        operator_bridge_ref="operator_bridge_protagonist_v5_8_4",
        notes="Bridge accepted Protagonist output.",
    )

    assert isinstance(result, ChildOutputUpwardSourceBridgeResult)
    assert result.bridged
    assert result.child_objective_node_id == protagonist.objective_node_id
    assert result.child_label == "Protagonist"
    assert result.source_id == shell.latest_child_output_source.source_id
    assert result.upward_metadata_key == UPWARD_OUTPUT_SOURCE_METADATA_KEY
    assert result.child_output_metadata_key == CHILD_OUTPUT_SOURCE_METADATA_KEY
    assert result.synthesis_ready
    assert not result.blocking_flags

    metadata = protagonist.metadata

    assert CHILD_OUTPUT_SOURCE_METADATA_KEY in metadata
    assert UPWARD_OUTPUT_SOURCE_METADATA_KEY in metadata
    assert CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY in metadata

    child_source_payload = metadata[CHILD_OUTPUT_SOURCE_METADATA_KEY]
    upward_payload = metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY]
    bridge_payload = metadata[CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY]

    assert child_source_payload["source_id"] == shell.latest_child_output_source.source_id
    assert child_source_payload["acceptance_status"] == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
    assert child_source_payload["metadata"]["upward_source_metadata_written"] is True

    assert upward_payload["source_kind"] == "accepted_child_output_source"
    assert upward_payload["synthesis_ready"] is True
    assert upward_payload["artifact_text"] == shell.latest_child_output_source.generated_content
    assert upward_payload["parent_ready_summary"] == (
        shell.latest_child_output_source.parent_ready_summary
    )
    assert upward_payload["completeness_status"] == "parent_ready"

    assert bridge_payload["bridge_version"] == CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION
    assert bridge_payload["operator_bridge_ref"] == "operator_bridge_protagonist_v5_8_4"

    # Tree shape is unchanged; only selected child metadata changed.
    assert tree.root_objective_node_id == tree_before["root_objective_node_id"]
    assert set(tree.nodes_by_id.keys()) == set(tree_before["nodes_by_id"].keys())

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: write_accepted_child_output_to_upward_source_metadata")
    print()


def test_bridge_blocks_unaccepted_child_output_without_tree_mutation() -> None:
    tree = build_default_novel_objective_tree()
    protagonist = find_node_by_label(tree, "Protagonist")
    tree_before = copy.deepcopy(tree.to_dict())

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=protagonist.objective_node_id,
        provider=fake_child_output_provider,
    )

    CrankshaftUIShell._main_workflow_generate_child_output_for_selected_node(shell)

    assert shell.latest_child_output_source.acceptance_status == (
        CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )

    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=protagonist.objective_node_id,
        source=shell.latest_child_output_source,
        operator_bridge_ref="operator_bridge_unaccepted_v5_8_4",
    )

    assert not result.bridged
    assert "child_output_source_not_synthesis_ready" in result.blocking_flags
    assert tree.to_dict() == tree_before

    print("PASS: bridge_blocks_unaccepted_child_output_without_tree_mutation")
    print()


def test_ui_workflow_writes_accepted_child_output_upward_source() -> None:
    shell, tree, protagonist = build_shell_with_accepted_protagonist_output()

    result = CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source(
        shell
    )

    assert result is True
    assert shell.latest_child_output_upward_source_bridge_result is not None
    assert shell.latest_child_output_upward_source_bridge_result.bridged
    assert "Accepted child output written as upward source." in shell.status_var.value

    metadata = protagonist.metadata

    assert UPWARD_OUTPUT_SOURCE_METADATA_KEY in metadata
    assert metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY]["synthesis_ready"] is True
    assert metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY]["source_kind"] == (
        "accepted_child_output_source"
    )

    print("PASS: ui_workflow_writes_accepted_child_output_upward_source")
    print()


def test_parent_synthesis_packet_uses_accepted_upward_source_not_scaffold() -> None:
    shell, tree, protagonist = build_shell_with_accepted_protagonist_output()
    character_system = find_node_by_label(tree, "Character System")

    CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source(shell)

    shell.selected_objective_node_id = character_system.objective_node_id

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)

    packet = shell.latest_parent_synthesis_packet

    assert packet is not None
    assert packet.selected_parent_label == "Character System"

    protagonist_summaries = [
        summary
        for summary in packet.child_packet_summaries
        if "Protagonist" in summary
    ]

    assert protagonist_summaries
    protagonist_summary = protagonist_summaries[0]

    assert "Mara gives the Character System a protagonist arc" in protagonist_summary
    assert "preview source packet built from current ObjectiveTree child metadata" not in (
        protagonist_summary
    )
    assert "Replace this preview packet with real accepted child output" not in (
        protagonist_summary
    )

    print("PASS: parent_synthesis_packet_uses_accepted_upward_source_not_scaffold")
    print()


def test_bridge_status_and_review_window_content_are_operator_readable() -> None:
    shell, tree, protagonist = build_shell_with_accepted_protagonist_output()

    CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source(shell)

    status_text = CrankshaftUIShell._format_child_output_upward_source_bridge_status(
        shell
    )

    assert "CHILD OUTPUT UPWARD SOURCE BRIDGE STATUS" in status_text
    assert "CHILD OUTPUT UPWARD SOURCE BRIDGE" in status_text
    assert "Bridged: True" in status_text
    assert "Child: Protagonist" in status_text
    assert "Synthesis Ready: True" in status_text

    review_text = CrankshaftUIShell._format_child_output_review_window_content(shell)

    assert "UPWARD SOURCE BRIDGE" in review_text
    assert "Bridged accepted child output for Protagonist" in review_text
    assert "CHILD OUTPUT UPWARD SOURCE BRIDGE" in review_text

    print("PASS: bridge_status_and_review_window_content_are_operator_readable")
    print()


def test_bridge_buttons_are_exposed() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    review_window_source = inspect.getsource(CrankshaftUIShell.open_child_output_review_window)

    assert 'text="Write Upward Source"' in right_panel_source
    assert "command=self._main_workflow_write_accepted_child_output_upward_source" in (
        right_panel_source
    )

    assert 'text="Write Upward Source"' in review_window_source
    assert "command=self._main_workflow_write_accepted_child_output_upward_source" in (
        review_window_source
    )

    print("PASS: bridge_buttons_are_exposed")
    print()


def test_v5_8_4_preserves_bridge_only_boundary() -> None:
    methods = [
        write_child_output_source_to_upward_source_metadata,
        format_child_output_upward_source_bridge_result,
        CrankshaftUIShell.write_latest_accepted_child_output_to_upward_source_metadata,
        CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source,
        CrankshaftUIShell._format_child_output_upward_source_bridge_status,
    ]

    combined = "\n".join(inspect.getsource(method) for method in methods)

    forbidden_calls = [
        "request_ai_decomposition_proposal(",
        "create_parent_orchestration_unit(",
        "add_child_work_assignment(",
        "approve_decomposition_proposal_into_parent_assignments(",
        "create_runtime_task(",
        "execute_runtime_task_with_microcycle(",
        "build_runtime_topology_from_cycle(",
        "apply_objective_tree_preview_to_tree(",
        "link_parent_orchestration_to_objective_tree(",
        ".add_child_node(",
        ".add_root_node(",
        "run_full_cycle(",
        "run_active_scoped_runtime_task(",
        "assign_triad_to_objective_node(",
        "attach_parent_synthesis_artifact_to_objective_node(",
        "capture_parent_synthesis_review_items_on_attached_artifact(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_8_4_preserves_bridge_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.4 ACCEPTED OUTPUT -> UPWARD SOURCE BRIDGE TESTS")
    print("=" * 80)
    print()

    test_bridge_version_exists()
    test_write_accepted_child_output_to_upward_source_metadata()
    test_bridge_blocks_unaccepted_child_output_without_tree_mutation()
    test_ui_workflow_writes_accepted_child_output_upward_source()
    test_parent_synthesis_packet_uses_accepted_upward_source_not_scaffold()
    test_bridge_status_and_review_window_content_are_operator_readable()
    test_bridge_buttons_are_exposed()
    test_v5_8_4_preserves_bridge_only_boundary()

    print("=" * 80)
    print("ALL V5.8.4 ACCEPTED OUTPUT -> UPWARD SOURCE BRIDGE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()