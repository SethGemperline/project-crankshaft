from __future__ import annotations

from crankshaft_step_carryforward import CrankshaftLiveCandidateMaterial
from objective_agent_runtime_scanner import _scan_route_child_question_candidate
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PAUSE_ONLY,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT,
)


# ============================================================
# PROJECT CRANKSHAFT V5.47.y
# LIVE PROPOSAL REVIEW PAUSE TESTS
# ============================================================
#
# Once live objective interpretation and live child proposal candidates both
# exist, route_child_question must not call qwen3 for another proposal.
# It pauses for review instead.


class _Plan:
    plan_id = "v5_47_y_child_question_plan"
    planned_question_count = 1
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    workflow_id = "v5_47_y_workflow"
    source_node_id = "objective_node_story_foundation"
    source_node_label = "Story Foundation"
    status = "active"
    ready_to_answer_uphill = False


def _candidate(
    *,
    decision_point: str,
    result_ref: str,
    parsed_text: str,
) -> CrankshaftLiveCandidateMaterial:
    return CrankshaftLiveCandidateMaterial(
        decision_point=decision_point,
        owner_node_id="objective_node_story_foundation",
        owner_node_label="Story Foundation",
        source_step_type="route_child_question",
        source_result_ref=result_ref,
        parsed_text=parsed_text,
        parse_status="success",
        prompt_text=f"Prompt for {decision_point}.",
        raw_response=parsed_text,
        metadata={
            "candidate_material_only": True,
        },
    )


def test_v5_47_y_route_child_question_pauses_when_proposal_candidate_exists() -> None:
    step = _scan_route_child_question_candidate(
        scan_id="v5_47_y_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
        live_candidate_material_by_decision_point={
            "objective_interpretation": _candidate(
                decision_point="objective_interpretation",
                result_ref="live_objective_interpretation_result",
                parsed_text="Story Foundation means premise and reader promise.",
            ),
            "child_proposal": _candidate(
                decision_point="child_proposal",
                result_ref="live_child_proposal_result",
                parsed_text="Ask the child to validate the reader promise.",
            ),
        },
    )

    assert step is not None
    assert step.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_PAUSE_REPORT
    assert step.status == OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_PAUSE_ONLY
    assert step.eligible is False
    assert step.pause_after_step is True
    assert "live_child_proposal_candidate_awaiting_review" in step.blocking_flags
    assert "live_child_proposal_result_ref:live_child_proposal_result" in step.blocking_flags


def test_v5_47_y_route_child_question_still_continues_when_only_interpretation_exists() -> None:
    step = _scan_route_child_question_candidate(
        scan_id="v5_47_y_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
        live_candidate_material_by_decision_point={
            "objective_interpretation": _candidate(
                decision_point="objective_interpretation",
                result_ref="live_objective_interpretation_result",
                parsed_text="Story Foundation means premise and reader promise.",
            ),
        },
    )

    assert step is not None
    assert step.step_type == "route_child_question"
    assert step.metadata["live_seam_continuation"] is True
    assert step.metadata["objective_interpretation_result_ref"] == (
        "live_objective_interpretation_result"
    )


def run_all_tests() -> None:
    test_v5_47_y_route_child_question_pauses_when_proposal_candidate_exists()
    test_v5_47_y_route_child_question_still_continues_when_only_interpretation_exists()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_y_live_proposal_review_pause_tests")