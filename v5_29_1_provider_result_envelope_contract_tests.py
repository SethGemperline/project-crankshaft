from __future__ import annotations

import inspect

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
    format_provider_result,
    make_objective_agent_provider_result,
    make_provider_blocked_result,
    make_provider_disabled_result,
    make_provider_empty_result,
    make_provider_malformed_result,
    make_provider_success_result,
    make_provider_timeout_result,
    make_provider_unavailable_result,
    make_provider_validation_failed_result,
    objective_agent_provider_result_boundary_summary,
    provider_result_blocks_trusted_state,
    provider_result_is_success,
    validate_provider_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.1
# PROVIDER RESULT ENVELOPE CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.29.1 defines the normalized ProviderResult envelope.
# - The envelope can represent success, disabled, unavailable, timeout,
#   empty, malformed, validation_failed, and blocked provider-shaped results.
# - The envelope stores provider metadata, prompt/output refs, text,
#   structured payload, raw output, elapsed_ms, warnings, blockers, and
#   error message.
# - Provider output is not trusted state by default.
#
# Boundary:
# - No live Ollama/provider call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def test_provider_result_envelope_contract_exists() -> None:
    import objective_agent_provider_result

    source = inspect.getsource(objective_agent_provider_result)

    assert (
        OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION
        == "v5_29_1_provider_result_envelope"
    )

    assert "class ObjectiveAgentProviderResult" in source
    assert "class ObjectiveAgentProviderResultValidation" in source
    assert "def make_objective_agent_provider_result" in source
    assert "def make_provider_success_result" in source
    assert "def make_provider_disabled_result" in source
    assert "def make_provider_unavailable_result" in source
    assert "def make_provider_timeout_result" in source
    assert "def make_provider_empty_result" in source
    assert "def make_provider_malformed_result" in source
    assert "def make_provider_validation_failed_result" in source
    assert "def make_provider_blocked_result" in source
    assert "def validate_provider_result" in source
    assert "def objective_agent_provider_result_boundary_summary" in source

    print("PASS: provider_result_envelope_contract_exists")
    print()


def test_provider_result_boundary_summary_states_contract_only_rules() -> None:
    summary = objective_agent_provider_result_boundary_summary()
    text = "\n".join(summary)

    assert "normalized provider result envelope contract" in text
    assert "success, disabled, unavailable, timeout, empty, malformed, validation_failed, and blocked" in text
    assert "provider text" in text
    assert "structured payload" in text
    assert "prompt ref" in text
    assert "output ref" in text
    assert "elapsed time" in text
    assert "provider name" in text
    assert "model name" in text
    assert "without requiring a live provider call" in text
    assert "provider-disabled behavior" in text
    assert "does not call live Ollama/provider" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state" in text

    print("PASS: provider_result_boundary_summary_states_contract_only_rules")
    print()


def test_provider_success_result_carries_text_payload_and_metadata() -> None:
    result = make_provider_success_result(
        result_id="v5_29_1_success_result",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        prompt_ref="prompt_ref_001",
        output_ref="output_ref_001",
        text="The protagonist has a clear motivation.",
        structured_payload={
            "answer": "The protagonist wants to recover the lost map.",
            "confidence": "fixture",
        },
        raw_output='{"answer": "The protagonist wants to recover the lost map."}',
        elapsed_ms=12,
        validation_passed=True,
        trusted_state_update_allowed=True,
        provider_was_called=False,
        warning_flags=["fixture_warning"],
        metadata={
            "source": "v5_29_1_test",
        },
    )

    validation = validate_provider_result(result)

    assert validation.is_valid is True
    assert validation.blocking_flags == []
    assert "fixture_warning" in validation.warning_flags

    assert result.version == OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION
    assert result.result_id == "v5_29_1_success_result"
    assert result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert result.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert result.provider_name == "deterministic_fixture"
    assert result.model_name == "fixture_model"
    assert result.prompt_ref == "prompt_ref_001"
    assert result.output_ref == "output_ref_001"
    assert result.text == "The protagonist has a clear motivation."
    assert result.structured_payload["answer"] == (
        "The protagonist wants to recover the lost map."
    )
    assert result.raw_output.startswith("{")
    assert result.elapsed_ms == 12

    assert result.validation_passed is True
    assert result.trusted_state_update_allowed is True
    assert result.succeeded is True
    assert result.failed is False
    assert result.retryable is False
    assert result.provider_was_called is False

    assert provider_result_is_success(result) is True
    assert provider_result_blocks_trusted_state(result) is False

    assert result.mutates_trusted_state is False
    assert result.creates_runtime_tasks is False
    assert result.mutates_runtime_topology is False
    assert result.mutates_objective_tree_structure is False
    assert result.recursive_execution_started is False
    assert result.routes_or_controls_judgment is False
    assert result.organic_growth_enabled is False

    print("PASS: provider_success_result_carries_text_payload_and_metadata")
    print(format_provider_result(result))
    print()


def test_provider_result_status_helpers_cover_failure_shapes() -> None:
    results = [
        make_provider_disabled_result(
            result_id="v5_29_1_disabled_result",
            prompt_ref="prompt_disabled",
            output_ref="output_disabled",
        ),
        make_provider_unavailable_result(
            result_id="v5_29_1_unavailable_result",
            provider_name="ollama",
            model_name="llama_fixture",
            prompt_ref="prompt_unavailable",
            output_ref="output_unavailable",
            elapsed_ms=5,
        ),
        make_provider_timeout_result(
            result_id="v5_29_1_timeout_result",
            provider_name="ollama",
            model_name="llama_fixture",
            prompt_ref="prompt_timeout",
            output_ref="output_timeout",
            elapsed_ms=1000,
        ),
        make_provider_empty_result(
            result_id="v5_29_1_empty_result",
            provider_name="ollama",
            model_name="llama_fixture",
            prompt_ref="prompt_empty",
            output_ref="output_empty",
            elapsed_ms=15,
        ),
        make_provider_malformed_result(
            result_id="v5_29_1_malformed_result",
            raw_output="not-json:::",
            provider_name="ollama",
            model_name="llama_fixture",
            prompt_ref="prompt_malformed",
            output_ref="output_malformed",
            elapsed_ms=16,
        ),
        make_provider_validation_failed_result(
            result_id="v5_29_1_validation_failed_result",
            raw_output='{"wrong": true}',
            provider_name="ollama",
            model_name="llama_fixture",
            prompt_ref="prompt_validation_failed",
            output_ref="output_validation_failed",
            error_message="Missing required answer field.",
            elapsed_ms=17,
        ),
        make_provider_blocked_result(
            result_id="v5_29_1_blocked_result",
            provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
            prompt_ref="prompt_blocked",
            output_ref="output_blocked",
            error_message="Provider blocked by deterministic test mode.",
            blocking_flags=["provider_budget_guard_blocked"],
        ),
    ]

    statuses = [
        result.status
        for result in results
    ]

    assert statuses == [
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
    ]

    for result in results:
        validation = validate_provider_result(result)

        assert validation.is_valid is False
        assert result.succeeded is False
        assert result.failed is True
        assert result.trusted_state_update_allowed is False
        assert provider_result_is_success(result) is False
        assert provider_result_blocks_trusted_state(result) is True
        assert result.error_message

        assert result.mutates_trusted_state is False
        assert result.creates_runtime_tasks is False
        assert result.mutates_runtime_topology is False
        assert result.mutates_objective_tree_structure is False
        assert result.recursive_execution_started is False
        assert result.routes_or_controls_judgment is False
        assert result.organic_growth_enabled is False

    assert results[0].provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert results[0].provider_was_called is False

    assert results[1].provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert results[1].provider_was_called is True
    assert results[1].retryable is True

    assert results[2].provider_was_called is True
    assert results[2].retryable is True

    assert results[3].provider_was_called is True
    assert results[3].retryable is False

    assert results[4].raw_output == "not-json:::"
    assert results[4].provider_was_called is True

    assert results[5].error_message == "Missing required answer field."
    assert results[5].provider_was_called is True

    assert "provider_budget_guard_blocked" in results[6].blocking_flags

    print("PASS: provider_result_status_helpers_cover_failure_shapes")
    print()


def test_provider_result_validation_blocks_bad_shapes() -> None:
    missing_id = make_objective_agent_provider_result(
        result_id="",
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        text="Some output.",
        validation_passed=True,
    )

    unknown_status = make_objective_agent_provider_result(
        result_id="v5_29_1_unknown_status",
        status="not_a_real_status",
        error_message="Unknown status.",
    )

    success_missing_output = make_objective_agent_provider_result(
        result_id="v5_29_1_success_missing_output",
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        validation_passed=True,
    )

    disabled_called_provider = make_objective_agent_provider_result(
        result_id="v5_29_1_disabled_called_provider",
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
        provider_was_called=True,
        error_message="Disabled should not call provider.",
    )

    bad_results = [
        missing_id,
        unknown_status,
        success_missing_output,
        disabled_called_provider,
    ]

    observed_blockers = []

    for result in bad_results:
        validation = validate_provider_result(result)

        assert validation.is_valid is False
        observed_blockers.extend(validation.blocking_flags)

    assert "missing_provider_result_id" in observed_blockers
    assert "unknown_provider_result_status:not_a_real_status" in observed_blockers
    assert "provider_success_missing_output" in observed_blockers
    assert "provider_disabled_result_may_not_call_provider" in observed_blockers

    print("PASS: provider_result_validation_blocks_bad_shapes")
    print()


def test_provider_result_never_mutates_protected_runtime_boundaries() -> None:
    result = make_provider_success_result(
        result_id="v5_29_1_boundary_success",
        text="Provider-shaped result remains an envelope only.",
        validation_passed=True,
        trusted_state_update_allowed=True,
    )

    payload = result.to_dict()

    assert payload["mutates_trusted_state"] is False
    assert payload["creates_runtime_tasks"] is False
    assert payload["mutates_runtime_topology"] is False
    assert payload["mutates_objective_tree_structure"] is False
    assert payload["recursive_execution_started"] is False
    assert payload["routes_or_controls_judgment"] is False
    assert payload["organic_growth_enabled"] is False

    validation = validate_provider_result(result)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    print("PASS: provider_result_never_mutates_protected_runtime_boundaries")
    print()


def test_provider_result_serializes_to_plain_dict() -> None:
    result = make_provider_success_result(
        result_id="v5_29_1_serialization_result",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        prompt_ref="prompt_serialization",
        output_ref="output_serialization",
        text="Serializable provider result.",
        structured_payload={"field": "value"},
        elapsed_ms=3,
        validation_passed=True,
        trusted_state_update_allowed=False,
        metadata={"node_label": "Character System"},
    )

    payload = result.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION
    assert payload["result_id"] == "v5_29_1_serialization_result"
    assert payload["status"] == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert payload["provider_name"] == "deterministic_fixture"
    assert payload["model_name"] == "fixture_model"
    assert payload["prompt_ref"] == "prompt_serialization"
    assert payload["output_ref"] == "output_serialization"
    assert payload["text"] == "Serializable provider result."
    assert payload["structured_payload"]["field"] == "value"
    assert payload["metadata"]["node_label"] == "Character System"
    assert payload["trusted_state_update_allowed"] is False

    print("PASS: provider_result_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_result_envelope_contract_exists()
    test_provider_result_boundary_summary_states_contract_only_rules()
    test_provider_success_result_carries_text_payload_and_metadata()
    test_provider_result_status_helpers_cover_failure_shapes()
    test_provider_result_validation_blocks_bad_shapes()
    test_provider_result_never_mutates_protected_runtime_boundaries()
    test_provider_result_serializes_to_plain_dict()