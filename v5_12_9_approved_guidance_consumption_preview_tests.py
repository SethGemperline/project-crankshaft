from __future__ import annotations

import inspect
from types import SimpleNamespace

from collaboration_consumption import (
    APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION,
    GUIDANCE_CONSUMPTION_READINESS_READY,
    build_approved_guidance_consumption_preview,
    format_approved_guidance_consumption_preview,
    validate_approved_guidance_consumption_preview,
)
from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import build_node_collaboration_thread
from collaboration_guidance import capture_approved_guidance_from_conversation
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.12.9
# APPROVED GUIDANCE CONSUMPTION PREVIEW TESTS
# ============================================================
#
# Purpose:
# - Convert applied Node Chat guidance into a read-only future-production
#   context preview.
# - Prove correct issue/node/workstream/provenance routing.
# - Keep handled guidance visible after addressed-item navigation advances.
#
# Boundary:
# - Preview only.
# - No child regeneration.
# - No child-output prompt injection.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No artifact attachment.
# - No ObjectiveTree mutation.
# - No RuntimeTasks.
# - No RuntimeTopology mutation.
# - No automatic cycle resume.


def make_context_package() -> SelectedNodeCollaborationContextPackage:
    return SelectedNodeCollaborationContextPackage(
        context_version="v5_12_4_selected_node_collaboration_context_package",
        built=True,
        operator_selected_node_id="parent_character_system",
        operator_selected_node_label="Character System",
        context_node_id="child_protagonist",
        context_node_label="Protagonist",
        context_node_description="Defines the protagonist's central conflict.",
        context_node_depth=2,
        owning_parent_node_id="parent_character_system",
        owning_parent_label="Character System",
        lineage_labels=["Write a Novel", "Character System", "Protagonist"],
        selected_review_item_id="issue_hidden_society",
        selected_review_item_status="open",
        selected_question_or_prompt=(
            "Protagonist: Is the hidden society real or a myth?"
        ),
        source_artifact_id="artifact_character_system",
        source_artifact_title="Character System Draft",
        source_artifact_summary="",
        active_question_count_for_context_node=2,
        accepted_child_output_available=True,
        accepted_child_output_source_id="child_output_protagonist",
        accepted_child_output_summary="",
        accepted_child_output_objective="",
        available_grounding=[],
        missing_grounding=[],
        future_collaboration_affordances=[],
        warning_flags=[],
        blocking_flags=[],
    )


def make_direct_applied_guidance_result():
    package = make_context_package()
    thread = build_node_collaboration_thread(package)

    result = capture_approved_guidance_from_conversation(
        package=package,
        thread=thread,
        approved_guidance_text=(
            "The hidden society is a membership scam disguised as a cult."
        ),
        guidance_ref="approved_guidance_hidden_society",
    )

    assert result.captured is True

    return result


def test_consumption_preview_contract_exists() -> None:
    import collaboration_consumption

    source = inspect.getsource(collaboration_consumption)

    assert (
        APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION
        == "v5_12_9_approved_guidance_consumption_preview"
    )
    assert "class ApprovedGuidanceConsumptionPreview" in source
    assert "def build_approved_guidance_consumption_preview" in source
    assert "Preview only." in source

    print("PASS: consumption_preview_contract_exists")
    print()


def test_direct_applied_guidance_builds_ready_consumption_preview() -> None:
    result = make_direct_applied_guidance_result()

    preview = build_approved_guidance_consumption_preview(result)

    assert preview.built is True
    assert preview.readiness_status == GUIDANCE_CONSUMPTION_READINESS_READY
    assert preview.guidance_ref == "approved_guidance_hidden_society"
    assert preview.target_node_label == "Protagonist"
    assert preview.owning_parent_label == "Character System"
    assert preview.source_issue_id == "issue_hidden_society"
    assert "membership scam disguised as a cult" in preview.approved_guidance_text
    assert preview.was_direct_operator_answer is True
    assert "without requiring an AI discussion turn" in preview.provenance_note
    assert len(preview.consumption_routes) == 3
    assert len(preview.production_context_lines) == 3
    assert len(preview.not_yet_executed) == 3

    validation = validate_approved_guidance_consumption_preview(preview)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: direct_applied_guidance_builds_ready_consumption_preview")
    print()


def test_formatter_reads_as_future_production_preview_not_execution() -> None:
    preview = build_approved_guidance_consumption_preview(
        make_direct_applied_guidance_result()
    )

    formatted = format_approved_guidance_consumption_preview(preview)

    assert "LATEST APPLIED GUIDANCE — FUTURE PRODUCTION CONSUMPTION PREVIEW" in formatted
    assert "Readiness: ready_for_future_production_consumption" in formatted
    assert "Node: Protagonist" in formatted
    assert "Owning Workstream: Character System" in formatted
    assert "Is the hidden society real or a myth?" in formatted
    assert "The hidden society is a membership scam disguised as a cult." in formatted
    assert "FUTURE PRODUCTION CONTEXT" in formatted
    assert "NOT YET EXECUTED" in formatted
    assert "No child output has been regenerated from this guidance." in formatted
    assert "No parent synthesis has been rebuilt from this guidance." in formatted

    print("PASS: formatter_reads_as_future_production_preview_not_execution")
    print()


def test_ui_stores_latest_consumption_preview_for_post_advance_display() -> None:
    result = make_direct_applied_guidance_result()

    shell = SimpleNamespace(
        approved_guidance_consumption_preview_registry={},
        latest_approved_guidance_consumption_preview=None,
        latest_approved_guidance_consumption_preview_message="",
    )

    preview = (
        CrankshaftUIShell._v5_12_9_build_and_store_approved_guidance_consumption_preview(
            shell,
            result,
        )
    )

    assert preview.built is True
    assert shell.latest_approved_guidance_consumption_preview is preview
    assert (
        shell.approved_guidance_consumption_preview_registry[
            "approved_guidance_hidden_society"
        ]
        is preview
    )

    formatted = (
        CrankshaftUIShell._v5_12_9_format_latest_approved_guidance_consumption_preview(
            shell
        )
    )

    assert "LATEST APPLIED GUIDANCE" in formatted
    assert "membership scam disguised as a cult" in formatted

    print("PASS: ui_stores_latest_consumption_preview_for_post_advance_display")
    print()


def test_ui_wires_preview_after_applied_guidance_without_new_execution_action() -> None:
    source = inspect.getsource(CrankshaftUIShell)
    approve_source = inspect.getsource(
        CrankshaftUIShell.approve_guidance_from_node_chat_conversation
    )
    surface_source = inspect.getsource(
        CrankshaftUIShell._format_v5_12_6_node_chat_surface
    )
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "PROJECT CRANKSHAFT V5.12.9" in source
    assert "latest_approved_guidance_consumption_preview" in source
    assert "_v5_12_9_build_and_store_approved_guidance_consumption_preview" in approve_source
    assert "_v5_12_9_format_latest_approved_guidance_consumption_preview" in surface_source

    assert "Run Production From Guidance" not in build_source
    assert "Regenerate From Guidance" not in build_source
    assert "Rebuild From Guidance" not in build_source

    print("PASS: ui_wires_preview_after_applied_guidance_without_new_execution_action")
    print()


def test_consumption_preview_preserves_preview_only_boundary() -> None:
    import collaboration_consumption

    source = inspect.getsource(collaboration_consumption)

    forbidden = [
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
        "update_parent_synthesis_review_capture_item_status(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: consumption_preview_preserves_preview_only_boundary")
    print()


def main() -> None:
    test_consumption_preview_contract_exists()
    test_direct_applied_guidance_builds_ready_consumption_preview()
    test_formatter_reads_as_future_production_preview_not_execution()
    test_ui_stores_latest_consumption_preview_for_post_advance_display()
    test_ui_wires_preview_after_applied_guidance_without_new_execution_action()
    test_consumption_preview_preserves_preview_only_boundary()

    print("=" * 80)
    print("ALL V5.12.9 APPROVED GUIDANCE CONSUMPTION PREVIEW TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()