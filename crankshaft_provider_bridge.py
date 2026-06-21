from __future__ import annotations

import json
import socket
import time
import urllib.error
import urllib.request
from dataclasses import MISSING, asdict, dataclass, field, fields, is_dataclass, replace
from typing import Any, Callable, Optional

from crankshaft_ollama_config import (
    CRANKSHAFT_OLLAMA_DEFAULT_MODEL,
    CrankshaftOllamaConfig,
    check_ollama_model_available,
    make_default_ollama_config,
    validate_ollama_config,
)
from objective_agent_provider_probe import (
    build_provider_probe_request,
)
from objective_agent_ollama_provider_probe import (
    make_ollama_provider_probe_adapter_config,
    run_ollama_provider_probe_with_transport,
    validate_ollama_provider_probe_report,
)
from objective_agent_provider_modes import make_live_ollama_provider_mode_config
from objective_agent_provider_probe import (
    OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION,
    ObjectiveAgentProviderProbeRequest,
)
from objective_agent_provider_prompt_snapshot import (
    build_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    ObjectiveAgentProviderResult,
    make_provider_disabled_result,
    make_provider_malformed_result,
    make_provider_timeout_result,
    make_provider_unavailable_result,
    validate_provider_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.44.2
# PROVIDER BRIDGE
# ============================================================
#
# What this module does:
# - Provides the single Crankshaft entry point for future live provider calls.
# - Accepts prompt text, Ollama config, optional context, and optional transports.
# - Checks the config enabled flag before any live path can run.
# - Checks model availability before attempting a live generate call.
# - Calls the existing Ollama provider probe adapter.
# - Returns a bridge-level result that contains the provider result envelope.
#
# Boundary:
# - Provider bridge only.
# - No UI dependency.
# - Does not wire agents to Ollama.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


CRANKSHAFT_PROVIDER_BRIDGE_VERSION = "v5_44_2_provider_bridge"
CRANKSHAFT_PROVIDER_BRIDGE_KIND = "crankshaft_provider_bridge"

CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_TIMEOUT = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_EMPTY = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED = OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED
CRANKSHAFT_PROVIDER_BRIDGE_STATUS_BLOCKED = "blocked"

CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_PROMPT_REF = "crankshaft_provider_bridge_prompt"
CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_OUTPUT_REF = "crankshaft_provider_bridge_output"
CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_OUTPUT_REF = "crankshaft_provider_bridge_output"

# V5.76: Inter-call gap — minimum sleep between successful provider calls.
# Gives the GPU breathing room on long runs. Unconditional for live provider calls.
CRANKSHAFT_PROVIDER_INTER_CALL_GAP_SECONDS: float = 1.5
CRANKSHAFT_PROVIDER_INTER_CALL_GAP_ENABLED: bool = True

# V5.76: Retry policy for provider call failures.
CRANKSHAFT_PROVIDER_MAX_RETRIES: int = 2
CRANKSHAFT_PROVIDER_RETRY_BACKOFF_SECONDS: list[float] = [5.0, 10.0]
CRANKSHAFT_PROVIDER_RETRY_ON_STATUSES: set[str] = {
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
}

ProviderGenerateTransport = Callable[[dict[str, Any]], dict[str, Any]]
ProviderGenerateTransport = Callable[[dict[str, Any]], dict[str, Any]]
ProviderModelCheckTransport = Callable[[str, float], dict[str, Any]]


@dataclass(frozen=True)
class CrankshaftProviderBridgeResult:
    version: str
    result_kind: str
    status: str

    prompt_ref: str
    output_ref: str

    provider_result: ObjectiveAgentProviderResult
    provider_probe_report: Any = None

    response_text: str = ""
    live_provider_used: bool = False
    provider_result_valid: bool = False
    provider_probe_valid: bool = False

    model_check_connected: bool = False
    model_available: bool = False

    # V5.44.2 intended behavior.
    uses_existing_ollama_probe_infrastructure: bool = True
    returns_provider_result_envelope: bool = True
    handles_disabled_path: bool = True
    handles_unavailable_path: bool = True
    handles_timeout_path: bool = True
    handles_malformed_path: bool = True
    single_future_entrypoint: bool = True

    # Protected boundaries.
    ui_dependency: bool = False
    wires_agent_decision_points: bool = False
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
        payload = asdict(self)

        if self.provider_result is not None and hasattr(self.provider_result, "to_dict"):
            payload["provider_result"] = self.provider_result.to_dict()

        if (
            self.provider_probe_report is not None
            and hasattr(self.provider_probe_report, "to_dict")
        ):
            payload["provider_probe_report"] = self.provider_probe_report.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_int(value: Any) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0
    
def _safe_float(value: Any, fallback: float = 0.0) -> float:
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError):
        return max(0.0, float(fallback))


def _active_inter_call_gap_seconds(config: CrankshaftOllamaConfig) -> float:
    return _safe_float(
        getattr(config, "inter_call_gap_seconds", CRANKSHAFT_PROVIDER_INTER_CALL_GAP_SECONDS),
        CRANKSHAFT_PROVIDER_INTER_CALL_GAP_SECONDS,
    )


def _active_inter_call_gap_enabled(config: CrankshaftOllamaConfig) -> bool:
    return bool(
        getattr(config, "inter_call_gap_enabled", CRANKSHAFT_PROVIDER_INTER_CALL_GAP_ENABLED)
    )


def _active_max_retries(config: CrankshaftOllamaConfig) -> int:
    try:
        return max(0, int(getattr(config, "max_retries", CRANKSHAFT_PROVIDER_MAX_RETRIES)))
    except (TypeError, ValueError):
        return CRANKSHAFT_PROVIDER_MAX_RETRIES


def _active_retry_backoff_seconds(config: CrankshaftOllamaConfig) -> list[float]:
    raw_backoffs = getattr(
        config,
        "retry_backoff_seconds",
        tuple(CRANKSHAFT_PROVIDER_RETRY_BACKOFF_SECONDS),
    )

    try:
        backoffs = list(raw_backoffs or [])
    except TypeError:
        backoffs = []

    cleaned = [_safe_float(item, 0.0) for item in backoffs]

    return cleaned or list(CRANKSHAFT_PROVIDER_RETRY_BACKOFF_SECONDS)


def _retry_backoff_for_attempt(backoffs: list[float], retry_index: int) -> float:
    if not backoffs:
        return 0.0

    if retry_index < len(backoffs):
        return backoffs[retry_index]

    return backoffs[-1]

def _result_status(provider_result: Optional[ObjectiveAgentProviderResult]) -> str:
    return _clean_text(getattr(provider_result, "status", "")) or (
        CRANKSHAFT_PROVIDER_BRIDGE_STATUS_BLOCKED
    )


def _provider_validation_is_valid(provider_result: ObjectiveAgentProviderResult) -> bool:
    try:
        validation = validate_provider_result(provider_result)
        return bool(validation.is_valid)
    except Exception:
        return False


def _make_bridge_result(
    *,
    status: str,
    prompt_ref: str,
    output_ref: str,
    provider_result: ObjectiveAgentProviderResult,
    provider_probe_report: Any = None,
    response_text: str = "",
    live_provider_used: bool = False,
    model_check_connected: bool = False,
    model_available: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftProviderBridgeResult:
    provider_result_valid = _provider_validation_is_valid(provider_result)

    probe_valid = False
    if provider_probe_report is not None:
        try:
            probe_valid = validate_ollama_provider_probe_report(
                provider_probe_report
            ).is_valid
        except Exception:
            probe_valid = False

    return CrankshaftProviderBridgeResult(
        version=CRANKSHAFT_PROVIDER_BRIDGE_VERSION,
        result_kind=CRANKSHAFT_PROVIDER_BRIDGE_KIND,
        status=_clean_text(status) or _result_status(provider_result),
        prompt_ref=_clean_text(prompt_ref),
        output_ref=_clean_text(output_ref),
        provider_result=provider_result,
        provider_probe_report=provider_probe_report,
        response_text=_clean_text(response_text),
        live_provider_used=bool(live_provider_used),
        provider_result_valid=provider_result_valid,
        provider_probe_valid=probe_valid,
        model_check_connected=bool(model_check_connected),
        model_available=bool(model_available),
        uses_existing_ollama_probe_infrastructure=True,
        returns_provider_result_envelope=True,
        handles_disabled_path=True,
        handles_unavailable_path=True,
        handles_timeout_path=True,
        handles_malformed_path=True,
        single_future_entrypoint=True,
        ui_dependency=False,
        wires_agent_decision_points=False,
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


def _fallback_value_for_field(field_name: str) -> Any:
    lowered = field_name.lower()

    if lowered in {"version"}:
        return OBJECTIVE_AGENT_PROVIDER_PROBE_VERSION

    if lowered in {"request_id", "probe_request_id"}:
        return "crankshaft_provider_bridge_probe_request"

    if lowered in {"request_kind", "kind"}:
        return "objective_agent_provider_probe_request"

    if lowered in {"provider_mode"}:
        return OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA

    if lowered in {"provider_name"}:
        return "ollama"

    if lowered in {"model_name", "model"}:
        return CRANKSHAFT_OLLAMA_DEFAULT_MODEL

    if lowered in {"prompt_text", "prompt", "user_prompt"}:
        return "Project Crankshaft provider bridge probe."

    if lowered in {"prompt_ref"}:
        return CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_PROMPT_REF

    if lowered in {"output_ref"}:
        return CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_OUTPUT_REF

    if lowered in {"ready_for_live_probe"}:
        return True

    if lowered.startswith("ready"):
        return True

    if lowered.startswith("uses_") or lowered.startswith("requires_"):
        return True

    if lowered.startswith("calls_") or lowered.startswith("mutates_"):
        return False

    if lowered.startswith("creates_") or lowered.startswith("routes_"):
        return False

    if lowered.endswith("_count") or lowered.endswith("_ms"):
        return 0

    if lowered.endswith("_flags") or lowered.endswith("_refs"):
        return []

    if lowered in {"metadata", "context_payload", "structured_payload"}:
        return {}

    return ""


def _build_dataclass_instance(cls: Any, values: dict[str, Any]) -> Any:
    if not is_dataclass(cls):
        raise TypeError(f"{cls!r} is not a dataclass")

    kwargs: dict[str, Any] = {}

    for field_info in fields(cls):
        name = field_info.name

        if name in values:
            kwargs[name] = values[name]
            continue

        if field_info.default is not MISSING:
            continue

        if field_info.default_factory is not MISSING:  # type: ignore[attr-defined]
            continue

        kwargs[name] = _fallback_value_for_field(name)

    return cls(**kwargs)


def _make_probe_request(
    *,
    prompt: str,
    config: CrankshaftOllamaConfig,
    provider_mode_config: Any,
    prompt_snapshot: Any,
    prompt_ref: str,
    output_ref: str,
    context: Optional[dict[str, Any]] = None,
):
    return build_provider_probe_request(
        request_id="crankshaft_provider_bridge_probe_request",
        provider_mode_config=provider_mode_config,
        prompt_snapshot=prompt_snapshot,
        live_probe_opt_in=True,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        metadata={
            "created_by": CRANKSHAFT_PROVIDER_BRIDGE_VERSION,
            "bridge_prompt_ref": prompt_ref,
            "bridge_output_ref": output_ref,
            "model": config.model,
            "context": dict(context or {}),
        },
    )


def _make_prompt_snapshot(
    *,
    prompt: str,
    config: CrankshaftOllamaConfig,
    provider_mode_config: Any,
    prompt_ref: str,
    context: Optional[dict[str, Any]] = None,
):
    return build_provider_prompt_snapshot(
        snapshot_id=f"{prompt_ref}_snapshot",
        prompt_text=prompt,
        prompt_purpose="V5.44.2 Crankshaft provider bridge probe prompt.",
        provider_mode_config=provider_mode_config,
        objective_tree_id=_clean_text(
            (context or {}).get("objective_tree_id")
        ) or "crankshaft_provider_bridge_tree",
        node_id=_clean_text(
            (context or {}).get("node_id")
        ) or "crankshaft_provider_bridge_node",
        node_label=_clean_text(
            (context or {}).get("node_label")
        ) or "Crankshaft Provider Bridge",
        node_depth=_safe_int((context or {}).get("node_depth")),
        node_path=list((context or {}).get("node_path") or []),
        node_path_labels=list((context or {}).get("node_path_labels") or []),
        context_summary=_clean_text(
            (context or {}).get("context_summary")
        ) or "Provider bridge isolated probe context.",
        constraints_summary=(
            "Return provider text only. Do not mutate state. "
            "Do not create runtime tasks. Do not alter ObjectiveTree structure."
        ),
        expected_output_shape="Plain text provider response.",
        validation_contract_ref="v5_44_2_provider_bridge_validation",
        trace_id="v5_44_2_provider_bridge_trace",
        runtime_step_id="v5_44_2_provider_bridge_no_runtime_step",
        loop_id="v5_44_2_provider_bridge_no_loop",
        metadata={
            "created_by": CRANKSHAFT_PROVIDER_BRIDGE_VERSION,
            "bridge_prompt_ref": prompt_ref,
            "model": config.model,
            "v5_45_agent_wiring_remains_closed": True,
        },
    )


def _default_generate_transport_for_config(
    config: CrankshaftOllamaConfig,
) -> ProviderGenerateTransport:
    def _transport(payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            url=f"{config.host}/api/generate",
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
        )

        t_start = time.perf_counter()
        with urllib.request.urlopen(
            request,
            timeout=config.timeout_seconds,
        ) as response:
            raw_bytes = response.read()
        elapsed_ms = int((time.perf_counter() - t_start) * 1000)

        raw_text = raw_bytes.decode("utf-8", errors="replace")

        try:
            parsed = json.loads(raw_text)
        except json.JSONDecodeError:
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
                "raw_output": raw_text,
                "elapsed_ms": elapsed_ms,
                "v5_76_elapsed_ms_is_actual": True,
            }

        if not isinstance(parsed, dict):
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
                "raw_output": raw_text,
                "elapsed_ms": elapsed_ms,
                "v5_76_elapsed_ms_is_actual": True,
            }

        return {
            "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
            "response": parsed.get("response", ""),
            "raw_output": raw_text,
            "structured_payload": parsed,
            "elapsed_ms": elapsed_ms,
            "v5_76_elapsed_ms_is_actual": True,
        }

    return _transport


def _safe_generate_transport(
    *,
    config: CrankshaftOllamaConfig,
    transport: Optional[ProviderGenerateTransport],
) -> ProviderGenerateTransport:
    active_transport = transport or _default_generate_transport_for_config(config)

    def _transport(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = active_transport(payload)
        except TimeoutError:
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
                "elapsed_ms": config.timeout_ms,
                "raw_output": "",
            }
        except socket.timeout:
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
                "elapsed_ms": config.timeout_ms,
                "raw_output": "",
            }
        except urllib.error.URLError as exc:
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
                "error_message": f"Ollama unavailable: {getattr(exc, 'reason', exc)}",
                "elapsed_ms": 0,
                "raw_output": "",
            }
        except Exception as exc:
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
                "error_message": str(exc),
                "elapsed_ms": 0,
                "raw_output": "",
            }

        if not isinstance(response, dict):
            return {
                "status": OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
                "raw_output": repr(response),
                "elapsed_ms": 0,
            }

        return response

    return _transport


def call_provider_bridge(
    *,
    prompt: str,
    config: Optional[CrankshaftOllamaConfig] = None,
    context: Optional[dict[str, Any]] = None,
    prompt_ref: str = CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_PROMPT_REF,
    output_ref: str = CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_OUTPUT_REF,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftProviderBridgeResult:
    active_config = config or make_default_ollama_config()
    cleaned_prompt = _clean_text(prompt)
    cleaned_prompt_ref = _clean_text(prompt_ref) or CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_PROMPT_REF
    cleaned_output_ref = _clean_text(output_ref) or CRANKSHAFT_PROVIDER_BRIDGE_DEFAULT_OUTPUT_REF

    config_blockers = validate_ollama_config(active_config)

    if config_blockers:
        provider_result = make_provider_unavailable_result(
            result_id="crankshaft_provider_bridge_invalid_config_result",
            provider_name="ollama",
            model_name=getattr(active_config, "model", ""),
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            error_message="Ollama config is invalid.",
            elapsed_ms=0,
        )
        return _make_bridge_result(
            status=CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            provider_result=provider_result,
            live_provider_used=False,
            blocking_flags=[f"ollama_config:{flag}" for flag in config_blockers],
        )

    if not active_config.enabled:
        provider_result = make_provider_disabled_result(
            result_id="crankshaft_provider_bridge_disabled_result",
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
        )
        return _make_bridge_result(
            status=CRANKSHAFT_PROVIDER_BRIDGE_STATUS_DISABLED,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            provider_result=provider_result,
            live_provider_used=False,
            blocking_flags=["ollama_provider_disabled"],
            metadata={
                "enabled_flag_is_master_switch": True,
            },
        )

    if not cleaned_prompt:
        provider_result = make_provider_malformed_result(
            result_id="crankshaft_provider_bridge_missing_prompt_result",
            raw_output="",
            provider_name="ollama",
            model_name=active_config.model,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            elapsed_ms=0,
        )
        return _make_bridge_result(
            status=CRANKSHAFT_PROVIDER_BRIDGE_STATUS_MALFORMED,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            provider_result=provider_result,
            live_provider_used=False,
            blocking_flags=["missing_provider_bridge_prompt"],
        )

    model_check = check_ollama_model_available(
        active_config,
        transport=model_check_transport,
    )

    if not model_check.connected or not model_check.model_available:
        provider_result = make_provider_unavailable_result(
            result_id="crankshaft_provider_bridge_model_unavailable_result",
            provider_name="ollama",
            model_name=active_config.model,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            error_message=model_check.message or "Ollama model unavailable.",
            elapsed_ms=model_check.elapsed_ms,
        )
        return _make_bridge_result(
            status=CRANKSHAFT_PROVIDER_BRIDGE_STATUS_UNAVAILABLE,
            prompt_ref=cleaned_prompt_ref,
            output_ref=cleaned_output_ref,
            provider_result=provider_result,
            live_provider_used=False,
            model_check_connected=model_check.connected,
            model_available=model_check.model_available,
            blocking_flags=[
                "ollama_model_check_failed",
                *list(model_check.blocking_flags),
            ],
            metadata={
                "model_check_status": model_check.status,
                "model_check_message": model_check.message,
            },
        )

    provider_mode_config = make_live_ollama_provider_mode_config(
        model_name=active_config.model,
        timeout_ms=active_config.timeout_ms,
        explicit_live_opt_in=True,
    )

    adapter_config = make_ollama_provider_probe_adapter_config(
        base_url=active_config.host,
        endpoint="/api/generate",
        model_name=active_config.model,
        timeout_ms=active_config.timeout_ms,
        max_output_chars=4000,
        explicit_live_opt_in=True,
        allow_real_network_transport=transport is None,
        metadata={
            "created_by": CRANKSHAFT_PROVIDER_BRIDGE_VERSION,
        },
    )

    prompt_snapshot = _make_prompt_snapshot(
        prompt=cleaned_prompt,
        config=active_config,
        provider_mode_config=provider_mode_config,
        prompt_ref=cleaned_prompt_ref,
        context=context,
    )

    request = _make_probe_request(
        prompt=cleaned_prompt,
        config=active_config,
        provider_mode_config=provider_mode_config,
        prompt_snapshot=prompt_snapshot,
        prompt_ref=cleaned_prompt_ref,
        output_ref=cleaned_output_ref,
        context=context,
    )

    safe_transport = _safe_generate_transport(
        config=active_config,
        transport=transport,
    )

    retry_attempts = 0
    retry_policy_active = True
    inter_call_gap_applied = False
    inter_call_gap_seconds = _active_inter_call_gap_seconds(active_config)
    inter_call_gap_enabled = _active_inter_call_gap_enabled(active_config)
    max_retries = _active_max_retries(active_config)
    retry_backoff_seconds = _active_retry_backoff_seconds(active_config)
    elapsed_ms_is_actual = False

    def _v5_76_transport(payload: dict[str, Any]) -> dict[str, Any]:
        nonlocal retry_attempts
        nonlocal inter_call_gap_applied
        nonlocal elapsed_ms_is_actual

        generate_response: dict[str, Any] = {}

        for attempt_index in range(max_retries + 1):
            generate_response = safe_transport(payload)
            response_status = _clean_text(generate_response.get("status"))
            elapsed_ms_is_actual = bool(
                generate_response.get("v5_76_elapsed_ms_is_actual")
            )

            if response_status not in CRANKSHAFT_PROVIDER_RETRY_ON_STATUSES:
                break

            if attempt_index >= max_retries:
                break

            backoff = _retry_backoff_for_attempt(
                retry_backoff_seconds,
                retry_attempts,
            )

            if backoff > 0:
                time.sleep(backoff)

            retry_attempts += 1

        response_status = _clean_text(generate_response.get("status"))

        if (
            response_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
            and inter_call_gap_enabled
            and inter_call_gap_seconds > 0
        ):
            time.sleep(inter_call_gap_seconds)
            inter_call_gap_applied = True

        return generate_response

    probe_report = run_ollama_provider_probe_with_transport(
        report_id="crankshaft_provider_bridge_ollama_probe_report",
        request=request,
        provider_mode_config=provider_mode_config,
        prompt_snapshot=prompt_snapshot,
        adapter_config=adapter_config,
        transport=_v5_76_transport,
    )

    provider_result = probe_report.provider_result

    provider_result_metadata = dict(getattr(provider_result, "metadata", {}) or {})
    provider_result_metadata.update(
        {
            "v5_76_retry_policy_active": retry_policy_active,
            "v5_76_retry_attempts": retry_attempts,
            "v5_76_max_retries": max_retries,
            "v5_76_retry_backoff_seconds": list(retry_backoff_seconds),
            "v5_76_inter_call_gap_applied": bool(inter_call_gap_applied),
            "v5_76_inter_call_gap_enabled": bool(inter_call_gap_enabled),
            "v5_76_inter_call_gap_seconds": inter_call_gap_seconds,
            "v5_76_elapsed_ms_is_actual": bool(elapsed_ms_is_actual),
        }
    )
    provider_result = replace(
        provider_result,
        metadata=provider_result_metadata,
    )
    probe_report = replace(
        probe_report,
        provider_result=provider_result,
        provider_result_id=provider_result.result_id,
        provider_result_status=provider_result.status,
    )

    status = _result_status(provider_result)

    response_text = (
        provider_result.text
        if status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        else ""
    )

    return _make_bridge_result(
        status=status,
        prompt_ref=cleaned_prompt_ref,
        output_ref=cleaned_output_ref,
        provider_result=provider_result,
        provider_probe_report=probe_report,
        response_text=response_text,
        live_provider_used=bool(provider_result.provider_was_called),
        model_check_connected=model_check.connected,
        model_available=model_check.model_available,
        warning_flags=list(getattr(probe_report, "warning_flags", []) or []),
        blocking_flags=[
            *list(getattr(probe_report, "blocking_flags", []) or []),
            *list(getattr(provider_result, "blocking_flags", []) or []),
        ],
        metadata={
            "model_check_status": model_check.status,
            "model_check_message": model_check.message,
            "uses_existing_ollama_probe_infrastructure": True,
            "v5_45_agent_wiring_remains_closed": True,
            "v5_76_retry_policy_active": retry_policy_active,
            "v5_76_retry_attempts": retry_attempts,
            "v5_76_max_retries": max_retries,
            "v5_76_retry_backoff_seconds": list(retry_backoff_seconds),
            "v5_76_inter_call_gap_applied": bool(inter_call_gap_applied),
            "v5_76_inter_call_gap_enabled": bool(inter_call_gap_enabled),
            "v5_76_inter_call_gap_seconds": inter_call_gap_seconds,
            "v5_76_elapsed_ms_is_actual": bool(elapsed_ms_is_actual),
        },
    )


def validate_provider_bridge_result(
    result: Optional[CrankshaftProviderBridgeResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_crankshaft_provider_bridge_result"]

    if result.version != CRANKSHAFT_PROVIDER_BRIDGE_VERSION:
        blockers.append("invalid_crankshaft_provider_bridge_version")

    if result.result_kind != CRANKSHAFT_PROVIDER_BRIDGE_KIND:
        blockers.append("invalid_crankshaft_provider_bridge_kind")

    if result.provider_result is None:
        blockers.append("missing_provider_result_envelope")

    if not result.returns_provider_result_envelope:
        blockers.append("provider_bridge_must_return_provider_result_envelope")

    if not result.uses_existing_ollama_probe_infrastructure:
        blockers.append("provider_bridge_must_use_existing_ollama_probe_infrastructure")

    if not result.single_future_entrypoint:
        blockers.append("provider_bridge_must_be_single_future_entrypoint")

    required_true_flags = {
        "handles_disabled_path": result.handles_disabled_path,
        "handles_unavailable_path": result.handles_unavailable_path,
        "handles_timeout_path": result.handles_timeout_path,
        "handles_malformed_path": result.handles_malformed_path,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"provider_bridge_requires_{flag_name}")

    forbidden_true_flags = {
        "ui_dependency": result.ui_dependency,
        "wires_agent_decision_points": result.wires_agent_decision_points,
        "executes_runtime_step": result.executes_runtime_step,
        "scans_runtime_state": result.scans_runtime_state,
        "plans_runtime_step": result.plans_runtime_step,
        "runs_runtime_loop": result.runs_runtime_loop,
        "mutates_trusted_state": result.mutates_trusted_state,
        "creates_runtime_tasks": result.creates_runtime_tasks,
        "mutates_runtime_topology": result.mutates_runtime_topology,
        "mutates_objective_tree_structure": result.mutates_objective_tree_structure,
        "recursive_execution_started": result.recursive_execution_started,
        "routes_or_controls_judgment": result.routes_or_controls_judgment,
        "organic_growth_enabled": result.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"provider_bridge_may_not_{flag_name}")

    return blockers