from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
    ObjectiveAgentProviderResult,
    validate_provider_result,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.3
# PROVIDER ERROR AND TIMEOUT MAPPING
# ============================================================
#
# What this module does:
# - Maps provider-shaped result statuses into deterministic runtime safety outcomes.
# - Converts disabled, unavailable, timeout, empty, malformed,
#   validation_failed, and blocked provider results into safe stop/block reasons.
# - Preserves provider metadata and diagnostic flags.
# - Identifies retryable provider failures.
#
# Boundary:
# - Mapping/report only.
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


OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION = "v5_29_3_provider_error_timeout_mapping"

OBJECTIVE_AGENT_PROVIDER_SAFETY_KIND = "objective_agent_provider_safety_mapping"

OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_OK = "provider_safety_ok"
OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_STOP = "provider_safety_stop"
OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_BLOCKED = "provider_safety_blocked"


OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE = "none"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED = "provider_disabled"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE = "provider_unavailable"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT = "provider_timeout"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT = "provider_empty_output"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT = (
    "provider_malformed_output"
)
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED = (
    "provider_validation_failed"
)
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED = "provider_blocked"
OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID = (
    "provider_result_invalid"
)


OBJECTIVE_AGENT_PROVIDER_SAFETY_REASONS = [
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID,
]


PROVIDER_STATUS_TO_SAFETY_REASON = {
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_DISABLED: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_UNAVAILABLE: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_EMPTY: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_MALFORMED: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_VALIDATION_FAILED: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED
    ),
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_BLOCKED: (
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED
    ),
}


PROVIDER_SAFETY_REASON_TO_RUNTIME_STOP_REASON = {
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE: "",
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_DISABLED: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_PROVIDER_DISABLED
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_EMPTY_OUTPUT: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_MALFORMED_OUTPUT: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_VALIDATION_FAILED: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_BLOCKED: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_BLOCKED
    ),
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID: (
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR
    ),
}


RETRYABLE_PROVIDER_SAFETY_REASONS = [
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_UNAVAILABLE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
]


@dataclass(frozen=True)
class ObjectiveAgentProviderSafetyMapping:
    version: str
    mapped: bool

    mapping_id: str
    mapping_kind: str
    status: str

    provider_result_id: str = ""
    provider_result_version: str = ""
    provider_status: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    safety_reason: str = OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    runtime_stop_reason: str = ""

    safe_to_continue: bool = False
    should_stop_runtime: bool = False
    should_block_trusted_state: bool = True
    retryable: bool = False

    provider_was_called: bool = False
    elapsed_ms: int = 0
    prompt_ref: str = ""
    output_ref: str = ""

    error_message: str = ""

    # V5.29.3 intended behavior.
    maps_provider_status_to_safety_reason: bool = True
    maps_to_runtime_stop_reason: bool = True
    preserves_provider_metadata: bool = True
    blocks_untrusted_state: bool = True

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
class ObjectiveAgentProviderSafetyValidation:
    version: str
    is_valid: bool

    mapping_id: str = ""
    safety_reason: str = ""
    runtime_stop_reason: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def provider_status_to_safety_reason(status: str) -> str:
    return PROVIDER_STATUS_TO_SAFETY_REASON.get(
        _clean_text(status),
        OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID,
    )


def provider_safety_reason_to_runtime_stop_reason(safety_reason: str) -> str:
    return PROVIDER_SAFETY_REASON_TO_RUNTIME_STOP_REASON.get(
        _clean_text(safety_reason),
        OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_ERROR,
    )


def provider_safety_reason_is_retryable(safety_reason: str) -> bool:
    return _clean_text(safety_reason) in RETRYABLE_PROVIDER_SAFETY_REASONS


def map_provider_result_to_safety(
    *,
    provider_result: Optional[ObjectiveAgentProviderResult],
    mapping_id: str = "provider_safety_mapping",
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderSafetyMapping:
    cleaned_mapping_id = _clean_text(mapping_id) or "provider_safety_mapping"

    if provider_result is None:
        safety_reason = OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID
        runtime_stop_reason = provider_safety_reason_to_runtime_stop_reason(
            safety_reason
        )

        return ObjectiveAgentProviderSafetyMapping(
            version=OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
            mapped=False,
            mapping_id=cleaned_mapping_id,
            mapping_kind=OBJECTIVE_AGENT_PROVIDER_SAFETY_KIND,
            status=OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_BLOCKED,
            safety_reason=safety_reason,
            runtime_stop_reason=runtime_stop_reason,
            safe_to_continue=False,
            should_stop_runtime=True,
            should_block_trusted_state=True,
            retryable=False,
            error_message="Provider result is missing.",
            warning_flags=[],
            blocking_flags=["missing_provider_result"],
            metadata=dict(metadata or {}),
        )

    validation = validate_provider_result(provider_result)

    structural_validation_blockers = [
        flag
        for flag in validation.blocking_flags
        if not flag.startswith("provider_result_status:")
    ]

    if structural_validation_blockers:
        safety_reason = OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_RESULT_INVALID
    elif provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS:
        safety_reason = OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE
    else:
        safety_reason = provider_status_to_safety_reason(provider_result.status)

    runtime_stop_reason = provider_safety_reason_to_runtime_stop_reason(safety_reason)

    safe_to_continue = bool(
        provider_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and validation.is_valid
        and not provider_result.blocking_flags
    )

    should_stop_runtime = not safe_to_continue
    should_block_trusted_state = not bool(
        safe_to_continue
        and provider_result.trusted_state_update_allowed
        and provider_result.validation_passed
    )

    retryable = provider_safety_reason_is_retryable(safety_reason)

    blocking_flags = [
        *[
            f"provider_result:{flag}"
            for flag in validation.blocking_flags
        ],
    ]

    if should_stop_runtime and safety_reason != OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE:
        blocking_flags.append(f"provider_safety_reason:{safety_reason}")

    return ObjectiveAgentProviderSafetyMapping(
        version=OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
        mapped=True,
        mapping_id=cleaned_mapping_id,
        mapping_kind=OBJECTIVE_AGENT_PROVIDER_SAFETY_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_OK
            if safe_to_continue
            else OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_STOP
        ),
        provider_result_id=provider_result.result_id,
        provider_result_version=provider_result.version,
        provider_status=provider_result.status,
        provider_mode=provider_result.provider_mode,
        provider_name=provider_result.provider_name,
        model_name=provider_result.model_name,
        safety_reason=safety_reason,
        runtime_stop_reason=runtime_stop_reason,
        safe_to_continue=safe_to_continue,
        should_stop_runtime=should_stop_runtime,
        should_block_trusted_state=should_block_trusted_state,
        retryable=retryable,
        provider_was_called=provider_result.provider_was_called,
        elapsed_ms=provider_result.elapsed_ms,
        prompt_ref=provider_result.prompt_ref,
        output_ref=provider_result.output_ref,
        error_message=provider_result.error_message,
        maps_provider_status_to_safety_reason=True,
        maps_to_runtime_stop_reason=True,
        preserves_provider_metadata=True,
        blocks_untrusted_state=True,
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
        warning_flags=list(validation.warning_flags),
        blocking_flags=blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_safety_mapping(
    mapping: Optional[ObjectiveAgentProviderSafetyMapping],
) -> ObjectiveAgentProviderSafetyValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if mapping is None:
        return ObjectiveAgentProviderSafetyValidation(
            version=OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_safety_mapping"],
        )

    if mapping.version != OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION:
        blocking_flags.append("invalid_provider_safety_mapping_version")

    if not _clean_text(mapping.mapping_id):
        blocking_flags.append("missing_provider_safety_mapping_id")

    if mapping.mapping_kind != OBJECTIVE_AGENT_PROVIDER_SAFETY_KIND:
        blocking_flags.append("invalid_provider_safety_mapping_kind")

    if mapping.safety_reason not in OBJECTIVE_AGENT_PROVIDER_SAFETY_REASONS:
        blocking_flags.append(f"unknown_provider_safety_reason:{mapping.safety_reason}")

    expected_stop_reason = provider_safety_reason_to_runtime_stop_reason(
        mapping.safety_reason
    )

    if mapping.runtime_stop_reason != expected_stop_reason:
        blocking_flags.append("provider_safety_runtime_stop_reason_mismatch")

    if mapping.safe_to_continue and mapping.should_stop_runtime:
        blocking_flags.append("provider_safety_cannot_continue_and_stop")

    if mapping.safe_to_continue and mapping.status != OBJECTIVE_AGENT_PROVIDER_SAFETY_STATUS_OK:
        blocking_flags.append("provider_safety_continue_requires_ok_status")

    if mapping.should_stop_runtime and not mapping.runtime_stop_reason:
        blocking_flags.append("provider_safety_stop_requires_runtime_stop_reason")

    if mapping.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE:
        if mapping.runtime_stop_reason:
            blocking_flags.append("provider_safety_none_may_not_have_stop_reason")
        if mapping.should_stop_runtime:
            blocking_flags.append("provider_safety_none_may_not_stop_runtime")

    if mapping.should_block_trusted_state is False and not mapping.safe_to_continue:
        blocking_flags.append("provider_safety_may_not_trust_blocked_result")

    if not mapping.maps_provider_status_to_safety_reason:
        blocking_flags.append("provider_safety_must_map_provider_status")

    if not mapping.maps_to_runtime_stop_reason:
        blocking_flags.append("provider_safety_must_map_runtime_stop_reason")

    if not mapping.preserves_provider_metadata:
        blocking_flags.append("provider_safety_must_preserve_provider_metadata")

    if not mapping.blocks_untrusted_state:
        blocking_flags.append("provider_safety_must_block_untrusted_state")

    if mapping.calls_live_provider:
        blocking_flags.append("v5_29_3_provider_safety_may_not_call_live_provider")

    if mapping.executes_runtime_step:
        blocking_flags.append("v5_29_3_provider_safety_may_not_execute_runtime_step")

    if mapping.scans_runtime_state:
        blocking_flags.append("v5_29_3_provider_safety_may_not_scan_runtime_state")

    if mapping.plans_runtime_step:
        blocking_flags.append("v5_29_3_provider_safety_may_not_plan_runtime_step")

    if mapping.runs_runtime_loop:
        blocking_flags.append("v5_29_3_provider_safety_may_not_run_runtime_loop")

    if mapping.mutates_trusted_state:
        blocking_flags.append("v5_29_3_provider_safety_may_not_mutate_trusted_state")

    if mapping.creates_runtime_tasks:
        blocking_flags.append("v5_29_3_provider_safety_may_not_create_runtime_tasks")

    if mapping.mutates_runtime_topology:
        blocking_flags.append("v5_29_3_provider_safety_may_not_mutate_runtime_topology")

    if mapping.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_29_3_provider_safety_may_not_mutate_objective_tree_structure"
        )

    if mapping.recursive_execution_started:
        blocking_flags.append("v5_29_3_provider_safety_may_not_start_recursive_execution")

    if mapping.routes_or_controls_judgment:
        blocking_flags.append("v5_29_3_provider_safety_may_not_route_or_control_judgment")

    if mapping.organic_growth_enabled:
        blocking_flags.append("v5_29_3_provider_safety_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(mapping.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(mapping.blocking_flags),
    ]

    return ObjectiveAgentProviderSafetyValidation(
        version=OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
        is_valid=not merged_blocking_flags,
        mapping_id=mapping.mapping_id,
        safety_reason=mapping.safety_reason,
        runtime_stop_reason=mapping.runtime_stop_reason,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def provider_safety_blocks_trusted_state(
    mapping: Optional[ObjectiveAgentProviderSafetyMapping],
) -> bool:
    if mapping is None:
        return True

    validation = validate_provider_safety_mapping(mapping)

    return bool(
        not validation.is_valid
        or mapping.should_block_trusted_state
        or mapping.blocking_flags
    )


def objective_agent_provider_safety_boundary_summary() -> list[str]:
    return [
        "V5.29.3 maps provider-shaped errors and timeout outcomes into deterministic safety outcomes.",
        "It maps provider result statuses to provider safety reasons.",
        "It maps provider safety reasons to runtime stop reasons.",
        "It handles disabled, unavailable, timeout, empty, malformed, validation_failed, and blocked provider results.",
        "It marks unavailable and timeout as retryable provider safety outcomes.",
        "It blocks trusted state for failed or invalid provider results.",
        "It preserves provider metadata, model name, elapsed time, prompt ref, and output ref.",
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


def format_provider_safety_mapping(
    mapping: ObjectiveAgentProviderSafetyMapping,
) -> str:
    validation = validate_provider_safety_mapping(mapping)

    lines = [
        "OBJECTIVE AGENT PROVIDER SAFETY MAPPING",
        "=======================================",
        f"Version: {mapping.version}",
        f"Mapping id: {mapping.mapping_id}",
        f"Status: {mapping.status}",
        f"Provider result id: {mapping.provider_result_id or 'none'}",
        f"Provider status: {mapping.provider_status or 'none'}",
        f"Provider mode: {mapping.provider_mode or 'none'}",
        f"Provider name: {mapping.provider_name or 'none'}",
        f"Model name: {mapping.model_name or 'none'}",
        "",
        "Safety:",
        f"- Safety reason: {mapping.safety_reason}",
        f"- Runtime stop reason: {mapping.runtime_stop_reason or 'none'}",
        f"- Safe to continue: {mapping.safe_to_continue}",
        f"- Should stop runtime: {mapping.should_stop_runtime}",
        f"- Should block trusted state: {mapping.should_block_trusted_state}",
        f"- Retryable: {mapping.retryable}",
        "",
        "Provider metadata:",
        f"- Provider was called: {mapping.provider_was_called}",
        f"- Elapsed ms: {mapping.elapsed_ms}",
        f"- Prompt ref: {mapping.prompt_ref or 'none'}",
        f"- Output ref: {mapping.output_ref or 'none'}",
        "",
        "Mapping behavior:",
        f"- Maps provider status: {mapping.maps_provider_status_to_safety_reason}",
        f"- Maps runtime stop reason: {mapping.maps_to_runtime_stop_reason}",
        f"- Preserves provider metadata: {mapping.preserves_provider_metadata}",
        f"- Blocks untrusted state: {mapping.blocks_untrusted_state}",
        "",
        "Protected boundaries:",
        f"- Calls live provider: {mapping.calls_live_provider}",
        f"- Executes runtime step: {mapping.executes_runtime_step}",
        f"- Scans runtime state: {mapping.scans_runtime_state}",
        f"- Plans runtime step: {mapping.plans_runtime_step}",
        f"- Runs runtime loop: {mapping.runs_runtime_loop}",
        f"- Mutates trusted state: {mapping.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {mapping.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {mapping.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {mapping.mutates_objective_tree_structure}",
        f"- Recursive execution started: {mapping.recursive_execution_started}",
        f"- Routes/controls Judgment: {mapping.routes_or_controls_judgment}",
        f"- Organic growth enabled: {mapping.organic_growth_enabled}",
    ]

    if mapping.error_message:
        lines.extend(["", "Error message:", mapping.error_message])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()