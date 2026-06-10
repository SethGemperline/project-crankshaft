from __future__ import annotations

from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
    build_live_leaf_execution_handler_report,
    make_live_leaf_execution_handler,
    validate_live_leaf_execution_handler_report,
)
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_ref,
)
from objective_agent_v540_stub_handlers import get_v540_stub_handler_for_step_type


# ============================================================
# PROJECT CRANKSHAFT V5.45.3
# LIVE LEAF EXECUTION HANDLER TESTS
# ============================================================
#
# Boundary:
# - Tests the first live execute_leaf handler.
# - Uses mocked provider transports.
# - Does not require Ollama.
# - Does not wire parent interpretation.
# - Does not wire child proposal.
# - Does not wire answer synthesis.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not enable organic growth.


def _model_available_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "qwen3:latest",
                "model": "qwen3:latest",
            }
        ]
    }


def _model_missing_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "llama3:latest",
                "model": "llama3:latest",
            }
        ]
    }


def _success_generate_transport(payload: dict) -> dict:
    assert payload["model"] == "qwen3"
    assert "Draft a one-paragraph premise" in payload["prompt"]
    assert "Complete your task" in payload["prompt"]

    return {
        "status": "success",
        "response": "A courier discovers the city is rewriting memory through unpaid debts.",
        "raw_output": (
            '{"response": "A courier discovers the city is rewriting memory through unpaid debts."}'
        ),
        "structured_payload": {
            "response": "A courier discovers the city is rewriting memory through unpaid debts.",
        },
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _echo_generate_transport(payload: dict) -> dict:
    return {
        "status": "success",
        "response": (
            "You are a leaf agent working on a specific task within a larger objective tree."
        ),
        "raw_output": (
            '{"response": "You are a leaf agent working on a specific task within a larger objective tree."}'
        ),
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _transport_must_not_be_called(payload: dict) -> dict:
    raise AssertionError("live provider transport should not have been called")


def _make_execute_leaf_step():
    return make_objective_agent_runtime_step(
        step_id="v5_45_3_test_execute_leaf",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        title="Execute live leaf task",
        rationale="Execute the first live leaf task through qwen3.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        source_refs=[
            make_runtime_step_ref(
                ref_type="leaf_task",
                ref_id="leaf_task_draft_premise",
                label="Draft a one-paragraph premise",
                role="leaf_task",
                metadata={
                    "task_description": "Draft a one-paragraph premise for the novel.",
                },
            )
        ],
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="leaf_node_draft_premise",
                label="Draft a one-paragraph premise",
                role="leaf_agent",
                metadata={
                    "description": "Write one paragraph summarizing the story premise.",
                },
            )
        ],
        workflow_refs=[
            make_runtime_step_ref(
                ref_type="workflow",
                ref_id="story_foundation_workflow",
                label="Story Foundation",
                role="parent_context",
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_leaf_registry=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        eligibility_reason="Leaf task is pending execution.",
        metadata={
            "parent_node_id": "story_foundation_node",
            "parent_node_label": "Story Foundation",
            "parent_context": "The story foundation needs a concrete premise.",
        },
    )


def _assert_protected_boundaries(result) -> None:
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.started_recursive_execution is False
    assert result.routed_or_controlled_judgment is False


def test_v5_45_3_handler_report_passes() -> None:
    report = build_live_leaf_execution_handler_report(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert report.built is True
    assert report.handler_id == CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID
    assert report.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    assert report.live_provider_enabled is True
    assert report.fallback_handler_present is True
    assert report.generate_transport_injected is True
    assert report.model_check_transport_injected is True
    assert report.uses_prompt_builder is True
    assert report.uses_provider_bridge is True
    assert report.uses_output_parser is True
    assert report.parent_interpretation_deferred is True
    assert report.child_proposal_deferred is True
    assert report.answer_synthesis_deferred is True
    assert validate_live_leaf_execution_handler_report(report) == []


def test_v5_45_3_disabled_provider_delegates_to_stub_handler() -> None:
    fallback = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    )

    handler = make_live_leaf_execution_handler(
        config=make_default_ollama_config(enabled=False),
        fallback_handler=fallback,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_execute_leaf_step())

    assert result.succeeded is True
    assert result.called_live_provider is False
    assert result.mutated_leaf_registry is True
    assert result.result_ref == "leaf_execution_result"
    assert result.metadata["v5_45_3_live_handler_delegated_to_stub"] is True
    _assert_protected_boundaries(result)


def test_v5_45_3_live_leaf_success_returns_live_leaf_execution_result() -> None:
    handler = make_live_leaf_execution_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_execute_leaf_step())

    assert result.succeeded is True
    assert result.handler_id == CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID
    assert result.result_ref == CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF
    assert result.mutated_leaf_registry is True
    assert result.called_live_provider is True
    assert "courier discovers the city" in result.result_summary
    assert result.blocking_flags == []

    assert result.metadata["v5_45_decision_point"] == "leaf_execution"
    assert result.metadata["prompt_record"]["prompt_type"] == "leaf_execution"
    assert result.metadata["provider_bridge_result"]["status"] == "success"
    assert result.metadata["parsed_output"]["parse_status"] == "success"
    assert result.metadata["parsed_output"]["safe_for_backbone_candidate"] is True
    assert result.metadata["parsed_leaf_output"] == result.result_summary

    _assert_protected_boundaries(result)


def test_v5_45_3_model_unavailable_blocks_cleanly_before_generation() -> None:
    handler = make_live_leaf_execution_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_transport_must_not_be_called,
        model_check_transport=_model_missing_transport,
    )

    result = handler(_make_execute_leaf_step())

    assert result.succeeded is False
    assert result.result_ref == CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF
    assert result.called_live_provider is False
    assert result.mutated_leaf_registry is False
    assert "provider_bridge_status:unavailable" in result.blocking_flags
    assert result.metadata["provider_bridge_result"]["status"] == "unavailable"
    _assert_protected_boundaries(result)


def test_v5_45_3_echo_output_blocks_after_parse() -> None:
    handler = make_live_leaf_execution_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        transport=_echo_generate_transport,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_execute_leaf_step())

    assert result.succeeded is False
    assert result.result_ref == CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF
    assert result.called_live_provider is True
    assert result.mutated_leaf_registry is False
    assert any(
        flag.startswith("parse:")
        for flag in result.blocking_flags
    )
    assert result.metadata["parsed_output"]["parse_status"] == "echo_detected"
    assert result.metadata["parsed_output"]["safe_for_backbone_candidate"] is False
    _assert_protected_boundaries(result)


def test_v5_45_3_wrong_step_type_blocks_without_provider_call() -> None:
    step = _make_execute_leaf_step()
    step = make_objective_agent_runtime_step(
        step_id=step.step_id,
        step_type="route_child_question",
        title=step.title,
        rationale=step.rationale,
        status=step.status,
        eligible=True,
    )

    handler = make_live_leaf_execution_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=None,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_available_transport,
    )

    result = handler(step)

    assert result.succeeded is False
    assert result.called_live_provider is False
    assert "live_leaf_handler_wrong_step_type" in result.blocking_flags
    _assert_protected_boundaries(result)


def run_all_tests() -> None:
    test_v5_45_3_handler_report_passes()
    test_v5_45_3_disabled_provider_delegates_to_stub_handler()
    test_v5_45_3_live_leaf_success_returns_live_leaf_execution_result()
    test_v5_45_3_model_unavailable_blocks_cleanly_before_generation()
    test_v5_45_3_echo_output_blocks_after_parse()
    test_v5_45_3_wrong_step_type_blocks_without_provider_call()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_3_live_leaf_execution_handler_tests")