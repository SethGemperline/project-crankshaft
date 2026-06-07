from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_budget_trace import (
    ObjectiveAgentProviderBudgetTrace,
    build_provider_budget_trace,
    provider_call_budget_available,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    ObjectiveAgentProviderModeConfig,
    validate_provider_mode_config,
)
from objective_agent_provider_prompt_snapshot import (
    ObjectiveAgentProviderPromptSnapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    ObjectiveAgentProviderResult,
    make_provider_disabled_result,
    validate_provider_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    ObjectiveAgentProviderSafetyMapping,
    map_provider_result_to_safety,
    validate_provider_safety_mapping,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.1
# PROVIDER PROBE CONTRACT
# ============================================================
#
# What this module does:
# - Defines a provider-neutral probe request/report contract.
# - Converts V5.29 provider mode + prompt snapshot into an inspectable
#   provider probe request.
# - Supports disabled, deterministic fixture, live_ollama, and external modes.
# - Proves disabled provider mode produces a safe disabled probe report.
# - Prepares the socket for future deterministic and optional live probes.
#
# Boundary:
# - Contract/request/report only.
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


OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION = "v5_30_1_provider_probe_contract"

OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_KIND = "objective_agent_provider_probe_request"
OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND = "objective_agent_provider_probe_report"

OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_READY = "provider_probe_request_ready"
OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED = "provider_probe_request_disabled"
OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_BLOCKED = "provider_probe_request_blocked"

OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED = "provider_probe_disabled"
OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_READY_ONLY = "provider_probe_ready_only"
OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_BLOCKED = "provider_probe_blocked"


@dataclass(frozen=True)
class ObjectiveAgentProviderProbeRequest:
    version: str
    built: bool

    request_id: str
    request_kind: str
    status: str

    provider_mode_config_id: str = ""
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    provider_name: str = ""
    model_name: str = ""

    prompt_snapshot_id: str = ""
    prompt_text: str = ""
    prompt_ref: str = ""
    output_ref: str = ""

    objective_tree_id: str = ""
    node_id: str = ""
    node_label: str = ""
    node_depth: int = 0
    node_path_labels: list[str] = field(default_factory=list)

    runtime_step_id: str = ""
    loop_id: str = ""

    prompt_char_count: int = 0
    context_char_count: int = 0
    prompt_token_estimate: int = 0

    max_output_chars: int = 0
    timeout_ms: int = 0
    max_provider_calls_per_step: int = 0
    max_provider_calls_per_loop: int = 0

    provider_calls_allowed: bool = False
    live_provider_allowed: bool = False
    deterministic_fixture_allowed: bool = False
    live_probe_opt_in: bool = False
    provider_call_budget_available: bool = False

    ready_for_deterministic_probe: bool = False
    ready_for_live_probe: bool = False
    provider_disabled: bool = True

    # V5.30.1 intended behavior.
    uses_provider_mode_config: bool = True
    uses_prompt_snapshot: bool = True
    records_probe_budget: bool = True
    records_prompt_size: bool = True
    records_node_depth_and_path: bool = True
    requires_explicit_live_opt_in: bool = True
    provider_neutral_probe: bool = True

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

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderProbeReport:
    version: str
    completed: bool

    report_id: str
    report_kind: str
    status: str

    request_id: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    provider_result: Optional[ObjectiveAgentProviderResult] = None
    provider_safety_mapping: Optional[ObjectiveAgentProviderSafetyMapping] = None
    provider_budget_trace: Optional[ObjectiveAgentProviderBudgetTrace] = None

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    runtime_stop_reason: str = ""

    safe_to_continue: bool = False
    should_stop_runtime: bool = False
    should_block_trusted_state: bool = True
    retryable: bool = False

    provider_was_called: bool = False
    provider_disabled: bool = True

    # V5.30.1 intended behavior.
    uses_provider_result_envelope: bool = True
    maps_provider_safety: bool = True
    builds_budget_trace: bool = True
    provider_neutral_probe: bool = True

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
        payload = asdict(self)

        if self.provider_result is not None:
            payload["provider_result"] = self.provider_result.to_dict()

        if self.provider_safety_mapping is not None:
            payload["provider_safety_mapping"] = self.provider_safety_mapping.to_dict()

        if self.provider_budget_trace is not None:
            payload["provider_budget_trace"] = self.provider_budget_trace.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderProbeValidation:
    version: str
    is_valid: bool

    object_id: str = ""
    provider_mode: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _probe_mode_is_live(provider_mode: str) -> bool:
    return provider_mode in [
        OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
    ]


def build_provider_probe_request(
    *,
    request_id: str,
    provider_mode_config: ObjectiveAgentProviderModeConfig,
    prompt_snapshot: ObjectiveAgentProviderPromptSnapshot,
    live_probe_opt_in: bool = False,
    prompt_ref: str = "",
    output_ref: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderProbeRequest:
    config_validation = validate_provider_mode_config(provider_mode_config)
    snapshot_validation = validate_provider_prompt_snapshot(prompt_snapshot)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"provider_mode:{flag}"
            for flag in config_validation.warning_flags
        ],
        *[
            f"prompt_snapshot:{flag}"
            for flag in snapshot_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"provider_mode:{flag}"
            for flag in config_validation.blocking_flags
        ],
        *[
            f"prompt_snapshot:{flag}"
            for flag in snapshot_validation.blocking_flags
        ],
    ]

    if not _clean_text(request_id):
        merged_blocking_flags.append("missing_provider_probe_request_id")

    provider_mode = provider_mode_config.provider_mode
    disabled = provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED

    budget_available = provider_call_budget_available(
        provider_calls_allowed=provider_mode_config.provider_calls_allowed,
        max_provider_calls_per_step=provider_mode_config.max_provider_calls_per_step,
        max_provider_calls_per_loop=provider_mode_config.max_provider_calls_per_loop,
    )

    ready_for_deterministic_probe = bool(
        provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
        and provider_mode_config.deterministic_fixture_allowed
        and not provider_mode_config.provider_calls_allowed
        and not provider_mode_config.live_provider_allowed
        and not merged_blocking_flags
    )

    ready_for_live_probe = bool(
        _probe_mode_is_live(provider_mode)
        and live_probe_opt_in
        and provider_mode_config.provider_calls_allowed
        and provider_mode_config.live_provider_allowed
        and budget_available
        and not merged_blocking_flags
    )

    if _probe_mode_is_live(provider_mode) and not live_probe_opt_in:
        merged_blocking_flags.append("provider_probe_live_mode_requires_explicit_opt_in")

    built = not merged_blocking_flags

    if disabled:
        status = OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED
    elif built:
        status = OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_READY
    else:
        status = OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_BLOCKED

    return ObjectiveAgentProviderProbeRequest(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        built=built or disabled,
        request_id=_clean_text(request_id) or "provider_probe_request",
        request_kind=OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_KIND,
        status=status,
        provider_mode_config_id=provider_mode_config.config_id,
        provider_mode=provider_mode,
        provider_name=provider_mode_config.provider_name,
        model_name=provider_mode_config.model_name,
        prompt_snapshot_id=prompt_snapshot.snapshot_id,
        prompt_text=prompt_snapshot.prompt_text,
        prompt_ref=_clean_text(prompt_ref) or prompt_snapshot.snapshot_id,
        output_ref=_clean_text(output_ref) or prompt_snapshot.validation_contract_ref,
        objective_tree_id=prompt_snapshot.objective_tree_id,
        node_id=prompt_snapshot.node_id,
        node_label=prompt_snapshot.node_label,
        node_depth=prompt_snapshot.node_depth,
        node_path_labels=list(prompt_snapshot.node_path_labels),
        runtime_step_id=prompt_snapshot.runtime_step_id,
        loop_id=prompt_snapshot.loop_id,
        prompt_char_count=prompt_snapshot.prompt_char_count,
        context_char_count=prompt_snapshot.context_char_count,
        prompt_token_estimate=prompt_snapshot.prompt_token_estimate,
        max_output_chars=provider_mode_config.max_output_chars,
        timeout_ms=provider_mode_config.timeout_ms,
        max_provider_calls_per_step=provider_mode_config.max_provider_calls_per_step,
        max_provider_calls_per_loop=provider_mode_config.max_provider_calls_per_loop,
        provider_calls_allowed=provider_mode_config.provider_calls_allowed,
        live_provider_allowed=provider_mode_config.live_provider_allowed,
        deterministic_fixture_allowed=provider_mode_config.deterministic_fixture_allowed,
        live_probe_opt_in=bool(live_probe_opt_in),
        provider_call_budget_available=budget_available,
        ready_for_deterministic_probe=ready_for_deterministic_probe,
        ready_for_live_probe=ready_for_live_probe,
        provider_disabled=disabled,
        uses_provider_mode_config=True,
        uses_prompt_snapshot=True,
        records_probe_budget=True,
        records_prompt_size=True,
        records_node_depth_and_path=True,
        requires_explicit_live_opt_in=True,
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
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_probe_request(
    request: Optional[ObjectiveAgentProviderProbeRequest],
) -> ObjectiveAgentProviderProbeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if request is None:
        return ObjectiveAgentProviderProbeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_probe_request"],
        )

    if request.version != OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION:
        blocking_flags.append("invalid_provider_probe_request_version")

    if not _clean_text(request.request_id):
        blocking_flags.append("missing_provider_probe_request_id")

    if request.request_kind != OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_KIND:
        blocking_flags.append("invalid_provider_probe_request_kind")

    if not _clean_text(request.prompt_snapshot_id):
        blocking_flags.append("missing_provider_probe_prompt_snapshot_id")

    if not _clean_text(request.prompt_text):
        blocking_flags.append("missing_provider_probe_prompt_text")

    if not _clean_text(request.node_id):
        blocking_flags.append("missing_provider_probe_node_id")

    if not _clean_text(request.node_label):
        blocking_flags.append("missing_provider_probe_node_label")

    expected_budget_available = provider_call_budget_available(
        provider_calls_allowed=request.provider_calls_allowed,
        max_provider_calls_per_step=request.max_provider_calls_per_step,
        max_provider_calls_per_loop=request.max_provider_calls_per_loop,
    )

    if request.provider_call_budget_available != expected_budget_available:
        blocking_flags.append("provider_probe_call_budget_available_mismatch")

    if request.ready_for_live_probe and not request.live_probe_opt_in:
        blocking_flags.append("provider_probe_live_ready_requires_opt_in")

    if request.ready_for_live_probe and not request.provider_call_budget_available:
        blocking_flags.append("provider_probe_live_ready_requires_call_budget")

    if request.provider_disabled and request.ready_for_live_probe:
        blocking_flags.append("provider_disabled_probe_may_not_be_live_ready")

    if request.provider_disabled and request.ready_for_deterministic_probe:
        blocking_flags.append("provider_disabled_probe_may_not_be_deterministic_ready")

    if not request.uses_provider_mode_config:
        blocking_flags.append("provider_probe_must_use_provider_mode_config")

    if not request.uses_prompt_snapshot:
        blocking_flags.append("provider_probe_must_use_prompt_snapshot")

    if not request.records_probe_budget:
        blocking_flags.append("provider_probe_must_record_budget")

    if not request.records_prompt_size:
        blocking_flags.append("provider_probe_must_record_prompt_size")

    if not request.records_node_depth_and_path:
        blocking_flags.append("provider_probe_must_record_node_depth_and_path")

    if not request.requires_explicit_live_opt_in:
        blocking_flags.append("provider_probe_must_require_explicit_live_opt_in")

    if not request.provider_neutral_probe:
        blocking_flags.append("provider_probe_must_remain_provider_neutral")

    if request.calls_live_provider:
        blocking_flags.append("v5_30_1_provider_probe_may_not_call_live_provider")

    if request.executes_runtime_step:
        blocking_flags.append("v5_30_1_provider_probe_may_not_execute_runtime_step")

    if request.scans_runtime_state:
        blocking_flags.append("v5_30_1_provider_probe_may_not_scan_runtime_state")

    if request.plans_runtime_step:
        blocking_flags.append("v5_30_1_provider_probe_may_not_plan_runtime_step")

    if request.runs_runtime_loop:
        blocking_flags.append("v5_30_1_provider_probe_may_not_run_runtime_loop")

    if request.mutates_trusted_state:
        blocking_flags.append("v5_30_1_provider_probe_may_not_mutate_trusted_state")

    if request.creates_runtime_tasks:
        blocking_flags.append("v5_30_1_provider_probe_may_not_create_runtime_tasks")

    if request.mutates_runtime_topology:
        blocking_flags.append("v5_30_1_provider_probe_may_not_mutate_runtime_topology")

    if request.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_30_1_provider_probe_may_not_mutate_objective_tree_structure"
        )

    if request.recursive_execution_started:
        blocking_flags.append("v5_30_1_provider_probe_may_not_start_recursive_execution")

    if request.routes_or_controls_judgment:
        blocking_flags.append("v5_30_1_provider_probe_may_not_route_or_control_judgment")

    if request.organic_growth_enabled:
        blocking_flags.append("v5_30_1_provider_probe_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(request.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(request.blocking_flags),
    ]

    # Disabled probe requests are valid as safe disabled requests even though
    # they are not executable provider calls.
    is_valid = bool(
        not merged_blocking_flags
        or request.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REQUEST_STATUS_DISABLED
    )

    return ObjectiveAgentProviderProbeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        is_valid=is_valid,
        object_id=request.request_id,
        provider_mode=request.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def build_disabled_provider_probe_report(
    *,
    report_id: str,
    request: ObjectiveAgentProviderProbeRequest,
) -> ObjectiveAgentProviderProbeReport:
    provider_result = make_provider_disabled_result(
        result_id=f"{request.request_id}_provider_disabled_result",
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
    )

    safety_mapping = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id=f"{request.request_id}_provider_disabled_safety",
        metadata={
            "provider_probe_request_id": request.request_id,
        },
    )

    budget_trace = build_provider_budget_trace(
        trace_id=f"{request.request_id}_provider_disabled_budget_trace",
        provider_mode_config=None,
        prompt_snapshot=None,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
        blocking_flags=[],
        metadata={
            "provider_probe_request_id": request.request_id,
            "provider_probe_report_id": report_id,
            "provider_mode": request.provider_mode,
            "prompt_token_estimate": request.prompt_token_estimate,
        },
    )

    return ObjectiveAgentProviderProbeReport(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        completed=True,
        report_id=_clean_text(report_id) or "provider_probe_disabled_report",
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
        message="Provider probe completed as disabled; no provider call was made.",
    )


def validate_provider_probe_report(
    report: Optional[ObjectiveAgentProviderProbeReport],
) -> ObjectiveAgentProviderProbeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderProbeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_probe_report"],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION:
        blocking_flags.append("invalid_provider_probe_report_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_provider_probe_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND:
        blocking_flags.append("invalid_provider_probe_report_kind")

    if not _clean_text(report.request_id):
        blocking_flags.append("missing_provider_probe_report_request_id")

    result_validation = validate_provider_result(report.provider_result)
    safety_validation = validate_provider_safety_mapping(report.provider_safety_mapping)
    budget_validation = validate_provider_budget_trace(report.provider_budget_trace)

    warning_flags.extend(
        f"provider_result:{flag}"
        for flag in result_validation.warning_flags
    )
    warning_flags.extend(
        f"provider_safety:{flag}"
        for flag in safety_validation.warning_flags
    )
    warning_flags.extend(
        f"provider_budget_trace:{flag}"
        for flag in budget_validation.warning_flags
    )

    if report.provider_result is None:
        blocking_flags.append("provider_probe_report_missing_provider_result")

    if report.provider_safety_mapping is None:
        blocking_flags.append("provider_probe_report_missing_safety_mapping")

    if report.provider_budget_trace is None:
        warning_flags.append("provider_probe_report_missing_budget_trace")

    if not report.uses_provider_result_envelope:
        blocking_flags.append("provider_probe_report_must_use_provider_result_envelope")

    if not report.maps_provider_safety:
        blocking_flags.append("provider_probe_report_must_map_provider_safety")

    if not report.provider_neutral_probe:
        blocking_flags.append("provider_probe_report_must_remain_provider_neutral")

    if report.calls_live_provider:
        blocking_flags.append("v5_30_1_probe_report_may_not_call_live_provider")

    if report.executes_runtime_step:
        blocking_flags.append("v5_30_1_probe_report_may_not_execute_runtime_step")

    if report.scans_runtime_state:
        blocking_flags.append("v5_30_1_probe_report_may_not_scan_runtime_state")

    if report.plans_runtime_step:
        blocking_flags.append("v5_30_1_probe_report_may_not_plan_runtime_step")

    if report.runs_runtime_loop:
        blocking_flags.append("v5_30_1_probe_report_may_not_run_runtime_loop")

    if report.mutates_trusted_state:
        blocking_flags.append("v5_30_1_probe_report_may_not_mutate_trusted_state")

    if report.creates_runtime_tasks:
        blocking_flags.append("v5_30_1_probe_report_may_not_create_runtime_tasks")

    if report.mutates_runtime_topology:
        blocking_flags.append("v5_30_1_probe_report_may_not_mutate_runtime_topology")

    if report.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_30_1_probe_report_may_not_mutate_objective_tree_structure"
        )

    if report.recursive_execution_started:
        blocking_flags.append("v5_30_1_probe_report_may_not_start_recursive_execution")

    if report.routes_or_controls_judgment:
        blocking_flags.append("v5_30_1_probe_report_may_not_route_or_control_judgment")

    if report.organic_growth_enabled:
        blocking_flags.append("v5_30_1_probe_report_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(report.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(report.blocking_flags),
    ]

    # Disabled reports intentionally carry invalid/blocked provider-result
    # semantics, but the report itself is valid if it safely did not call.
    is_valid_disabled_report = bool(
        report.status == OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_STATUS_DISABLED
        and report.provider_result_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
        and report.provider_safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
        and not report.provider_was_called
        and not report.calls_live_provider
    )

    is_valid = bool(
        not merged_blocking_flags
        or is_valid_disabled_report
    )

    return ObjectiveAgentProviderProbeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        is_valid=is_valid,
        object_id=report.report_id,
        provider_mode=report.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_probe_boundary_summary() -> list[str]:
    return [
        "V5.30.1 defines a provider-neutral probe request/report contract.",
        "It converts provider mode config and prompt snapshot into an inspectable provider probe request.",
        "It supports provider_disabled, deterministic, live_ollama, and external provider modes.",
        "It requires explicit live opt-in before a live probe can be ready.",
        "It records provider call budget, timeout, max output chars, prompt size, and rough token estimate.",
        "It records ObjectiveTree node id, label, depth, and path labels.",
        "It can produce a disabled provider probe report without making a provider call.",
        "It uses ProviderResult envelopes for provider-shaped probe outcomes.",
        "It maps provider results through provider safety mapping.",
        "It can attach provider budget trace metadata.",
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


def format_provider_probe_request(request: ObjectiveAgentProviderProbeRequest) -> str:
    validation = validate_provider_probe_request(request)

    lines = [
        "OBJECTIVE AGENT PROVIDER PROBE REQUEST",
        "======================================",
        f"Version: {request.version}",
        f"Built: {request.built}",
        f"Status: {request.status}",
        f"Request id: {request.request_id}",
        "",
        "Provider:",
        f"- Mode: {request.provider_mode}",
        f"- Config id: {request.provider_mode_config_id}",
        f"- Provider: {request.provider_name or 'none'}",
        f"- Model: {request.model_name or 'none'}",
        f"- Provider disabled: {request.provider_disabled}",
        f"- Deterministic ready: {request.ready_for_deterministic_probe}",
        f"- Live ready: {request.ready_for_live_probe}",
        f"- Live opt-in: {request.live_probe_opt_in}",
        "",
        "Prompt:",
        f"- Snapshot id: {request.prompt_snapshot_id}",
        f"- Prompt chars: {request.prompt_char_count}",
        f"- Context chars: {request.context_char_count}",
        f"- Rough token estimate: {request.prompt_token_estimate}",
        "",
        "Budget:",
        f"- Calls allowed: {request.provider_calls_allowed}",
        f"- Live allowed: {request.live_provider_allowed}",
        f"- Call budget available: {request.provider_call_budget_available}",
        f"- Max output chars: {request.max_output_chars}",
        f"- Timeout ms: {request.timeout_ms}",
        f"- Max calls per step: {request.max_provider_calls_per_step}",
        f"- Max calls per loop: {request.max_provider_calls_per_loop}",
        "",
        "Node:",
        f"- Tree id: {request.objective_tree_id or 'none'}",
        f"- Node id: {request.node_id}",
        f"- Label: {request.node_label}",
        f"- Depth: {request.node_depth}",
        f"- Path labels: {' > '.join(request.node_path_labels) if request.node_path_labels else 'none'}",
        "",
        "Protected boundaries:",
        f"- Calls live provider: {request.calls_live_provider}",
        f"- Executes runtime step: {request.executes_runtime_step}",
        f"- Runs runtime loop: {request.runs_runtime_loop}",
        f"- Mutates trusted state: {request.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {request.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {request.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {request.mutates_objective_tree_structure}",
        f"- Routes/controls Judgment: {request.routes_or_controls_judgment}",
        f"- Organic growth enabled: {request.organic_growth_enabled}",
    ]

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()


def format_provider_probe_report(report: ObjectiveAgentProviderProbeReport) -> str:
    validation = validate_provider_probe_report(report)

    lines = [
        "OBJECTIVE AGENT PROVIDER PROBE REPORT",
        "=====================================",
        f"Version: {report.version}",
        f"Completed: {report.completed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        f"Request id: {report.request_id}",
        "",
        "Provider:",
        f"- Mode: {report.provider_mode}",
        f"- Provider: {report.provider_name or 'none'}",
        f"- Model: {report.model_name or 'none'}",
        f"- Provider disabled: {report.provider_disabled}",
        f"- Provider was called: {report.provider_was_called}",
        "",
        "Provider result:",
        f"- Result id: {report.provider_result_id or 'none'}",
        f"- Result status: {report.provider_result_status or 'none'}",
        "",
        "Safety:",
        f"- Safety reason: {report.provider_safety_reason or 'none'}",
        f"- Runtime stop reason: {report.runtime_stop_reason or 'none'}",
        f"- Safe to continue: {report.safe_to_continue}",
        f"- Should stop runtime: {report.should_stop_runtime}",
        f"- Should block trusted state: {report.should_block_trusted_state}",
        f"- Retryable: {report.retryable}",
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

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()