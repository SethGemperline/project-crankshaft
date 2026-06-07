from __future__ import annotations

import inspect

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
    make_objective_agent_provider_result,
    make_provider_blocked_result,
    make_provider_disabled_result,
    make_provider_empty_result,
    make_provider_malformed_result,
    make_provider_success_result,
    make_provider_timeout_result,
    make_provider_unavailable_result,
    make_provider_validation_failed_result,
    OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_OK,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_STOP,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
    format_provider_safety_mapping,
    map_provider_result_to_safety,
    objective_agent_provider_safety_boundary_summary,
    provider_safety_blocks_trusted_state,
    provider_safety_reason_is_retryable,
    provider_safety_reason_to_runtime_stop_reason,
    provider_status_to_safety_reason,
    validate_provider_safety_mapping,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.3
# PROVIDER ERROR AND TIMEOUT MAPPING TESTS
# ============================================================
#
# What this test proves:
# - Provider-shaped failures map into deterministic safety reasons.
# - Provider safety reasons map into runtime stop/block reasons.
# - Disabled, unavailable, timeout, empty, malformed, validation_failed,
#   and blocked provider outputs stop safely.
# - Timeout and unavailable are retryable, but still blocked from trusted state.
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


def test_provider_error_timeout_mapping_contract_exists() -> None:
    import objective_agent_provider_safety

    source = inspect.getsource(objective_agent_provider_safety)

    assert (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION
        == "v5_29_3_provider_error_timeout_mapping"
    )

    assert "class ObjectiveAgentProviderSafetyMapping" in source
    assert "class ObjectiveAgentProviderSafetyValidation" in source
    assert "def provider_status_to_safety_reason" in source
    assert "def provider_safety_reason_to_runtime_stop_reason" in source
    assert "def provider_safety_reason_is_retryable" in source
    assert "def map_provider_result_to_safety" in source
    assert "def validate_provider_safety_mapping" in source
    assert "def objective_agent_provider_safety_boundary_summary" in source

    print("PASS: provider_error_timeout_mapping_contract_exists")
    print()


def test_provider_safety_boundary_summary_states_mapping_only_rules() -> None:
    summary = objective_agent_provider_safety_boundary_summary()
    text = "\n".join(summary)

    assert "provider-shaped errors and timeout outcomes" in text
    assert "provider result statuses" in text
    assert "provider safety reasons" in text
    assert "runtime stop reasons" in text
    assert "disabled, unavailable, timeout, empty, malformed, validation_failed, and blocked" in text
    assert "unavailable and timeout as retryable" in text
    assert "blocks trusted state" in text
    assert "provider metadata" in text
    assert "prompt ref" in text
    assert "output ref" in text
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

    print("PASS: provider_safety_boundary_summary_states_mapping_only_rules")
    print()


def test_provider_status_to_safety_reason_mapping_table() -> None:
    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED

    assert provider_status_to_safety_reason(
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED

    assert provider_status_to_safety_reason(
        "not_real"
    ) == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID

    print("PASS: provider_status_to_safety_reason_mapping_table")
    print()


def test_provider_safety_reason_to_runtime_stop_reason_mapping_table() -> None:
    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    ) == ""

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED

    assert provider_safety_reason_to_runtime_stop_reason(
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID
    ) == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR

    print("PASS: provider_safety_reason_to_runtime_stop_reason_mapping_table")
    print()


def test_provider_safety_maps_success_to_continue_without_stop() -> None:
    result = make_provider_success_result(
        result_id="v5_29_3_success",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        prompt_ref="prompt_success",
        output_ref="output_success",
        text="A deterministic provider-shaped success.",
        structured_payload={"answer": "safe fixture output"},
        validation_passed=True,
        trusted_state_update_allowed=True,
    )

    mapping = map_provider_result_to_safety(
        provider_result=result,
        mapping_id="v5_29_3_success_mapping",
    )

    validation = validate_provider_safety_mapping(mapping)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert mapping.status == OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_OK
    assert mapping.provider_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert mapping.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert mapping.runtime_stop_reason == ""
    assert mapping.safe_to_continue is True
    assert mapping.should_stop_runtime is False
    assert mapping.should_block_trusted_state is False
    assert mapping.retryable is False

    assert provider_safety_blocks_trusted_state(mapping) is False

    print("PASS: provider_safety_maps_success_to_continue_without_stop")
    print(format_provider_safety_mapping(mapping))
    print()


def test_provider_safety_maps_failure_shapes_to_safe_stop() -> None:
    results_and_expected = [
        (
            make_provider_disabled_result(result_id="v5_29_3_disabled"),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
            False,
        ),
        (
            make_provider_unavailable_result(result_id="v5_29_3_unavailable"),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            True,
        ),
        (
            make_provider_timeout_result(result_id="v5_29_3_timeout", elapsed_ms=30000),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            True,
        ),
        (
            make_provider_empty_result(result_id="v5_29_3_empty"),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
            False,
        ),
        (
            make_provider_malformed_result(
                result_id="v5_29_3_malformed",
                raw_output="not-json:::",
            ),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
            False,
        ),
        (
            make_provider_validation_failed_result(
                result_id="v5_29_3_validation_failed",
                raw_output='{"wrong": true}',
                error_message="Missing required packet field.",
            ),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
            False,
        ),
        (
            make_provider_blocked_result(
                result_id="v5_29_3_blocked",
                error_message="Provider blocked by guard.",
            ),
            OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED,
            OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
            False,
        ),
    ]

    for provider_result, expected_reason, expected_stop, expected_retryable in (
        results_and_expected
    ):
        mapping = map_provider_result_to_safety(
            provider_result=provider_result,
            mapping_id=f"mapping_{provider_result.result_id}",
        )

        assert mapping.status == OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_STOP
        assert mapping.safety_reason == expected_reason
        assert mapping.runtime_stop_reason == expected_stop
        assert mapping.safe_to_continue is False
        assert mapping.should_stop_runtime is True
        assert mapping.should_block_trusted_state is True
        assert mapping.retryable is expected_retryable
        assert provider_safety_reason_is_retryable(expected_reason) is expected_retryable
        assert provider_safety_blocks_trusted_state(mapping) is True

        assert mapping.calls_live_provider is False
        assert mapping.executes_runtime_step is False
        assert mapping.scans_runtime_state is False
        assert mapping.plans_runtime_step is False
        assert mapping.runs_runtime_loop is False
        assert mapping.mutates_trusted_state is False
        assert mapping.creates_runtime_tasks is False
        assert mapping.mutates_runtime_topology is False
        assert mapping.mutates_objective_tree_structure is False
        assert mapping.recursive_execution_started is False
        assert mapping.routes_or_controls_judgment is False
        assert mapping.organic_growth_enabled is False

    print("PASS: provider_safety_maps_failure_shapes_to_safe_stop")
    print()


def test_provider_safety_preserves_provider_metadata() -> None:
    result = make_provider_timeout_result(
        result_id="v5_29_3_timeout_metadata",
        provider_name="ollama",
        model_name="llama_fixture",
        prompt_ref="prompt_timeout_metadata",
        output_ref="output_timeout_metadata",
        elapsed_ms=12345,
    )

    mapping = map_provider_result_to_safety(
        provider_result=result,
        mapping_id="v5_29_3_timeout_metadata_mapping",
        metadata={"runtime_step_id": "provider_backed_child_answer_step"},
    )

    assert mapping.provider_result_id == "v5_29_3_timeout_metadata"
    assert mapping.provider_result_version == OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION
    assert mapping.provider_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert mapping.provider_mode == result.provider_mode
    assert mapping.provider_name == "ollama"
    assert mapping.model_name == "llama_fixture"
    assert mapping.provider_was_called is True
    assert mapping.elapsed_ms == 12345
    assert mapping.prompt_ref == "prompt_timeout_metadata"
    assert mapping.output_ref == "output_timeout_metadata"
    assert mapping.metadata["runtime_step_id"] == "provider_backed_child_answer_step"

    print("PASS: provider_safety_preserves_provider_metadata")
    print()


def test_provider_safety_blocks_invalid_provider_result_shape() -> None:
    invalid_result = make_objective_agent_provider_result(
        result_id="",
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        text="Output with missing id.",
        validation_passed=True,
        trusted_state_update_allowed=True,
    )

    mapping = map_provider_result_to_safety(
        provider_result=invalid_result,
        mapping_id="v5_29_3_invalid_provider_result_mapping",
    )

    validation = validate_provider_safety_mapping(mapping)

    assert mapping.safe_to_continue is False
    assert mapping.should_stop_runtime is True
    assert mapping.should_block_trusted_state is True
    assert mapping.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    assert provider_safety_blocks_trusted_state(mapping) is True

    assert validation.is_valid is False
    assert any(
        flag.startswith("provider_result:missing_provider_result_id")
        for flag in validation.blocking_flags
    )

    print("PASS: provider_safety_blocks_invalid_provider_result_shape")
    print()


def test_provider_safety_blocks_missing_provider_result() -> None:
    mapping = map_provider_result_to_safety(
        provider_result=None,
        mapping_id="v5_29_3_missing_provider_result_mapping",
    )

    validation = validate_provider_safety_mapping(mapping)

    assert mapping.mapped is False
    assert mapping.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID
    assert mapping.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    assert mapping.safe_to_continue is False
    assert mapping.should_stop_runtime is True
    assert mapping.should_block_trusted_state is True
    assert "missing_provider_result" in mapping.blocking_flags

    assert validation.is_valid is False
    assert "missing_provider_result" in validation.blocking_flags

    print("PASS: provider_safety_blocks_missing_provider_result")
    print()


def test_provider_safety_serializes_to_plain_dict() -> None:
    result = make_provider_timeout_result(
        result_id="v5_29_3_serialization_timeout",
        prompt_ref="prompt_serialization",
        output_ref="output_serialization",
        elapsed_ms=50,
    )

    mapping = map_provider_result_to_safety(
        provider_result=result,
        mapping_id="v5_29_3_serialization_mapping",
    )

    payload = mapping.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION
    assert payload["mapping_id"] == "v5_29_3_serialization_mapping"
    assert payload["provider_status"] == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert payload["safety_reason"] == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert payload["runtime_stop_reason"] == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    assert payload["should_stop_runtime"] is True
    assert payload["should_block_trusted_state"] is True
    assert payload["retryable"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_safety_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_error_timeout_mapping_contract_exists()
    test_provider_safety_boundary_summary_states_mapping_only_rules()
    test_provider_status_to_safety_reason_mapping_table()
    test_provider_safety_reason_to_runtime_stop_reason_mapping_table()
    test_provider_safety_maps_success_to_continue_without_stop()
    test_provider_safety_maps_failure_shapes_to_safe_stop()
    test_provider_safety_preserves_provider_metadata()
    test_provider_safety_blocks_invalid_provider_result_shape()
    test_provider_safety_blocks_missing_provider_result()
    test_provider_safety_serializes_to_plain_dict()