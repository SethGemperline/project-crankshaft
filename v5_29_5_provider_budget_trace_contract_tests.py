from __future__ import annotations

import inspect

from objective_agent_provider_budget_trace import (
    OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
    build_provider_budget_trace,
    format_provider_budget_trace,
    objective_agent_provider_budget_trace_boundary_summary,
    provider_call_budget_available,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
    make_provider_disabled_mode_config,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    make_provider_success_result,
    make_provider_timeout_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
    map_provider_result_to_safety,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.5
# PROVIDER BUDGET TRACE CONTRACT TESTS
# ============================================================
#
# What this test proves:
# - V5.29.5 defines inspectable provider budget traces.
# - Budget traces include prompt chars, context chars, rough token estimate,
#   output limits, timeout, and call budget.
# - Budget traces can attach provider result and provider safety metadata.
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


def test_provider_budget_trace_contract_exists() -> None:
    import objective_agent_provider_budget_trace

    source = inspect.getsource(objective_agent_provider_budget_trace)

    assert (
        OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION
        == "v5_29_5_provider_budget_trace"
    )

    assert "class ObjectiveAgentProviderBudgetTrace" in source
    assert "class ObjectiveAgentProviderBudgetTraceValidation" in source
    assert "def provider_call_budget_available" in source
    assert "def build_provider_budget_trace" in source
    assert "def validate_provider_budget_trace" in source
    assert "def objective_agent_provider_budget_trace_boundary_summary" in source

    print("PASS: provider_budget_trace_contract_exists")
    print()


def test_provider_budget_trace_boundary_summary_states_trace_only_rules() -> None:
    summary = objective_agent_provider_budget_trace_boundary_summary()
    text = "\n".join(summary)

    assert "inspectable provider budget trace contract" in text
    assert "provider mode configuration" in text
    assert "call permissions" in text
    assert "prompt character count" in text
    assert "context character count" in text
    assert "rough token estimate" in text
    assert "timeout" in text
    assert "max output chars" in text
    assert "provider-call budgets" in text
    assert "ObjectiveTree node id, label, depth, and path labels" in text
    assert "provider result status" in text
    assert "elapsed time" in text
    assert "provider safety reason" in text
    assert "runtime stop reason" in text
    assert "retryability" in text
    assert "trusted-state blocking" in text
    assert "without requiring a provider call" in text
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

    print("PASS: provider_budget_trace_boundary_summary_states_trace_only_rules")
    print()


def test_provider_budget_trace_records_disabled_default_budget() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_29_5_disabled_budget_config",
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_5_disabled_prompt_snapshot",
        prompt_text="Provider-disabled prompt is inspectable only.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=0,
        node_path=["node"],
        node_path_labels=["Node"],
        context_summary="Disabled context.",
        runtime_step_id="disabled_runtime_step",
        loop_id="disabled_loop",
    )

    trace = build_provider_budget_trace(
        trace_id="v5_29_5_disabled_budget_trace",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    validation = validate_provider_budget_trace(trace)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert trace.version == OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION
    assert trace.built is True
    assert trace.status == OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BUILT

    assert trace.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    assert trace.provider_mode_config_id == "v5_29_5_disabled_budget_config"
    assert trace.provider_calls_allowed is False
    assert trace.live_provider_allowed is False
    assert trace.provider_call_budget_available is False

    assert trace.snapshot_id == "v5_29_5_disabled_prompt_snapshot"
    assert trace.prompt_char_count == len("Provider-disabled prompt is inspectable only.")
    assert trace.context_char_count == len("Disabled context.")
    assert trace.prompt_token_estimate > 0
    assert trace.max_output_chars == 0
    assert trace.timeout_ms == 0
    assert trace.max_provider_calls_per_step == 0
    assert trace.max_provider_calls_per_loop == 0

    assert trace.node_id == "node"
    assert trace.node_label == "Node"
    assert trace.node_depth == 0
    assert trace.node_path_labels == ["Node"]

    assert trace.runtime_step_id == "disabled_runtime_step"
    assert trace.loop_id == "disabled_loop"

    assert trace.records_provider_budget is True
    assert trace.records_prompt_size is True
    assert trace.records_token_estimate is True
    assert trace.records_timeout_and_output_limits is True
    assert trace.inspectable_without_provider_call is True

    assert trace.calls_live_provider is False
    assert trace.executes_runtime_step is False
    assert trace.scans_runtime_state is False
    assert trace.plans_runtime_step is False
    assert trace.runs_runtime_loop is False
    assert trace.mutates_trusted_state is False
    assert trace.creates_runtime_tasks is False
    assert trace.mutates_runtime_topology is False
    assert trace.mutates_objective_tree_structure is False
    assert trace.recursive_execution_started is False
    assert trace.routes_or_controls_judgment is False
    assert trace.organic_growth_enabled is False

    print("PASS: provider_budget_trace_records_disabled_default_budget")
    print(format_provider_budget_trace(trace))
    print()


def test_provider_budget_trace_records_live_opt_in_budget_without_calling_provider() -> None:
    config = make_live_ollama_provider_mode_config(
        config_id="v5_29_5_live_budget_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=2,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_5_live_prompt_snapshot",
        prompt_text="This prompt has a live-compatible budget, but no call is made.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="character_system",
        node_label="Character System",
        node_depth=2,
        node_path=["root", "story_outline", "character_system"],
        node_path_labels=["Root", "Story Outline", "Character System"],
        context_summary="Live budget trace context.",
        runtime_step_id="answer_uphill_step",
        loop_id="provider_budget_loop",
    )

    trace = build_provider_budget_trace(
        trace_id="v5_29_5_live_budget_trace",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    validation = validate_provider_budget_trace(trace)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert trace.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA
    assert trace.provider_name == "ollama"
    assert trace.model_name == "llama_fixture"
    assert trace.provider_calls_allowed is True
    assert trace.live_provider_allowed is True
    assert trace.provider_call_budget_available is True
    assert trace.max_provider_calls_per_step == 1
    assert trace.max_provider_calls_per_loop == 2
    assert trace.timeout_ms == 15000
    assert trace.max_output_chars == 1200

    assert trace.prompt_token_estimate > 0
    assert trace.provider_was_called is False
    assert trace.calls_live_provider is False

    print("PASS: provider_budget_trace_records_live_opt_in_budget_without_calling_provider")
    print()


def test_provider_budget_trace_attaches_success_result_and_safety_metadata() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_29_5_success_budget_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_5_success_prompt_snapshot",
        prompt_text="Build a deterministic answer for Character System.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="character_system",
        node_label="Character System",
        node_depth=2,
        node_path=["root", "story_outline", "character_system"],
        node_path_labels=["Root", "Story Outline", "Character System"],
        runtime_step_id="answer_uphill_step",
        loop_id="budget_success_loop",
    )

    provider_result = make_provider_success_result(
        result_id="v5_29_5_success_provider_result",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        prompt_ref=snapshot.snapshot_id,
        output_ref="provider_output_ref",
        text="Deterministic answer.",
        validation_passed=True,
        trusted_state_update_allowed=True,
        elapsed_ms=7,
    )

    safety = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id="v5_29_5_success_safety_mapping",
    )

    trace = build_provider_budget_trace(
        trace_id="v5_29_5_success_budget_trace",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        provider_result=provider_result,
        provider_safety_mapping=safety,
    )

    validation = validate_provider_budget_trace(trace)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert trace.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert trace.deterministic_fixture_allowed is True
    assert trace.provider_result_id == "v5_29_5_success_provider_result"
    assert trace.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert trace.provider_was_called is False
    assert trace.provider_elapsed_ms == 7

    assert trace.provider_safety_mapping_id == "v5_29_5_success_safety_mapping"
    assert trace.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert trace.runtime_stop_reason == ""
    assert trace.safe_to_continue is True
    assert trace.should_stop_runtime is False
    assert trace.should_block_trusted_state is False
    assert trace.retryable is False

    assert trace.records_provider_result_metadata is True
    assert trace.records_provider_safety_metadata is True

    print("PASS: provider_budget_trace_attaches_success_result_and_safety_metadata")
    print()


def test_provider_budget_trace_attaches_timeout_result_and_safety_metadata() -> None:
    config = make_live_ollama_provider_mode_config(
        config_id="v5_29_5_timeout_budget_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=10000,
        max_output_chars=1000,
        explicit_live_opt_in=True,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_5_timeout_prompt_snapshot",
        prompt_text="Prompt that later timed out.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=1,
        node_path=["root", "node"],
        node_path_labels=["Root", "Node"],
    )

    provider_result = make_provider_timeout_result(
        result_id="v5_29_5_timeout_provider_result",
        model_name="llama_fixture",
        prompt_ref=snapshot.snapshot_id,
        output_ref="timeout_output_ref",
        elapsed_ms=10000,
    )

    safety = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id="v5_29_5_timeout_safety_mapping",
    )

    trace = build_provider_budget_trace(
        trace_id="v5_29_5_timeout_budget_trace",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        provider_result=provider_result,
        provider_safety_mapping=safety,
    )

    validation = validate_provider_budget_trace(trace)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert trace.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
    assert trace.provider_was_called is True
    assert trace.provider_elapsed_ms == 10000
    assert trace.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    assert trace.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    assert trace.safe_to_continue is False
    assert trace.should_stop_runtime is True
    assert trace.should_block_trusted_state is True
    assert trace.retryable is True

    assert trace.calls_live_provider is False
    assert trace.mutates_trusted_state is False

    print("PASS: provider_budget_trace_attaches_timeout_result_and_safety_metadata")
    print()


def test_provider_call_budget_available_helper() -> None:
    assert provider_call_budget_available(
        provider_calls_allowed=False,
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
    ) is False

    assert provider_call_budget_available(
        provider_calls_allowed=True,
        max_provider_calls_per_step=0,
        max_provider_calls_per_loop=1,
    ) is False

    assert provider_call_budget_available(
        provider_calls_allowed=True,
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=0,
    ) is False

    assert provider_call_budget_available(
        provider_calls_allowed=True,
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
    ) is True

    print("PASS: provider_call_budget_available_helper")
    print()


def test_provider_budget_trace_blocks_missing_snapshot() -> None:
    trace = build_provider_budget_trace(
        trace_id="v5_29_5_missing_snapshot_trace",
        provider_mode_config=make_provider_disabled_mode_config(),
        prompt_snapshot=None,
    )

    validation = validate_provider_budget_trace(trace)

    assert trace.built is False
    assert trace.status == OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BLOCKED
    assert validation.is_valid is False
    assert "missing_provider_prompt_snapshot" in validation.blocking_flags

    print("PASS: provider_budget_trace_blocks_missing_snapshot")
    print()


def test_provider_budget_trace_serializes_to_plain_dict() -> None:
    config = make_deterministic_provider_mode_config(
        config_id="v5_29_5_serialization_config",
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_5_serialization_prompt_snapshot",
        prompt_text="Serializable provider budget trace prompt.",
        provider_mode_config=config,
        objective_tree_id="tree",
        node_id="node",
        node_label="Node",
        node_depth=1,
        node_path=["root", "node"],
        node_path_labels=["Root", "Node"],
    )

    trace = build_provider_budget_trace(
        trace_id="v5_29_5_serialization_trace",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        metadata={"serializable": True},
    )

    payload = trace.to_dict()

    assert payload["version"] == OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION
    assert payload["trace_id"] == "v5_29_5_serialization_trace"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert payload["snapshot_id"] == "v5_29_5_serialization_prompt_snapshot"
    assert payload["prompt_token_estimate"] > 0
    assert payload["records_token_estimate"] is True
    assert payload["metadata"]["serializable"] is True
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: provider_budget_trace_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_provider_budget_trace_contract_exists()
    test_provider_budget_trace_boundary_summary_states_trace_only_rules()
    test_provider_budget_trace_records_disabled_default_budget()
    test_provider_budget_trace_records_live_opt_in_budget_without_calling_provider()
    test_provider_budget_trace_attaches_success_result_and_safety_metadata()
    test_provider_budget_trace_attaches_timeout_result_and_safety_metadata()
    test_provider_call_budget_available_helper()
    test_provider_budget_trace_blocks_missing_snapshot()
    test_provider_budget_trace_serializes_to_plain_dict()