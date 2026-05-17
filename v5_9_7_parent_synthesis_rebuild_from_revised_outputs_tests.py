from __future__ import annotations

import inspect
from types import SimpleNamespace

from objective_tree_demo_templates import build_default_novel_objective_tree

from upward_synthesis import (
    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY,
    PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION,
    PARENT_SYNTHESIS_REBUILD_METADATA_KEY,
    accept_child_output_source_for_upward_synthesis,
    build_child_output_source_from_generated_content,
    build_parent_synthesis_rebuild_result,
    format_parent_synthesis_rebuild_result,
    write_child_output_source_to_upward_source_metadata,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.9.7
# PARENT SYNTHESIS REBUILD FROM REVISED OUTPUTS TESTS
# ============================================================
#
# Purpose:
# - Rebuild selected parent/workstream synthesis from current accepted child outputs.
# - Confirm revised accepted child output replaces older accepted output in the
#   rebuilt parent draft.
# - Keep rebuild operator-controlled and draft-only.
#
# Boundary:
# - Rebuild only.
# - No automatic child regeneration.
# - No automatic acceptance.
# - No upward-source write inside rebuild.
# - No automatic artifact attachment.
# - No review capture.
# - No review resolution.
# - No root synthesis.
# - No ObjectiveTree shape mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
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
        objective_tree_selection_message="V5.9.7 parent synthesis rebuild fixture.",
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
        latest_parent_synthesis_review_status_message=(
            "No parent synthesis review item status update has been performed yet."
        ),
        latest_parent_synthesis_readiness_result=None,
        latest_parent_synthesis_readiness_message=(
            "Parent synthesis readiness has not been evaluated yet."
        ),
        latest_accepted_output_parent_synthesis_message=(
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        ),
        latest_parent_synthesis_rebuild_result=None,
        latest_parent_synthesis_rebuild_message=(
            "No parent synthesis rebuild from revised outputs has been performed yet."
        ),
        latest_parent_synthesis_rebuild_count=0,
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
                f"This material should be used by parent synthesis."
            ),
            parent_ready_summary=(
                f"{child.label} {marker} accepted parent-ready summary for Character System synthesis."
            ),
            key_decisions=[
                f"{child.label} {marker} supplies a concrete Character System decision."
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
            provider_run_ref=f"provider_run_{child.objective_node_id}_{marker}_v5_9_7",
            generation_prompt_ref=f"prompt_{child.objective_node_id}_{marker}_v5_9_7",
        ),
        operator_acceptance_ref=(
            f"operator_acceptance_{child.objective_node_id}_{marker}_v5_9_7"
        ),
        accepted_at="2026-05-17T07:00:00+00:00",
    )


def bridge_child_source(tree, child, source, *, marker: str):
    result = write_child_output_source_to_upward_source_metadata(
        tree=tree,
        child_objective_node_id=child.objective_node_id,
        source=source,
        operator_bridge_ref=(
            f"operator_bridge_{child.objective_node_id}_{marker}_v5_9_7"
        ),
        notes=f"V5.9.7 {marker} accepted source fixture.",
    )

    assert result.bridged, result.blocking_flags
    return result


def bridge_all_character_system_children(tree, character_system, *, marker: str):
    for child in tree.get_children(character_system.objective_node_id):
        source = build_accepted_source_for_child(
            child,
            character_system,
            marker=marker,
        )
        bridge_child_source(tree, child, source, marker=marker)


def test_parent_synthesis_rebuild_version_exists() -> None:
    assert (
        PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION
        == "v5_9_7_parent_synthesis_rebuild_from_revised_outputs"
    )

    print("PASS: parent_synthesis_rebuild_version_exists")
    print()


def test_rebuild_result_detects_changed_child_source_refs() -> None:
    previous_packet = SimpleNamespace(
        synthesis_packet_id="parent_packet_previous",
        child_packet_refs=["old_packet_ref"],
        metadata={
            ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY: {
                "readiness_gate": {
                    "child_statuses": [
                        {"source_id": "source_protagonist_old"},
                        {"source_id": "source_antagonist_same"},
                    ]
                }
            }
        },
    )
    rebuilt_packet = SimpleNamespace(
        synthesis_packet_id="parent_packet_rebuilt",
        child_packet_refs=["new_packet_ref"],
        metadata={
            ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY: {
                "readiness_gate": {
                    "child_statuses": [
                        {"source_id": "source_protagonist_new"},
                        {"source_id": "source_antagonist_same"},
                    ]
                }
            }
        },
    )
    previous_artifact = SimpleNamespace(artifact_id="artifact_previous")
    rebuilt_artifact = SimpleNamespace(artifact_id="artifact_rebuilt")
    readiness = SimpleNamespace(
        ready=True,
        parent_objective_node_id="objective_node_character_system",
        parent_label="Character System",
        accepted_child_count=2,
        total_child_count=2,
    )

    result = build_parent_synthesis_rebuild_result(
        previous_packet=previous_packet,
        previous_artifact=previous_artifact,
        rebuilt_packet=rebuilt_packet,
        rebuilt_artifact=rebuilt_artifact,
        readiness_result=readiness,
        rebuild_index=2,
    )

    assert result.rebuilt
    assert result.previous_packet_id == "parent_packet_previous"
    assert result.rebuilt_packet_id == "parent_packet_rebuilt"
    assert result.previous_artifact_id == "artifact_previous"
    assert result.rebuilt_artifact_id == "artifact_rebuilt"
    assert result.changed_child_source_ids == ["source_protagonist_new"]
    assert result.unchanged_child_source_ids == ["source_antagonist_same"]
    assert result.rebuild_index == 2

    text = format_parent_synthesis_rebuild_result(result)

    assert "PARENT SYNTHESIS REBUILD" in text
    assert "Rebuilt: True" in text
    assert "Changed:" in text
    assert "source_protagonist_new" in text

    print("PASS: rebuild_result_detects_changed_child_source_refs")
    print()


def test_ui_rebuilds_parent_draft_from_revised_accepted_output() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    bridge_all_character_system_children(tree, character_system, marker="ORIGINAL")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    built = CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(
        shell
    )
    assert built is True

    previous_artifact = shell.latest_parent_synthesis_artifact
    previous_packet = shell.latest_parent_synthesis_packet

    revised_source = build_accepted_source_for_child(
        protagonist,
        character_system,
        marker="REVISED",
    )
    bridge_child_source(tree, protagonist, revised_source, marker="REVISED")

    rebuilt = (
        CrankshaftUIShell._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs(
            shell
        )
    )

    assert rebuilt is True
    assert shell.latest_parent_synthesis_rebuild_result is not None
    assert shell.latest_parent_synthesis_rebuild_result.rebuilt
    assert shell.latest_parent_synthesis_rebuild_count == 1

    assert shell.latest_parent_synthesis_artifact is not None
    assert shell.latest_parent_synthesis_artifact.artifact_id != (
        previous_artifact.artifact_id
    )
    assert shell.latest_parent_synthesis_packet.synthesis_packet_id != (
        previous_packet.synthesis_packet_id
    )

    artifact_text = "\n".join(
        [
            shell.latest_parent_synthesis_artifact.integrated_summary,
            "\n".join(shell.latest_parent_synthesis_artifact.accepted_facts),
            "\n".join(shell.latest_parent_synthesis_artifact.unresolved_questions),
            "\n".join(shell.latest_parent_synthesis_artifact.revision_requests),
        ]
    )

    assert "Protagonist REVISED accepted parent-ready summary" in artifact_text
    assert PARENT_SYNTHESIS_REBUILD_METADATA_KEY in (
        shell.latest_parent_synthesis_artifact.metadata
    )
    assert shell.latest_parent_synthesis_artifact.metadata[
        PARENT_SYNTHESIS_REBUILD_METADATA_KEY
    ]["rebuilt"] is True

    print("PASS: ui_rebuilds_parent_draft_from_revised_accepted_output")
    print()


def test_rebuild_clears_stale_attachment_and_review_capture_state() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    bridge_all_character_system_children(tree, character_system, marker="ORIGINAL")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(shell)

    shell.latest_parent_synthesis_artifact_attachment_result = SimpleNamespace(
        attached=True
    )
    shell.latest_parent_synthesis_artifact_attachment_message = "Old artifact attached."
    shell.latest_parent_synthesis_review_capture_result = SimpleNamespace(
        captured=True
    )
    shell.latest_parent_synthesis_review_capture_message = "Old review captured."
    shell.latest_parent_synthesis_review_status_message = "Old review status."

    revised_source = build_accepted_source_for_child(
        protagonist,
        character_system,
        marker="REVISED",
    )
    bridge_child_source(tree, protagonist, revised_source, marker="REVISED")

    ok = CrankshaftUIShell._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs(
        shell
    )

    assert ok is True
    assert shell.latest_parent_synthesis_artifact_attachment_result is None
    assert shell.latest_parent_synthesis_review_capture_result is None
    assert "rebuilt draft" in shell.latest_parent_synthesis_artifact_attachment_message
    assert "rebuilt draft" in shell.latest_parent_synthesis_review_capture_message
    assert "rebuilt draft" in shell.latest_parent_synthesis_review_status_message

    print("PASS: rebuild_clears_stale_attachment_and_review_capture_state")
    print()


def test_rebuild_button_and_status_sources_are_exposed() -> None:
    right_panel_source = inspect.getsource(CrankshaftUIShell._build_right_panels)
    accepted_status_source = inspect.getsource(
        CrankshaftUIShell._format_accepted_output_parent_synthesis_status
    )
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )

    assert 'text="Rebuild Parent Draft"' in right_panel_source
    assert (
        "command=self._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs"
        in right_panel_source
    )

    assert "_format_parent_synthesis_rebuild_status" in accepted_status_source
    assert "PARENT SYNTHESIS REBUILD MESSAGE" in preview_source
    assert "format_parent_synthesis_rebuild_result" in preview_source

    print("PASS: rebuild_button_and_status_sources_are_exposed")
    print()


def test_rebuild_status_is_operator_readable() -> None:
    tree = build_default_novel_objective_tree()
    character_system = find_node_by_label(tree, "Character System")
    protagonist = find_node_by_label(tree, "Protagonist")

    bridge_all_character_system_children(tree, character_system, marker="ORIGINAL")

    shell = make_shell_stub(
        tree=tree,
        selected_objective_node_id=character_system.objective_node_id,
    )

    CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(shell)

    revised_source = build_accepted_source_for_child(
        protagonist,
        character_system,
        marker="REVISED",
    )
    bridge_child_source(tree, protagonist, revised_source, marker="REVISED")

    CrankshaftUIShell._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs(
        shell
    )

    status_text = CrankshaftUIShell._format_parent_synthesis_rebuild_status(shell)

    assert "PARENT SYNTHESIS REBUILD STATUS" in status_text
    assert "Rebuilt V5.9.7 parent synthesis draft" in status_text
    assert "Changed:" in status_text

    preview_text = CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
        shell
    )

    assert "PARENT SYNTHESIS REBUILD MESSAGE" in preview_text
    assert "PARENT SYNTHESIS REBUILD" in preview_text

    print("PASS: rebuild_status_is_operator_readable")
    print()


def test_v5_9_7_preserves_rebuild_only_boundary() -> None:
    methods = [
        build_parent_synthesis_rebuild_result,
        format_parent_synthesis_rebuild_result,
        CrankshaftUIShell.rebuild_parent_synthesis_draft_from_revised_outputs,
        CrankshaftUIShell._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs,
        CrankshaftUIShell._format_parent_synthesis_rebuild_status,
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
        "write_child_output_source_to_upward_source_metadata(",
        "regenerate_child_output_for_selected_objective_node_with_operator_notes(",
        "accept_child_output_source_for_upward_synthesis(",
    ]

    for forbidden in forbidden_calls:
        assert forbidden not in combined, forbidden

    print("PASS: v5_9_7_preserves_rebuild_only_boundary")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V5.9.7 PARENT SYNTHESIS REBUILD FROM REVISED OUTPUTS TESTS")
    print("=" * 80)
    print()

    test_parent_synthesis_rebuild_version_exists()
    test_rebuild_result_detects_changed_child_source_refs()
    test_ui_rebuilds_parent_draft_from_revised_accepted_output()
    test_rebuild_clears_stale_attachment_and_review_capture_state()
    test_rebuild_button_and_status_sources_are_exposed()
    test_rebuild_status_is_operator_readable()
    test_v5_9_7_preserves_rebuild_only_boundary()

    print("=" * 80)
    print("ALL V5.9.7 PARENT SYNTHESIS REBUILD FROM REVISED OUTPUTS TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()