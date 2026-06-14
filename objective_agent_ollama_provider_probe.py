from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from objective_agent_provider_budget_trace import (
    build_provider_budget_trace,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    ObjectiveAgentProviderModeConfig,
    validate_provider_mode_config,
)
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    ObjectiveAgentProviderProbeReport,
    ObjectiveAgentProviderProbeRequest,
    validate_provider_probe_request,
    validate_provider_probe_report,
)
from objective_agent_provider_prompt_snapshot import (
    ObjectiveAgentProviderPromptSnapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    make_provider_empty_result,
    make_provider_malformed_result,
    make_provider_success_result,
    make_provider_timeout_result,
    make_provider_unavailable_result,
)
from objective_agent_provider_safety import (
    map_provider_result_to_safety,
)


# ============================================================
# PROJECT CRANKSHAFT V5.30.4
# OLLAMA PROVIDER PROBE ADAPTER CONTRACT
# ============================================================
#
# What this module does:
# - Defines an Ollama-shaped provider probe adapter.
# - Uses an injected transport callable so normal tests do not perform network I/O.
# - Converts transport success/failure into ProviderResult envelopes.
# - Maps ProviderResult through provider safety.
# - Builds provider budget trace.
# - Returns a provider-neutral ProviderProbeReport.
#
# Boundary:
# - Adapter/probe only.
# - Normal tests use fake transport, not real Ollama.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state by default.


OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION = (
    "v5_30_4_ollama_provider_probe_adapter"
)

OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_KIND = (
    "objective_agent_ollama_provider_probe_adapter"
)

OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED = (
    "ollama_provider_probe_completed"
)
OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED = (
    "ollama_provider_probe_blocked"
)


OllamaProbeTransport = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class ObjectiveAgentOllamaProviderProbeAdapterConfig:
    version: str
    config_id: str
    config_kind: str

    base_url: str = "http://localhost:11434"
    endpoint: str = "/api/generate"
    model_name: str = ""
    timeout_ms: int = 120000
    max_output_chars: int = 4000

    stream: bool = False
    request_format: str = ""

    explicit_live_opt_in: bool = False
    allow_real_network_transport: bool = False

    # V5.30.4 intended behavior.
    requires_injected_transport: bool = True
    returns_provider_result_envelope: bool = True
    maps_provider_safety: bool = True
    builds_budget_trace: bool = True
    provider_neutral_probe_report: bool = True

    # Protected boundaries.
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
class ObjectiveAgentOllamaProviderProbeValidation:
    version: str
    is_valid: bool

    object_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _non_negative_int(value: Any) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def make_ollama_provider_probe_adapter_config(
    *,
    config_id: str = "ollama_provider_probe_adapter_config",
    base_url: str = "http://localhost:11434",
    endpoint: str = "/api/generate",
    model_name: str = "",
    timeout_ms: int = 120000,
    max_output_chars: int = 4000,
    stream: bool = False,
    request_format: str = "",
    explicit_live_opt_in: bool = False,
    allow_real_network_transport: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentOllamaProviderProbeAdapterConfig:
    return ObjectiveAgentOllamaProviderProbeAdapterConfig(
        version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
        config_id=_clean_text(config_id) or "ollama_provider_probe_adapter_config",
        config_kind=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_KIND,
        base_url=_clean_text(base_url) or "http://localhost:11434",
        endpoint=_clean_text(endpoint) or "/api/generate",
        model_name=_clean_text(model_name),
        timeout_ms=_non_negative_int(timeout_ms),
        max_output_chars=_non_negative_int(max_output_chars),
        stream=bool(stream),
        request_format=_clean_text(request_format),
        explicit_live_opt_in=bool(explicit_live_opt_in),
        allow_real_network_transport=bool(allow_real_network_transport),
        requires_injected_transport=True,
        returns_provider_result_envelope=True,
        maps_provider_safety=True,
        builds_budget_trace=True,
        provider_neutral_probe_report=True,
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
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
        metadata=dict(metadata or {}),
    )


def validate_ollama_provider_probe_adapter_config(
    config: Optional[ObjectiveAgentOllamaProviderProbeAdapterConfig],
) -> ObjectiveAgentOllamaProviderProbeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if config is None:
        return ObjectiveAgentOllamaProviderProbeValidation(
            version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_ollama_provider_probe_adapter_config"],
        )

    if config.version != OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION:
        blocking_flags.append("invalid_ollama_provider_probe_adapter_version")

    if not _clean_text(config.config_id):
        blocking_flags.append("missing_ollama_provider_probe_adapter_config_id")

    if config.config_kind != OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_KIND:
        blocking_flags.append("invalid_ollama_provider_probe_adapter_kind")

    if not _clean_text(config.model_name):
        blocking_flags.append("missing_ollama_provider_probe_model_name")

    if config.timeout_ms < 1:
        blocking_flags.append("ollama_provider_probe_timeout_required")

    if config.max_output_chars < 1:
        blocking_flags.append("ollama_provider_probe_max_output_chars_required")

    if not config.explicit_live_opt_in:
        blocking_flags.append("ollama_provider_probe_requires_explicit_live_opt_in")

    if not config.requires_injected_transport:
        blocking_flags.append("ollama_provider_probe_must_require_injected_transport")

    if not config.returns_provider_result_envelope:
        blocking_flags.append("ollama_provider_probe_must_return_provider_result_envelope")

    if not config.maps_provider_safety:
        blocking_flags.append("ollama_provider_probe_must_map_provider_safety")

    if not config.builds_budget_trace:
        blocking_flags.append("ollama_provider_probe_must_build_budget_trace")

    if not config.provider_neutral_probe_report:
        blocking_flags.append("ollama_provider_probe_must_return_provider_neutral_report")

    if config.executes_runtime_step:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_execute_runtime_step")

    if config.scans_runtime_state:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_scan_runtime_state")

    if config.plans_runtime_step:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_plan_runtime_step")

    if config.runs_runtime_loop:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_run_runtime_loop")

    if config.mutates_trusted_state:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_mutate_trusted_state")

    if config.creates_runtime_tasks:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_create_runtime_tasks")

    if config.mutates_runtime_topology:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_mutate_runtime_topology")

    if config.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_30_4_ollama_probe_may_not_mutate_objective_tree_structure"
        )

    if config.recursive_execution_started:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_start_recursive_execution")

    if config.routes_or_controls_judgment:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_route_or_control_judgment")

    if config.organic_growth_enabled:
        blocking_flags.append("v5_30_4_ollama_probe_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(config.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(config.blocking_flags),
    ]

    return ObjectiveAgentOllamaProviderProbeValidation(
        version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=config.config_id,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def build_ollama_generate_payload(
    *,
    request: ObjectiveAgentProviderProbeRequest,
    adapter_config: ObjectiveAgentOllamaProviderProbeAdapterConfig,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "model": adapter_config.model_name or request.model_name,
        "prompt": request.prompt_text,
        "stream": adapter_config.stream,
    }

    if adapter_config.request_format:
        payload["format"] = adapter_config.request_format

    return payload


def _provider_result_from_transport_response(
    *,
    request: ObjectiveAgentProviderProbeRequest,
    adapter_config: ObjectiveAgentOllamaProviderProbeAdapterConfig,
    response: dict[str, Any],
) -> Any:
    status = _clean_text(response.get("status")) or OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    elapsed_ms = _non_negative_int(response.get("elapsed_ms", 0))
    raw_output = str(response.get("raw_output", ""))

    if status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT:
        return make_provider_timeout_result(
            result_id=f"{request.request_id}_ollama_timeout_result",
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            elapsed_ms=elapsed_ms or adapter_config.timeout_ms,
        )

    if status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE:
        return make_provider_unavailable_result(
            result_id=f"{request.request_id}_ollama_unavailable_result",
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            error_message=_clean_text(response.get("error_message")) or "Ollama provider unavailable.",
            elapsed_ms=elapsed_ms,
        )

    if status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY:
        return make_provider_empty_result(
            result_id=f"{request.request_id}_ollama_empty_result",
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            elapsed_ms=elapsed_ms,
        )

    if status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED:
        return make_provider_malformed_result(
            result_id=f"{request.request_id}_ollama_malformed_result",
            raw_output=raw_output,
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            elapsed_ms=elapsed_ms,
        )

    text = _clean_text(response.get("text") or response.get("response"))

    if not text:
        return make_provider_empty_result(
            result_id=f"{request.request_id}_ollama_empty_result",
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            elapsed_ms=elapsed_ms,
        )

    if adapter_config.max_output_chars and len(text) > adapter_config.max_output_chars:
        text = text[: adapter_config.max_output_chars]

    return make_provider_success_result(
        result_id=f"{request.request_id}_ollama_success_result",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        provider_name="ollama",
        model_name=adapter_config.model_name or request.model_name,
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
        text=text,
        structured_payload=dict(response.get("structured_payload") or {}),
        raw_output=raw_output or text,
        elapsed_ms=elapsed_ms,
        validation_passed=bool(response.get("validation_passed", True)),
        trusted_state_update_allowed=bool(
            response.get("trusted_state_update_allowed", False)
        ),
        provider_was_called=True,
        warning_flags=list(response.get("warning_flags") or []),
        metadata={
            "ollama_adapter_config_id": adapter_config.config_id,
            "fake_transport": bool(response.get("fake_transport", False)),
        },
    )


def run_ollama_provider_probe_with_transport(
    *,
    report_id: str,
    request: ObjectiveAgentProviderProbeRequest,
    provider_mode_config: ObjectiveAgentProviderModeConfig,
    prompt_snapshot: ObjectiveAgentProviderPromptSnapshot,
    adapter_config: ObjectiveAgentOllamaProviderProbeAdapterConfig,
    transport: Optional[OllamaProbeTransport],
) -> ObjectiveAgentProviderProbeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    request_validation = validate_provider_probe_request(request)
    provider_mode_validation = validate_provider_mode_config(provider_mode_config)
    prompt_validation = validate_provider_prompt_snapshot(prompt_snapshot)
    adapter_validation = validate_ollama_provider_probe_adapter_config(adapter_config)

    warning_flags.extend(f"request:{flag}" for flag in request_validation.warning_flags)
    warning_flags.extend(f"provider_mode:{flag}" for flag in provider_mode_validation.warning_flags)
    warning_flags.extend(f"prompt:{flag}" for flag in prompt_validation.warning_flags)
    warning_flags.extend(f"adapter:{flag}" for flag in adapter_validation.warning_flags)

    blocking_flags.extend(f"request:{flag}" for flag in request_validation.blocking_flags)
    blocking_flags.extend(f"provider_mode:{flag}" for flag in provider_mode_validation.blocking_flags)
    blocking_flags.extend(f"prompt:{flag}" for flag in prompt_validation.blocking_flags)
    blocking_flags.extend(f"adapter:{flag}" for flag in adapter_validation.blocking_flags)

    if request.provider_mode != OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA:
        blocking_flags.append("ollama_provider_probe_requires_live_ollama_request")

    if not request.ready_for_live_probe:
        blocking_flags.append("ollama_provider_probe_request_not_live_ready")

    if transport is None:
        blocking_flags.append("ollama_provider_probe_missing_transport")

    if blocking_flags:
        provider_result = make_provider_unavailable_result(
            result_id=f"{request.request_id}_ollama_probe_blocked_result",
            provider_name="ollama",
            model_name=adapter_config.model_name or request.model_name,
            prompt_ref=request.prompt_ref,
            output_ref=request.output_ref,
            error_message="Ollama provider probe blocked before transport call.",
            elapsed_ms=0,
        )
    else:
        payload = build_ollama_generate_payload(
            request=request,
            adapter_config=adapter_config,
        )

        try:
            transport_response = transport(payload) if transport is not None else {}
        except TimeoutError:
            transport_response = {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
                "elapsed_ms": adapter_config.timeout_ms,
                "raw_output": "",
            }
        except Exception as exc:
            transport_response = {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
                "error_message": str(exc),
                "elapsed_ms": 0,
                "raw_output": "",
            }

        provider_result = _provider_result_from_transport_response(
            request=request,
            adapter_config=adapter_config,
            response=transport_response,
        )

    safety_mapping = map_provider_result_to_safety(
        provider_result=provider_result,
        mapping_id=f"{request.request_id}_ollama_provider_safety",
        metadata={
            "provider_probe_request_id": request.request_id,
            "ollama_adapter_config_id": adapter_config.config_id,
        },
    )

    budget_trace = build_provider_budget_trace(
        trace_id=f"{request.request_id}_ollama_provider_budget_trace",
        provider_mode_config=provider_mode_config,
        prompt_snapshot=prompt_snapshot,
        provider_result=provider_result,
        provider_safety_mapping=safety_mapping,
        prompt_ref=request.prompt_ref,
        output_ref=request.output_ref,
        metadata={
            "provider_probe_request_id": request.request_id,
            "provider_probe_report_id": report_id,
            "ollama_adapter_config_id": adapter_config.config_id,
        },
    )

    budget_validation = validate_provider_budget_trace(budget_trace)

    warning_flags.extend(f"budget:{flag}" for flag in budget_validation.warning_flags)

    completed = bool(
        not blocking_flags
        and provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and safety_mapping.safe_to_continue
        and budget_validation.is_valid
    )

    return ObjectiveAgentProviderProbeReport(
        version=OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
        completed=completed,
        report_id=_clean_text(report_id) or "ollama_provider_probe_report",
        report_kind=OBJECTIVE_AGENT_PROVIDER_PROBE_REPORT_KIND,
        status=(
            OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_COMPLETED
            if completed
            else OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_STATUS_BLOCKED
        ),
        request_id=request.request_id,
        provider_mode=request.provider_mode,
        provider_name="ollama",
        model_name=adapter_config.model_name or request.model_name,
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
        provider_was_called=provider_result.provider_was_called,
        provider_disabled=False,
        uses_provider_result_envelope=True,
        maps_provider_safety=True,
        builds_budget_trace=True,
        provider_neutral_probe=True,
        # This means no direct runtime call occurred. The provider result
        # records whether the injected transport was invoked.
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
            "Ollama provider probe adapter completed through injected transport."
            if completed
            else "Ollama provider probe adapter was blocked or returned a safe failure."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "ollama_adapter_config_id": adapter_config.config_id,
            "allow_real_network_transport": adapter_config.allow_real_network_transport,
        },
    )


def validate_ollama_provider_probe_report(
    report: Optional[ObjectiveAgentProviderProbeReport],
) -> ObjectiveAgentOllamaProviderProbeValidation:
    base_validation = validate_provider_probe_report(report)

    blocking_flags = list(base_validation.blocking_flags)
    warning_flags = list(base_validation.warning_flags)

    if report is None:
        return ObjectiveAgentOllamaProviderProbeValidation(
            version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
            is_valid=False,
            blocking_flags=["missing_ollama_provider_probe_report"],
        )

    if report.provider_mode != OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA:
        blocking_flags.append("ollama_provider_probe_report_requires_live_ollama_mode")

    if report.calls_live_provider:
        blocking_flags.append("ollama_provider_probe_report_may_not_mark_runtime_live_call")

    if report.executes_runtime_step:
        blocking_flags.append("ollama_provider_probe_report_may_not_execute_runtime_step")

    if report.runs_runtime_loop:
        blocking_flags.append("ollama_provider_probe_report_may_not_run_runtime_loop")

    if report.mutates_trusted_state:
        blocking_flags.append("ollama_provider_probe_report_may_not_mutate_trusted_state")

    merged_blocking_flags = [
        *blocking_flags,
        *list(report.blocking_flags),
    ]

    merged_warning_flags = [
        *warning_flags,
        *list(report.warning_flags),
    ]

    return ObjectiveAgentOllamaProviderProbeValidation(
        version=OBJECTIVE_AGENT_OLLAMA_PROVIDER_PROBE_VERSION,
        is_valid=not merged_blocking_flags,
        object_id=report.report_id,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_ollama_provider_probe_boundary_summary() -> list[str]:
    return [
        "V5.30.4 defines an Ollama-shaped provider probe adapter.",
        "It uses an injected transport callable so smoke tests do not perform real network I/O.",
        "It builds an Ollama /api/generate style payload with model, prompt, optional format, and stream false.",
        "It converts transport success into a ProviderResult success envelope.",
        "It converts timeout, unavailable, empty, and malformed transport outcomes into ProviderResult failure envelopes.",
        "It maps ProviderResult through provider safety mapping.",
        "It builds provider budget trace metadata.",
        "It returns a provider-neutral ProviderProbeReport.",
        "It requires explicit live opt-in before the probe request can be live-ready.",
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