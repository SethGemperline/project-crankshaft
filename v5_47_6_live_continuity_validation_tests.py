from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any

from crankshaft_live_handler_registry import make_live_route_child_question_handler
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from crankshaft_run_capture import make_crankshaft_run_capture
from crankshaft_runtime_history import (
    append_runtime_history_from_bridge_result,
    make_initial_runtime_history_state,
)
from crankshaft_step_carryforward import (
    make_initial_step_carryforward_state,
    update_step_carryforward_after_bridge_result,
)
from crankshaft_trace_registry import CrankshaftTraceRegistry
from objective_agent_runtime_scanner import _scan_route_child_question_candidate


# ============================================================
# PROJECT CRANKSHAFT V5.47.6
# LIVE CONTINUITY VALIDATION TESTS
# ============================================================
#
# V5.47.6 validates the live route seam:
#
#   Step 1: route_child_question -> objective_interpretation candidate
#   Step 2: route_child_question + carried interpretation -> child_proposal candidate
#
# The route is still not considered completed.
# Candidate material is still not trusted backbone state.
# Stub fallback must not occur while live mode is enabled.


class _Plan:
    plan_id = "v5_47_6_child_question_plan"
    planned_question_count = 1
    target_node_id = "objective_node_story_foundation"
    target_node_label = "Story Foundation"
    source_node_id = "objective_node_story_outline"
    source_node_label = "Story Outline"


class _Workflow:
    workflow_id = "v5_47_6_workflow"
    source_node_id = "objective_node_story_foundation"
    source_node_label = "Story Foundation"
    status = "active"
    ready_to_answer_uphill = False


@dataclass(frozen=True)
class _OneStepResult:
    selected_step_type: str
    result_ref: str
    result_summary: str
    handler_result: Any
    trace_report: Any = None
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class _BridgeResult:
    selected_step_type: str
    last_result_ref: str
    last_result_summary: str
    final_stop_reason: str
    status: str
    loop_run_report: Any
    blocking_flags: list[str]
    warning_flags: list[str]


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


def _model_check_transport(*args: Any, **kwargs: Any) -> dict[str, Any]:
    return {
        "models": [
            {
                "name": "qwen3",
                "model": "qwen3",
            }
        ]
    }


def _interpretation_transport(*args: Any, **kwargs: Any) -> dict[str, Any]:
    response_text = (
        "INTERPRETATION: Story Foundation means premise, tone, reader promise, "
        "and the core dramatic contract of the project."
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
    }


def _proposal_transport(*args: Any, **kwargs: Any) -> dict[str, Any]:
    call_text = _combined_call_text(*args, **kwargs)

    assert "Story Foundation means premise" in call_text

    response_text = (
        "PROPOSAL: Create child work around premise clarity, tone control, "
        "reader promise alignment, and dramatic contract verification."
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
    }


def _bridge_from_handler_result(handler_result: Any) -> _BridgeResult:
    metadata = dict(getattr(handler_result, "metadata", {}) or {})
    result_ref = str(getattr(handler_result, "result_ref", "") or "")
    result_summary = str(getattr(handler_result, "result_summary", "") or "")

    trace_report = SimpleNamespace(
        trace_id=f"trace_{result_ref}",
        node_id="objective_node_story_foundation",
        selected_step_type="route_child_question",
        step_type="route_child_question",
        result_ref=result_ref,
        result_summary=result_summary,
        metadata=metadata,
    )

    one_step_result = _OneStepResult(
        selected_step_type="route_child_question",
        result_ref=result_ref,
        result_summary=result_summary,
        handler_result=handler_result,
        trace_report=trace_report,
        metadata=metadata,
    )

    return _BridgeResult(
        selected_step_type="route_child_question",
        last_result_ref=result_ref,
        last_result_summary=result_summary,
        final_stop_reason="budget_exhausted",
        status="crankshaft_runtime_bridge_ready",
        loop_run_report=SimpleNamespace(one_step_results=[one_step_result]),
        blocking_flags=list(getattr(handler_result, "blocking_flags", []) or []),
        warning_flags=list(getattr(handler_result, "warning_flags", []) or []),
    )


def _live_handler(transport):
    config = enable_ollama_provider(make_default_ollama_config())

    return make_live_route_child_question_handler(
        config=config,
        transport=transport,
        model_check_transport=_model_check_transport,
    )


def _scan_route_step(candidate_store: dict[str, Any] | None = None):
    return _scan_route_child_question_candidate(
        scan_id="v5_47_6_scan",
        child_question_plan=_Plan(),
        child_route_execution_result=None,
        workflow=_Workflow(),
        live_candidate_material_by_decision_point=candidate_store or {},
    )


def test_v5_47_6_live_step_one_stores_interpretation_candidate_only() -> None:
    state = make_initial_step_carryforward_state(workflow=_Workflow())

    step = _scan_route_step()
    assert step is not None

    result = _live_handler(_interpretation_transport)(step)

    assert result.succeeded is True
    assert result.called_live_provider is True
    assert result.result_ref == "live_objective_interpretation_result"
    assert result.metadata["v5_45_decision_point"] == "objective_interpretation"
    assert result.metadata["candidate_material_only"] is True
    assert "v5_45_5_live_handler_delegated_to_stub" not in result.metadata

    bridge_result = _bridge_from_handler_result(result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=bridge_result,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    assert state.step_count == 1
    assert "objective_interpretation" in state.live_candidate_material_by_decision_point
    assert "child_route_execution_result" not in state.artifacts_by_input_name

    material = state.live_candidate_material_by_decision_point[
        "objective_interpretation"
    ]

    assert material.decision_point == "objective_interpretation"
    assert material.source_result_ref == "live_objective_interpretation_result"
    assert "Story Foundation means premise" in material.parsed_text


def test_v5_47_6_live_step_two_uses_interpretation_and_stores_proposal_candidate() -> None:
    state = make_initial_step_carryforward_state(workflow=_Workflow())

    step_one = _scan_route_step()
    first_result = _live_handler(_interpretation_transport)(step_one)
    first_bridge = _bridge_from_handler_result(first_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=first_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    bridge_kwargs = state.to_bridge_kwargs()
    candidate_store = bridge_kwargs["live_candidate_material_by_decision_point"]

    step_two = _scan_route_step(candidate_store)

    assert step_two is not None
    assert step_two.metadata["live_seam_continuation"] is True
    assert "Story Foundation means premise" in step_two.metadata[
        "objective_interpretation"
    ]

    second_result = _live_handler(_proposal_transport)(step_two)

    assert second_result.succeeded is True
    assert second_result.called_live_provider is True
    assert second_result.result_ref == "live_child_proposal_result"
    assert second_result.metadata["v5_45_decision_point"] == "child_proposal"
    assert second_result.metadata["candidate_material_only"] is True
    assert "v5_45_5_live_handler_delegated_to_stub" not in second_result.metadata

    second_bridge = _bridge_from_handler_result(second_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=second_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )

    assert state.step_count == 2
    assert "objective_interpretation" in state.live_candidate_material_by_decision_point
    assert "child_proposal" in state.live_candidate_material_by_decision_point
    assert "child_route_execution_result" not in state.artifacts_by_input_name

    proposal = state.live_candidate_material_by_decision_point["child_proposal"]

    assert proposal.decision_point == "child_proposal"
    assert proposal.source_result_ref == "live_child_proposal_result"
    assert "premise clarity" in proposal.parsed_text


def test_v5_47_6_runtime_history_records_consecutive_live_decision_points() -> None:
    state = make_initial_step_carryforward_state(workflow=_Workflow())
    history = make_initial_runtime_history_state()

    step_one = _scan_route_step()
    first_result = _live_handler(_interpretation_transport)(step_one)
    first_bridge = _bridge_from_handler_result(first_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=first_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )
    history = append_runtime_history_from_bridge_result(
        state=history,
        bridge_result=first_bridge,
        step_number=state.step_count,
        fallback_node_id="objective_node_story_foundation",
    )

    step_two = _scan_route_step(
        state.to_bridge_kwargs()["live_candidate_material_by_decision_point"]
    )
    second_result = _live_handler(_proposal_transport)(step_two)
    second_bridge = _bridge_from_handler_result(second_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=second_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )
    history = append_runtime_history_from_bridge_result(
        state=history,
        bridge_result=second_bridge,
        step_number=state.step_count,
        fallback_node_id="objective_node_story_foundation",
    )

    assert len(history.entries) == 2

    decision_points = {
        entry.metadata["v5_45_decision_point"]
        for entry in history.entries
    }

    assert decision_points == {
        "objective_interpretation",
        "child_proposal",
    }

    result_refs = {entry.result_ref for entry in history.entries}

    assert result_refs == {
        "live_objective_interpretation_result",
        "live_child_proposal_result",
    }


def test_v5_47_6_run_capture_contains_two_live_continuity_records() -> None:
    state = make_initial_step_carryforward_state(workflow=_Workflow())
    history = make_initial_runtime_history_state()

    first_result = _live_handler(_interpretation_transport)(_scan_route_step())
    first_bridge = _bridge_from_handler_result(first_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=first_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )
    history = append_runtime_history_from_bridge_result(
        state=history,
        bridge_result=first_bridge,
        step_number=state.step_count,
        fallback_node_id="objective_node_story_foundation",
    )

    second_result = _live_handler(_proposal_transport)(
        _scan_route_step(
            state.to_bridge_kwargs()["live_candidate_material_by_decision_point"]
        )
    )
    second_bridge = _bridge_from_handler_result(second_result)

    state = update_step_carryforward_after_bridge_result(
        state=state,
        bridge_result=second_bridge,
        workflow=_Workflow(),
        child_question_plan=_Plan(),
    )
    history = append_runtime_history_from_bridge_result(
        state=history,
        bridge_result=second_bridge,
        step_number=state.step_count,
        fallback_node_id="objective_node_story_foundation",
    )

    trace_registry = CrankshaftTraceRegistry(
        latest_trace_by_node_id={
            "objective_node_story_foundation": {
                "trace_id": "trace_live_child_proposal_result",
                "node_id": "objective_node_story_foundation",
                "selected_step_type": "route_child_question",
                "result_ref": "live_child_proposal_result",
            }
        },
        latest_result_ref_by_node_id={
            "objective_node_story_foundation": "live_child_proposal_result"
        },
        update_count=1,
    )

    packet = make_crankshaft_run_capture(
        runtime_history_state=history,
        trace_registry=trace_registry,
        step_carryforward_state=state,
        latest_bridge_result=second_bridge,
        capture_id="v5_47_6_live_continuity_capture",
        timestamp="2026-06-10T00:00:01+00:00",
    )

    payload = packet.to_dict()
    entries = payload["payload"]["runtime_history_state"]["entries"]
    candidate_store = payload["payload"]["step_carryforward_state"][
        "live_candidate_material_by_decision_point"
    ]

    assert packet.runtime_history_entry_count == 2
    assert len(entries) == 2

    assert {
        entry["metadata"]["v5_45_decision_point"]
        for entry in entries
    } == {
        "objective_interpretation",
        "child_proposal",
    }

    assert "objective_interpretation" in candidate_store
    assert "child_proposal" in candidate_store
    assert candidate_store["child_proposal"]["source_result_ref"] == (
        "live_child_proposal_result"
    )


def run_all_tests() -> None:
    test_v5_47_6_live_step_one_stores_interpretation_candidate_only()
    test_v5_47_6_live_step_two_uses_interpretation_and_stores_proposal_candidate()
    test_v5_47_6_runtime_history_records_consecutive_live_decision_points()
    test_v5_47_6_run_capture_contains_two_live_continuity_records()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_47_6_live_continuity_validation_tests")