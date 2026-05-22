from __future__ import annotations

import inspect

from collaboration_maintenance import (
    COLLABORATION_ISSUE_STATUS_ACTIVE,
    COLLABORATION_ISSUE_STATUS_ADDRESSED,
    COLLABORATION_ISSUE_STATUS_REDIRECTED,
    GUIDANCE_DECISION_CREATIVE_DECISION,
    GUIDANCE_DECISION_REDIRECT,
    MAINTENANCE_COLLABORATION_CONTRACT_VERSION,
    MAINTENANCE_SESSION_STATUS_ACTIVE,
    MAINTENANCE_SESSION_STATUS_RESUME_READY,
    OPERATING_MODE_MAINTENANCE_COLLABORATION,
    OPERATING_MODE_PRODUCTION_CYCLE,
    active_collaboration_issues,
    approve_collaboration_guidance,
    begin_maintenance_collaboration_session,
    build_collaboration_issue_ref,
    format_maintenance_collaboration_session,
    prepare_maintenance_session_for_resume,
    validate_maintenance_collaboration_session,
)


# ============================================================
# PROJECT CRANKSHAFT V5.12.2
# MAINTENANCE / COLLABORATION CONTRACT TESTS
# ============================================================
#
# Purpose:
# - Establish backend state for node-centered operator collaboration.
# - Model maintenance sessions, active issues, and approved guidance.
# - Prove approved guidance can handle the originating issue without a
#   separate visible reconcile-origin workflow.
#
# Boundary:
# - Contract/state only.
# - No UI controls.
# - No AI/provider calls.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No regeneration.
# - No synthesis.
# - No autonomous resume.


def make_character_system_issue():
    return build_collaboration_issue_ref(
        issue_ref="review_item_character_system_protagonist_1",
        question_or_prompt=(
            "How should Lila's background connect to the cover-up?"
        ),
        source_node_id="objective_node_character_system",
        source_node_label="Character System",
        source_artifact_ref="parent_artifact_character_system_draft_1",
        target_node_id="objective_node_protagonist",
        target_node_label="Protagonist",
    )


def make_session():
    return begin_maintenance_collaboration_session(
        selected_node_id="objective_node_protagonist",
        selected_node_label="Protagonist",
        issues=[make_character_system_issue()],
        session_ref="maintenance_session_v5_12_2_test",
    )


def test_contract_constants_define_two_operating_modes() -> None:
    assert (
        MAINTENANCE_COLLABORATION_CONTRACT_VERSION
        == "v5_12_2_maintenance_collaboration_contract"
    )
    assert OPERATING_MODE_PRODUCTION_CYCLE == "production_cycle"
    assert OPERATING_MODE_MAINTENANCE_COLLABORATION == "maintenance_collaboration"

    print("PASS: contract_constants_define_two_operating_modes")
    print()


def test_maintenance_session_begins_with_node_grounded_active_issue() -> None:
    session = make_session()

    assert session.status == MAINTENANCE_SESSION_STATUS_ACTIVE
    assert session.entered_from_mode == OPERATING_MODE_PRODUCTION_CYCLE
    assert session.current_mode == OPERATING_MODE_MAINTENANCE_COLLABORATION
    assert session.selected_node_label == "Protagonist"
    assert len(session.issues) == 1
    assert session.issues[0].status == COLLABORATION_ISSUE_STATUS_ACTIVE
    assert session.issues[0].source_node_label == "Character System"
    assert session.issues[0].target_node_label == "Protagonist"

    validation = validate_maintenance_collaboration_session(session)

    assert validation.valid is True
    assert validation.errors == ()

    print("PASS: maintenance_session_begins_with_node_grounded_active_issue")
    print()


def test_approved_guidance_addresses_issue_without_visible_reconcile_step() -> None:
    session = make_session()

    updated = approve_collaboration_guidance(
        session,
        issue_ref="review_item_character_system_protagonist_1",
        operator_response=(
            "Lila is not a scientist. Make her a local journalist investigating "
            "her father's disappearance."
        ),
        approved_guidance_text=(
            "The protagonist is a local journalist whose investigation into her "
            "father's disappearance exposes the antagonist's cover-up."
        ),
        decision_type=GUIDANCE_DECISION_CREATIVE_DECISION,
        addresses_originating_issue=True,
        target_node_id="objective_node_protagonist",
        target_node_label="Protagonist",
        guidance_ref="approved_guidance_protagonist_origin_1",
    )

    assert len(updated.approved_guidance) == 1
    assert updated.issues[0].status == COLLABORATION_ISSUE_STATUS_ADDRESSED
    assert (
        updated.issues[0].addressed_by_guidance_ref
        == "approved_guidance_protagonist_origin_1"
    )
    assert active_collaboration_issues(updated) == ()

    source = inspect.getsource(approve_collaboration_guidance)

    assert "second visible" in source
    assert "reconcile origin" in source

    print("PASS: approved_guidance_addresses_issue_without_visible_reconcile_step")
    print()


def test_guidance_can_redirect_issue_to_another_node() -> None:
    session = make_session()

    updated = approve_collaboration_guidance(
        session,
        issue_ref="review_item_character_system_protagonist_1",
        operator_response=(
            "This is really an antagonist motive question; redirect it there."
        ),
        approved_guidance_text=(
            "Define the antagonist's cover-up motive before revising "
            "the protagonist's investigation."
        ),
        decision_type=GUIDANCE_DECISION_REDIRECT,
        target_node_id="objective_node_antagonist",
        target_node_label="Antagonist / Opposition",
        guidance_ref="approved_guidance_redirect_1",
    )

    issue = updated.issues[0]

    assert issue.status == COLLABORATION_ISSUE_STATUS_REDIRECTED
    assert issue.redirected_to_node_id == "objective_node_antagonist"
    assert issue.redirected_to_node_label == "Antagonist / Opposition"
    assert issue.addressed_by_guidance_ref == "approved_guidance_redirect_1"

    print("PASS: guidance_can_redirect_issue_to_another_node")
    print()


def test_addressed_session_can_be_prepared_for_later_resume() -> None:
    session = make_session()

    updated = approve_collaboration_guidance(
        session,
        issue_ref="review_item_character_system_protagonist_1",
        operator_response=(
            "Tie the protagonist directly to the cover-up through her father."
        ),
        approved_guidance_text=(
            "The father's disappearance is the entry point into the cover-up."
        ),
        decision_type=GUIDANCE_DECISION_CREATIVE_DECISION,
        guidance_ref="approved_guidance_resume_1",
    )

    resume_ready = prepare_maintenance_session_for_resume(updated)

    assert resume_ready.status == MAINTENANCE_SESSION_STATUS_RESUME_READY
    assert "Production cycles may later resume" in resume_ready.resume_summary

    validation = validate_maintenance_collaboration_session(resume_ready)

    assert validation.valid is True

    print("PASS: addressed_session_can_be_prepared_for_later_resume")
    print()


def test_active_issue_blocks_resume_preparation() -> None:
    session = make_session()

    try:
        prepare_maintenance_session_for_resume(session)
        raise AssertionError("Active issue should block resume preparation.")
    except ValueError as exc:
        assert "active collaboration issues remain" in str(exc)

    print("PASS: active_issue_blocks_resume_preparation")
    print()


def test_formatted_session_reads_like_maintenance_collaboration_state() -> None:
    session = make_session()

    formatted = format_maintenance_collaboration_session(session)

    assert "MAINTENANCE / COLLABORATION SESSION" in formatted
    assert "Selected Node: Protagonist" in formatted
    assert "Current Mode: maintenance_collaboration" in formatted
    assert "Active: 1" in formatted
    assert "How should Lila's background connect to the cover-up?" in formatted

    print("PASS: formatted_session_reads_like_maintenance_collaboration_state")
    print()


def test_contract_preserves_no_execution_no_ui_boundary() -> None:
    import collaboration_maintenance

    source = inspect.getsource(collaboration_maintenance)

    forbidden_imports_or_calls = [
        "import tkinter",
        "from tkinter",
        "Ollama",
        "request_ai_decomposition_proposal",
        "create_runtime_task(",
        "execute_runtime_task",
        "runtime_topology_state",
        "add_child_node(",
        "write_child_output_source_to_upward_source_metadata(",
        "build_parent_synthesis_rebuild_result(",
    ]

    for forbidden in forbidden_imports_or_calls:
        assert forbidden not in source, forbidden

    print("PASS: contract_preserves_no_execution_no_ui_boundary")
    print()


def main() -> None:
    test_contract_constants_define_two_operating_modes()
    test_maintenance_session_begins_with_node_grounded_active_issue()
    test_approved_guidance_addresses_issue_without_visible_reconcile_step()
    test_guidance_can_redirect_issue_to_another_node()
    test_addressed_session_can_be_prepared_for_later_resume()
    test_active_issue_blocks_resume_preparation()
    test_formatted_session_reads_like_maintenance_collaboration_state()
    test_contract_preserves_no_execution_no_ui_boundary()

    print("=" * 80)
    print("ALL V5.12.2 MAINTENANCE / COLLABORATION CONTRACT TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()