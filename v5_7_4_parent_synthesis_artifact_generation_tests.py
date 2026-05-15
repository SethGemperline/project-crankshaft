from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_VERSION,
    UPWARD_COMPLETENESS_PARENT_READY,
    build_parent_synthesis_artifact_from_packet,
    build_parent_synthesis_packet_for_selected_node,
    build_upward_output_packet_from_child_summary,
    format_parent_synthesis_artifact_preview,
    parent_synthesis_artifact_is_reviewable,
    validate_parent_synthesis_artifact,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.7.4
# PARENT SYNTHESIS ARTIFACT GENERATION TESTS
# ============================================================
#
# Purpose:
# - Prove a ParentSynthesisPacket can produce a draft ParentSynthesisArtifact.
# - Prove the draft artifact is previewable before approval/attachment.
# - Prove UI workflow can generate the draft artifact without runtime execution.
#
# Boundary:
# - Draft artifact generation only.
# - No UI execution beyond source/fake-shell calls.
# - No AI call.
# - No ObjectiveTree mutation.
# - No artifact attachment.
# - No autonomous approval.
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


def build_character_system_packet():
    protagonist = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_protagonist_v5_7_4",
        source_objective_node_id="node_protagonist",
        parent_objective_node_id="node_character_system",
        source_label="Protagonist",
        source_structural_role="child_objective",
        objective_answered="Define protagonist goal and arc.",
        artifact_text="Mara wants to recover her brother and learn judgment beyond loyalty.",
        parent_ready_summary="Mara supplies the loyalty/judgment arc for the character system.",
        key_decisions=["Mara's central arc is loyalty versus judgment."],
        assumptions=["The missing brother remains central."],
        open_questions=["How much does Mara know at the start?"],
        conflicts_or_risks=["Risk: loyalty theme may become repetitive."],
        reusable_context=["Use Mara's loyalty pressure in antagonist scenes."],
        completeness_status=UPWARD_COMPLETENESS_PARENT_READY,
        suggested_parent_use="Use as protagonist component.",
    )

    antagonist = build_upward_output_packet_from_child_summary(
        packet_id="upward_packet_antagonist_v5_7_4",
        source_objective_node_id="node_antagonist",
        parent_objective_node_id="node_character_system",
        source_label="Antagonist / Opposition",
        source_structural_role="child_objective",
        objective_answered="Define opposing force.",
        artifact_text="The antagonist controls archive access and manipulates through partial truths.",
        parent_ready_summary="The antagonist pressures Mara's loyalty by controlling information.",
        key_decisions=["Opposition pressure is selective truth."],
        assumptions=["The antagonist knows more than Mara."],
        open_questions=[],
        conflicts_or_risks=["Risk: antagonist needs visible action, not only concept pressure."],
        reusable_context=["Use antagonist as the test of Mara's judgment."],
        completeness_status=UPWARD_COMPLETENESS_PARENT_READY,
        suggested_parent_use="Use as opposition component.",
    )

    packet = build_parent_synthesis_packet_for_selected_node(
        synthesis_packet_id="parent_synthesis_packet_character_system_v5_7_4",
        selected_parent_node_id="node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Integrate character child outputs into one Character System Package.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packets=[protagonist, antagonist],
        operator_notes=["Keep focus on character system integration."],
        synthesis_instructions="Create a draft Character System Package from the child packets.",
        recommended_synthesis_artifact_type="Character System Package",
    )

    return packet


def make_shell_stub(*, tree, selected_objective_node_id):
    shell = SimpleNamespace(
        objective_tree_state=tree,
        selected_objective_node_id=selected_objective_node_id,
        objective_tree_selection_message="V5.7.4 artifact generation fixture.",
        latest_parent_synthesis_packet=None,
        latest_parent_synthesis_packet_message=(
            "No parent synthesis packet has been built yet."
        ),
        latest_parent_synthesis_artifact=None,
        latest_parent_synthesis_artifact_message=(
            "No parent synthesis artifact draft has been generated yet."
        ),
        parent_synthesis_packet_preview_window=None,
        parent_synthesis_packet_preview_text=None,
        drawer_lines=[],
        status_var=FakeStatusVar(),
    )

    def _append_drawer_line(message):
        shell.drawer_lines.append(message)

    shell._append_drawer_line = _append_drawer_line

    return shell


def test_parent_synthesis_artifact_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_ARTIFACT_VERSION
        == "v5_7_4_parent_synthesis_artifact_generation"
    )

    print("PASS: parent_synthesis_artifact_version_exists")
    print()


def test_build_parent_synthesis_artifact_from_packet() -> None:
    packet = build_character_system_packet()

    artifact = build_parent_synthesis_artifact_from_packet(
        packet=packet,
        artifact_id="parent_synthesis_artifact_character_system_v5_7_4",
    )

    assert artifact.artifact_id == "parent_synthesis_artifact_character_system_v5_7_4"
    assert artifact.owner_objective_node_id == "node_character_system"
    assert artifact.artifact_type == "Character System Package"
    assert artifact.title == "Character System — Character System Package"
    assert "integrates child upward packets for Character System" in artifact.integrated_summary
    assert "Mara supplies the loyalty/judgment arc" in artifact.integrated_summary
    assert len(artifact.accepted_facts) == 2
    assert artifact.source_child_packet_refs == [
        "upward_packet_protagonist_v5_7_4",
        "upward_packet_antagonist_v5_7_4",
    ]
    assert artifact.unresolved_questions
    assert artifact.revision_requests
    assert artifact.metadata["draft_only"] is True
    assert artifact.metadata["attached_to_objective_tree"] is False
    assert artifact.metadata["requires_operator_approval"] is True

    validation = validate_parent_synthesis_artifact(artifact)

    assert validation.is_valid
    assert not validation.blocking_flags
    assert "artifact_has_unresolved_questions" in validation.warning_flags
    assert "artifact_has_revision_requests" in validation.warning_flags
    assert parent_synthesis_artifact_is_reviewable(artifact) is True

    print("PASS: build_parent_synthesis_artifact_from_packet")
    print()


def test_format_parent_synthesis_artifact_preview_is_operator_readable() -> None:
    artifact = build_parent_synthesis_artifact_from_packet(
        packet=build_character_system_packet(),
        artifact_id="parent_synthesis_artifact_character_system_v5_7_4",
    )

    text = format_parent_synthesis_artifact_preview(artifact)

    assert "PARENT SYNTHESIS ARTIFACT DRAFT" in text
    assert "Version: v5_7_4_parent_synthesis_artifact_generation" in text
    assert "Artifact Type: Character System Package" in text
    assert "Integrated Summary:" in text
    assert "Accepted Facts:" in text
    assert "Unresolved Questions:" in text
    assert "Revision Requests:" in text
    assert "Recommended Next Actions:" in text
    assert "Source Child Packet Refs:" in text
    assert "upward_packet_protagonist_v5_7_4" in text

    print("PASS: format_parent_synthesis_artifact_preview_is_operator_readable")
    print()


def test_ui_generates_parent_synthesis_artifact_draft_from_selected_node() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(shell)
    CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(shell)

    artifact = shell.latest_parent_synthesis_artifact

    assert artifact is not None
    assert artifact.owner_objective_node_id == character_system.objective_node_id
    assert artifact.artifact_type == "Character System Synthesis Package"
    assert "Character System" in artifact.title
    assert artifact.source_child_packet_refs
    assert "Generated V5.7.4 parent synthesis artifact draft" in (
        shell.latest_parent_synthesis_artifact_message
    )
    assert shell.drawer_lines

    preview_text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "ARTIFACT VALIDATION" in preview_text
    assert "PARENT SYNTHESIS ARTIFACT DRAFT" in preview_text
    assert "Character System Synthesis Package" in preview_text

    print("PASS: ui_generates_parent_synthesis_artifact_draft_from_selected_node")
    print()


def test_main_workflow_generate_artifact_wrapper() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    result = CrankshaftUIShell._main_workflow_generate_parent_synthesis_artifact(shell)

    assert result is True
    assert shell.latest_parent_synthesis_packet is not None
    assert shell.latest_parent_synthesis_artifact is not None
    assert "Parent synthesis artifact draft generated." in shell.status_var.value

    print("PASS: main_workflow_generate_artifact_wrapper")
    print()


def test_preview_window_source_exposes_generate_draft_button() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_parent_synthesis_packet_preview_window)
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert 'text="Generate Draft Artifact"' in source
    assert "command=self._main_workflow_generate_parent_synthesis_artifact" in source

    assert 'text="Generate Synthesis Draft"' in right_panel_source
    assert "command=self._main_workflow_generate_parent_synthesis_artifact" in right_panel_source

    print("PASS: preview_window_source_exposes_generate_draft_button")
    print()


def test_v5_7_4_preserves_draft_generation_only_boundary() -> None:
    methods = [
        build_parent_synthesis_artifact_from_packet,
        validate_parent_synthesis_artifact,
        format_parent_synthesis_artifact_preview,
        parent_synthesis_artifact_is_reviewable,
        CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet,
        CrankshaftUIShell._main_workflow_generate_parent_synthesis_artifact,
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

    print("PASS: v5_7_4_preserves_draft_generation_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.7.4 PARENT SYNTHESIS ARTIFACT GENERATION TESTS")
    print("=" * 80)
    print()

    test_parent_synthesis_artifact_version_exists()
    test_build_parent_synthesis_artifact_from_packet()
    test_format_parent_synthesis_artifact_preview_is_operator_readable()
    test_ui_generates_parent_synthesis_artifact_draft_from_selected_node()
    test_main_workflow_generate_artifact_wrapper()
    test_preview_window_source_exposes_generate_draft_button()
    test_v5_7_4_preserves_draft_generation_only_boundary()

    print("=" * 80)
    print("ALL V5.7.4 PARENT SYNTHESIS ARTIFACT GENERATION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()