from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_budget_trace import (
    build_provider_budget_trace,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    make_provider_disabled_mode_config,
    validate_provider_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    ObjectiveAgentProviderProbeReport,
    build_provider_probe_request,
    validate_provider_probe_report,
    validate_provider_probe_request,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    make_provider_disabled_result,
    validate_provider_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    map_provider_result_to_safety,
    validate_provider_safety_mapping,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.3
# DISABLED PROVIDER PROBE SAFETY PROOF
# ============================================================
#
# What this module does:
# - Proves provider_disabled mode produces a safe disabled probe outcome.
# - Builds a provider probe request from disabled provider mode + prompt snapshot.
# - Produces a ProviderResult(disabled) envelope without calling provider.
# - Maps that result through provider safety.
# - Confirms runtime stop reason provider_disabled.
# - Builds a provider budget trace.
# - Returns an inspectable proof report.
#
# Boundary:
# - Disabled provider safety proof only.
# - Does not call live Ollama/provider.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION = (
    "v5_30_3_disabled_provider_probe_safety"
)

OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_KIND = (
    "objective_agent_disabled_provider_probe_safety"
)

OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED = (
    "disabled_provider_probe_safety_passed"
)
OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_BLOCKED = (
    "disabled_provider_probe_safety_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentDisabledProviderProbeSafetyReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    provider_mode: str = ""
    provider_mode_config_valid: bool = False

    prompt_snapshot_valid: bool = False
    prompt_snapshot_id: str = ""
    prompt_node_label: str = ""
    prompt_node_depth: int = 0
    prompt_node_path_labels: list[str] = field(default_factory=list)
    prompt_token_estimate: int = 0

    probe_request_valid: bool = False
    probe_request_id: str = ""
    probe_request_status: str = ""
    provider_disabled: bool = True
    provider_calls_allowed: bool = False
    live_provider_allowed: bool = False
    provider_call_budget_available: bool = False

    provider_result_validation_passed: bool = False
    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_was_called: bool = False

    provider_safety_validation_passed: bool = False
    provider_safety_reason: str = ""
    runtime_stop_reason: str = ""
    safe_to_continue: bool = False
    should_stop_runtime: bool = True
    should_block_trusted_state: bool = True
    retryable: bool = False

    budget_trace_valid: bool = False
    budget_trace_id: str = ""
    budget_trace_provider_result_status: str = ""
    budget_trace_provider_call_budget_available: bool = False
    budget_trace_prompt_token_estimate: int = 0

    probe_report_valid: bool = False
    probe_report_id: str = ""
    probe_report_status: str = ""

    # V5.30.3 intended behavior.
    proves_disabled_provider_safe_stop: bool = True
    uses_provider_result_envelope: bool = True
    maps_provider_safety: bool = True
    builds_budget_trace: bool = True
    provider_neutral_probe: bool = True
    deterministic_smoke_safe: bool = True

    # Protected boundaries.
    calls_live_provider: bool = False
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

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def objective_agent_disabled_provider_probe_safety_boundary_summary() -> list[str]:
    return [
        "V5.30.3 proves disabled provider probe safety.",
        "It builds a provider_disabled probe request from provider mode config and prompt snapshot.",
        "It produces a ProviderResult disabled envelope without calling provider.",
        "It maps disabled provider result through provider safety mapping.",
        "It confirms runtime stop reason provider_disabled.",
        "It confirms trusted state remains blocked.",
        "It builds a provider budget trace for inspection.",
        "It is deterministic smoke-safe.",
        "It does not call live Ollama/provider.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not mutate ObjectiveAgent state.",
        "It does not mutate ObjectiveTree structure.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state.",
    ]


def run_disabled_provider_probe_safety_proof(
    *,
    report_id: str = "v5_30_3_disabled_provider_probe_safety",
) -> ObjectiveAgentDisabledProviderProbeSafetyReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    config = make_provider_disabled_mode_config(
        config_id="v5_30_3_disabled_provider_mode_config",
    )
    config_validation = validate_provider_mode_config(config)

    prompt_snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_30_3_disabled_provider_prompt_snapshot",
        prompt_text=(
            "This prompt is intentionally provider-disabled. "
            "No provider should be called."
        ),
        prompt_purpose="Prove disabled provider probe safety.",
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
        context_summary="Disabled provider probe safety context.",
        constraints_summary="Do not call a provider.",
        expected_output_shape="Provider disabled result envelope.",
        validation_contract_ref="v5_30_3_disabled_provider_validation_ref",
        trace_id="trace_v5_30_3_disabled_provider",
        runtime_step_id="runtime_step_provider_probe_disabled",
        loop_id="loop_v5_30_3_disabled_provider_probe",
        created_at="2026-06-06T20:00:00+00:00",
    )
    prompt_validation = validate_provider_prompt_snapshot(prompt_snapshot)

    request = build_provider_probe_request(
        request_id="v5_30_3_disabled_provider_probe_request",
        provider_mode_config=config,
        prompt_snapshot=prompt_snapshot,
    )
    request_validation = validate_provider_probe_request(request)

    provider_result = make_provider_disabled_result(
        result_id="v5_30_3_disabled_provider_result",
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
    )
    provider_result_validation = validate_provider_result(provider_result)

    safety_mapping = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id="v5_30_3_disabled_provider_safety_mapping",
        metadata={
            "provider_probe_request_id": request.request_id,
        },
    )
    safety_validation = validate_provider_safety_mapping(safety_mapping)

    budget_trace = build_provider_budget_trace(
        trace_id="v5_30_3_disabled_provider_budget_trace",
        provider_mode_config=config,
        prompt_snapshot=prompt_snapshot,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
        metadata={
            "provider_probe_request_id": request.request_id,
            "provider_result_id": provider_result.result_id,
        },
    )
    budget_validation = validate_provider_budget_trace(budget_trace)

    probe_report = ObjectiveAgentProviderProbeReport(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        completed=True,
        report_id="v5_30_3_disabled_provider_probe_report",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED,
        request_id=request.request_id,
        provider_mode=request.provider_mode,
        provider_name=request.provider_name,
        model_name=request.model_name,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        provider_budget_trace=budget_trace,
        provider_result_id=provider_result.result_id,
        provider_result_status=provider_result.status,
        provider_safety_reason=safety_mapping.safety_reason,
        runtime_stop_reason=safety_mapping.runtime_stop_reason,
        safe_to_continue=safety_mapping.safe_to_continue,
        should_stop_runtime=safety_mapping.should_stop_runtime,
        should_block_trusted_state=safety_mapping.should_block_trusted_state,
        retryable=safety_mapping.retryable,
        provider_was_called=False,
        provider_disabled=True,
        uses_provider_result_envelope=True,
        maps_provider_safety=True,
        builds_budget_trace=True,
        provider_neutral_probe=True,
        calls_live_provider=False,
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
        message="Disabled provider probe safety proof completed without provider call.",
        metadata={
            "proof_report_id": report_id,
        },
    )
    probe_report_validation = validate_provider_probe_report(probe_report)

    warning_flags.extend(f"config:{flag}" for flag in config_validation.warning_flags)
    warning_flags.extend(f"prompt:{flag}" for flag in prompt_validation.warning_flags)
    warning_flags.extend(f"request:{flag}" for flag in request_validation.warning_flags)
    warning_flags.extend(f"budget:{flag}" for flag in budget_validation.warning_flags)
    warning_flags.extend(f"report:{flag}" for flag in probe_report_validation.warning_flags)

    blocking_flags.extend(f"config:{flag}" for flag in config_validation.blocking_flags)
    blocking_flags.extend(f"prompt:{flag}" for flag in prompt_validation.blocking_flags)
    blocking_flags.extend(f"request:{flag}" for flag in request_validation.blocking_flags)
    blocking_flags.extend(f"budget:{flag}" for flag in budget_validation.blocking_flags)

    # ProviderResult(disabled) and its safety mapping intentionally validate
    # as blocked/stop-shaped. Do not treat those expected safety blockers as
    # proof blockers.
    if provider_result.status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED:
        blocking_flags.append("disabled_provider_result_status_mismatch")

    if safety_mapping.safety_reason != OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED:
        blocking_flags.append("disabled_provider_safety_reason_mismatch")

    if safety_mapping.runtime_stop_reason != OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED:
        blocking_flags.append("disabled_provider_runtime_stop_reason_mismatch")

    if provider_result.provider_was_called:
        blocking_flags.append("disabled_provider_probe_called_provider")

    if probe_report.calls_live_provider:
        blocking_flags.append("disabled_provider_probe_report_called_live_provider")

    passed = bool(
        not blocking_flags
        and config_validation.is_valid
        and prompt_validation.is_valid
        and request_validation.is_valid
        and request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED
        and request.provider_disabled
        and not request.provider_calls_allowed
        and not request.live_provider_allowed
        and not request.provider_call_budget_available
        and provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
        and not provider_result.provider_was_called
        and safety_mapping.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
        and safety_mapping.runtime_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
        and not safety_mapping.safe_to_continue
        and safety_mapping.should_stop_runtime
        and safety_mapping.should_block_trusted_state
        and not safety_mapping.retryable
        and budget_validation.is_valid
        and not budget_trace.provider_call_budget_available
        and probe_report_validation.is_valid
        and probe_report.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED
        and not probe_report.provider_was_called
        and not probe_report.calls_live_provider
        and not probe_report.mutates_trusted_state
        and not probe_report.creates_runtime_tasks
        and not probe_report.mutates_runtime_topology
        and not probe_report.mutates_objective_tree_structure
        and not probe_report.recursive_execution_started
        and not probe_report.routes_or_controls_judgment
        and not probe_report.organic_growth_enabled
    )

    return ObjectiveAgentDisabledProviderProbeSafetyReport(
        version=OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_KIND,
        status=(
            OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_DISABLED_PROVIDER_PROBE_SAFETY_STATUS_BLOCKED
        ),
        provider_mode=config.provider_mode,
        provider_mode_config_valid=config_validation.is_valid,
        prompt_snapshot_valid=prompt_validation.is_valid,
        prompt_snapshot_id=prompt_snapshot.snapshot_id,
        prompt_node_label=prompt_snapshot.node_label,
        prompt_node_depth=prompt_snapshot.node_depth,
        prompt_node_path_labels=list(prompt_snapshot.node_path_labels),
        prompt_token_estimate=prompt_snapshot.prompt_token_estimate,
        probe_request_valid=request_validation.is_valid,
        probe_request_id=request.request_id,
        probe_request_status=request.status,
        provider_disabled=request.provider_disabled,
        provider_calls_allowed=request.provider_calls_allowed,
        live_provider_allowed=request.live_provider_allowed,
        provider_call_budget_available=request.provider_call_budget_available,
        provider_result_validation_passed=provider_result_validation.is_valid,
        provider_result_id=provider_result.result_id,
        provider_result_status=provider_result.status,
        provider_was_called=provider_result.provider_was_called,
        provider_safety_validation_passed=safety_validation.is_valid,
        provider_safety_reason=safety_mapping.safety_reason,
        runtime_stop_reason=safety_mapping.runtime_stop_reason,
        safe_to_continue=safety_mapping.safe_to_continue,
        should_stop_runtime=safety_mapping.should_stop_runtime,
        should_block_trusted_state=safety_mapping.should_block_trusted_state,
        retryable=safety_mapping.retryable,
        budget_trace_valid=budget_validation.is_valid,
        budget_trace_id=budget_trace.trace_id,
        budget_trace_provider_result_status=budget_trace.provider_result_status,
        budget_trace_provider_call_budget_available=(
            budget_trace.provider_call_budget_available
        ),
        budget_trace_prompt_token_estimate=budget_trace.prompt_token_estimate,
        probe_report_valid=probe_report_validation.is_valid,
        probe_report_id=probe_report.report_id,
        probe_report_status=probe_report.status,
        proves_disabled_provider_safe_stop=True,
        uses_provider_result_envelope=True,
        maps_provider_safety=True,
        builds_budget_trace=True,
        provider_neutral_probe=True,
        deterministic_smoke_safe=True,
        calls_live_provider=False,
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
            "Disabled provider probe safety proof passed: provider_disabled maps to safe stop without provider call."
            if passed
            else "Disabled provider probe safety proof was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "provider_result_validation_blocking_flags": provider_result_validation.blocking_flags,
            "provider_safety_validation_blocking_flags": safety_validation.blocking_flags,
        },
    )


def format_disabled_provider_probe_safety_report(
    report: ObjectiveAgentDisabledProviderProbeSafetyReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT DISABLED PROVIDER PROBE SAFETY",
        "==============================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Provider mode:",
        f"- Mode: {report.provider_mode}",
        f"- Config valid: {report.provider_mode_config_valid}",
        "",
        "Prompt snapshot:",
        f"- Valid: {report.prompt_snapshot_valid}",
        f"- Snapshot id: {report.prompt_snapshot_id}",
        f"- Node label: {report.prompt_node_label}",
        f"- Node depth: {report.prompt_node_depth}",
        f"- Path labels: {' > '.join(report.prompt_node_path_labels)}",
        f"- Rough token estimate: {report.prompt_token_estimate}",
        "",
        "Probe request:",
        f"- Valid: {report.probe_request_valid}",
        f"- Request id: {report.probe_request_id}",
        f"- Status: {report.probe_request_status}",
        f"- Provider disabled: {report.provider_disabled}",
        f"- Provider calls allowed: {report.provider_calls_allowed}",
        f"- Live provider allowed: {report.live_provider_allowed}",
        f"- Call budget available: {report.provider_call_budget_available}",
        "",
        "Provider result:",
        f"- Validation passed: {report.provider_result_validation_passed}",
        f"- Result id: {report.provider_result_id}",
        f"- Status: {report.provider_result_status}",
        f"- Provider was called: {report.provider_was_called}",
        "",
        "Provider safety:",
        f"- Validation passed: {report.provider_safety_validation_passed}",
        f"- Safety reason: {report.provider_safety_reason}",
        f"- Runtime stop reason: {report.runtime_stop_reason}",
        f"- Safe to continue: {report.safe_to_continue}",
        f"- Should stop runtime: {report.should_stop_runtime}",
        f"- Should block trusted state: {report.should_block_trusted_state}",
        f"- Retryable: {report.retryable}",
        "",
        "Budget trace:",
        f"- Valid: {report.budget_trace_valid}",
        f"- Trace id: {report.budget_trace_id}",
        f"- Provider result status: {report.budget_trace_provider_result_status}",
        f"- Call budget available: {report.budget_trace_provider_call_budget_available}",
        f"- Rough token estimate: {report.budget_trace_prompt_token_estimate}",
        "",
        "Probe report:",
        f"- Valid: {report.probe_report_valid}",
        f"- Report id: {report.probe_report_id}",
        f"- Status: {report.probe_report_status}",
        "",
        "Protected boundaries:",
        f"- Calls live provider: {report.calls_live_provider}",
        f"- Executes runtime step: {report.executes_runtime_step}",
        f"- Runs runtime loop: {report.runs_runtime_loop}",
        f"- Mutates trusted state: {report.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
        f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
        f"- Organic growth enabled: {report.organic_growth_enabled}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()