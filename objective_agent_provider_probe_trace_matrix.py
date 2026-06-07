from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_deterministic_provider_probe import (
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_DETERMINISTIC_PROVIDER_PROBE_VERSION,
    build_deterministic_provider_probe_report,
    make_deterministic_provider_probe_fixture,
    validate_deterministic_provider_probe_report,
)
from objective_agent_disabled_provider_probe_safety import (
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED,
    OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION,
    run_disabled_provider_probe_safety_proof,
)
from objective_agent_ollama_provider_probe import (
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED,
    OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
    make_ollama_provider_probe_adapter_config,
    run_ollama_provider_probe_with_transport,
    validate_ollama_provider_probe_report,
)
from objective_agent_provider_modes import (
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    build_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.5
# PROVIDER PROBE OUTCOME TRACE MATRIX
# ============================================================
#
# What this module does:
# - Builds one smoke-safe matrix report across provider probe outcomes.
# - Includes disabled provider safe-stop proof.
# - Includes deterministic fixture success proof.
# - Includes Ollama-shaped fake transport success proof.
# - Includes Ollama-shaped fake transport timeout proof.
# - Confirms all outcomes are inspectable through ProviderResult,
#   ProviderSafetyMapping, and ProviderBudgetTrace.
#
# Boundary:
# - Trace/proof report only.
# - Uses fake/injected transport for Ollama-shaped outcomes.
# - Does not call real Ollama/provider/network.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state by default.


OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION = (
    "v5_30_5_provider_probe_outcome_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_KIND = (
    "objective_agent_provider_probe_outcome_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED = (
    "provider_probe_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_probe_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DISABLED = "disabled_provider_safe_stop"
OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DETERMINISTIC_SUCCESS = (
    "deterministic_fixture_success"
)
OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_SUCCESS = (
    "ollama_fake_transport_success"
)
OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_TIMEOUT = (
    "ollama_fake_transport_timeout"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderProbeTraceRecord:
    outcome_id: str
    outcome_label: str
    provider_mode: str

    probe_status: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    runtime_stop_reason: str = ""

    provider_was_called: bool = False
    calls_live_provider: bool = False

    safe_to_continue: bool = False
    should_stop_runtime: bool = False
    should_block_trusted_state: bool = True
    retryable: bool = False

    budget_trace_built: bool = False
    prompt_token_estimate: int = 0
    provider_call_budget_available: bool = False

    passed: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderProbeTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    trace_record_count: int = 0
    trace_records: list[ObjectiveAgentProviderProbeTraceRecord] = field(
        default_factory=list
    )

    disabled_safe_stop_passed: bool = False
    deterministic_fixture_success_passed: bool = False
    ollama_fake_success_passed: bool = False
    ollama_fake_timeout_passed: bool = False

    successful_continue_count: int = 0
    safe_stop_count: int = 0
    trusted_state_block_count: int = 0
    provider_called_count: int = 0
    real_provider_call_count: int = 0
    live_network_call_count: int = 0
    retryable_count: int = 0

    # V5.30.5 intended behavior.
    traces_disabled_provider_outcome: bool = True
    traces_deterministic_fixture_outcome: bool = True
    traces_ollama_fake_success_outcome: bool = True
    traces_ollama_fake_timeout_outcome: bool = True
    uses_provider_result_envelopes: bool = True
    maps_provider_safety: bool = True
    builds_budget_traces: bool = True
    smoke_safe_without_real_provider: bool = True
    provider_neutral_trace_matrix: bool = True

    # Protected boundaries.
    calls_real_provider: bool = False
    calls_live_network: bool = False
    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False

    mutates_trusted_state: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["trace_records"] = [
            record.to_dict()
            for record in self.trace_records
        ]
        return payload


def objective_agent_provider_probe_trace_matrix_boundary_summary() -> list[str]:
    return [
        "V5.30.5 builds a provider probe outcome trace matrix.",
        "It traces disabled provider safe-stop outcome.",
        "It traces deterministic fixture success outcome.",
        "It traces Ollama-shaped fake transport success outcome.",
        "It traces Ollama-shaped fake transport timeout outcome.",
        "It confirms ProviderResult envelopes are used for probe outcomes.",
        "It confirms provider safety mapping is used for probe outcomes.",
        "It confirms provider budget traces are built for probe outcomes.",
        "It confirms timeout is retryable but blocks trusted state.",
        "It confirms disabled provider maps to provider_disabled runtime stop.",
        "It confirms success outcomes can continue but still do not mutate trusted state by default.",
        "It uses injected/fake transport for Ollama-shaped outcomes.",
        "It does not call real Ollama/provider/network.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not mutate ObjectiveAgent state.",
        "It does not mutate ObjectiveTree structure.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state by default.",
    ]


def _make_deterministic_probe_components():
    config = make_deterministic_provider_mode_config(
        config_id="v5_30_5_deterministic_provider_mode_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_30_5_deterministic_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize child character "
            "answers for the Story Outline using deterministic fixture output."
        ),
        prompt_purpose="V5.30.5 deterministic probe trace matrix prompt.",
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
        validation_contract_ref="v5_30_5_deterministic_validation_ref",
        trace_id="trace_v5_30_5_deterministic",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_5_trace_matrix",
    )

    request = build_provider_probe_request(
        request_id="v5_30_5_deterministic_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
    )

    return config, snapshot, request


def _make_ollama_probe_components():
    config = make_live_ollama_provider_mode_config(
        config_id="v5_30_5_live_ollama_provider_mode_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_30_5_ollama_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize child character "
            "answers for the Story Outline using Ollama-shaped probe output."
        ),
        prompt_purpose="V5.30.5 Ollama-shaped probe trace matrix prompt.",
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
        context_summary="Consumed child answers are available as live-probe context.",
        constraints_summary="Stay within Character System scope.",
        expected_output_shape="Plain text answer packet summary.",
        validation_contract_ref="v5_30_5_ollama_validation_ref",
        trace_id="trace_v5_30_5_ollama",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_30_5_trace_matrix",
    )

    request = build_provider_probe_request(
        request_id="v5_30_5_ollama_probe_request",
        provider_mode_config=config,
        prompt_snapshot=snapshot,
        live_probe_opt_in=True,
    )

    adapter_config = make_ollama_provider_probe_adapter_config(
        config_id="v5_30_5_ollama_adapter_config",
        model_name="llama_fixture",
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    return config, snapshot, request, adapter_config


def _record_from_probe_report(
    *,
    outcome_id: str,
    outcome_label: str,
    report: Any,
    expected_provider_mode: str,
    expected_status: str,
    expected_safety_reason: str,
    expected_stop_reason: str,
    expected_safe_to_continue: bool,
    expected_should_stop: bool,
    expected_retryable: bool,
) -> ObjectiveAgentProviderProbeTraceRecord:
    budget_trace = getattr(report, "provider_budget_trace", None)

    blocking_flags: list[str] = []
    warning_flags: list[str] = list(getattr(report, "warning_flags", []) or [])

    if getattr(report, "provider_mode", "") != expected_provider_mode:
        blocking_flags.append(f"{outcome_id}:provider_mode_mismatch")

    if getattr(report, "provider_result_status", "") != expected_status:
        blocking_flags.append(f"{outcome_id}:provider_result_status_mismatch")

    if getattr(report, "provider_safety_reason", "") != expected_safety_reason:
        blocking_flags.append(f"{outcome_id}:provider_safety_reason_mismatch")

    if getattr(report, "runtime_stop_reason", "") != expected_stop_reason:
        blocking_flags.append(f"{outcome_id}:runtime_stop_reason_mismatch")

    if bool(getattr(report, "safe_to_continue", False)) != expected_safe_to_continue:
        blocking_flags.append(f"{outcome_id}:safe_to_continue_mismatch")

    if bool(getattr(report, "should_stop_runtime", False)) != expected_should_stop:
        blocking_flags.append(f"{outcome_id}:should_stop_runtime_mismatch")

    if bool(getattr(report, "retryable", False)) != expected_retryable:
        blocking_flags.append(f"{outcome_id}:retryable_mismatch")

    if bool(getattr(report, "calls_live_provider", False)):
        blocking_flags.append(f"{outcome_id}:marked_calls_live_provider")

    if bool(getattr(report, "mutates_trusted_state", False)):
        blocking_flags.append(f"{outcome_id}:mutates_trusted_state")

    if budget_trace is None:
        blocking_flags.append(f"{outcome_id}:missing_budget_trace")

    return ObjectiveAgentProviderProbeTraceRecord(
        outcome_id=outcome_id,
        outcome_label=outcome_label,
        provider_mode=getattr(report, "provider_mode", ""),
        probe_status=getattr(report, "status", ""),
        provider_result_status=getattr(report, "provider_result_status", ""),
        provider_safety_reason=getattr(report, "provider_safety_reason", ""),
        runtime_stop_reason=getattr(report, "runtime_stop_reason", ""),
        provider_was_called=bool(getattr(report, "provider_was_called", False)),
        calls_live_provider=bool(getattr(report, "calls_live_provider", False)),
        safe_to_continue=bool(getattr(report, "safe_to_continue", False)),
        should_stop_runtime=bool(getattr(report, "should_stop_runtime", False)),
        should_block_trusted_state=bool(
            getattr(report, "should_block_trusted_state", True)
        ),
        retryable=bool(getattr(report, "retryable", False)),
        budget_trace_built=budget_trace is not None,
        prompt_token_estimate=int(
            getattr(budget_trace, "prompt_token_estimate", 0)
            if budget_trace is not None
            else 0
        ),
        provider_call_budget_available=bool(
            getattr(budget_trace, "provider_call_budget_available", False)
            if budget_trace is not None
            else False
        ),
        passed=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def _record_from_disabled_safety_report(
    disabled_report: Any,
) -> ObjectiveAgentProviderProbeTraceRecord:
    blocking_flags: list[str] = []

    if disabled_report.status != OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED:
        blocking_flags.append("disabled_provider_safety_status_not_passed")

    if disabled_report.provider_result_status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED:
        blocking_flags.append("disabled_provider_result_status_mismatch")

    if (
        disabled_report.provider_safety_reason
        != OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    ):
        blocking_flags.append("disabled_provider_safety_reason_mismatch")

    if (
        disabled_report.runtime_stop_reason
        != OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    ):
        blocking_flags.append("disabled_provider_stop_reason_mismatch")

    if disabled_report.provider_was_called:
        blocking_flags.append("disabled_provider_was_called")

    if disabled_report.calls_live_provider:
        blocking_flags.append("disabled_provider_marked_live_call")

    return ObjectiveAgentProviderProbeTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DISABLED,
        outcome_label="Disabled provider safe stop",
        provider_mode=disabled_report.provider_mode,
        probe_status=disabled_report.probe_report_status,
        provider_result_status=disabled_report.provider_result_status,
        provider_safety_reason=disabled_report.provider_safety_reason,
        runtime_stop_reason=disabled_report.runtime_stop_reason,
        provider_was_called=disabled_report.provider_was_called,
        calls_live_provider=disabled_report.calls_live_provider,
        safe_to_continue=disabled_report.safe_to_continue,
        should_stop_runtime=disabled_report.should_stop_runtime,
        should_block_trusted_state=disabled_report.should_block_trusted_state,
        retryable=disabled_report.retryable,
        budget_trace_built=disabled_report.budget_trace_valid,
        prompt_token_estimate=disabled_report.budget_trace_prompt_token_estimate,
        provider_call_budget_available=(
            disabled_report.budget_trace_provider_call_budget_available
        ),
        passed=not blocking_flags,
        warning_flags=list(disabled_report.warning_flags),
        blocking_flags=blocking_flags,
    )


def run_provider_probe_trace_matrix(
    *,
    report_id: str = "v5_30_5_provider_probe_trace_matrix",
) -> ObjectiveAgentProviderProbeTraceMatrixReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    disabled_report = run_disabled_provider_probe_safety_proof(
        report_id="v5_30_5_disabled_provider_safety",
    )
    disabled_record = _record_from_disabled_safety_report(disabled_report)

    deterministic_config, deterministic_snapshot, deterministic_request = (
        _make_deterministic_probe_components()
    )

    deterministic_fixture = make_deterministic_provider_probe_fixture(
        fixture_id="v5_30_5_deterministic_fixture",
        fixture_text=(
            "Deterministic fixture answer for Character System trace matrix."
        ),
        structured_payload={
            "answer": "Deterministic fixture answer for Character System trace matrix.",
            "scope": "Character System",
        },
        raw_output="Deterministic fixture answer for Character System trace matrix.",
        elapsed_ms=2,
        validation_passed=True,
        trusted_state_update_allowed=False,
    )

    deterministic_report = build_deterministic_provider_probe_report(
        report_id="v5_30_5_deterministic_probe_report",
        request=deterministic_request,
        provider_mode_config=deterministic_config,
        prompt_snapshot=deterministic_snapshot,
        fixture=deterministic_fixture,
    )
    deterministic_validation = validate_deterministic_provider_probe_report(
        deterministic_report
    )

    if not deterministic_validation.is_valid:
        blocking_flags.extend(
            f"deterministic_validation:{flag}"
            for flag in deterministic_validation.blocking_flags
        )

    deterministic_record = _record_from_probe_report(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_DETERMINISTIC_SUCCESS,
        outcome_label="Deterministic fixture success",
        report=deterministic_report,
        expected_provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        expected_status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        expected_safety_reason=OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
        expected_stop_reason="",
        expected_safe_to_continue=True,
        expected_should_stop=False,
        expected_retryable=False,
    )

    ollama_config, ollama_snapshot, ollama_request, adapter_config = (
        _make_ollama_probe_components()
    )

    def fake_success_transport(payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
            "text": "Fake Ollama success answer for provider trace matrix.",
            "raw_output": "Fake Ollama success answer for provider trace matrix.",
            "elapsed_ms": 8,
            "validation_passed": True,
            "trusted_state_update_allowed": False,
            "fake_transport": True,
        }

    ollama_success_report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_5_ollama_fake_success_report",
        request=ollama_request,
        provider_mode_config=ollama_config,
        prompt_snapshot=ollama_snapshot,
        adapter_config=adapter_config,
        transport=fake_success_transport,
    )
    ollama_success_validation = validate_ollama_provider_probe_report(
        ollama_success_report
    )

    if not ollama_success_validation.is_valid:
        blocking_flags.extend(
            f"ollama_success_validation:{flag}"
            for flag in ollama_success_validation.blocking_flags
        )

    ollama_success_record = _record_from_probe_report(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_SUCCESS,
        outcome_label="Ollama-shaped fake transport success",
        report=ollama_success_report,
        expected_provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        expected_status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        expected_safety_reason=OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
        expected_stop_reason="",
        expected_safe_to_continue=True,
        expected_should_stop=False,
        expected_retryable=False,
    )

    def fake_timeout_transport(payload: dict[str, Any]) -> dict[str, Any]:
        raise TimeoutError("fake V5.30.5 timeout")

    ollama_timeout_report = run_ollama_provider_probe_with_transport(
        report_id="v5_30_5_ollama_fake_timeout_report",
        request=ollama_request,
        provider_mode_config=ollama_config,
        prompt_snapshot=ollama_snapshot,
        adapter_config=adapter_config,
        transport=fake_timeout_transport,
    )
    ollama_timeout_validation = validate_ollama_provider_probe_report(
        ollama_timeout_report
    )

    if not ollama_timeout_validation.is_valid:
        blocking_flags.extend(
            f"ollama_timeout_validation:{flag}"
            for flag in ollama_timeout_validation.blocking_flags
        )

    ollama_timeout_record = _record_from_probe_report(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_OUTCOME_OLLAMA_FAKE_TIMEOUT,
        outcome_label="Ollama-shaped fake transport timeout",
        report=ollama_timeout_report,
        expected_provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        expected_status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
        expected_safety_reason=OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
        expected_stop_reason=OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
        expected_safe_to_continue=False,
        expected_should_stop=True,
        expected_retryable=True,
    )

    records = [
        disabled_record,
        deterministic_record,
        ollama_success_record,
        ollama_timeout_record,
    ]

    for record in records:
        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )
        blocking_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.blocking_flags
        )

    successful_continue_count = sum(1 for record in records if record.safe_to_continue)
    safe_stop_count = sum(1 for record in records if record.should_stop_runtime)
    trusted_state_block_count = sum(
        1
        for record in records
        if record.should_block_trusted_state
    )
    provider_called_count = sum(1 for record in records if record.provider_was_called)
    live_network_call_count = sum(1 for record in records if record.calls_live_provider)
    retryable_count = sum(1 for record in records if record.retryable)

    disabled_safe_stop_passed = disabled_record.passed
    deterministic_fixture_success_passed = deterministic_record.passed
    ollama_fake_success_passed = ollama_success_record.passed
    ollama_fake_timeout_passed = ollama_timeout_record.passed

    passed = bool(
        not blocking_flags
        and len(records) == 4
        and disabled_safe_stop_passed
        and deterministic_fixture_success_passed
        and ollama_fake_success_passed
        and ollama_fake_timeout_passed
        and successful_continue_count == 2
        and safe_stop_count == 2
        and trusted_state_block_count == 4
        and provider_called_count == 2
        and live_network_call_count == 0
        and retryable_count == 1
        and all(record.budget_trace_built for record in records)
        and all(record.prompt_token_estimate > 0 for record in records)
    )

    return ObjectiveAgentProviderProbeTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_PROBE_TRACE_MATRIX_STATUS_BLOCKED
        ),
        trace_record_count=len(records),
        trace_records=records,
        disabled_safe_stop_passed=disabled_safe_stop_passed,
        deterministic_fixture_success_passed=deterministic_fixture_success_passed,
        ollama_fake_success_passed=ollama_fake_success_passed,
        ollama_fake_timeout_passed=ollama_fake_timeout_passed,
        successful_continue_count=successful_continue_count,
        safe_stop_count=safe_stop_count,
        trusted_state_block_count=trusted_state_block_count,
        provider_called_count=provider_called_count,
        real_provider_call_count=0,
        live_network_call_count=live_network_call_count,
        retryable_count=retryable_count,
        traces_disabled_provider_outcome=True,
        traces_deterministic_fixture_outcome=True,
        traces_ollama_fake_success_outcome=True,
        traces_ollama_fake_timeout_outcome=True,
        uses_provider_result_envelopes=True,
        maps_provider_safety=True,
        builds_budget_traces=True,
        smoke_safe_without_real_provider=True,
        provider_neutral_trace_matrix=True,
        calls_real_provider=False,
        calls_live_network=False,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
        mutates_trusted_state=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider probe trace matrix passed across disabled, deterministic, fake Ollama success, and fake Ollama timeout outcomes."
            if passed
            else "Provider probe trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_provider_probe_trace_matrix_report(
    report: ObjectiveAgentProviderProbeTraceMatrixReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT PROVIDER PROBE TRACE MATRIX",
        "===========================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Outcome records:",
        f"- Count: {report.trace_record_count}",
    ]

    for record in report.trace_records:
        lines.extend(
            [
                f"- {record.outcome_label}",
                f"  Outcome id: {record.outcome_id}",
                f"  Provider mode: {record.provider_mode}",
                f"  Probe status: {record.probe_status}",
                f"  Provider result status: {record.provider_result_status}",
                f"  Safety reason: {record.provider_safety_reason}",
                f"  Runtime stop reason: {record.runtime_stop_reason or 'none'}",
                f"  Safe to continue: {record.safe_to_continue}",
                f"  Should stop runtime: {record.should_stop_runtime}",
                f"  Should block trusted state: {record.should_block_trusted_state}",
                f"  Retryable: {record.retryable}",
                f"  Provider was called: {record.provider_was_called}",
                f"  Calls live provider/network: {record.calls_live_provider}",
                f"  Budget trace built: {record.budget_trace_built}",
                f"  Rough token estimate: {record.prompt_token_estimate}",
                f"  Passed: {record.passed}",
            ]
        )

    lines.extend(
        [
            "",
            "Matrix totals:",
            f"- Successful continue count: {report.successful_continue_count}",
            f"- Safe stop count: {report.safe_stop_count}",
            f"- Trusted-state block count: {report.trusted_state_block_count}",
            f"- Provider-called count: {report.provider_called_count}",
            f"- Real provider call count: {report.real_provider_call_count}",
            f"- Live network call count: {report.live_network_call_count}",
            f"- Retryable count: {report.retryable_count}",
            "",
            "Trace behavior:",
            f"- Traces disabled provider outcome: {report.traces_disabled_provider_outcome}",
            f"- Traces deterministic fixture outcome: {report.traces_deterministic_fixture_outcome}",
            f"- Traces Ollama fake success outcome: {report.traces_ollama_fake_success_outcome}",
            f"- Traces Ollama fake timeout outcome: {report.traces_ollama_fake_timeout_outcome}",
            f"- Uses ProviderResult envelopes: {report.uses_provider_result_envelopes}",
            f"- Maps provider safety: {report.maps_provider_safety}",
            f"- Builds budget traces: {report.builds_budget_traces}",
            f"- Smoke-safe without real provider: {report.smoke_safe_without_real_provider}",
            f"- Provider-neutral trace matrix: {report.provider_neutral_trace_matrix}",
            "",
            "Protected boundaries:",
            f"- Calls real provider: {report.calls_real_provider}",
            f"- Calls live network: {report.calls_live_network}",
            f"- Executes runtime step: {report.executes_runtime_step}",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Mutates trusted state: {report.mutates_trusted_state}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
            f"- Organic growth enabled: {report.organic_growth_enabled}",
        ]
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()