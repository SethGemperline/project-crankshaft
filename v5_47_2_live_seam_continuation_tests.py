from __future__ import annotations

from typing import Any

from crankshaft_live_handler_registry import make_live_route_child_question_handler
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from crankshaft_step_carryforward import (
    CrankshaftLiveCandidateMaterial,
    CrankshaftStepCarryforwardState,
    make_initial_step_carryforward_state,
)
from objective_agent_runtime_scanner import _scan_route_child_question_candidate


# ============================================================
# PROJECT CRANKSHAFT V5.47.2
# LIVE SEAM CONTINUATION TESTS
# ============================================================
#
# V5.47.2 proves the first continuation hop:
#
#   stored objective_interpretation candidate
#   -> bridge kwargs expose candidate material
#   -> scanner places candidate material on route_child_question step metadata
#   -> live route wrapper chooses child_proposal instead of repeating interpretation
#
# This does not complete routing yet. It only proves:
# objective_interpretation -> child_proposal


class _Plan:
    plan_id = "v5_47_2_child_question_plan"
    planned_question_count = 1
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    workflow_id = "v5_47_2_workflow"
    source_node_id = "objective_node_story_foundation"
    source_node_label = "Story Foundation"
    status = "active"
    ready_to_answer_uphill = False


def _candidate_material() -> CrankshaftLiveCandidateMaterial:
    return CrankshaftLiveCandidateMaterial(
        decision_point="objective_interpretation",
        owner_node_id="objective_node_story_foundation",
        owner_node_label="Story Foundation",
        source_step_type="route_child_question",
        source_result_ref="live_objective_interpretation_result",
        parsed_text="Story Foundation means premise, tone, and reader promise.",
        parse_status="success",
        prompt_text="Prompt for Story Foundation interpretation.",
        raw_response=(
            "INTERPRETATION: Story Foundation means premise, tone, "
            "and reader promise."
        ),
        metadata={
            "candidate_material_only": True,
        },
    )


def _combined_call_text(*args: Any, **kwargs: Any) -> str:
    parts: list[str] = []

    for arg in args:
        if isinstance(arg, dict):
            parts.extend(str(value) for value in arg.values())
        else:
            parts.append(str(arg))

    for value in kwargs.values():
        if isinstance(value, dict):
            parts.extend(str(nested_value) for nested_value in value.values())
        else:
            parts.append(str(value))

    return "\n".join(parts)


def _proposal_transport(*args: Any, **kwargs: Any) -> dict[str, Any]:
    call_text = _combined_call_text(*args, **kwargs)

    assert "Story Foundation means premise" in call_text

    response_text = (
        "PROPOSAL: Create child work around premise clarity, tone control, "
        "and reader promise alignment."
    )

    return {
        "status": "success",
        "response": response_text,
        "text": response_text,
        "raw_output": response_text,
        "structured_payload": {
            "response": response_text,
            "text": response_text,
        },
        "elapsed_ms": 25,
        "metadata": {
            "mock_transport": True,
            "v5_47_2": True,
        },
    }


def _model_check_transport(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "models": [
            {
                "name": "qwen3",
                "model": "qwen3",
            }
        ]
    }


def test_v5_47_2_carryforward_exposes_live_candidate_to_bridge_kwargs() -> None:
    initial_state = make_initial_step_carryforward_state()

    state = CrankshaftStepCarryforwardState(
        workflow=initial_state.workflow,
        live_candidate_material_by_decision_point={
            "objective_interpretation": _candidate_material()
        },
    )

    kwargs = state.to_bridge_kwargs()

    assert "live_candidate_material_by_decision_point" in kwargs

    material = kwargs["live_candidate_material_by_decision_point"][
        "objective_interpretation"
    ]

    assert isinstance(material, CrankshaftLiveCandidateMaterial)
    assert material.parsed_text.startswith("Story Foundation means premise")


def test_v5_47_2_scanner_places_live_interpretation_on_route_step() -> None:
    material = _candidate_material()

    step = _scan_route_child_question_candidate(
        scan_id="v5_47_2_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
        live_candidate_material_by_decision_point={
            "objective_interpretation": material
        },
    )

    assert step is not None
    assert step.step_type == "route_child_question"
    assert step.metadata["v5_47_slice"] == "V5.47.2"
    assert step.metadata["live_seam_continuation"] is True
    assert "Story Foundation means premise" in step.metadata["objective_interpretation"]

    live_metadata = step.metadata["live_objective_interpretation"]

    assert live_metadata["decision_point"] == "objective_interpretation"
    assert live_metadata["source_result_ref"] == "live_objective_interpretation_result"
    assert "Story Foundation means premise" in live_metadata["parsed_text"]


def test_v5_47_2_live_route_wrapper_uses_proposal_after_interpretation() -> None:
    material = _candidate_material()

    step = _scan_route_child_question_candidate(
        scan_id="v5_47_2_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
        live_candidate_material_by_decision_point={
            "objective_interpretation": material
        },
    )

    assert step is not None

    config = enable_ollama_provider(make_default_ollama_config())

    handler = make_live_route_child_question_handler(
        config=config,
        transport=_proposal_transport,
        model_check_transport=_model_check_transport,
    )

    result = handler(step)

    assert result.succeeded is True
    assert result.result_ref == "live_child_proposal_result"
    assert result.called_live_provider is True
    assert result.metadata["v5_45_decision_point"] == "child_proposal"
    assert result.metadata["candidate_material_only"] is True

    parsed_output = result.metadata["parsed_output"]

    assert parsed_output["parse_status"] == "success"
    assert "premise clarity" in parsed_output["parsed_text"]


def run_all_tests() -> None:
    test_v5_47_2_carryforward_exposes_live_candidate_to_bridge_kwargs()
    test_v5_47_2_scanner_places_live_interpretation_on_route_step()
    test_v5_47_2_live_route_wrapper_uses_proposal_after_interpretation()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_2_live_seam_continuation_tests")