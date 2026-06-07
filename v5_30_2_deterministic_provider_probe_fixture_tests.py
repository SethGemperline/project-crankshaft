from __future__ import annotations

import inspect

from objective_agent_deterministic_provider_probe import (
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
    objective_agent_deterministic_provider_probe_boundary_summary,
    validate_deterministic_provider_probe_fixture,
    validate_deterministic_provider_probe_report,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_provider_disabled_mode_config,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
    format_provider_probe_report,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.2
# DETERMINISTIC PROVIDER PROBE FIXTURE TESTS
# ============================================================
#
# What this test proves:
# - Deterministic provider probe fixture can produce a ProviderResult success.
# - The fixture result maps through provider safety.
# - The fixture result builds a provider budget trace.
# - No live provider call occurs.
#
# Boundary:
# - No live Ollama/provider call.
# - No runtime step execution.
# - No loop/scanner/planner integration.
# - No trusted state mutation by default.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree mutation.
# - No recursive execution.
# - No Judgment routing/control.
# - No organic growth.


def make_test_deterministic_config():
    return make_deterministic_provider_mode_config(
        config_id="v5_30_2_deterministic_probe_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )


def make_test_prompt_snapshot(config):
    return build_provider_prompt_snapshot(
        snapshot_id="v5_30_2_character_system_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize how child "
            "character answers support the Story Outline."
        ),
        prompt_purpose="Deterministic provider probe fixture prompt.",
        provider_mode_config=config,
        objective_tree_id="objective_tree_novel_demo",
        node_id="character_system_node",
        node_label="Character System",
        node_depth=2,
        node_path=[
            "root_novel",
            "story_outline_node",
            "character_system_node",
        ],
        node_path_labels=[
            "Novel Project",
            "Story Outline",
            "Character System",
        ],
        context_summary="Consumed child answers are available as deterministic context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text answer packet summary.",
        validation_contract_ref="v5_30_2_probe_validation_ref",
        trace_id="trace_v5_30_2_character_system",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_2_probe_fixture",
    )


def make_test_request(config, snapshot):
    return build_provider_probe_request(
        request_id="v5_30_2_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )


def test_deterministic_provider_probe_fixture_contract_exists() -> None:
    import objective_agent_deterministic_provider_probe

    source = inspect.getsource(objective_agent_deterministic_provider_probe)

    assert (
        OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION
        == "v5_30_2_deterministic_provider_probe_fixture"
    )

    assert "class ObjectiveAgentDeterministicProviderProbeFixture" in source
    assert "def make_deterministic_provider_probe_fixture" in source
    assert "def validate_deterministic_provider_probe_fixture" in source
    assert "def build_deterministic_provider_probe_report" in source
    assert "def validate_deterministic_provider_probe_report" in source
    assert "def objective_agent_deterministic_provider_probe_boundary_summary" in source

    print("PASS: deterministic_provider_probe_fixture_contract_exists")
    print()


def test_deterministic_provider_probe_boundary_summary_states_fixture_rules() -> None:
    summary = objective_agent_deterministic_provider_probe_boundary_summary()
    text = "\n".join(summary)

    assert "deterministic provider probe fixture execution" in text
    assert "provider probe request in deterministic mode" in text
    assert "fixture text and payload into a ProviderResult success envelope" in text
    assert "provider safety mapping" in text
    assert "provider budget trace" in text
    assert "provider_was_called false" in text
    assert "calls_live_provider false" in text
    assert "does not execute runtime steps" in text
    assert "does not scan, plan, or run the runtime loop" in text
    assert "does not mutate ObjectiveAgent state" in text
    assert "does not mutate ObjectiveTree structure" in text
    assert "does not create RuntimeTasks" in text
    assert "does not mutate RuntimeTopology" in text
    assert "does not route or control Artificial Judgment" in text
    assert "does not enable organic growth" in text
    assert "does not make provider output trusted state by default" in text

    print("PASS: deterministic_provider_probe_boundary_summary_states_fixture_rules")
    print()


def test_deterministic_provider_probe_fixture_validation_accepts_text_payload() -> None:
    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_2_fixture",
        fixture_text="Character System answer fixture.",
        structured_payload={
            "answer": "Character System answer fixture.",
            "source": "deterministic",
        },
        raw_output="Character System answer fixture.",
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    validation = validate_deterministic_provider_probe_fixture(fixture)

    assert validation.is_valid is True
    assert validation.blocking_flags == []
    assert fixture.fixture_id == "v5_30_2_fixture"
    assert fixture.fixture_text == "Character System answer fixture."
    assert fixture.structured_payload["source"] == "deterministic"
    assert fixture.elapsed_ms == 2
    assert fixture.validation_passed is True
    assert fixture.trusted_state_update_allowed is False

    print("PASS: deterministic_provider_probe_fixture_validation_accepts_text_payload")
    print()


def test_deterministic_provider_probe_report_completes_without_live_call() -> None:
    config = make_test_deterministic_config()
    snapshot = make_test_prompt_snapshot(config)
    request = make_test_request(config, snapshot)

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_2_character_system_fixture",
        fixture_text=(
            "Character System synthesizes protagonist, antagonist, and supporting "
            "cast signals into one scoped answer."
        ),
        structured_payload={
            "answer": "Character System scoped fixture answer.",
            "scope": "Character System",
        },
        raw_output="Character System scoped fixture answer.",
        elapsed_ms=3,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_30_2_deterministic_probe_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    validation = validate_deterministic_provider_probe_report(report)

    assert validation.is_valid is True
    assert validation.blocking_flags == []

    assert report.version == "v5_30_1_provider_probe_contract"
    assert report.completed is True
    assert report.status == OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED
    assert report.report_id == "v5_30_2_deterministic_probe_report"

    assert report.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert report.provider_name == "deterministic_fixture"
    assert report.model_name == "fixture_model"

    assert report.provider_result is not None
    assert report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    assert report.provider_result.text.startswith("Character System synthesizes")
    assert report.provider_result.structured_payload["scope"] == "Character System"
    assert report.provider_result.provider_was_called is False
    assert report.provider_result.trusted_state_update_allowed is False

    assert report.provider_safety_mapping is not None
    assert report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    assert report.runtime_stop_reason == ""
    assert report.safe_to_continue is True
    assert report.should_stop_runtime is False
    assert report.should_block_trusted_state is True
    assert report.retryable is False

    assert report.provider_budget_trace is not None
    assert report.provider_budget_trace.provider_result_status == (
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    )
    assert report.provider_budget_trace.prompt_token_estimate == (
        snapshot.prompt_token_estimate
    )
    assert report.provider_budget_trace.max_output_chars == 2500

    assert report.provider_was_called is False
    assert report.provider_disabled is False

    assert report.uses_provider_result_envelope is True
    assert report.maps_provider_safety is True
    assert report.builds_budget_trace is True
    assert report.provider_neutral_probe is True

    assert report.calls_live_provider is False
    assert report.executes_runtime_step is False
    assert report.scans_runtime_state is False
    assert report.plans_runtime_step is False
    assert report.runs_runtime_loop is False
    assert report.mutates_trusted_state is False
    assert report.creates_runtime_tasks is False
    assert report.mutates_runtime_topology is False
    assert report.mutates_objective_tree_structure is False
    assert report.recursive_execution_started is False
    assert report.routes_or_controls_judgment is False
    assert report.organic_growth_enabled is False

    print("PASS: deterministic_provider_probe_report_completes_without_live_call")
    print(format_provider_probe_report(report))
    print()


def test_deterministic_provider_probe_report_blocks_wrong_provider_mode() -> None:
    config = make_provider_disabled_mode_config(
        config_id="v5_30_2_wrong_mode_disabled_config",
    )
    snapshot = make_test_prompt_snapshot(config)

    request = build_provider_probe_request(
        request_id="v5_30_2_wrong_mode_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_2_wrong_mode_fixture",
        fixture_text="This fixture should not run in provider_disabled mode.",
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_30_2_wrong_mode_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    validation = validate_deterministic_provider_probe_report(report)

    assert report.completed is False
    assert validation.is_valid is False
    assert "deterministic_provider_probe_requires_deterministic_mode" in (
        validation.blocking_flags
    )
    assert "deterministic_provider_probe_request_not_ready" in (
        validation.blocking_flags
    )

    assert report.calls_live_provider is False
    assert report.provider_was_called is False

    print("PASS: deterministic_provider_probe_report_blocks_wrong_provider_mode")
    print()


def test_deterministic_provider_probe_fixture_blocks_missing_output() -> None:
    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_2_empty_fixture",
        fixture_text="",
        structured_payload={},
    )

    validation = validate_deterministic_provider_probe_fixture(fixture)

    assert validation.is_valid is False
    assert "deterministic_provider_probe_fixture_missing_output" in (
        validation.blocking_flags
    )

    print("PASS: deterministic_provider_probe_fixture_blocks_missing_output")
    print()


def test_deterministic_provider_probe_report_serializes_to_plain_dict() -> None:
    config = make_test_deterministic_config()
    snapshot = make_test_prompt_snapshot(config)
    request = make_test_request(config, snapshot)

    fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_2_serialization_fixture",
        fixture_text="Serializable deterministic fixture output.",
        structured_payload={"serializable": True},
    )

    report = build_deterministic_provider_probe_report(
        report_id="v5_30_2_serialization_report",
        request=request,
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        fixture=fixture,
    )

    payload = report.to_dict()

    assert payload["version"] == "v5_30_1_provider_probe_contract"
    assert payload["report_id"] == "v5_30_2_serialization_report"
    assert payload["provider_mode"] == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
    assert payload["provider_result"]["text"] == "Serializable deterministic fixture output."
    assert payload["provider_result"]["structured_payload"]["serializable"] is True
    assert payload["provider_budget_trace"]["prompt_token_estimate"] > 0
    assert payload["calls_live_provider"] is False
    assert payload["organic_growth_enabled"] is False

    print("PASS: deterministic_provider_probe_report_serializes_to_plain_dict")
    print()


if __name__ == "__main__":
    test_deterministic_provider_probe_fixture_contract_exists()
    test_deterministic_provider_probe_boundary_summary_states_fixture_rules()
    test_deterministic_provider_probe_fixture_validation_accepts_text_payload()
    test_deterministic_provider_probe_report_completes_without_live_call()
    test_deterministic_provider_probe_report_blocks_wrong_provider_mode()
    test_deterministic_provider_probe_fixture_blocks_missing_output()
    test_deterministic_provider_probe_report_serializes_to_plain_dict()