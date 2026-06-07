from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.2
# PROVIDER MODE / DISABLED DEFAULT CONTRACT
# ============================================================
#
# What this module does:
# - Defines provider mode configuration for the ObjectiveAgent runtime.
# - Keeps provider_disabled as the safe default.
# - Allows deterministic fixture mode without live provider calls.
# - Defines future live_ollama and external_provider modes without enabling
#   them by default.
# - Provides validation helpers for provider mode config.
#
# Boundary:
# - Contract/config only.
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


OBJECTIVE_AGENT_PROVIDER_MODES_VERSION = "v5_29_2_provider_mode_disabled_default"

OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_KIND = "objective_agent_provider_mode_config"

OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_STATUS_CONFIGURED = "provider_mode_configured"
OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_STATUS_BLOCKED = "provider_mode_blocked"


OBJECTIVE_AGENT_PROVIDER_MODES = [
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
]


OBJECTIVE_AGENT_PROVIDER_MODE_LABELS = {
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED: "Provider disabled",
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC: "Deterministic provider fixture",
    OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA: "Live Ollama provider",
    OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL: "External provider",
}


@dataclass(frozen=True)
class ObjectiveAgentProviderModeConfig:
    version: str
    config_id: str
    config_kind: str
    status: str

    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    provider_name: str = ""
    model_name: str = ""

    provider_calls_allowed: bool = False
    live_provider_allowed: bool = False
    deterministic_fixture_allowed: bool = False

    require_explicit_live_opt_in: bool = True
    require_provider_result_envelope: bool = True
    require_output_validation_before_trust: bool = True

    max_provider_calls_per_step: int = 0
    max_provider_calls_per_loop: int = 0
    timeout_ms: int = 0
    max_output_chars: int = 0

    # V5.29.2 intended behavior.
    provider_disabled_by_default: bool = True
    normal_smoke_requires_provider: bool = False
    provider_neutral_runtime: bool = True

    # Protected boundaries.
    calls_live_provider: bool = False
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
class ObjectiveAgentProviderModeValidation:
    version: str
    is_valid: bool

    config_id: str = ""
    provider_mode: str = ""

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


def make_provider_mode_config(
    *,
    config_id: str = "provider_mode_config",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    provider_name: str = "",
    model_name: str = "",
    provider_calls_allowed: bool = False,
    live_provider_allowed: bool = False,
    deterministic_fixture_allowed: bool = False,
    require_explicit_live_opt_in: bool = True,
    require_provider_result_envelope: bool = True,
    require_output_validation_before_trust: bool = True,
    max_provider_calls_per_step: int = 0,
    max_provider_calls_per_loop: int = 0,
    timeout_ms: int = 0,
    max_output_chars: int = 0,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderModeConfig:
    cleaned_mode = _clean_text(provider_mode) or OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED

    return ObjectiveAgentProviderModeConfig(
        version=OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
        config_id=_clean_text(config_id) or "provider_mode_config",
        config_kind=OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_KIND,
        status=OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_STATUS_CONFIGURED,
        provider_mode=cleaned_mode,
        provider_name=_clean_text(provider_name),
        model_name=_clean_text(model_name),
        provider_calls_allowed=bool(provider_calls_allowed),
        live_provider_allowed=bool(live_provider_allowed),
        deterministic_fixture_allowed=bool(deterministic_fixture_allowed),
        require_explicit_live_opt_in=bool(require_explicit_live_opt_in),
        require_provider_result_envelope=bool(require_provider_result_envelope),
        require_output_validation_before_trust=bool(require_output_validation_before_trust),
        max_provider_calls_per_step=_non_negative_int(max_provider_calls_per_step),
        max_provider_calls_per_loop=_non_negative_int(max_provider_calls_per_loop),
        timeout_ms=_non_negative_int(timeout_ms),
        max_output_chars=_non_negative_int(max_output_chars),
        provider_disabled_by_default=True,
        normal_smoke_requires_provider=False,
        provider_neutral_runtime=True,
        calls_live_provider=False,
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


def make_provider_disabled_mode_config(
    *,
    config_id: str = "provider_disabled_mode_config",
) -> ObjectiveAgentProviderModeConfig:
    return make_provider_mode_config(
        config_id=config_id,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
        provider_name="",
        model_name="",
        provider_calls_allowed=False,
        live_provider_allowed=False,
        deterministic_fixture_allowed=False,
        max_provider_calls_per_step=0,
        max_provider_calls_per_loop=0,
        timeout_ms=0,
        max_output_chars=0,
    )


def make_deterministic_provider_mode_config(
    *,
    config_id: str = "deterministic_provider_mode_config",
    provider_name: str = "deterministic_fixture",
    model_name: str = "fixture_model",
    max_output_chars: int = 4000,
) -> ObjectiveAgentProviderModeConfig:
    return make_provider_mode_config(
        config_id=config_id,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name=provider_name,
        model_name=model_name,
        provider_calls_allowed=False,
        live_provider_allowed=False,
        deterministic_fixture_allowed=True,
        max_provider_calls_per_step=0,
        max_provider_calls_per_loop=0,
        timeout_ms=0,
        max_output_chars=max_output_chars,
    )


def make_live_ollama_provider_mode_config(
    *,
    config_id: str = "live_ollama_provider_mode_config",
    model_name: str = "",
    max_provider_calls_per_step: int = 1,
    max_provider_calls_per_loop: int = 1,
    timeout_ms: int = 30000,
    max_output_chars: int = 4000,
    explicit_live_opt_in: bool = False,
) -> ObjectiveAgentProviderModeConfig:
    return make_provider_mode_config(
        config_id=config_id,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        provider_name="ollama",
        model_name=model_name,
        provider_calls_allowed=bool(explicit_live_opt_in),
        live_provider_allowed=bool(explicit_live_opt_in),
        deterministic_fixture_allowed=False,
        require_explicit_live_opt_in=True,
        max_provider_calls_per_step=max_provider_calls_per_step,
        max_provider_calls_per_loop=max_provider_calls_per_loop,
        timeout_ms=timeout_ms,
        max_output_chars=max_output_chars,
        blocking_flags=[] if explicit_live_opt_in else ["live_provider_requires_explicit_opt_in"],
    )


def make_external_provider_mode_config(
    *,
    config_id: str = "external_provider_mode_config",
    provider_name: str = "",
    model_name: str = "",
    max_provider_calls_per_step: int = 1,
    max_provider_calls_per_loop: int = 1,
    timeout_ms: int = 30000,
    max_output_chars: int = 4000,
    explicit_live_opt_in: bool = False,
) -> ObjectiveAgentProviderModeConfig:
    return make_provider_mode_config(
        config_id=config_id,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
        provider_name=provider_name,
        model_name=model_name,
        provider_calls_allowed=bool(explicit_live_opt_in),
        live_provider_allowed=bool(explicit_live_opt_in),
        deterministic_fixture_allowed=False,
        require_explicit_live_opt_in=True,
        max_provider_calls_per_step=max_provider_calls_per_step,
        max_provider_calls_per_loop=max_provider_calls_per_loop,
        timeout_ms=timeout_ms,
        max_output_chars=max_output_chars,
        blocking_flags=[] if explicit_live_opt_in else ["live_provider_requires_explicit_opt_in"],
    )


def provider_mode_allows_live_provider_call(
    config: Optional[ObjectiveAgentProviderModeConfig],
) -> bool:
    validation = validate_provider_mode_config(config)

    return bool(
        config is not None
        and validation.is_valid
        and config.provider_mode in [
            OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
            OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
        ]
        and config.provider_calls_allowed
        and config.live_provider_allowed
    )


def provider_mode_is_provider_disabled(
    config: Optional[ObjectiveAgentProviderModeConfig],
) -> bool:
    return bool(
        config is None
        or config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
        or not config.provider_calls_allowed
    )


def validate_provider_mode_config(
    config: Optional[ObjectiveAgentProviderModeConfig],
) -> ObjectiveAgentProviderModeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if config is None:
        return ObjectiveAgentProviderModeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_mode_config"],
        )

    if config.version != OBJECTIVE_AGENT_PROVIDER_MODES_VERSION:
        blocking_flags.append("invalid_provider_mode_config_version")

    if not _clean_text(config.config_id):
        blocking_flags.append("missing_provider_mode_config_id")

    if config.config_kind != OBJECTIVE_AGENT_PROVIDER_MODE_CONFIG_KIND:
        blocking_flags.append("invalid_provider_mode_config_kind")

    if config.provider_mode not in OBJECTIVE_AGENT_PROVIDER_MODES:
        blocking_flags.append(f"unknown_provider_mode:{config.provider_mode}")

    if config.normal_smoke_requires_provider:
        blocking_flags.append("normal_smoke_may_not_require_provider")

    if not config.provider_neutral_runtime:
        blocking_flags.append("runtime_must_remain_provider_neutral")

    if not config.require_provider_result_envelope:
        blocking_flags.append("provider_mode_must_require_provider_result_envelope")

    if not config.require_output_validation_before_trust:
        blocking_flags.append("provider_mode_must_require_output_validation_before_trust")

    if config.calls_live_provider:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_call_live_provider")

    if config.mutates_trusted_state:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_mutate_trusted_state")

    if config.creates_runtime_tasks:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_create_runtime_tasks")

    if config.mutates_runtime_topology:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_mutate_runtime_topology")

    if config.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_29_2_provider_mode_config_may_not_mutate_objective_tree_structure"
        )

    if config.recursive_execution_started:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_start_recursive_execution")

    if config.routes_or_controls_judgment:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_route_or_control_judgment")

    if config.organic_growth_enabled:
        blocking_flags.append("v5_29_2_provider_mode_config_may_not_enable_organic_growth")

    if config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED:
        if config.provider_calls_allowed:
            blocking_flags.append("provider_disabled_mode_may_not_allow_provider_calls")
        if config.live_provider_allowed:
            blocking_flags.append("provider_disabled_mode_may_not_allow_live_provider")
        if config.max_provider_calls_per_step != 0:
            blocking_flags.append("provider_disabled_mode_step_call_budget_must_be_zero")
        if config.max_provider_calls_per_loop != 0:
            blocking_flags.append("provider_disabled_mode_loop_call_budget_must_be_zero")

    if config.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC:
        if config.provider_calls_allowed:
            blocking_flags.append("deterministic_provider_mode_may_not_allow_live_provider_calls")
        if config.live_provider_allowed:
            blocking_flags.append("deterministic_provider_mode_may_not_allow_live_provider")
        if not config.deterministic_fixture_allowed:
            blocking_flags.append("deterministic_provider_mode_must_allow_fixture_output")

    if config.provider_mode in [
        OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
        OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL,
    ]:
        if config.require_explicit_live_opt_in and not config.live_provider_allowed:
            blocking_flags.append("live_provider_mode_requires_explicit_live_opt_in")
        if config.provider_calls_allowed and config.max_provider_calls_per_step < 1:
            blocking_flags.append("provider_call_step_budget_required_when_calls_allowed")
        if config.provider_calls_allowed and config.max_provider_calls_per_loop < 1:
            blocking_flags.append("provider_call_loop_budget_required_when_calls_allowed")
        if config.provider_calls_allowed and config.timeout_ms < 1:
            blocking_flags.append("provider_timeout_required_when_calls_allowed")
        if config.provider_calls_allowed and config.max_output_chars < 1:
            blocking_flags.append("provider_output_limit_required_when_calls_allowed")

    merged_warning_flags = [
        *warning_flags,
        *list(config.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(config.blocking_flags),
    ]

    return ObjectiveAgentProviderModeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
        is_valid=not merged_blocking_flags,
        config_id=config.config_id,
        provider_mode=config.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_modes_boundary_summary() -> list[str]:
    return [
        "V5.29.2 defines provider mode configuration for the ObjectiveAgent runtime.",
        "It keeps provider_disabled as the safe default.",
        "It supports deterministic fixture mode without live provider calls.",
        "It defines live_ollama and external_provider modes for future opt-in use.",
        "It requires explicit live opt-in before live provider calls are allowed.",
        "It requires ProviderResult envelopes for provider-shaped output.",
        "It requires validation before provider output can become trusted state.",
        "It keeps normal smoke tests provider-disabled and deterministic.",
        "It keeps the runtime provider-neutral rather than Ollama-specific.",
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


def format_provider_mode_config(config: ObjectiveAgentProviderModeConfig) -> str:
    validation = validate_provider_mode_config(config)

    lines = [
        "OBJECTIVE AGENT PROVIDER MODE CONFIG",
        "====================================",
        f"Version: {config.version}",
        f"Config id: {config.config_id}",
        f"Status: {config.status}",
        f"Provider mode: {config.provider_mode}",
        f"Provider label: {OBJECTIVE_AGENT_PROVIDER_MODE_LABELS.get(config.provider_mode, 'unknown')}",
        f"Provider name: {config.provider_name or 'none'}",
        f"Model name: {config.model_name or 'none'}",
        "",
        "Provider permissions:",
        f"- Provider calls allowed: {config.provider_calls_allowed}",
        f"- Live provider allowed: {config.live_provider_allowed}",
        f"- Deterministic fixture allowed: {config.deterministic_fixture_allowed}",
        f"- Explicit live opt-in required: {config.require_explicit_live_opt_in}",
        "",
        "Provider safety:",
        f"- Requires ProviderResult envelope: {config.require_provider_result_envelope}",
        f"- Requires validation before trust: {config.require_output_validation_before_trust}",
        f"- Max provider calls per step: {config.max_provider_calls_per_step}",
        f"- Max provider calls per loop: {config.max_provider_calls_per_loop}",
        f"- Timeout ms: {config.timeout_ms}",
        f"- Max output chars: {config.max_output_chars}",
        "",
        "Runtime policy:",
        f"- Provider disabled by default: {config.provider_disabled_by_default}",
        f"- Normal smoke requires provider: {config.normal_smoke_requires_provider}",
        f"- Provider-neutral runtime: {config.provider_neutral_runtime}",
        "",
        "Protected boundaries:",
        f"- Calls live provider: {config.calls_live_provider}",
        f"- Mutates trusted state: {config.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {config.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {config.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {config.mutates_objective_tree_structure}",
        f"- Recursive execution started: {config.recursive_execution_started}",
        f"- Routes/controls Judgment: {config.routes_or_controls_judgment}",
        f"- Organic growth enabled: {config.organic_growth_enabled}",
    ]

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()