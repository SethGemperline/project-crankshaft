from __future__ import annotations

from objective_agent_runtime_executor import (
    _validate_handler_result_against_boundaries,
    make_runtime_step_handler_result,
)
from objective_agent_runtime_scanner import _scan_route_child_question_candidate


# ============================================================
# PROJECT CRANKSHAFT V5.46.4.2
# LIVE ROUTE EXECUTOR PERMISSION ALIGNMENT TESTS
# ============================================================


class _Plan:
    plan_id = "v5_46_4_2_child_question_plan"
    planned_question_count = 1
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    workflow_id = "v5_46_4_2_workflow"
    source_node_label = "Story Foundation"
    status = "active"
    ready_to_answer_uphill = False


def _route_step():
    step = _scan_route_child_question_candidate(
        scan_id="v5_46_4_2_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
    )

    assert step is not None
    return step


def test_v5_46_4_2_scanner_boundary_remains_legacy_safe() -> None:
    step = _route_step()

    assert step.step_type == "route_child_question"
    assert step.boundary.may_call_live_provider is False
    assert step.boundary.may_mutate_workflow is False
    assert step.boundary.may_mutate_agent_registry is True
    assert step.boundary.may_mutate_node_metadata is True


def test_v5_46_4_2_live_route_candidate_is_allowed_by_executor_gate() -> None:
    step = _route_step()

    handler_result = make_runtime_step_handler_result(
        handler_id="v5_45_4_live_objective_interpretation_handler",
        succeeded=True,
        result_ref="live_objective_interpretation_result",
        result_summary="Live objective interpretation succeeded.",
        mutated_workflow=True,
        called_live_provider=True,
        metadata={
            "v5_45_decision_point": "objective_interpretation",
            "candidate_material_only": True,
        },
    )

    blockers = _validate_handler_result_against_boundaries(
        step=step,
        handler_result=handler_result,
    )

    assert "handler_called_live_provider" not in blockers
    assert "handler_called_live_provider_without_step_permission" not in blockers
    assert "handler_mutated_workflow_without_step_permission" not in blockers
    assert blockers == []


def test_v5_46_4_2_generic_live_provider_call_still_blocks() -> None:
    step = _route_step()

    handler_result = make_runtime_step_handler_result(
        handler_id="generic_handler",
        succeeded=True,
        result_ref="generic_result",
        result_summary="Generic handler result.",
        mutated_workflow=True,
        called_live_provider=True,
        metadata={},
    )

    blockers = _validate_handler_result_against_boundaries(
        step=step,
        handler_result=handler_result,
    )

    assert "handler_called_live_provider" in blockers
    assert "handler_called_live_provider_without_step_permission" in blockers
    assert "handler_mutated_workflow_without_step_permission" in blockers


def run_all_tests() -> None:
    test_v5_46_4_2_scanner_boundary_remains_legacy_safe()
    test_v5_46_4_2_live_route_candidate_is_allowed_by_executor_gate()
    test_v5_46_4_2_generic_live_provider_call_still_blocks()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_46_4_2_live_route_step_boundary_permission_tests")