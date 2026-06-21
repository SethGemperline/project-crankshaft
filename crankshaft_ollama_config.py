from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.44.1
# OLLAMA CONFIG MODULE
# ============================================================
#
# What this module does:
# - Defines the local Ollama configuration used by Project Crankshaft.
# - Keeps live provider use disabled by default.
# - Provides lightweight connection and model-availability checks.
# - Uses localhost Ollama only; no external/cloud provider.
# - Provides injectable transport hooks so normal tests do not require Ollama.
#
# Boundary:
# - Config/check layer only.
# - Does not call agent decision points.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


CRANKSHAFT_OLLAMA_CONFIG_VERSION = "v5_44_1_ollama_config"
CRANKSHAFT_OLLAMA_CONFIG_KIND = "crankshaft_ollama_config"

CRANKSHAFT_OLLAMA_CHECK_VERSION = "v5_44_1_ollama_check"
CRANKSHAFT_OLLAMA_CHECK_KIND = "crankshaft_ollama_check_result"

CRANKSHAFT_OLLAMA_DEFAULT_HOST = "http://localhost:11434"
CRANKSHAFT_OLLAMA_DEFAULT_MODEL = "qwen3"
CRANKSHAFT_OLLAMA_DEFAULT_TIMEOUT_SECONDS = 300.0
CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_SECONDS = 1.5
CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_ENABLED = True
CRANKSHAFT_OLLAMA_DEFAULT_MAX_RETRIES = 2
CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS = (5.0, 10.0)

CRANKSHAFT_OLLAMA_TAGS_ENDPOINT = "/api/tags"

CRANKSHAFT_OLLAMA_STATUS_CONNECTED = "connected"
CRANKSHAFT_OLLAMA_STATUS_OFFLINE = "offline"
CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE = "unavailable"
CRANKSHAFT_OLLAMA_STATUS_TIMEOUT = "timeout"
CRANKSHAFT_OLLAMA_STATUS_MALFORMED = "malformed"

OllamaConfigTransport = Callable[[str, float], dict[str, Any]]


@dataclass(frozen=True)
class CrankshaftOllamaConfig:
    version: str = CRANKSHAFT_OLLAMA_CONFIG_VERSION
    config_kind: str = CRANKSHAFT_OLLAMA_CONFIG_KIND

    host: str = CRANKSHAFT_OLLAMA_DEFAULT_HOST
    model: str = CRANKSHAFT_OLLAMA_DEFAULT_MODEL
    timeout_seconds: float = CRANKSHAFT_OLLAMA_DEFAULT_TIMEOUT_SECONDS
    enabled: bool = False

    # V5.76: Robustness parameters.
    inter_call_gap_seconds: float = CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_SECONDS
    inter_call_gap_enabled: bool = CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_ENABLED
    max_retries: int = CRANKSHAFT_OLLAMA_DEFAULT_MAX_RETRIES
    retry_backoff_seconds: tuple[float, ...] = CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS

    tags_endpoint: str = CRANKSHAFT_OLLAMA_TAGS_ENDPOINT

    provider_name: str = "ollama"
    provider_mode: str = "live_ollama"

    local_only: bool = True
    cloud_dependency: bool = False
    external_api_calls_allowed: bool = False

    configurable_model: bool = True
    enabled_flag_is_master_switch: bool = True
    safe_default_disabled: bool = True

    # Protected boundaries.
    calls_agent_decision_points: bool = False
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

    @property
    def timeout_ms(self) -> int:
        return max(0, int(float(self.timeout_seconds or 0.0) * 1000))


@dataclass(frozen=True)
class CrankshaftOllamaCheckResult:
    version: str
    result_kind: str
    status: str

    connected: bool = False
    model_available: bool = False

    host: str = ""
    model: str = ""
    endpoint: str = ""
    message: str = ""

    available_models: list[str] = field(default_factory=list)
    elapsed_ms: int = 0

    # Protected boundaries.
    calls_agent_decision_points: bool = False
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


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_timeout_seconds(value: Any) -> float:
    try:
        return max(0.1, float(value or CRANKSHAFT_OLLAMA_DEFAULT_TIMEOUT_SECONDS))
    except (TypeError, ValueError):
        return CRANKSHAFT_OLLAMA_DEFAULT_TIMEOUT_SECONDS
    
def _safe_non_negative_float(value: Any, fallback: float) -> float:
    try:
        return max(0.0, float(value))
    except (TypeError, ValueError):
        return float(fallback)


def _safe_non_negative_int(value: Any, fallback: int) -> int:
    try:
        return max(0, int(value))
    except (TypeError, ValueError):
        return int(fallback)


def _safe_retry_backoff_seconds(value: Any) -> tuple[float, ...]:
    try:
        raw_values = tuple(value or CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS)
    except TypeError:
        raw_values = CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS

    cleaned: list[float] = []

    for item in raw_values:
        cleaned.append(_safe_non_negative_float(item, 0.0))

    return tuple(cleaned) or CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS

def _normalize_host(host: Any) -> str:
    cleaned = _clean_text(host) or CRANKSHAFT_OLLAMA_DEFAULT_HOST

    if cleaned.endswith("/"):
        cleaned = cleaned[:-1]

    return cleaned


def _normalize_endpoint(endpoint: Any) -> str:
    cleaned = _clean_text(endpoint) or CRANKSHAFT_OLLAMA_TAGS_ENDPOINT

    if not cleaned.startswith("/"):
        cleaned = f"/{cleaned}"

    return cleaned


def _make_check_result(
    *,
    config: CrankshaftOllamaConfig,
    status: str,
    connected: bool = False,
    model_available: bool = False,
    message: str = "",
    available_models: Optional[list[str]] = None,
    elapsed_ms: int = 0,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftOllamaCheckResult:
    return CrankshaftOllamaCheckResult(
        version=CRANKSHAFT_OLLAMA_CHECK_VERSION,
        result_kind=CRANKSHAFT_OLLAMA_CHECK_KIND,
        status=_clean_text(status),
        connected=bool(connected),
        model_available=bool(model_available),
        host=config.host,
        model=config.model,
        endpoint=config.tags_endpoint,
        message=_clean_text(message),
        available_models=[
            _clean_text(model)
            for model in list(available_models or [])
            if _clean_text(model)
        ],
        elapsed_ms=max(0, int(elapsed_ms or 0)),
        calls_agent_decision_points=False,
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


def make_default_ollama_config(
    *,
    host: str = CRANKSHAFT_OLLAMA_DEFAULT_HOST,
    model: str = CRANKSHAFT_OLLAMA_DEFAULT_MODEL,
    timeout_seconds: float = CRANKSHAFT_OLLAMA_DEFAULT_TIMEOUT_SECONDS,
    enabled: bool = False,
    inter_call_gap_seconds: float = CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_SECONDS,
    inter_call_gap_enabled: bool = CRANKSHAFT_OLLAMA_DEFAULT_INTER_CALL_GAP_ENABLED,
    max_retries: int = CRANKSHAFT_OLLAMA_DEFAULT_MAX_RETRIES,
    retry_backoff_seconds: tuple[float, ...] = CRANKSHAFT_OLLAMA_DEFAULT_RETRY_BACKOFF_SECONDS,
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftOllamaConfig:
    return CrankshaftOllamaConfig(
        version=CRANKSHAFT_OLLAMA_CONFIG_VERSION,
        config_kind=CRANKSHAFT_OLLAMA_CONFIG_KIND,
        host=_normalize_host(host),
        model=_clean_text(model) or CRANKSHAFT_OLLAMA_DEFAULT_MODEL,
        timeout_seconds=_safe_timeout_seconds(timeout_seconds),
        enabled=bool(enabled),
        tags_endpoint=CRANKSHAFT_OLLAMA_TAGS_ENDPOINT,
        provider_name="ollama",
        provider_mode="live_ollama",
        local_only=True,
        cloud_dependency=False,
        external_api_calls_allowed=False,
        configurable_model=True,
        enabled_flag_is_master_switch=True,
        safe_default_disabled=True,
        calls_agent_decision_points=False,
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
        warning_flags=[],
        blocking_flags=[],
        metadata=dict(metadata or {}),
    )


def replace_ollama_config(
    config: Optional[CrankshaftOllamaConfig],
    *,
    host: Optional[str] = None,
    model: Optional[str] = None,
    timeout_seconds: Optional[float] = None,
    enabled: Optional[bool] = None,
    inter_call_gap_seconds: Optional[float] = None,
    inter_call_gap_enabled: Optional[bool] = None,
    max_retries: Optional[int] = None,
    retry_backoff_seconds: Optional[tuple[float, ...]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> CrankshaftOllamaConfig:
    base = config or make_default_ollama_config()

    return make_default_ollama_config(
        host=base.host if host is None else host,
        model=base.model if model is None else model,
        timeout_seconds=(
            base.timeout_seconds
            if timeout_seconds is None
            else timeout_seconds
        ),
        enabled=base.enabled if enabled is None else enabled,
        inter_call_gap_seconds=(
            base.inter_call_gap_seconds
            if inter_call_gap_seconds is None
            else inter_call_gap_seconds
        ),
        inter_call_gap_enabled=(
            base.inter_call_gap_enabled
            if inter_call_gap_enabled is None
            else inter_call_gap_enabled
        ),
        max_retries=base.max_retries if max_retries is None else max_retries,
        retry_backoff_seconds=(
            base.retry_backoff_seconds
            if retry_backoff_seconds is None
            else retry_backoff_seconds
        ),
        metadata=base.metadata if metadata is None else metadata,
    )

def enable_ollama_provider(
    config: Optional[CrankshaftOllamaConfig],
) -> CrankshaftOllamaConfig:
    return replace_ollama_config(config, enabled=True)


def disable_ollama_provider(
    config: Optional[CrankshaftOllamaConfig],
) -> CrankshaftOllamaConfig:
    return replace_ollama_config(config, enabled=False)


def _default_tags_transport(url: str, timeout_seconds: float) -> dict[str, Any]:
    request = urllib.request.Request(
        url=url,
        method="GET",
        headers={"Accept": "application/json"},
    )

    with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
        raw_bytes = response.read()

    raw_text = raw_bytes.decode("utf-8", errors="replace")

    return json.loads(raw_text)


def _tags_url(config: CrankshaftOllamaConfig) -> str:
    return f"{config.host}{_normalize_endpoint(config.tags_endpoint)}"


def _extract_available_models(payload: Any) -> list[str]:
    if not isinstance(payload, dict):
        return []

    models = payload.get("models", [])

    try:
        model_items = list(models or [])
    except TypeError:
        return []

    available: list[str] = []

    for item in model_items:
        if not isinstance(item, dict):
            continue

        name = _clean_text(item.get("name"))
        model = _clean_text(item.get("model"))

        if name:
            available.append(name)

        if model and model not in available:
            available.append(model)

    return available


def _model_matches_configured_model(available_model: str, configured_model: str) -> bool:
    available = _clean_text(available_model)
    configured = _clean_text(configured_model)

    if not available or not configured:
        return False

    if available == configured:
        return True

    # Ollama commonly reports tags such as qwen3:latest while an operator may
    # configure qwen3. Treat that as available.
    if available.startswith(f"{configured}:"):
        return True

    return False


def check_ollama_connection(
    config: Optional[CrankshaftOllamaConfig] = None,
    *,
    transport: Optional[OllamaConfigTransport] = None,
) -> CrankshaftOllamaCheckResult:
    active_config = config or make_default_ollama_config()
    active_transport = transport or _default_tags_transport

    try:
        payload = active_transport(
            _tags_url(active_config),
            active_config.timeout_seconds,
        )
    except TimeoutError:
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
            connected=False,
            message="Ollama connection check timed out.",
            blocking_flags=["ollama_connection_timeout"],
        )
    except socket.timeout:
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
            connected=False,
            message="Ollama connection check timed out.",
            blocking_flags=["ollama_connection_timeout"],
        )
    except urllib.error.URLError as exc:
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
            connected=False,
            message=f"Ollama offline or unreachable: {exc.reason}",
            blocking_flags=["ollama_offline"],
        )
    except Exception as exc:
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
            connected=False,
            message=f"Ollama connection check failed: {exc}",
            blocking_flags=["ollama_connection_unavailable"],
        )

    if not isinstance(payload, dict):
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_MALFORMED,
            connected=False,
            message="Ollama /api/tags response was not a JSON object.",
            blocking_flags=["ollama_tags_response_malformed"],
        )

    available_models = _extract_available_models(payload)

    return _make_check_result(
        config=active_config,
        status=CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
        connected=True,
        message="Ollama connection check succeeded.",
        available_models=available_models,
    )


def check_ollama_model_available(
    config: Optional[CrankshaftOllamaConfig] = None,
    *,
    transport: Optional[OllamaConfigTransport] = None,
) -> CrankshaftOllamaCheckResult:
    active_config = config or make_default_ollama_config()

    connection = check_ollama_connection(
        active_config,
        transport=transport,
    )

    if not connection.connected:
        return connection

    model_available = any(
        _model_matches_configured_model(model, active_config.model)
        for model in connection.available_models
    )

    if model_available:
        return _make_check_result(
            config=active_config,
            status=CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
            connected=True,
            model_available=True,
            message=f"Ollama model available: {active_config.model}",
            available_models=connection.available_models,
        )

    return _make_check_result(
        config=active_config,
        status=CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
        connected=True,
        model_available=False,
        message=(
            f"Ollama is connected, but configured model is unavailable: "
            f"{active_config.model}"
        ),
        available_models=connection.available_models,
        blocking_flags=["ollama_model_unavailable"],
    )


def validate_ollama_config(
    config: Optional[CrankshaftOllamaConfig],
) -> list[str]:
    blockers: list[str] = []

    if config is None:
        return ["missing_crankshaft_ollama_config"]

    if config.version != CRANKSHAFT_OLLAMA_CONFIG_VERSION:
        blockers.append("invalid_crankshaft_ollama_config_version")

    if config.config_kind != CRANKSHAFT_OLLAMA_CONFIG_KIND:
        blockers.append("invalid_crankshaft_ollama_config_kind")

    if not _clean_text(config.host):
        blockers.append("missing_ollama_host")

    if not _clean_text(config.model):
        blockers.append("missing_ollama_model")

    if config.timeout_seconds <= 0:
        blockers.append("ollama_timeout_required")

    if config.inter_call_gap_seconds < 0:
        blockers.append("ollama_inter_call_gap_may_not_be_negative")

    if config.max_retries < 0:
        blockers.append("ollama_max_retries_may_not_be_negative")

    if any(backoff < 0 for backoff in config.retry_backoff_seconds):
        blockers.append("ollama_retry_backoff_may_not_be_negative")

    if not config.local_only:
        blockers.append("ollama_config_must_be_local_only")

    if config.cloud_dependency:
        blockers.append("ollama_config_may_not_have_cloud_dependency")

    if config.external_api_calls_allowed:
        blockers.append("ollama_config_may_not_allow_external_api_calls")

    if not config.configurable_model:
        blockers.append("ollama_config_model_must_be_configurable")

    if not config.enabled_flag_is_master_switch:
        blockers.append("ollama_config_requires_enabled_master_switch")

    if not config.safe_default_disabled:
        blockers.append("ollama_config_must_preserve_safe_disabled_default")

    forbidden_true_flags = {
        "calls_agent_decision_points": config.calls_agent_decision_points,
        "executes_runtime_step": config.executes_runtime_step,
        "scans_runtime_state": config.scans_runtime_state,
        "plans_runtime_step": config.plans_runtime_step,
        "runs_runtime_loop": config.runs_runtime_loop,
        "mutates_trusted_state": config.mutates_trusted_state,
        "creates_runtime_tasks": config.creates_runtime_tasks,
        "mutates_runtime_topology": config.mutates_runtime_topology,
        "mutates_objective_tree_structure": config.mutates_objective_tree_structure,
        "recursive_execution_started": config.recursive_execution_started,
        "routes_or_controls_judgment": config.routes_or_controls_judgment,
        "organic_growth_enabled": config.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"ollama_config_may_not_{flag_name}")

    blockers.extend(config.blocking_flags)

    return blockers


def validate_ollama_check_result(
    result: Optional[CrankshaftOllamaCheckResult],
) -> list[str]:
    blockers: list[str] = []

    if result is None:
        return ["missing_crankshaft_ollama_check_result"]

    if result.version != CRANKSHAFT_OLLAMA_CHECK_VERSION:
        blockers.append("invalid_crankshaft_ollama_check_version")

    if result.result_kind != CRANKSHAFT_OLLAMA_CHECK_KIND:
        blockers.append("invalid_crankshaft_ollama_check_kind")

    if result.status not in {
        CRANKSHAFT_OLLAMA_STATUS_CONNECTED,
        CRANKSHAFT_OLLAMA_STATUS_OFFLINE,
        CRANKSHAFT_OLLAMA_STATUS_UNAVAILABLE,
        CRANKSHAFT_OLLAMA_STATUS_TIMEOUT,
        CRANKSHAFT_OLLAMA_STATUS_MALFORMED,
    }:
        blockers.append(f"unknown_ollama_check_status:{result.status}")

    if not _clean_text(result.host):
        blockers.append("ollama_check_missing_host")

    forbidden_true_flags = {
        "calls_agent_decision_points": result.calls_agent_decision_points,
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
            blockers.append(f"ollama_check_may_not_{flag_name}")

    return blockers