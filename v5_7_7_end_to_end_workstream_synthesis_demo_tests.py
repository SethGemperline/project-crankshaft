from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree import validate_objective_tree
from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY,
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.7.7
# END-TO-END WORKSTREAM SYNTHESIS DEMO TESTS
# ============================================================
#
# Purpose:
# - Prove one selected workstream can move through the V5.7 upward path:
#   child outputs -> parent synthesis packet -> draft artifact -> attachment
#   -> review capture.
# - Use meaningful child-output metadata, not empty/dummy plumbing.
# - Use the demo novel Character System workstream as the proving ground.
#
# Boundary:
# - Demo validation only.
# - No AI call.
# - No automatic whole-tree synthesis.
# - No autonomous revision loop.
# - No ObjectiveTree node creation.
# - No ObjectiveTree shape mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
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
        objective_tree_selection_message="V5.7.7 end-to-end synthesis demo fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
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


def seed_meaningful_character_system_child_outputs(tree):
    protagonist = find_node_by_label(tree, "Protagonist")
    antagonist = find_node_by_label(tree, "Antagonist / Opposition")
    supporting_cast = find_node_by_label(tree, "Supporting Cast")

    protagonist.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "objective_answered": (
            "Define the protagonist's external goal, internal pressure, and arc seed."
        ),
        "artifact_text": (
            "Mara wants to recover her missing brother from the city archive. "
            "Her deeper pressure is that loyalty keeps turning into obedience. "
            "Her arc should force her to distinguish loyalty from judgment."
        ),
        "parent_ready_summary": (
            "Mara supplies the Character System's central loyalty/judgment arc: "
            "she wants to recover her brother but must learn when loyalty requires "
            "verification instead of obedience."
        ),
        "key_decisions": [
            "External goal: recover missing brother.",
            "Internal pressure: loyalty versus independent judgment.",
            "Arc seed: loyalty becomes mature only when paired with verification.",
        ],
        "assumptions": [
            "The missing brother remains emotionally central.",
            "The city archive remains a major story location.",
        ],
        "open_questions": [
            "How much does Mara know about the archive at the start?",
        ],
        "conflicts_or_risks": [
            "Risk: loyalty theme may become repetitive without distinct scene pressure.",
        ],
        "reusable_context": [
            "Use Mara's loyalty pressure in every major antagonist encounter.",
        ],
        "completeness_status": UPWARD_COMPLETENESS_PARENT_READY,
        "suggested_parent_use": "Use as protagonist core of the Character System Package.",
        "source_run_ref": "v5_7_7_operator_child_output_protagonist",
    }

    antagonist.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "objective_answered": "Define the opposing force and pressure method.",
        "artifact_text": (
            "The antagonist controls access to archive records and manipulates Mara "
            "through partial truths about her brother. Their pressure method is not "
            "raw force; it is selective disclosure."
        ),
        "parent_ready_summary": (
            "The antagonist functions as an archive gatekeeper who pressures Mara's "
            "loyalty/judgment arc by offering selective truths."
        ),
        "key_decisions": [
            "Opposition role: archive gatekeeper.",
            "Pressure method: selective truth.",
        ],
        "assumptions": [
            "The antagonist knows more about the missing brother than Mara does.",
        ],
        "open_questions": [
            "Should the antagonist believe they are protecting the city?",
        ],
        "conflicts_or_risks": [
            "Risk: antagonist may become too abstract unless tied to visible action.",
        ],
        "reusable_context": [
            "Use antagonist pressure to force Mara to verify what loyalty asks of her.",
        ],
        "completeness_status": UPWARD_COMPLETENESS_PARENT_READY,
        "suggested_parent_use": "Use as opposition component of the Character System Package.",
        "source_run_ref": "v5_7_7_operator_child_output_antagonist",
    }

    supporting_cast.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = {
        "objective_answered": "Define supporting cast functions.",
        "artifact_text": (
            "A skeptical archivist friend challenges Mara's assumptions. A rival "
            "searcher creates urgency. A mentor figure knows old city rules but "
            "withholds context."
        ),
        "parent_ready_summary": (
            "The supporting cast triangulates Mara's arc: friend challenges assumptions, "
            "rival creates urgency, and mentor supplies partial context."
        ),
        "key_decisions": [
            "Friend function: challenge assumptions.",
            "Rival function: create urgency.",
            "Mentor function: partial context and ambiguity.",
        ],
        "assumptions": [
            "Supporting cast should serve the central arc rather than sprawl.",
        ],
        "open_questions": [
            "Should the mentor be trustworthy, compromised, or both?",
        ],
        "conflicts_or_risks": [
            "Risk: too many support roles could dilute the clean character system.",
        ],
        "reusable_context": [
            "Use support roles to externalize Mara's internal judgment conflict.",
        ],
        "completeness_status": UPWARD_COMPLETENESS_PARENT_READY,
        "suggested_parent_use": "Use as supporting cast component of the Character System Package.",
        "source_run_ref": "v5_7_7_operator_child_output_supporting_cast",
    }

    return protagonist, antagonist, supporting_cast


def build_v5_7_7_demo_shell():
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    seed_meaningful_character_system_child_outputs(tree)

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    return shell, tree, character_system


def tree_shape_signature(tree):
    return {
        node_id: tuple(node.child_objective_node_ids)
        for node_id, node in tree.nodes_by_id.items()
    }


def test_v5_7_7_uses_meaningful_child_outputs_not_preview_scaffold() -> None:
    shell, tree, character_system = build_v5_7_7_demo_shell()

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)

    packet = shell.latest_parent_synthesis_packet

    assert packet is not None
    assert packet.selected_parent_label == "Character System"
    assert len(packet.child_packet_summaries) == 3

    joined = "\n".join(packet.child_packet_summaries)

    assert "Mara supplies the Character System's central loyalty/judgment arc" in joined
    assert "archive gatekeeper" in joined
    assert "supporting cast triangulates Mara's arc" in joined

    assert "preview source packet built from current ObjectiveTree child metadata" not in joined
    assert "Replace this preview packet with real accepted child output" not in joined

    print("PASS: v5_7_7_uses_meaningful_child_outputs_not_preview_scaffold")
    print()


def test_v5_7_7_end_to_end_character_system_workstream_flow() -> None:
    shell, tree, character_system = build_v5_7_7_demo_shell()
    shape_before = tree_shape_signature(tree)

    assert CrankshaftUIShell._main_workflow_build_parent_synthesis_packet(shell) is True
    assert CrankshaftUIShell._main_workflow_generate_parent_synthesis_artifact(shell) is True
    assert CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell) is True
    assert CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(shell) is True

    packet = shell.latest_parent_synthesis_packet
    artifact = shell.latest_parent_synthesis_artifact
    attachment = shell.latest_parent_synthesis_artifact_attachment_result
    capture = shell.latest_parent_synthesis_review_capture_result

    assert packet is not None
    assert artifact is not None
    assert attachment is not None and attachment.attached
    assert capture is not None and capture.captured

    assert packet.selected_parent_node_id == character_system.objective_node_id
    assert artifact.owner_objective_node_id == character_system.objective_node_id
    assert attachment.objective_node_id == character_system.objective_node_id
    assert capture.objective_node_id == character_system.objective_node_id

    assert "Character System" in artifact.title
    assert "Mara supplies the Character System's central loyalty/judgment arc" in (
        artifact.integrated_summary
    )
    assert "archive gatekeeper" in artifact.integrated_summary
    assert "supporting cast triangulates Mara's arc" in artifact.integrated_summary

    metadata = character_system.metadata

    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY in metadata
    assert PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY in metadata

    assert metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY][-1]["artifact_id"] == (
        artifact.artifact_id
    )
    assert metadata[PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY]["artifact_id"] == (
        artifact.artifact_id
    )

    assert capture.review_item_count > 0
    assert capture.open_item_count > 0

    # Tree structure is unchanged. V5.7.7 writes only selected-node metadata.
    assert tree_shape_signature(tree) == shape_before

    validation = validate_objective_tree(tree)
    assert validation.is_valid, validation.warning_flags

    print("PASS: v5_7_7_end_to_end_character_system_workstream_flow")
    print()


def test_v5_7_7_status_surfaces_report_attachment_and_review_capture() -> None:
    shell, tree, character_system = build_v5_7_7_demo_shell()

    CrankshaftUIShell._main_workflow_build_parent_synthesis_packet(shell)
    CrankshaftUIShell._main_workflow_generate_parent_synthesis_artifact(shell)
    CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)
    CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(shell)

    status_text = CrankshaftUIShell._format_selected_node_synthesis_artifact_status(
        shell
    )

    assert "SYNTHESIS ARTIFACT STATUS" in status_text
    assert "Attached artifacts: 1" in status_text
    assert "Character System" in status_text
    assert "SYNTHESIS REVIEW CAPTURE" in status_text
    assert "Review items:" in status_text
    assert "Open review items:" in status_text

    preview_text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "PARENT SYNTHESIS PACKET PREVIEW" in preview_text
    assert "PARENT SYNTHESIS ARTIFACT DRAFT" in preview_text
    assert "PARENT SYNTHESIS ARTIFACT ATTACHMENT" in preview_text
    assert "PARENT SYNTHESIS REVIEW CAPTURE" in preview_text
    assert "Captured: True" in preview_text

    print("PASS: v5_7_7_status_surfaces_report_attachment_and_review_capture")
    print()


def test_v5_7_7_scope_stays_selected_workstream_not_root_synthesis() -> None:
    shell, tree, character_system = build_v5_7_7_demo_shell()
    root = tree.get_root_node()
    assert root is not None

    CrankshaftUIShell._main_workflow_build_parent_synthesis_packet(shell)
    CrankshaftUIShell._main_workflow_generate_parent_synthesis_artifact(shell)
    CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(shell)

    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY in character_system.metadata
    assert PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY not in root.metadata

    # The first V5.7 proof is selected workstream synthesis, not full-root synthesis.
    assert shell.latest_parent_synthesis_packet.selected_parent_label == "Character System"
    assert shell.latest_parent_synthesis_artifact.owner_objective_node_id == (
        character_system.objective_node_id
    )

    print("PASS: v5_7_7_scope_stays_selected_workstream_not_root_synthesis")
    print()


def test_v5_7_7_preserves_end_to_end_demo_boundary() -> None:
    methods = [
        CrankshaftUIShell._get_v5_7_upward_output_source_metadata,
        CrankshaftUIShell._build_preview_upward_packets_for_selected_parent,
        CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node,
        CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet,
        CrankshaftUIShell.approve_and_attach_latest_parent_synthesis_artifact_to_selected_node,
        CrankshaftUIShell.capture_review_items_for_latest_parent_synthesis_artifact,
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
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    assert "revision_loop_started = True" not in combined
    assert "automation_allowed = True" not in combined

    print("PASS: v5_7_7_preserves_end_to_end_demo_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.7 END-TO-END WORKSTREAM SYNTHESIS DEMO TESTS")
    print("=" * 80)
    print()

    test_v5_7_7_uses_meaningful_child_outputs_not_preview_scaffold()
    test_v5_7_7_end_to_end_character_system_workstream_flow()
    test_v5_7_7_status_surfaces_report_attachment_and_review_capture()
    test_v5_7_7_scope_stays_selected_workstream_not_root_synthesis()
    test_v5_7_7_preserves_end_to_end_demo_boundary()

    print("=" * 80)
    print("ALL V5.7.7 END-TO-END WORKSTREAM SYNTHESIS DEMO TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()