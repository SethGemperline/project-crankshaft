from __future__ import annotations

from types import SimpleNamespace

from crankshaft_step_carryforward import (
    CrankshaftLiveCandidateMaterial,
    update_step_carryforward_after_bridge_result,
    validate_step_carryforward_state,
)


# ============================================================
# PROJECT CRANKSHAFT V5.47.1
# LIVE CANDIDATE CARRYFORWARD TESTS
# ============================================================


class _Plan:
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    source_node_id = "objective_node_story_foundation"
    source_node_label = "Story Foundation"


def _live_candidate_bridge_result():
    handler_result = SimpleNamespace(
        metadata={
            "v5_45_decision_point": "objective_interpretation",
            "candidate_material_only": True,
            "prompt_record": {
                "prompt_text": "Prompt for Story Foundation interpretation.",
            },
            "provider_result": {
                "status": "success",
                "raw_output": "INTERPRETATION: Story Foundation means premise and tone.",
            },
            "provider_bridge_result": {
                "status": "success",
                "response_text": "INTERPRETATION: Story Foundation means premise and tone.",
            },
            "parsed_output": {
                "parse_status": "success",
                "parsed_text": "Story Foundation means premise and tone.",
            },
        }
    )

    execution_result = SimpleNamespace(handler_result=handler_result)

    one_step_result = SimpleNamespace(
        execution_result=execution_result,
        selected_step_type="route_child_question",
        result_ref="live_objective_interpretation_result",
    )

    return SimpleNamespace(
        selected_step_type="route_child_question",
        last_result_ref="live_objective_interpretation_result",
        loop_run_report=SimpleNamespace(one_step_results=[one_step_result]),
    )


def _stub_route_bridge_result():
    one_step_result = SimpleNamespace(
        selected_step_type="route_child_question",
        result_ref="child_question_route_execution_result",
    )

    return SimpleNamespace(
        selected_step_type="route_child_question",
        last_result_ref="child_question_route_execution_result",
        loop_run_report=SimpleNamespace(one_step_results=[one_step_result]),
    )


def test_v5_47_1_live_candidate_material_is_stored() -> None:
    state = update_step_carryforward_after_bridge_result(
        state=None,
        bridge_result=_live_candidate_bridge_result(),
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    assert validate_step_carryforward_state(state) == []
    assert state.step_count == 1
    assert state.last_step_type == "route_child_question"
    assert state.last_result_ref == "live_objective_interpretation_result"

    material = state.live_candidate_material_by_decision_point.get(
        "objective_interpretation"
    )

    assert isinstance(material, CrankshaftLiveCandidateMaterial)
    assert material.decision_point == "objective_interpretation"
    assert material.owner_node_id == "objective_node_story_foundation"
    assert material.owner_node_label == "Story Foundation"
    assert material.source_step_type == "route_child_question"
    assert material.source_result_ref == "live_objective_interpretation_result"
    assert material.parse_status == "success"
    assert "Story Foundation" in material.parsed_text
    assert "Prompt for Story Foundation" in material.prompt_text
    assert "INTERPRETATION:" in material.raw_response


def test_v5_47_1_candidate_only_route_does_not_mark_routing_complete() -> None:
    state = update_step_carryforward_after_bridge_result(
        state=None,
        bridge_result=_live_candidate_bridge_result(),
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    assert "child_route_execution_result" not in state.artifacts_by_input_name
    assert "answer_context_report" not in state.artifacts_by_input_name


def test_v5_47_1_stub_route_still_marks_routing_complete() -> None:
    state = update_step_carryforward_after_bridge_result(
        state=None,
        bridge_result=_stub_route_bridge_result(),
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    assert "child_route_execution_result" in state.artifacts_by_input_name
    assert "answer_context_report" in state.artifacts_by_input_name
    assert state.live_candidate_material_by_decision_point == {}

    route_artifact = state.artifacts_by_input_name["child_route_execution_result"]
    answer_context = state.artifacts_by_input_name["answer_context_report"]

    assert route_artifact.executed is True
    assert answer_context.built is True


def test_v5_47_1_live_candidate_material_survives_to_dict() -> None:
    state = update_step_carryforward_after_bridge_result(
        state=None,
        bridge_result=_live_candidate_bridge_result(),
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    payload = state.to_dict()

    assert "live_candidate_material_by_decision_point" in payload
    material_payload = payload["live_candidate_material_by_decision_point"][
        "objective_interpretation"
    ]

    assert material_payload["decision_point"] == "objective_interpretation"
    assert material_payload["parse_status"] == "success"
    assert "Story Foundation" in material_payload["parsed_text"]


def run_all_tests() -> None:
    test_v5_47_1_live_candidate_material_is_stored()
    test_v5_47_1_candidate_only_route_does_not_mark_routing_complete()
    test_v5_47_1_stub_route_still_marks_routing_complete()
    test_v5_47_1_live_candidate_material_survives_to_dict()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_1_live_candidate_carryforward_tests")