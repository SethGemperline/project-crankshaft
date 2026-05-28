from __future__ import annotations

import inspect

from synthesis_question_calibration import (
    SYNTHESIS_ATTENTION_STATUS_REVIEW_REQUIRED,
    SYNTHESIS_ATTENTION_STATUS_ZERO_VALID,
    SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION,
    SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK,
    SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION,
    SYNTHESIS_QUESTION_CALIBRATION_VERSION,
    build_synthesis_question_calibration_report,
    format_synthesis_question_calibration_report,
    format_synthesis_question_calibration_summary_line,
)
from upward_synthesis import (
    ParentSynthesisPacket,
    build_parent_synthesis_artifact_from_packet,
    build_parent_synthesis_review_items_from_artifact,
)
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V5.13.1
# SYNTHESIS QUESTION CALIBRATION PATH TESTS
# ============================================================
#
# Purpose:
# - Remove false active review work from clean synthesis artifacts.
# - Prove a synthesis artifact may legitimately raise zero active questions.
# - Audit meaningful issue categories and attention demand when issues exist.
# - Surface the audit through the existing parent synthesis preview path.
#
# Boundary:
# - Calibration/reporting only.
# - No AI call.
# - No regeneration.
# - No upward write.
# - No parent rebuild.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Production / Cycle Mode resume.


def build_clean_packet() -> ParentSynthesisPacket:
    return ParentSynthesisPacket(
        synthesis_packet_id="packet_clean_character_system",
        selected_parent_node_id="objective_node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Integrate coherent character material.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packet_refs=[
            "packet_protagonist",
            "packet_antagonist",
            "packet_supporting_cast",
        ],
        child_packet_summaries=[
            "Protagonist has a clear goal and internal conflict.",
            "Antagonist directly pressures the protagonist's goal.",
            "Supporting cast functions support the central conflict.",
        ],
        detected_conflicts=[],
        detected_gaps=[],
        detected_open_questions=[],
        operator_notes=[],
        synthesis_instructions=(
            "Integrate accepted child material into a coherent character system."
        ),
        recommended_synthesis_artifact_type="Character System Synthesis Package",
    )


def build_attention_required_packet() -> ParentSynthesisPacket:
    return ParentSynthesisPacket(
        synthesis_packet_id="packet_attention_character_system",
        selected_parent_node_id="objective_node_character_system",
        selected_parent_label="Character System",
        selected_parent_objective="Integrate character material requiring review.",
        parent_lineage=["Write a Novel", "Character System"],
        child_packet_refs=[
            "packet_protagonist",
            "packet_antagonist",
        ],
        child_packet_summaries=[
            "Protagonist summary.",
            "Antagonist summary.",
        ],
        detected_conflicts=[
            "Protagonist: Her stated goal conflicts with her established motive."
        ],
        detected_gaps=[
            "Antagonist / Opposition: The source of leverage is not established."
        ],
        detected_open_questions=[
            "Protagonist: Should she reveal the hidden organization publicly?"
        ],
        operator_notes=[],
        synthesis_instructions="Integrate material and surface genuine blockers.",
        recommended_synthesis_artifact_type="Character System Synthesis Package",
    )


def test_calibration_contract_exists() -> None:
    import synthesis_question_calibration

    source = inspect.getsource(synthesis_question_calibration)

    assert (
        SYNTHESIS_QUESTION_CALIBRATION_VERSION
        == "v5_13_1_synthesis_question_calibration_path"
    )
    assert "class SynthesisQuestionCalibrationReport" in source
    assert "def build_synthesis_question_calibration_report" in source
    assert "Permit a valid zero-question synthesis outcome" in source

    print("PASS: calibration_contract_exists")
    print()


def test_clean_synthesis_does_not_manufacture_active_review_item() -> None:
    artifact = build_parent_synthesis_artifact_from_packet(
        packet=build_clean_packet(),
        artifact_id="artifact_clean_character_system",
    )

    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    assert artifact.unresolved_questions == []
    assert artifact.revision_requests == []
    assert review_items == []

    print("PASS: clean_synthesis_does_not_manufacture_active_review_item")
    print()


def test_clean_synthesis_builds_zero_question_valid_outcome() -> None:
    artifact = build_parent_synthesis_artifact_from_packet(
        packet=build_clean_packet(),
        artifact_id="artifact_clean_character_system",
    )
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    report = build_synthesis_question_calibration_report(
        artifact=artifact,
        review_items=review_items,
    )

    assert report.built is True
    assert report.attention_status == SYNTHESIS_ATTENTION_STATUS_ZERO_VALID
    assert report.zero_question_valid_outcome is True
    assert report.generated_review_item_count == 0
    assert report.active_review_item_count == 0
    assert report.blocking_count == 0
    assert report.source_synthesis_packet_id == "packet_clean_character_system"

    summary_line = format_synthesis_question_calibration_summary_line(report)
    formatted = format_synthesis_question_calibration_report(report)

    assert "zero active questions" in summary_line
    assert "ZERO-QUESTION VALID OUTCOME" in formatted
    assert "No meaningful blocker" in formatted

    print("PASS: clean_synthesis_builds_zero_question_valid_outcome")
    print()


def test_real_attention_items_are_traced_and_categorized() -> None:
    artifact = build_parent_synthesis_artifact_from_packet(
        packet=build_attention_required_packet(),
        artifact_id="artifact_attention_character_system",
    )
    review_items = build_parent_synthesis_review_items_from_artifact(artifact)

    # One open question, one conflict/risk, and one detected-gap revision.
    # The duplicate wrapper for the open question remains cleaned up by V5.8.8.
    assert len(review_items) == 3

    report = build_synthesis_question_calibration_report(
        artifact=artifact,
        review_items=review_items,
    )

    assert report.attention_status == SYNTHESIS_ATTENTION_STATUS_REVIEW_REQUIRED
    assert report.zero_question_valid_outcome is False
    assert report.active_review_item_count == 3
    assert report.blocking_count == 1
    assert report.operator_required_count == 2
    assert (
        report.category_counts[SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK]
        == 1
    )
    assert report.category_counts[SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION] == 1
    assert report.category_counts[SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION] == 1

    prompts = [trace.prompt for trace in report.trace_items]
    assert any("stated goal conflicts" in prompt for prompt in prompts)
    assert any("source of leverage" in prompt for prompt in prompts)
    assert any("hidden organization publicly" in prompt for prompt in prompts)

    formatted = format_synthesis_question_calibration_report(report)

    assert "QUESTION SOURCE TRACE" in formatted
    assert "Blocking: 1" in formatted
    assert "Operator Decision / Clarification: 2" in formatted

    print("PASS: real_attention_items_are_traced_and_categorized")
    print()


def test_ui_wires_calibration_into_existing_capture_and_preview_without_new_buttons() -> None:
    capture_source = inspect.getsource(
        CrankshaftUIShell.capture_review_items_for_latest_parent_synthesis_artifact
    )
    preview_source = inspect.getsource(
        CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content
    )
    build_source = inspect.getsource(CrankshaftUIShell._build_right_panels)

    assert "build_synthesis_question_calibration_report" in capture_source
    assert "latest_synthesis_question_calibration_report" in capture_source
    assert "format_synthesis_question_calibration_report" in preview_source
    assert "QUESTION CALIBRATION MESSAGE" in preview_source

    assert "Question Calibration Button" not in build_source
    assert "Generate Questions" not in build_source
    assert "Force Questions" not in build_source

    print("PASS: ui_wires_calibration_into_existing_capture_and_preview_without_new_buttons")
    print()


def test_calibration_preserves_read_only_boundary() -> None:
    import synthesis_question_calibration

    source = inspect.getsource(synthesis_question_calibration)

    forbidden = [
        "request_grounded_node_ai_collaboration_turn(",
        "build_parent_synthesis_artifact_from_packet(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
    ]

    for forbidden_text in forbidden:
        assert forbidden_text not in source, forbidden_text

    print("PASS: calibration_preserves_read_only_boundary")
    print()


def main() -> None:
    test_calibration_contract_exists()
    test_clean_synthesis_does_not_manufacture_active_review_item()
    test_clean_synthesis_builds_zero_question_valid_outcome()
    test_real_attention_items_are_traced_and_categorized()
    test_ui_wires_calibration_into_existing_capture_and_preview_without_new_buttons()
    test_calibration_preserves_read_only_boundary()

    print("=" * 80)
    print("ALL V5.13.1 SYNTHESIS QUESTION CALIBRATION PATH TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()