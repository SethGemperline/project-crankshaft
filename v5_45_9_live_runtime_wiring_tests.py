from __future__ import annotations

from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
    CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
    CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF,
)
from crankshaft_live_handler_registry import (
    build_live_handler_registry_report,
    make_crankshaft_live_handler_registry,
    validate_live_handler_registry_report,
)
from crankshaft_ollama_config import enable_ollama_provider, make_default_ollama_config
from crankshaft_runtime_bridge import (
    _handler_registry_allows_live_provider,
    build_crankshaft_handler_registry,
)
from objective_agent_runtime_handler_registry import (
    export_executor_step_handler_map,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_STATUS_ELIGIBLE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    make_objective_agent_runtime_step,
    make_runtime_step_boundary,
    make_runtime_step_ref,
)


# ============================================================
# PROJECT CRANKSHAFT V5.45.9
# LIVE RUNTIME WIRING TESTS
# ============================================================


def _model_available_transport(url: str, timeout_seconds: float) -> dict:
    return {
        "models": [
            {
                "name": "qwen3:latest",
                "model": "qwen3:latest",
            }
        ]
    }


def _success_generate_transport(payload: dict) -> dict:
    assert payload["model"] == "qwen3"

    if "INTERPRETATION:" in payload["prompt"]:
        response = "INTERPRETATION: Story Foundation defines premise, tone, and promise."
    elif "PROPOSAL:" in payload["prompt"]:
        response = "PROPOSAL: Ask Premise and Genre to draft a premise."
    elif "SYNTHESIS:" in payload["prompt"]:
        response = "SYNTHESIS: Story Foundation produces a coherent answer."
    else:
        response = "A haunted courier discovers the city is rewriting memory."

    return {
        "status": "success",
        "response": response,
        "raw_output": response,
        "structured_payload": {"response": response},
        "elapsed_ms": 20,
        "validation_passed": True,
        "trusted_state_update_allowed": False,
        "fake_transport": True,
    }


def _make_route_step():
    return make_objective_agent_runtime_step(
        step_id="v5_45_9_route_child_question",
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        title="Route planned child question",
        rationale="Use live registry route handler.",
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
                    "description": "Premise, genre, reader promise, tone, theme.",
                    "depth": "1",
                    "parent_node_id": "story_outline_root",
                },
            )
        ],
        boundary=make_runtime_step_boundary(
            may_mutate_workflow=True,
            may_call_live_provider=True,
        ),
        eligible=True,
        metadata={
            "parent_node_id": "story_outline_root",
            "parent_node_label": "Story Outline",
            "parent_context": "The root objective is to create a usable story outline.",
            "node_depth": "1",
        },
    )


def test_v5_45_9_live_handler_registry_report_passes() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    report = build_live_handler_registry_report(
        config=config,
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert report.built is True
    assert report.registry_valid is True
    assert report.live_provider_enabled is True
    assert report.wraps_execute_leaf is True
    assert report.wraps_route_child_question is True
    assert report.wraps_answer_uphill is True
    assert validate_live_handler_registry_report(report) == []


def test_v5_45_9_live_registry_replaces_selected_stub_handlers() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    registry = make_crankshaft_live_handler_registry(
        config=config,
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )

    assert validate_runtime_handler_registry(registry) == []

    registrations = registry.registrations_by_step_type

    assert (
        registrations[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF].handler_id
        == CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID
    )
    assert (
        registrations[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION].handler_id
        == CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID
    )
    assert (
        registrations[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL].handler_id
        == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
    )

    handler_map = export_executor_step_handler_map(registry=registry)

    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF in handler_map
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION in handler_map
    assert OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL in handler_map


def test_v5_45_9_route_handler_calls_live_interpretation_when_enabled() -> None:
    config = enable_ollama_provider(make_default_ollama_config())

    registry = make_crankshaft_live_handler_registry(
        config=config,
        transport=_success_generate_transport,
        model_check_transport=_model_available_transport,
    )
    handler_map = export_executor_step_handler_map(registry=registry)

    result = handler_map[OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION](
        _make_route_step()
    )

    assert result.succeeded is True
    assert result.result_ref == CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF
    assert result.called_live_provider is True
    assert result.metadata["v5_45_decision_point"] == "objective_interpretation"
    assert result.metadata["provider_bridge_result"]["status"] == "success"
    assert result.metadata["parsed_output"]["parse_status"] == "success"
    assert "Story Foundation defines" in result.result_summary

    assert result.created_runtime_tasks is False
    assert result.mutated_runtime_topology is False
    assert result.mutated_objective_tree_structure is False
    assert result.routed_or_controlled_judgment is False


def test_v5_45_9_bridge_registry_builder_switches_by_ollama_config() -> None:
    disabled_registry, disabled_blockers = build_crankshaft_handler_registry(
        ollama_config=make_default_ollama_config(enabled=False),
    )
    assert disabled_blockers == []
    assert disabled_registry is not None
    assert _handler_registry_allows_live_provider(disabled_registry) is False

    enabled_registry, enabled_blockers = build_crankshaft_handler_registry(
        ollama_config=enable_ollama_provider(make_default_ollama_config()),
    )
    assert enabled_blockers == []
    assert enabled_registry is not None
    assert _handler_registry_allows_live_provider(enabled_registry) is True


def run_all_tests() -> None:
    test_v5_45_9_live_handler_registry_report_passes()
    test_v5_45_9_live_registry_replaces_selected_stub_handlers()
    test_v5_45_9_route_handler_calls_live_interpretation_when_enabled()
    test_v5_45_9_bridge_registry_builder_switches_by_ollama_config()


if __name__ == "__main__":
    run_all_tests()
    print("PASS: v5_45_9_live_runtime_wiring_tests")