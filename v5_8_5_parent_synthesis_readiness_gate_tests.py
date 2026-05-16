from __future__ import annotations

import copy
import inspect
import json
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY,
    PARENT_SYNTHESIS_READINESS_GATE_VERSION,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    build_child_output_source_from_generated_content,
    accept_child_output_source_for_upward_synthesis,
    evaluate_parent_synthesis_readiness_gate,
    format_parent_synthesis_readiness_gate_result,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.8.5
# PARENT SYNTHESIS READINESS GATE TESTS
# ============================================================
#
# Purpose:
# - Prove selected parent/workstream synthesis is READY only when every
#   immediate child has accepted child output bridged into upward-source metadata.
# - Prove missing children are listed accurately.
# - Prove readiness is visible in UI status/preview surfaces.
#
# Boundary:
# - Readiness gate only.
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


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.8.5 parent readiness gate fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        latest_parent_synthesis_readiness_result=None,
        latest_parent_synthesis_readiness_message=(
            "Parent synthesis readiness has not been evaluated yet."
        ),
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
        objective_tree_selected_detail_text=None,
        objective_tree_workflow_state_text=None,
        objective_tree_visual_skeleton_text=None,
        objective_tree_card_map_canvas=None,
        objective_tree_card_map_frame=None,
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def build_accepted_source_for_child(child, parent):
    return accept_child_output_source_for_upward_synthesis(
        build_child_output_source_from_generated_content(
            child_objective_node_id=child.objective_node_id,
            parent_objective_node_id=parent.objective_node_id,
            child_label=child.label,
            child_structural_role="child_objective",
            objective_answered=f"Generate useful child output for {child.label}.",
            generated_content=(
                f"{child.label} generated content for Character System. "
                f"This is accepted child output, not scaffold metadata."
            ),
            parent_ready_summary=(
                f"{child.label} accepted summary for parent Character System synthesis."
            ),
            key_decisions=[
                f"{child.label} contributes a concrete character-system decision."
            ],
            assumptions=[
                f"{child.label} assumption for parent integration."
            ],
            open_questions=[],
            conflicts_or_risks=[],
            reusable_context=[
                f"{child.label} reusable context for Character System."
            ],
            provider_name="fake_child_output_provider",
            provider_run_ref=f"provider_run_{child.label.lower().replace(' ', '_').replace('/', '_')}_v5_8_5",
            generation_prompt_ref=f"prompt_{child.objective_node_id}_v5_8_5",
        ),
        operator_acceptance_ref=f"operator_acceptance_{child.objective_node_id}_v5_8_5",
        accepted_at="2026-05-16T04:40:00+00:00",
    )


def bridge_accepted_child(tree, child, parent):
    source = build_accepted_source_for_child(child, parent)

    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=child.objective_node_id,
        source=source,
        operator_bridge_ref=f"operator_bridge_{child.objective_node_id}_v5_8_5",
        notes="V5.8.5 readiness fixture.",
    )

    assert result.bridged, result.blocking_flags
    return source, result


def bridge_named_children(tree, parent, labels):
    bridged = {}

    for label in labels:
        child = find_node_by_label(tree, label)
        bridged[label] = bridge_accepted_child(tree, child, parent)

    return bridged


def test_readiness_gate_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_READINESS_GATE_VERSION
        == "v5_8_5_parent_synthesis_readiness_gate"
    )

    print("PASS: readiness_gate_version_exists")
    print()


def test_parent_not_ready_when_no_child_outputs_are_accepted() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    tree_before = copy.deepcopy(tree.to_dict())

    result = evaluate_parent_synthesis_readiness_gate(
        tree=tree,
        parent_objective_node_id=character_system.objective_node_id,
    )

    assert result.ready is False
    assert result.parent_label == "Character System"
    assert result.total_child_count == 3
    assert result.accepted_child_count == 0
    assert result.missing_child_count == 3
    assert result.missing_child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    assert any("Protagonist" in flag for flag in result.blocking_flags)
    assert tree.to_dict() == tree_before

    print("PASS: parent_not_ready_when_no_child_outputs_are_accepted")
    print()


def test_parent_not_ready_when_only_some_children_are_accepted() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    bridge_named_children(
        tree,
        character_system,
        ["Protagonist"],
    )

    shape_before = {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }

    result = evaluate_parent_synthesis_readiness_gate(
        tree=tree,
        parent_objective_node_id=character_system.objective_node_id,
    )

    assert result.ready is False
    assert result.total_child_count == 3
    assert result.accepted_child_count == 1
    assert result.missing_child_count == 2
    assert result.accepted_child_labels == ["Protagonist"]
    assert result.missing_child_labels == [
        "Antagonist / Opposition",
        "Supporting Cast",
    ]

    # Readiness evaluation itself does not mutate tree shape.
    assert {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    } == shape_before

    print("PASS: parent_not_ready_when_only_some_children_are_accepted")
    print()


def test_parent_ready_when_all_immediate_children_are_accepted() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    bridge_named_children(
        tree,
        character_system,
        [
            "Protagonist",
            "Antagonist / Opposition",
            "Supporting Cast",
        ],
    )

    result = evaluate_parent_synthesis_readiness_gate(
        tree=tree,
        parent_objective_node_id=character_system.objective_node_id,
    )

    assert result.ready is True
    assert result.total_child_count == 3
    assert result.accepted_child_count == 3
    assert result.missing_child_count == 0
    assert result.accepted_child_labels == [
        "Protagonist",
        "Antagonist / Opposition",
        "Supporting Cast",
    ]
    assert result.missing_child_labels == []
    assert not result.blocking_flags

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: parent_ready_when_all_immediate_children_are_accepted")
    print()


def test_readiness_formatter_is_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    bridge_named_children(
        tree,
        character_system,
        ["Protagonist"],
    )

    result = evaluate_parent_synthesis_readiness_gate(
        tree=tree,
        parent_objective_node_id=character_system.objective_node_id,
    )

    text = format_parent_synthesis_readiness_gate_result(result)

    assert "PARENT SYNTHESIS READINESS GATE" in text
    assert "Version: v5_8_5_parent_synthesis_readiness_gate" in text
    assert "Ready: False" in text
    assert "Parent: Character System" in text
    assert "Accepted Child Outputs: 1/3" in text
    assert "Missing Child Outputs: 2" in text
    assert "[READY] Protagonist" in text
    assert "[MISSING] Antagonist / Opposition" in text
    assert "[MISSING] Supporting Cast" in text

    print("PASS: readiness_formatter_is_operator_readable")
    print()


def test_ui_workflow_reports_not_ready_and_ready_states() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    not_ready = CrankshaftUIShell._main_workflow_check_parent_synthesis_readiness(
        shell
    )

    assert not_ready is False
    assert shell.latest_parent_synthesis_readiness_result is not None
    assert shell.latest_parent_synthesis_readiness_result.ready is False
    assert "Parent synthesis not ready." in shell.status_var.value

    bridge_named_children(
        tree,
        character_system,
        [
            "Protagonist",
            "Antagonist / Opposition",
            "Supporting Cast",
        ],
    )

    ready = CrankshaftUIShell._main_workflow_check_parent_synthesis_readiness(shell)

    assert ready is True
    assert shell.latest_parent_synthesis_readiness_result.ready is True
    assert "Parent synthesis ready." in shell.status_var.value

    print("PASS: ui_workflow_reports_not_ready_and_ready_states")
    print()


def test_packet_metadata_records_readiness_gate_result() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    bridge_named_children(
        tree,
        character_system,
        [
            "Protagonist",
            "Antagonist / Opposition",
            "Supporting Cast",
        ],
    )

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)

    packet = shell.latest_parent_synthesis_packet

    assert packet is not None
    assert PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY in packet.metadata

    readiness_payload = packet.metadata[PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY]

    assert readiness_payload["ready"] is True
    assert readiness_payload["accepted_child_count"] == 3
    assert readiness_payload["missing_child_count"] == 0

    print("PASS: packet_metadata_records_readiness_gate_result")
    print()


def test_preview_and_status_surfaces_include_readiness_gate() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.evaluate_parent_synthesis_readiness_for_selected_node(shell)

    status_text = CrankshaftUIShell._format_parent_synthesis_readiness_gate_status(
        shell
    )

    assert "PARENT SYNTHESIS READINESS STATUS" in status_text
    assert "PARENT SYNTHESIS READINESS GATE" in status_text
    assert "Ready: False" in status_text
    assert "Accepted Child Outputs: 0/3" in status_text

    preview_text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "READINESS MESSAGE" in preview_text
    assert "PARENT SYNTHESIS READINESS GATE" in preview_text
    assert "Missing Child Outputs: 3" in preview_text

    source_detail = inspect.getsource(CrankshaftUIShell._format_selected_objective_detail_panel)
    source_workflow = inspect.getsource(CrankshaftUIShell._format_objective_tree_workflow_state_panel)
    source_buttons = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "_format_parent_synthesis_readiness_gate_status" in source_detail
    assert "_format_parent_synthesis_readiness_gate_status" in source_workflow
    assert 'text="Check Synthesis Readiness"' in source_buttons

    print("PASS: preview_and_status_surfaces_include_readiness_gate")
    print()


def test_v5_8_5_preserves_readiness_gate_boundary() -> None:
    methods = [
        evaluate_parent_synthesis_readiness_gate,
        format_parent_synthesis_readiness_gate_result,
        CrankshaftUIShell.evaluate_parent_synthesis_readiness_for_selected_node,
        CrankshaftUIShell._main_workflow_check_parent_synthesis_readiness,
        CrankshaftUIShell._format_parent_synthesis_readiness_gate_status,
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
        "build_parent_synthesis_artifact_from_packet(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_8_5_preserves_readiness_gate_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.8.5 PARENT SYNTHESIS READINESS GATE TESTS")
    print("=" * 80)
    print()

    test_readiness_gate_version_exists()
    test_parent_not_ready_when_no_child_outputs_are_accepted()
    test_parent_not_ready_when_only_some_children_are_accepted()
    test_parent_ready_when_all_immediate_children_are_accepted()
    test_readiness_formatter_is_operator_readable()
    test_ui_workflow_reports_not_ready_and_ready_states()
    test_packet_metadata_records_readiness_gate_result()
    test_preview_and_status_surfaces_include_readiness_gate()
    test_v5_8_5_preserves_readiness_gate_boundary()

    print("=" * 80)
    print("ALL V5.8.5 PARENT SYNTHESIS READINESS GATE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()