from __future__ import annotations

from types import SimpleNamespace

from objective_agent_runtime_scanner import (
    scan_runtime_eligible_steps,
    validate_runtime_eligibility_scan_report,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
)


# ============================================================
# PROJECT CRANKSHAFT V5.48
# AUTONOMOUS LIVE PROPOSAL AUTO-ACCEPT TESTS
# ============================================================
#
# Historical note:
# This file used to freeze the V5.47.y behavior where a live child proposal
# candidate forced an operator review pause.
#
# V5.48 intentionally removes that human gate.
#
# New expected behavior:
# - objective_interpretation candidate exists
# - child_proposal candidate exists
# - scanner emits an eligible route_child_question completion step
# - step metadata carries the accepted proposal
# - no pause_report is emitted for live_child_proposal_candidate_awaiting_review
# - no ObjectiveTree mutation occurs in scanner


def _make_child_question_plan() -> SimpleNamespace:
    return SimpleNamespace(
        plan_id="v5_48_test_child_question_plan",
        planned_question_count=1,
        target_node_id="objective_node_child",
        target_node_label="Child Objective",
        source_node_id="objective_node_parent",
        source_node_label="Parent Objective",
    )


def _make_workflow() -> SimpleNamespace:
    return SimpleNamespace(
        workflow_id="v5_48_test_workflow",
        source_node_id="objective_node_parent",
        source_node_label="Parent Objective",
        status="running",
        ready_to_answer_uphill=False,
    )


def _make_live_candidate_material() -> dict:
    return {
        "objective_interpretation": {
            "decision_point": "objective_interpretation",
            "owner_node_id": "objective_node_child",
            "owner_node_label": "Child Objective",
            "source_step_type": "route_child_question",
            "source_result_ref": "live_objective_interpretation_result",
            "parsed_text": (
                "Interpret the child objective and identify what work should "
                "be delegated."
            ),
            "parse_status": "success",
            "metadata": {
                "candidate_material_only": True,
            },
        },
        "child_proposal": {
            "decision_point": "child_proposal",
            "owner_node_id": "objective_node_child",
            "owner_node_label": "Child Objective",
            "source_step_type": "route_child_question",
            "source_result_ref": "live_child_proposal_result",
            "parsed_text": (
                "Send the child objective a focused task that continues the "
                "planned route."
            ),
            "parse_status": "success",
            "metadata": {
                "candidate_material_only": True,
            },
        },
    }


def test_v5_48_route_child_question_auto_accepts_live_child_proposal() -> None:
    report = scan_runtime_eligible_steps(
        scan_id="v5_48_auto_accept_scan",
        workflow=_make_workflow(),
        child_question_plan=_make_child_question_plan(),
        child_route_execution_result=None,
        live_candidate_material_by_decision_point=_make_live_candidate_material(),
    )

    blockers = validate_runtime_eligibility_scan_report(report)
    assert blockers == []

    assert report.eligible_step_count == 1
    assert report.pause_step_count == 0
    assert report.blocked_step_count == 0
    assert report.blocking_flags == []

    step = report.eligible_steps[0]

    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step.eligible is True
    assert step.blocking_flags == []

    assert step.metadata["v5_48_auto_accepted_proposal"] is True
    assert step.metadata["live_seam_continuation"] is True
    assert step.metadata["accepted_proposal_text"] == (
        "Send the child objective a focused task that continues the "
        "planned route."
    )
    assert step.metadata["accepted_proposal_result_ref"] == (
        "live_child_proposal_result"
    )

    assert "live_objective_interpretation" in step.metadata
    assert "live_child_proposal" in step.metadata
    assert step.metadata["objective_interpretation"] == (
        "Interpret the child objective and identify what work should "
        "be delegated."
    )
    assert step.metadata["objective_interpretation_result_ref"] == (
        "live_objective_interpretation_result"
    )

    assert step.title == "Complete route using accepted live proposal"
    assert step.rationale == "Live proposal auto-accepted. Completing route."
    assert step.eligibility_reason == (
        "Live child proposal was auto-accepted for route completion."
    )


def test_v5_48_no_review_pause_blocker_when_live_proposal_exists() -> None:
    report = scan_runtime_eligible_steps(
        scan_id="v5_48_no_review_pause_scan",
        workflow=_make_workflow(),
        child_question_plan=_make_child_question_plan(),
        child_route_execution_result=None,
        live_candidate_material_by_decision_point=_make_live_candidate_material(),
    )

    step = report.eligible_steps[0]

    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step.step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT

    all_blockers = list(report.blocking_flags) + list(step.blocking_flags)

    assert "live_child_proposal_candidate_awaiting_review" not in all_blockers
    assert "live_child_proposal_result_ref:live_child_proposal_result" not in all_blockers


def test_v5_48_single_interpretation_candidate_still_continues_live_seam() -> None:
    live_material = {
        "objective_interpretation": _make_live_candidate_material()[
            "objective_interpretation"
        ],
    }

    report = scan_runtime_eligible_steps(
        scan_id="v5_48_single_interpretation_scan",
        workflow=_make_workflow(),
        child_question_plan=_make_child_question_plan(),
        child_route_execution_result=None,
        live_candidate_material_by_decision_point=live_material,
    )

    blockers = validate_runtime_eligibility_scan_report(report)
    assert blockers == []

    assert report.eligible_step_count == 1
    assert report.pause_step_count == 0
    assert report.blocking_flags == []

    step = report.eligible_steps[0]

    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert step.eligible is True
    assert step.blocking_flags == []

    assert step.metadata["v5_47_slice"] == "V5.47.2"
    assert step.metadata["live_seam_continuation"] is True
    assert "live_objective_interpretation" in step.metadata
    assert "live_child_proposal" not in step.metadata
    assert "v5_48_auto_accepted_proposal" not in step.metadata


def test_v5_48_completed_route_result_still_blocks_repeat_route_scan() -> None:
    completed_route = SimpleNamespace(
        executed=True,
        result_id="child_question_route_execution_result",
    )

    report = scan_runtime_eligible_steps(
        scan_id="v5_48_completed_route_scan",
        workflow=_make_workflow(),
        child_question_plan=_make_child_question_plan(),
        child_route_execution_result=completed_route,
        live_candidate_material_by_decision_point=_make_live_candidate_material(),
    )

    assert report.eligible_step_count == 0
    assert report.pause_step_count == 1

    step = report.eligible_steps[0]

    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert "no_eligible_runtime_step" in step.blocking_flags


def run_all_tests() -> None:
    test_v5_48_route_child_question_auto_accepts_live_child_proposal()
    print("PASS: test_v5_48_route_child_question_auto_accepts_live_child_proposal")

    test_v5_48_no_review_pause_blocker_when_live_proposal_exists()
    print("PASS: test_v5_48_no_review_pause_blocker_when_live_proposal_exists")

    test_v5_48_single_interpretation_candidate_still_continues_live_seam()
    print("PASS: test_v5_48_single_interpretation_candidate_still_continues_live_seam")

    test_v5_48_completed_route_result_still_blocks_repeat_route_scan()
    print("PASS: test_v5_48_completed_route_result_still_blocks_repeat_route_scan")


if __name__ == "__main__":
    run_all_tests()