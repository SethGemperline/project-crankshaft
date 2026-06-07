from __future__ import annotations

import inspect

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
)
from objective_agent_provider_modes import (
    OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
    format_provider_mode_config,
    make_deterministic_provider_mode_config,
    make_external_provider_mode_config,
    make_live_ollama_provider_mode_config,
    make_provider_disabled_mode_config,
    make_provider_mode_config,
    objective_agent_provider_modes_boundary_summary,
    provider_mode_allows_live_provider_call,
    provider_mode_is_provider_disabled,
    validate_provider_mode_config,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.2
# PROVIDER MODE / DISABLED DEFAULT TESTS
# ============================================================
#
# What this test proves:
# - V5.29.2 defines provider mode configuration.
# - provider_disabled is the safe default.
# - deterministic fixture mode does not allow live provider calls.
# - live_ollama/external provider modes require explicit live opt-in.
# - normal smoke remains provider-disabled/deterministic.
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


def test_provider_mode_disabled_default_contract_exists() -> None:
    import objective_agent_provider_modes

    source = inspect.getsource(objective_agent_provider_modes)

    assert (
        OBJECTIVE_AGENT_PROVIDER_MODES_VERSION
        == "v5_29_2_provider_mode_disabled_default"
    )

    assert "class ObjectiveAgentProviderModeConfig" in source
    assert "class ObjectiveAgentProviderModeValidation" in source
    assert "def make_provider_mode_config" in source
    assert "def make_provider_disabled_mode_config" in source
    assert "def make_deterministic_provider_mode_config" in source
    assert "def make_live_ollama_provider_mode_config" in source
    assert "def make_external_provider_mode_config" in source
    assert "def validate_provider_mode_config" in source
    assert "def provider_mode_allows_live_provider_call" in source
    assert "def objective_agent_provider_modes_boundary_summary" in source

    print("PASS: provider_mode_disabled_default_contract_exists")
    print()


def test_provider_modes_boundary_summary_states_disabled_default_rules() -> None:
    summary = objective_agent_provider_modes_boundary_summary()
    text = "\n".join(summary)

    assert "provider mode configuration" in text
    assert "provider_disabled as the safe default" in text
    assert "deterministic fixture mode" in text
    assert "without live provider calls" in text
    assert "live_ollama and external_provider modes" in text
    assert "explicit live opt-in" in text
    assert "ProviderResult envelopes" in text
    assert "validation before provider output can become trusted state" in text
    assert "normal smoke tests provider-disabled and deterministic" in text
    assert "provider-neutral" in text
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

    print("PASS: provider_modes_boundary_summary_states_disabled_default_rules")
    print()


def test_provider_disabled_mode_is_safe_default() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_29_2_disabled_default",
    )

    validation = validate_provider_mode_config(config)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert config.version == OBJECTIVE_AGENT_PROVIDER_MODES_VERSION
    assert config.config_id == "v5_29_2_disabled_default"
    assert config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert config.provider_calls_allowed is False
    assert config.live_provider_allowed is False
    assert config.deterministic_fixture_allowed is False
    assert config.require_explicit_live_opt_in is True
    assert config.require_provider_result_envelope is True
    assert config.require_output_validation_before_trust is True

    assert config.max_provider_calls_per_step == 0
    assert config.max_provider_calls_per_loop == 0
    assert config.timeout_ms == 0
    assert config.max_output_chars == 0

    assert config.provider_disabled_by_default is True
    assert config.normal_smoke_requires_provider is False
    assert config.provider_neutral_runtime is True

    assert provider_mode_is_provider_disabled(config) is True
    assert provider_mode_allows_live_provider_call(config) is False

    assert config.calls_live_provider is False
    assert config.mutates_trusted_state is False
    assert config.creates_runtime_tasks is False
    assert config.mutates_runtime_topology is False
    assert config.mutates_objective_tree_structure is False
    assert config.recursive_execution_started is False
    assert config.routes_or_controls_judgment is False
    assert config.organic_growth_enabled is False

    print("PASS: provider_disabled_mode_is_safe_default")
    print(format_provider_mode_config(config))
    print()


def test_deterministic_provider_mode_allows_fixtures_but_not_live_calls() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_29_2_deterministic_fixture",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    validation = validate_provider_mode_config(config)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert config.provider_name == "deterministic_fixture"
    assert config.model_name == "fixture_model"
    assert config.provider_calls_allowed is False
    assert config.live_provider_allowed is False
    assert config.deterministic_fixture_allowed is True
    assert config.max_provider_calls_per_step == 0
    assert config.max_provider_calls_per_loop == 0
    assert config.max_output_chars == 2500

    assert provider_mode_is_provider_disabled(config) is True
    assert provider_mode_allows_live_provider_call(config) is False

    assert config.normal_smoke_requires_provider is False
    assert config.calls_live_provider is False

    print("PASS: deterministic_provider_mode_allows_fixtures_but_not_live_calls")
    print()


def test_live_ollama_mode_requires_explicit_opt_in_before_calls_allowed() -> None:
    blocked_config = make_live_ollama_provider_mode_config(
        config_id="v5_29_2_live_ollama_without_opt_in",
        model_name="llama_fixture",
        explicit_live_opt_in=False,
    )

    blocked_validation = validate_provider_mode_config(blocked_config)

    assert blocked_validation.is_valid is False
    assert "live_provider_requires_explicit_opt_in" in blocked_validation.blocking_flags
    assert "live_provider_mode_requires_explicit_live_opt_in" in blocked_validation.blocking_flags
    assert blocked_config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert blocked_config.provider_calls_allowed is False
    assert blocked_config.live_provider_allowed is False
    assert provider_mode_allows_live_provider_call(blocked_config) is False

    allowed_config = make_live_ollama_provider_mode_config(
        config_id="v5_29_2_live_ollama_with_opt_in",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=2,
        timeout_ms=12000,
        max_output_chars=1500,
        explicit_live_opt_in=True,
    )

    allowed_validation = validate_provider_mode_config(allowed_config)

    assert allowed_validation.is_valid is True
    assert allowed_validation.blocking_flags == []
    assert allowed_config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert allowed_config.provider_name == "ollama"
    assert allowed_config.model_name == "llama_fixture"
    assert allowed_config.provider_calls_allowed is True
    assert allowed_config.live_provider_allowed is True
    assert allowed_config.max_provider_calls_per_step == 1
    assert allowed_config.max_provider_calls_per_loop == 2
    assert allowed_config.timeout_ms == 12000
    assert allowed_config.max_output_chars == 1500
    assert provider_mode_allows_live_provider_call(allowed_config) is True

    assert allowed_config.calls_live_provider is False
    assert allowed_config.mutates_trusted_state is False

    print("PASS: live_ollama_mode_requires_explicit_opt_in_before_calls_allowed")
    print()


def test_external_provider_mode_is_provider_neutral_and_opt_in() -> None:
    config = make_external_provider_mode_config(
        config_id="v5_29_2_external_provider",
        provider_name="future_provider",
        model_name="future_model",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=10000,
        max_output_chars=1000,
        explicit_live_opt_in=True,
    )

    validation = validate_provider_mode_config(config)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL
    assert config.provider_name == "future_provider"
    assert config.model_name == "future_model"
    assert config.provider_calls_allowed is True
    assert config.live_provider_allowed is True
    assert config.provider_neutral_runtime is True
    assert config.normal_smoke_requires_provider is False
    assert provider_mode_allows_live_provider_call(config) is True

    assert config.calls_live_provider is False
    assert config.creates_runtime_tasks is False
    assert config.mutates_runtime_topology is False
    assert config.mutates_objective_tree_structure is False
    assert config.routes_or_controls_judgment is False
    assert config.organic_growth_enabled is False

    print("PASS: external_provider_mode_is_provider_neutral_and_opt_in")
    print()


def test_provider_mode_validation_blocks_bad_configs() -> None:
    unknown_mode = make_provider_mode_config(
        config_id="v5_29_2_unknown_mode",
        provider_mode="not_a_real_provider_mode",
    )

    disabled_with_calls = make_provider_mode_config(
        config_id="v5_29_2_disabled_with_calls",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
        provider_calls_allowed=True,
        live_provider_allowed=True,
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
    )

    deterministic_with_live = make_provider_mode_config(
        config_id="v5_29_2_deterministic_with_live",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_calls_allowed=True,
        live_provider_allowed=True,
        deterministic_fixture_allowed=True,
    )

    live_without_budget = make_provider_mode_config(
        config_id="v5_29_2_live_without_budget",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        provider_calls_allowed=True,
        live_provider_allowed=True,
        max_provider_calls_per_step=0,
        max_provider_calls_per_loop=0,
        timeout_ms=0,
        max_output_chars=0,
    )

    observed_blockers = []

    for config in [
        unknown_mode,
        disabled_with_calls,
        deterministic_with_live,
        live_without_budget,
    ]:
        validation = validate_provider_mode_config(config)

        assert validation.is_valid is False
        observed_blockers.extend(validation.blocking_flags)

    assert "unknown_provider_mode:not_a_real_provider_mode" in observed_blockers
    assert "provider_disabled_mode_may_not_allow_provider_calls" in observed_blockers
    assert "provider_disabled_mode_may_not_allow_live_provider" in observed_blockers
    assert "deterministic_provider_mode_may_not_allow_live_provider_calls" in observed_blockers
    assert "deterministic_provider_mode_may_not_allow_live_provider" in observed_blockers
    assert "provider_call_step_budget_required_when_calls_allowed" in observed_blockers
    assert "provider_call_loop_budget_required_when_calls_allowed" in observed_blockers
    assert "provider_timeout_required_when_calls_allowed" in observed_blockers
    assert "provider_output_limit_required_when_calls_allowed" in observed_blockers

    print("PASS: provider_mode_validation_blocks_bad_configs")
    print()


def test_provider_mode_serializes_to_plain_dict() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_29_2_serialization_config",
    )

    payload = config.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_MODES_VERSION
    assert payload["config_id"] == "v5_29_2_serialization_config"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert payload["provider_calls_allowed"] is False
    assert payload["live_provider_allowed"] is False
    assert payload["provider_disabled_by_default"] is True
    assert payload["normal_smoke_requires_provider"] is False
    assert payload["provider_neutral_runtime"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_mode_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_mode_disabled_default_contract_exists()
    test_provider_modes_boundary_summary_states_disabled_default_rules()
    test_provider_disabled_mode_is_safe_default()
    test_deterministic_provider_mode_allows_fixtures_but_not_live_calls()
    test_live_ollama_mode_requires_explicit_opt_in_before_calls_allowed()
    test_external_provider_mode_is_provider_neutral_and_opt_in()
    test_provider_mode_validation_blocks_bad_configs()
    test_provider_mode_serializes_to_plain_dict()