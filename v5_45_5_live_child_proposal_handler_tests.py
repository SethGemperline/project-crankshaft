from __future__ import annotations

from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF,
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
    build_live_child_proposal_handler_report,
    make_live_child_proposal_handler,
    validate_live_child_proposal_handler_report,
)
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_ref,
)
from objective_agent_v540_stub_handlers import get_v540_stub_handler_for_step_type


# ============================================================
# PROJECT CRANKSHAFT V5.45.5
# LIVE CHILD PROPOSAL HANDLER TESTS
# ============================================================
#
# Boundary:
# - Tests live child proposal generation.
# - Uses mocked provider transports.
# - Does not require Ollama.
# - Requires objective interpretation candidate material.
# - Does not wire answer synthesis.
# - Does not create a new backbone stage.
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
    assert "Story Foundation" in payload["prompt"]
    assert "Premise and Genre" in payload["prompt"]
    assert "PROPOSAL:" in payload["prompt"]
    assert "/no_think" in payload["prompt"]

    return {
        "status": "success",
        "response": (
            "PROPOSAL: Ask Premise and Genre to draft a one-paragraph premise "
            "that names the genre, central conflict, and reader promise."
        ),
        "raw_output": (
            '{"response": "PROPOSAL: Ask Premise and Genre to draft a one-paragraph premise."}'
        ),
        "structured_payload": {
            "response": (
                "PROPOSAL: Ask Premise and Genre to draft a one-paragraph premise "
                "that names the genre, central conflict, and reader promise."
            ),
        },
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _malformed_generate_transport(payload: dict) -> dict:
    return {
        "status": "success",
        "response": "Ask the child for a premise, but without a proposal label.",
        "raw_output": '{"response": "Ask the child for a premise."}',
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _transport_must_not_be_called(payload: dict) -> dict:
    raise AssertionError("live provider transport should not have been called")


def _make_route_child_question_step(*, with_interpretation: bool = True):
    metadata = {
        "parent_node_id": "story_outline_root",
        "parent_node_label": "Story Outline",
        "parent_context": "The root objective is to create a usable story outline.",
        "node_depth": "1",
        "child_nodes": [
            {
                "objective_node_id": "premise_and_genre_node",
                "label": "Premise and Genre",
                "description": "Define the core premise, genre lane, and story container.",
                "parent_node_id": "story_foundation_node",
            },
            {
                "objective_node_id": "reader_promise_node",
                "label": "Reader Promise and Tone",
                "description": "Clarify the reader promise and tonal lane.",
                "parent_node_id": "story_foundation_node",
            },
        ],
    }

    if with_interpretation:
        metadata["objective_interpretation"] = (
            "Story Foundation means defining premise, reader promise, tone, "
            "theme, and central question before drafting."
        )

    return make_objective_agent_runtime_step(
        step_id="v5_45_5_test_route_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Route planned child question",
        rationale="Use interpretation to propose child work.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        source_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="story_outline_root",
                label="Story Outline",
                role="parent_objective",
            )
        ],
        target_refs=[
            make_runtime_step_ref(
                ref_type="objective_agent",
                ref_id="story_foundation_node",
                label="Story Foundation",
                role="asking_node",
                metadata={
                    "description": (
                        "Premise, genre, reader promise, tone, theme, and central question."
                    ),
                    "depth": "1",
                    "parent_node_id": "story_outline_root",
                },
            )
        ],
        workflow_refs=[
            make_runtime_step_ref(
                ref_type="workflow",
                ref_id="story_foundation_workflow",
                label="Story Foundation",
                role="workflow",
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        eligibility_reason="Objective interpretation candidate is ready.",
        metadata=metadata,
    )


def _assert_protected_boundaries(result) -> None:
    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.started_recursive_execution is False
    assert result.routed_or_controlled_judgment is False


def test_v5_45_5_handler_report_passes() -> None:
    report = build_live_child_proposal_handler_report(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert report.built is True
    assert report.handler_id == CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID
    assert report.step_type == OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    assert report.live_provider_enabled is True
    assert report.fallback_handler_present is True
    assert report.generate_transport_injected is True
    assert report.model_check_transport_injected is True
    assert report.uses_prompt_builder is True
    assert report.uses_provider_bridge is True
    assert report.uses_output_parser is True
    assert report.child_proposal_only is True
    assert report.requires_objective_interpretation_candidate is True
    assert report.answer_synthesis_deferred is True
    assert report.no_new_backbone_stage is True
    assert validate_live_child_proposal_handler_report(report) == []


def test_v5_45_5_disabled_provider_delegates_to_route_stub_handler() -> None:
    fallback = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )

    handler = make_live_child_proposal_handler(
        config=make_default_ollama_config(enabled=False),
        fallback_handler=fallback,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_route_child_question_step())

    assert result.succeeded is True
    assert result.called_live_provider is False
    assert result.result_ref
    assert result.metadata["v5_45_5_live_handler_delegated_to_stub"] is True
    assert result.metadata["live_provider_enabled"] is False
    _assert_protected_boundaries(result)


def test_v5_45_5_missing_interpretation_blocks_before_provider_call() -> None:
    handler = make_live_child_proposal_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_must_not_be_called,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_route_child_question_step(with_interpretation=False))

    assert result.succeeded is False
    assert result.result_ref == CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF
    assert result.called_live_provider is False
    assert result.mutated_workflow is False
    assert "missing_objective_interpretation_candidate" in result.blocking_flags
    assert result.metadata["candidate_material_only"] is True
    assert result.metadata["no_new_backbone_stage"] is True
    _assert_protected_boundaries(result)


def test_v5_45_5_live_child_proposal_success() -> None:
    handler = make_live_child_proposal_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_route_child_question_step())

    assert result.succeeded is True
    assert result.handler_id == CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID
    assert result.result_ref == CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF
    assert result.mutated_workflow is True
    assert result.called_live_provider is True
    assert "one-paragraph premise" in result.result_summary
    assert result.blocking_flags == []

    assert result.metadata["v5_45_decision_point"] == "child_proposal"
    assert result.metadata["prompt_record"]["prompt_type"] == "child_proposal"
    assert result.metadata["provider_bridge_result"]["status"] == "success"
    assert result.metadata["parsed_output"]["parse_status"] == "success"
    assert result.metadata["parsed_output"]["safe_for_backbone_candidate"] is True
    assert result.metadata["child_proposal"] == result.result_summary
    assert result.metadata["candidate_material_only"] is True
    assert result.metadata["proposal_not_executed_yet"] is True
    assert result.metadata["answer_synthesis_deferred_to_v5_45_6"] is True
    assert result.metadata["no_new_backbone_stage"] is True
    assert "Premise and Genre" in result.metadata["child_node_labels"]

    _assert_protected_boundaries(result)


def test_v5_45_5_model_unavailable_blocks_cleanly_before_generation() -> None:
    handler = make_live_child_proposal_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_transport_must_not_be_called,
        model_check_transport=_model_missing_transport,
    )

    result = handler(_make_route_child_question_step())

    assert result.succeeded is False
    assert result.result_ref == CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF
    assert result.called_live_provider is False
    assert result.mutated_workflow is False
    assert "provider_bridge_status:unavailable" in result.blocking_flags
    assert result.metadata["provider_bridge_result"]["status"] == "unavailable"
    _assert_protected_boundaries(result)


def test_v5_45_5_malformed_proposal_blocks_after_parse() -> None:
    handler = make_live_child_proposal_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=get_v540_stub_handler_for_step_type(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
        ),
        transport=_malformed_generate_transport,
        model_check_transport=_model_available_transport,
    )

    result = handler(_make_route_child_question_step())

    assert result.succeeded is False
    assert result.result_ref == CRANKSHAFT_LIVE_CHILD_PROPOSAL_BLOCKED_REF
    assert result.called_live_provider is True
    assert result.mutated_workflow is False
    assert any(flag.startswith("parse:") for flag in result.blocking_flags)
    assert result.metadata["parsed_output"]["parse_status"] == "malformed"
    assert result.metadata["parsed_output"]["safe_for_backbone_candidate"] is False
    _assert_protected_boundaries(result)


def test_v5_45_5_wrong_step_type_blocks_without_provider_call() -> None:
    step = make_objective_agent_runtime_step(
        step_id="v5_45_5_wrong_step",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        title="Wrong step",
        rationale="Wrong step type for child proposal handler.",
        status=OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
        eligible=True,
    )

    handler = make_live_child_proposal_handler(
        config=enable_ollama_provider(make_default_ollama_config()),
        fallback_handler=None,
        transport=_transport_must_not_be_called,
        model_check_transport=_model_available_transport,
    )

    result = handler(step)

    assert result.succeeded is False
    assert result.called_live_provider is False
    assert "live_child_proposal_wrong_step_type" in result.blocking_flags
    _assert_protected_boundaries(result)


def run_all_tests() -> None:
    test_v5_45_5_handler_report_passes()
    test_v5_45_5_disabled_provider_delegates_to_route_stub_handler()
    test_v5_45_5_missing_interpretation_blocks_before_provider_call()
    test_v5_45_5_live_child_proposal_success()
    test_v5_45_5_model_unavailable_blocks_cleanly_before_generation()
    test_v5_45_5_malformed_proposal_blocks_after_parse()
    test_v5_45_5_wrong_step_type_blocks_without_provider_call()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_5_live_child_proposal_handler_tests")