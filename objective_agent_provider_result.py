from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.29.1
# PROVIDER RESULT ENVELOPE CONTRACT
# ============================================================
#
# What this module does:
# - Defines the normalized provider-facing result envelope.
# - Represents success, disabled, unavailable, timeout, empty,
#   malformed, validation_failed, and blocked provider-shaped outcomes.
# - Stores provider text, structured payload, warning flags, blocking flags,
#   error message, elapsed time, model/provider metadata, prompt refs, and
#   output refs.
# - Provides validation and formatting helpers.
#
# Boundary:
# - Contract/model only.
# - Does not call live Ollama/provider.
# - Does not execute a runtime step.
# - Does not scan, plan, or run the runtime loop.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION = "v5_29_1_provider_result_envelope"

OBJECTIVE_AGENT_PROVIDER_RESULT_KIND = "objective_agent_provider_result"


# Provider result statuses.
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS = "success"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED = "disabled"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE = "unavailable"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT = "timeout"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY = "empty"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED = "malformed"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED = "validation_failed"
OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED = "blocked"


OBJECTIVE_AGENT_PROVIDER_RESULT_STATUSES = [
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
]


# Provider mode labels. V5.29.2 will likely formalize provider modes,
# but V5.29.1 keeps lightweight string constants so the envelope can already
# carry mode metadata.
OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED = "provider_disabled"
OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC = "deterministic"
OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA = "live_ollama"
OBJECTIVE_AGENT_PROVIDER_MODE_EXTERNAL = "external_provider"


@dataclass(frozen=True)
class ObjectiveAgentProviderResult:
    version: str
    result_id: str
    result_kind: str
    status: str

    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    provider_name: str = ""
    model_name: str = ""

    prompt_ref: str = ""
    output_ref: str = ""

    text: str = ""
    structured_payload: dict[str, Any] = field(default_factory=dict)
    raw_output: str = ""

    elapsed_ms: int = 0

    error_message: str = ""

    validation_passed: bool = False
    trusted_state_update_allowed: bool = False

    # Status convenience flags.
    succeeded: bool = False
    failed: bool = False
    retryable: bool = False
    provider_was_called: bool = False

    # Protected boundaries.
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
class ObjectiveAgentProviderResultValidation:
    version: str
    is_valid: bool

    result_id: str = ""
    status: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _normalized_elapsed_ms(value: Any) -> int:
    try:
        return max(0, int(value or 0))
    except (TypeError, ValueError):
        return 0


def _status_is_failure(status: str) -> bool:
    return status in [
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
    ]


def _status_is_retryable(status: str) -> bool:
    return status in [
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
        OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    ]


def make_objective_agent_provider_result(
    *,
    result_id: str,
    status: str,
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    provider_name: str = "",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    text: str = "",
    structured_payload: Optional[dict[str, Any]] = None,
    raw_output: str = "",
    elapsed_ms: int = 0,
    error_message: str = "",
    validation_passed: bool = False,
    trusted_state_update_allowed: bool = False,
    provider_was_called: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderResult:
    cleaned_status = _clean_text(status)
    cleaned_text = _clean_text(text)
    payload = dict(structured_payload or {})

    succeeded = cleaned_status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
    failed = _status_is_failure(cleaned_status)

    safe_trusted_state_update_allowed = bool(
        succeeded
        and validation_passed
        and trusted_state_update_allowed
    )

    return ObjectiveAgentProviderResult(
        version=OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
        result_id=_clean_text(result_id),
        result_kind=OBJECTIVE_AGENT_PROVIDER_RESULT_KIND,
        status=cleaned_status,
        provider_mode=_clean_text(provider_mode) or OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
        provider_name=_clean_text(provider_name),
        model_name=_clean_text(model_name),
        prompt_ref=_clean_text(prompt_ref),
        output_ref=_clean_text(output_ref),
        text=cleaned_text,
        structured_payload=payload,
        raw_output=str(raw_output or ""),
        elapsed_ms=_normalized_elapsed_ms(elapsed_ms),
        error_message=_clean_text(error_message),
        validation_passed=bool(validation_passed),
        trusted_state_update_allowed=safe_trusted_state_update_allowed,
        succeeded=succeeded,
        failed=failed,
        retryable=_status_is_retryable(cleaned_status),
        provider_was_called=bool(provider_was_called),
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


def make_provider_success_result(
    *,
    result_id: str,
    text: str = "",
    structured_payload: Optional[dict[str, Any]] = None,
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    provider_name: str = "",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    raw_output: str = "",
    elapsed_ms: int = 0,
    validation_passed: bool = True,
    trusted_state_update_allowed: bool = False,
    provider_was_called: bool = False,
    warning_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderResult:
    return make_objective_agent_provider_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        text=text,
        structured_payload=structured_payload,
        raw_output=raw_output,
        elapsed_ms=elapsed_ms,
        validation_passed=validation_passed,
        trusted_state_update_allowed=trusted_state_update_allowed,
        provider_was_called=provider_was_called,
        warning_flags=warning_flags,
        metadata=metadata,
    )


def make_provider_failure_result(
    *,
    result_id: str,
    status: str,
    error_message: str,
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    provider_name: str = "",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    raw_output: str = "",
    elapsed_ms: int = 0,
    provider_was_called: bool = False,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderResult:
    failure_status = _clean_text(status)

    return make_objective_agent_provider_result(
        result_id=result_id,
        status=failure_status,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        raw_output=raw_output,
        elapsed_ms=elapsed_ms,
        error_message=error_message,
        validation_passed=False,
        trusted_state_update_allowed=False,
        provider_was_called=provider_was_called,
        warning_flags=warning_flags,
        blocking_flags=[
            *(blocking_flags or []),
            f"provider_result_status:{failure_status}",
        ],
        metadata=metadata,
    )


def make_provider_disabled_result(
    *,
    result_id: str = "provider_disabled_result",
    prompt_ref: str = "",
    output_ref: str = "",
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
        error_message="Provider call was disabled by runtime/provider mode.",
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        provider_was_called=False,
    )


def make_provider_unavailable_result(
    *,
    result_id: str = "provider_unavailable_result",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    provider_name: str = "ollama",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    error_message: str = "Provider was unavailable.",
    elapsed_ms: int = 0,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        error_message=error_message,
        elapsed_ms=elapsed_ms,
        provider_was_called=True,
    )


def make_provider_timeout_result(
    *,
    result_id: str = "provider_timeout_result",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    provider_name: str = "ollama",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    elapsed_ms: int = 0,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        error_message="Provider call timed out.",
        elapsed_ms=elapsed_ms,
        provider_was_called=True,
    )


def make_provider_empty_result(
    *,
    result_id: str = "provider_empty_result",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    provider_name: str = "ollama",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    elapsed_ms: int = 0,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        error_message="Provider returned empty output.",
        elapsed_ms=elapsed_ms,
        provider_was_called=True,
    )


def make_provider_malformed_result(
    *,
    result_id: str = "provider_malformed_result",
    raw_output: str = "",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    provider_name: str = "ollama",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    elapsed_ms: int = 0,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        raw_output=raw_output,
        error_message="Provider output was malformed.",
        elapsed_ms=elapsed_ms,
        provider_was_called=True,
    )


def make_provider_validation_failed_result(
    *,
    result_id: str = "provider_validation_failed_result",
    raw_output: str = "",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_LIVE_OLLAMA,
    provider_name: str = "ollama",
    model_name: str = "",
    prompt_ref: str = "",
    output_ref: str = "",
    error_message: str = "Provider output failed validation.",
    elapsed_ms: int = 0,
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
        provider_mode=provider_mode,
        provider_name=provider_name,
        model_name=model_name,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        raw_output=raw_output,
        error_message=error_message,
        elapsed_ms=elapsed_ms,
        provider_was_called=True,
        warning_flags=warning_flags,
    )


def make_provider_blocked_result(
    *,
    result_id: str = "provider_blocked_result",
    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    prompt_ref: str = "",
    output_ref: str = "",
    error_message: str = "Provider call was blocked by runtime guard.",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderResult:
    return make_provider_failure_result(
        result_id=result_id,
        status=OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
        provider_mode=provider_mode,
        prompt_ref=prompt_ref,
        output_ref=output_ref,
        error_message=error_message,
        provider_was_called=False,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_provider_result(
    result: Optional[ObjectiveAgentProviderResult],
) -> ObjectiveAgentProviderResultValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if result is None:
        return ObjectiveAgentProviderResultValidation(
            version=OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_result"],
        )

    if result.version != OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION:
        blocking_flags.append("invalid_provider_result_version")

    if not _clean_text(result.result_id):
        blocking_flags.append("missing_provider_result_id")

    if result.result_kind != OBJECTIVE_AGENT_PROVIDER_RESULT_KIND:
        blocking_flags.append("invalid_provider_result_kind")

    if result.status not in OBJECTIVE_AGENT_PROVIDER_RESULT_STATUSES:
        blocking_flags.append(f"unknown_provider_result_status:{result.status}")

    if result.elapsed_ms < 0:
        blocking_flags.append("provider_elapsed_ms_must_not_be_negative")

    if result.succeeded and result.status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS:
        blocking_flags.append("provider_result_succeeded_flag_status_mismatch")

    if result.failed and not _status_is_failure(result.status):
        blocking_flags.append("provider_result_failed_flag_status_mismatch")

    if (
        result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and not result.text
        and not result.structured_payload
    ):
        blocking_flags.append("provider_success_missing_output")

    if (
        result.status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and result.trusted_state_update_allowed
    ):
        blocking_flags.append("failed_provider_result_may_not_allow_trusted_state_update")

    if result.trusted_state_update_allowed and not result.validation_passed:
        blocking_flags.append("trusted_state_update_requires_validation_passed")

    if result.mutates_trusted_state:
        blocking_flags.append("v5_29_1_provider_result_may_not_mutate_trusted_state")

    if result.creates_runtime_tasks:
        blocking_flags.append("v5_29_1_provider_result_may_not_create_runtime_tasks")

    if result.mutates_runtime_topology:
        blocking_flags.append("v5_29_1_provider_result_may_not_mutate_runtime_topology")

    if result.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_29_1_provider_result_may_not_mutate_objective_tree_structure"
        )

    if result.recursive_execution_started:
        blocking_flags.append("v5_29_1_provider_result_may_not_start_recursive_execution")

    if result.routes_or_controls_judgment:
        blocking_flags.append("v5_29_1_provider_result_may_not_route_or_control_judgment")

    if result.organic_growth_enabled:
        blocking_flags.append("v5_29_1_provider_result_may_not_enable_organic_growth")

    if (
        result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED
        and result.provider_was_called
    ):
        blocking_flags.append("provider_disabled_result_may_not_call_provider")

    if (
        result.status in [
            OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
            OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
            OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
            OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
            OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
        ]
        and not result.provider_was_called
    ):
        warning_flags.append("provider_failure_status_without_provider_called_flag")

    merged_warning_flags = [
        *warning_flags,
        *list(result.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(result.blocking_flags),
    ]

    return ObjectiveAgentProviderResultValidation(
        version=OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
        is_valid=not merged_blocking_flags,
        result_id=result.result_id,
        status=result.status,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def provider_result_is_success(result: Optional[ObjectiveAgentProviderResult]) -> bool:
    validation = validate_provider_result(result)

    return bool(
        result is not None
        and validation.is_valid
        and result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and result.succeeded
    )


def provider_result_blocks_trusted_state(
    result: Optional[ObjectiveAgentProviderResult],
) -> bool:
    if result is None:
        return True

    validation = validate_provider_result(result)

    return bool(
        not validation.is_valid
        or not result.trusted_state_update_allowed
        or result.blocking_flags
    )


def objective_agent_provider_result_boundary_summary() -> list[str]:
    return [
        "V5.29.1 defines a normalized provider result envelope contract.",
        "It supports success, disabled, unavailable, timeout, empty, malformed, validation_failed, and blocked statuses.",
        "It records provider text, structured payload, raw output, prompt ref, output ref, elapsed time, provider name, model name, warnings, blockers, and error message.",
        "It can represent provider-shaped results without requiring a live provider call.",
        "It keeps provider-disabled behavior available by default.",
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


def format_provider_result(result: ObjectiveAgentProviderResult) -> str:
    validation = validate_provider_result(result)

    lines = [
        "OBJECTIVE AGENT PROVIDER RESULT",
        "===============================",
        f"Version: {result.version}",
        f"Result id: {result.result_id}",
        f"Status: {result.status}",
        f"Provider mode: {result.provider_mode}",
        f"Provider name: {result.provider_name or 'none'}",
        f"Model name: {result.model_name or 'none'}",
        f"Provider was called: {result.provider_was_called}",
        f"Elapsed ms: {result.elapsed_ms}",
        "",
        "Refs:",
        f"- Prompt ref: {result.prompt_ref or 'none'}",
        f"- Output ref: {result.output_ref or 'none'}",
        "",
        "Output:",
        f"- Text chars: {len(result.text)}",
        f"- Structured payload keys: {len(result.structured_payload)}",
        f"- Raw output chars: {len(result.raw_output)}",
        "",
        "Trust:",
        f"- Validation passed: {result.validation_passed}",
        f"- Trusted state update allowed: {result.trusted_state_update_allowed}",
        f"- Blocks trusted state: {provider_result_blocks_trusted_state(result)}",
        "",
        "Status flags:",
        f"- Succeeded: {result.succeeded}",
        f"- Failed: {result.failed}",
        f"- Retryable: {result.retryable}",
        "",
        "Protected boundaries:",
        f"- Mutates trusted state: {result.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
        f"- Routes/controls Judgment: {result.routes_or_controls_judgment}",
        f"- Organic growth enabled: {result.organic_growth_enabled}",
    ]

    if result.error_message:
        lines.extend(["", "Error message:", result.error_message])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()