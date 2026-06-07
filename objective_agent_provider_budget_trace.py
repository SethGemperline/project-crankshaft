from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_modes import (
    OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
    ObjectiveAgentProviderModeConfig,
    make_provider_disabled_mode_config,
    validate_provider_mode_config,
)
from objective_agent_provider_prompt_snapshot import (
    OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
    ObjectiveAgentProviderPromptSnapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
    ObjectiveAgentProviderResult,
    validate_provider_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
    ObjectiveAgentProviderSafetyMapping,
    validate_provider_safety_mapping,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.5
# PROVIDER BUDGET TRACE CONTRACT
# ============================================================
#
# What this module does:
# - Defines an inspectable provider budget trace.
# - Records provider mode budget limits.
# - Records prompt chars and rough token estimate from prompt snapshot.
# - Records timeout/output/call budget hints.
# - Optionally records provider result and provider safety outcome metadata.
# - Helps future runtime/history/UI show why provider work was allowed,
#   blocked, timed out, or safe to inspect.
#
# Boundary:
# - Contract/report only.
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


OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION = (
    "v5_29_5_provider_budget_trace"
)

OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_KIND = (
    "objective_agent_provider_budget_trace"
)

OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BUILT = "provider_budget_trace_built"
OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BLOCKED = "provider_budget_trace_blocked"


@dataclass(frozen=True)
class ObjectiveAgentProviderBudgetTrace:
    version: str
    built: bool

    trace_id: str
    trace_kind: str
    status: str

    provider_mode_config_version: str = ""
    prompt_snapshot_version: str = ""
    provider_result_version: str = ""
    provider_safety_version: str = ""

    provider_mode_config_id: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    snapshot_id: str = ""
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
    provider_call_budget_available: bool = False

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_was_called: bool = False
    provider_elapsed_ms: int = 0

    provider_safety_mapping_id: str = ""
    provider_safety_reason: str = ""
    runtime_stop_reason: str = ""
    safe_to_continue: bool = False
    should_stop_runtime: bool = False
    should_block_trusted_state: bool = True
    retryable: bool = False

    # V5.29.5 intended behavior.
    records_provider_budget: bool = True
    records_prompt_size: bool = True
    records_token_estimate: bool = True
    records_timeout_and_output_limits: bool = True
    records_provider_result_metadata: bool = True
    records_provider_safety_metadata: bool = True
    inspectable_without_provider_call: bool = True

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
class ObjectiveAgentProviderBudgetTraceValidation:
    version: str
    is_valid: bool

    trace_id: str = ""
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


def provider_call_budget_available(
    *,
    provider_calls_allowed: bool,
    max_provider_calls_per_step: int,
    max_provider_calls_per_loop: int,
) -> bool:
    return bool(
        provider_calls_allowed
        and int(max_provider_calls_per_step) > 0
        and int(max_provider_calls_per_loop) > 0
    )


def build_provider_budget_trace(
    *,
    trace_id: str,
    provider_mode_config: Optional[ObjectiveAgentProviderModeConfig] = None,
    prompt_snapshot: Optional[ObjectiveAgentProviderPromptSnapshot] = None,
    provider_result: Optional[ObjectiveAgentProviderResult] = None,
    provider_safety_mapping: Optional[ObjectiveAgentProviderSafetyMapping] = None,
    prompt_ref: str = "",
    output_ref: str = "",
    runtime_step_id: str = "",
    loop_id: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderBudgetTrace:
    selected_config = provider_mode_config or make_provider_disabled_mode_config()

    config_validation = validate_provider_mode_config(selected_config)
    snapshot_validation = validate_provider_prompt_snapshot(prompt_snapshot)
    result_validation = validate_provider_result(provider_result) if provider_result is not None else None
    safety_validation = (
        validate_provider_safety_mapping(provider_safety_mapping)
        if provider_safety_mapping is not None
        else None
    )

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"provider_mode:{flag}"
            for flag in config_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"provider_mode:{flag}"
            for flag in config_validation.blocking_flags
        ],
    ]

    if prompt_snapshot is None:
        merged_blocking_flags.append("missing_provider_prompt_snapshot")
    else:
        merged_warning_flags.extend(
            f"prompt_snapshot:{flag}"
            for flag in snapshot_validation.warning_flags
        )
        merged_blocking_flags.extend(
            f"prompt_snapshot:{flag}"
            for flag in snapshot_validation.blocking_flags
        )

    if result_validation is not None:
        merged_warning_flags.extend(
            f"provider_result:{flag}"
            for flag in result_validation.warning_flags
        )

    if safety_validation is not None:
        merged_warning_flags.extend(
            f"provider_safety:{flag}"
            for flag in safety_validation.warning_flags
        )

    if not _clean_text(trace_id):
        merged_blocking_flags.append("missing_provider_budget_trace_id")

    selected_prompt_ref = _clean_text(prompt_ref)
    selected_output_ref = _clean_text(output_ref)

    if prompt_snapshot is not None:
        selected_prompt_ref = selected_prompt_ref or prompt_snapshot.snapshot_id
        selected_output_ref = selected_output_ref or prompt_snapshot.validation_contract_ref

    if provider_result is not None:
        selected_prompt_ref = selected_prompt_ref or provider_result.prompt_ref
        selected_output_ref = selected_output_ref or provider_result.output_ref

    budget_available = provider_call_budget_available(
        provider_calls_allowed=selected_config.provider_calls_allowed,
        max_provider_calls_per_step=selected_config.max_provider_calls_per_step,
        max_provider_calls_per_loop=selected_config.max_provider_calls_per_loop,
    )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderBudgetTrace(
        version=OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
        built=built,
        trace_id=_clean_text(trace_id) or "provider_budget_trace",
        trace_kind=OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_STATUS_BLOCKED
        ),
        provider_mode_config_version=OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
        prompt_snapshot_version=(
            prompt_snapshot.version
            if prompt_snapshot is not None
            else ""
        ),
        provider_result_version=(
            provider_result.version
            if provider_result is not None
            else ""
        ),
        provider_safety_version=(
            provider_safety_mapping.version
            if provider_safety_mapping is not None
            else ""
        ),
        provider_mode_config_id=selected_config.config_id,
        provider_mode=selected_config.provider_mode,
        provider_name=selected_config.provider_name,
        model_name=selected_config.model_name,
        snapshot_id=(
            prompt_snapshot.snapshot_id
            if prompt_snapshot is not None
            else ""
        ),
        prompt_ref=selected_prompt_ref,
        output_ref=selected_output_ref,
        objective_tree_id=(
            prompt_snapshot.objective_tree_id
            if prompt_snapshot is not None
            else ""
        ),
        node_id=(
            prompt_snapshot.node_id
            if prompt_snapshot is not None
            else ""
        ),
        node_label=(
            prompt_snapshot.node_label
            if prompt_snapshot is not None
            else ""
        ),
        node_depth=(
            prompt_snapshot.node_depth
            if prompt_snapshot is not None
            else 0
        ),
        node_path_labels=(
            list(prompt_snapshot.node_path_labels)
            if prompt_snapshot is not None
            else []
        ),
        runtime_step_id=(
            _clean_text(runtime_step_id)
            or (
                prompt_snapshot.runtime_step_id
                if prompt_snapshot is not None
                else ""
            )
        ),
        loop_id=(
            _clean_text(loop_id)
            or (
                prompt_snapshot.loop_id
                if prompt_snapshot is not None
                else ""
            )
        ),
        prompt_char_count=(
            prompt_snapshot.prompt_char_count
            if prompt_snapshot is not None
            else 0
        ),
        context_char_count=(
            prompt_snapshot.context_char_count
            if prompt_snapshot is not None
            else 0
        ),
        prompt_token_estimate=(
            prompt_snapshot.prompt_token_estimate
            if prompt_snapshot is not None
            else 0
        ),
        max_output_chars=_non_negative_int(selected_config.max_output_chars),
        timeout_ms=_non_negative_int(selected_config.timeout_ms),
        max_provider_calls_per_step=_non_negative_int(
            selected_config.max_provider_calls_per_step
        ),
        max_provider_calls_per_loop=_non_negative_int(
            selected_config.max_provider_calls_per_loop
        ),
        provider_calls_allowed=selected_config.provider_calls_allowed,
        live_provider_allowed=selected_config.live_provider_allowed,
        deterministic_fixture_allowed=selected_config.deterministic_fixture_allowed,
        provider_call_budget_available=budget_available,
        provider_result_id=(
            provider_result.result_id
            if provider_result is not None
            else ""
        ),
        provider_result_status=(
            provider_result.status
            if provider_result is not None
            else ""
        ),
        provider_was_called=(
            provider_result.provider_was_called
            if provider_result is not None
            else False
        ),
        provider_elapsed_ms=(
            provider_result.elapsed_ms
            if provider_result is not None
            else 0
        ),
        provider_safety_mapping_id=(
            provider_safety_mapping.mapping_id
            if provider_safety_mapping is not None
            else ""
        ),
        provider_safety_reason=(
            provider_safety_mapping.safety_reason
            if provider_safety_mapping is not None
            else ""
        ),
        runtime_stop_reason=(
            provider_safety_mapping.runtime_stop_reason
            if provider_safety_mapping is not None
            else ""
        ),
        safe_to_continue=(
            provider_safety_mapping.safe_to_continue
            if provider_safety_mapping is not None
            else False
        ),
        should_stop_runtime=(
            provider_safety_mapping.should_stop_runtime
            if provider_safety_mapping is not None
            else False
        ),
        should_block_trusted_state=(
            provider_safety_mapping.should_block_trusted_state
            if provider_safety_mapping is not None
            else True
        ),
        retryable=(
            provider_safety_mapping.retryable
            if provider_safety_mapping is not None
            else False
        ),
        records_provider_budget=True,
        records_prompt_size=True,
        records_token_estimate=True,
        records_timeout_and_output_limits=True,
        records_provider_result_metadata=True,
        records_provider_safety_metadata=True,
        inspectable_without_provider_call=True,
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


def validate_provider_budget_trace(
    trace: Optional[ObjectiveAgentProviderBudgetTrace],
) -> ObjectiveAgentProviderBudgetTraceValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if trace is None:
        return ObjectiveAgentProviderBudgetTraceValidation(
            version=OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_budget_trace"],
        )

    if trace.version != OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION:
        blocking_flags.append("invalid_provider_budget_trace_version")

    if not _clean_text(trace.trace_id):
        blocking_flags.append("missing_provider_budget_trace_id")

    if trace.trace_kind != OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_KIND:
        blocking_flags.append("invalid_provider_budget_trace_kind")

    if trace.prompt_snapshot_version not in [
        "",
        OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
    ]:
        blocking_flags.append("invalid_prompt_snapshot_version_ref")

    if trace.provider_result_version not in [
        "",
        OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
    ]:
        blocking_flags.append("invalid_provider_result_version_ref")

    if trace.provider_safety_version not in [
        "",
        OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
    ]:
        blocking_flags.append("invalid_provider_safety_version_ref")

    if trace.prompt_char_count < 0:
        blocking_flags.append("provider_budget_prompt_char_count_must_not_be_negative")

    if trace.context_char_count < 0:
        blocking_flags.append("provider_budget_context_char_count_must_not_be_negative")

    if trace.prompt_token_estimate < 0:
        blocking_flags.append("provider_budget_token_estimate_must_not_be_negative")

    if trace.prompt_char_count > 0 and trace.prompt_token_estimate < 1:
        blocking_flags.append("provider_budget_token_estimate_missing_for_prompt")

    if trace.max_output_chars < 0:
        blocking_flags.append("provider_budget_max_output_chars_must_not_be_negative")

    if trace.timeout_ms < 0:
        blocking_flags.append("provider_budget_timeout_must_not_be_negative")

    if trace.max_provider_calls_per_step < 0:
        blocking_flags.append("provider_budget_step_calls_must_not_be_negative")

    if trace.max_provider_calls_per_loop < 0:
        blocking_flags.append("provider_budget_loop_calls_must_not_be_negative")

    expected_budget_available = provider_call_budget_available(
        provider_calls_allowed=trace.provider_calls_allowed,
        max_provider_calls_per_step=trace.max_provider_calls_per_step,
        max_provider_calls_per_loop=trace.max_provider_calls_per_loop,
    )

    if trace.provider_call_budget_available != expected_budget_available:
        blocking_flags.append("provider_call_budget_available_mismatch")

    if not trace.records_provider_budget:
        blocking_flags.append("provider_budget_trace_must_record_provider_budget")

    if not trace.records_prompt_size:
        blocking_flags.append("provider_budget_trace_must_record_prompt_size")

    if not trace.records_token_estimate:
        blocking_flags.append("provider_budget_trace_must_record_token_estimate")

    if not trace.records_timeout_and_output_limits:
        blocking_flags.append("provider_budget_trace_must_record_timeout_and_output_limits")

    if not trace.records_provider_result_metadata:
        blocking_flags.append("provider_budget_trace_must_record_provider_result_metadata")

    if not trace.records_provider_safety_metadata:
        blocking_flags.append("provider_budget_trace_must_record_provider_safety_metadata")

    if not trace.inspectable_without_provider_call:
        blocking_flags.append("provider_budget_trace_must_be_inspectable_without_provider_call")

    if trace.calls_live_provider:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_call_live_provider")

    if trace.executes_runtime_step:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_execute_runtime_step")

    if trace.scans_runtime_state:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_scan_runtime_state")

    if trace.plans_runtime_step:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_plan_runtime_step")

    if trace.runs_runtime_loop:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_run_runtime_loop")

    if trace.mutates_trusted_state:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_mutate_trusted_state")

    if trace.creates_runtime_tasks:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_create_runtime_tasks")

    if trace.mutates_runtime_topology:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_mutate_runtime_topology")

    if trace.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_29_5_provider_budget_trace_may_not_mutate_objective_tree_structure"
        )

    if trace.recursive_execution_started:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_start_recursive_execution")

    if trace.routes_or_controls_judgment:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_route_or_control_judgment")

    if trace.organic_growth_enabled:
        blocking_flags.append("v5_29_5_provider_budget_trace_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(trace.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(trace.blocking_flags),
    ]

    return ObjectiveAgentProviderBudgetTraceValidation(
        version=OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
        is_valid=not merged_blocking_flags,
        trace_id=trace.trace_id,
        provider_mode=trace.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_budget_trace_boundary_summary() -> list[str]:
    return [
        "V5.29.5 defines an inspectable provider budget trace contract.",
        "It records provider mode configuration and call permissions.",
        "It records prompt character count, context character count, and rough token estimate.",
        "It records timeout, max output chars, and provider-call budgets.",
        "It records ObjectiveTree node id, label, depth, and path labels from the prompt snapshot.",
        "It can record provider result status, elapsed time, and provider-was-called metadata.",
        "It can record provider safety reason, runtime stop reason, retryability, and trusted-state blocking.",
        "It remains inspectable without requiring a provider call.",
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


def format_provider_budget_trace(trace: ObjectiveAgentProviderBudgetTrace) -> str:
    validation = validate_provider_budget_trace(trace)

    lines = [
        "OBJECTIVE AGENT PROVIDER BUDGET TRACE",
        "=====================================",
        f"Version: {trace.version}",
        f"Built: {trace.built}",
        f"Status: {trace.status}",
        f"Trace id: {trace.trace_id}",
        "",
        "Provider:",
        f"- Mode: {trace.provider_mode or 'none'}",
        f"- Config id: {trace.provider_mode_config_id or 'none'}",
        f"- Provider: {trace.provider_name or 'none'}",
        f"- Model: {trace.model_name or 'none'}",
        f"- Provider calls allowed: {trace.provider_calls_allowed}",
        f"- Live provider allowed: {trace.live_provider_allowed}",
        f"- Deterministic fixture allowed: {trace.deterministic_fixture_allowed}",
        f"- Call budget available: {trace.provider_call_budget_available}",
        "",
        "Prompt budget:",
        f"- Snapshot id: {trace.snapshot_id or 'none'}",
        f"- Prompt chars: {trace.prompt_char_count}",
        f"- Context chars: {trace.context_char_count}",
        f"- Rough token estimate: {trace.prompt_token_estimate}",
        f"- Max output chars: {trace.max_output_chars}",
        f"- Timeout ms: {trace.timeout_ms}",
        f"- Max calls per step: {trace.max_provider_calls_per_step}",
        f"- Max calls per loop: {trace.max_provider_calls_per_loop}",
        "",
        "ObjectiveTree node:",
        f"- Tree id: {trace.objective_tree_id or 'none'}",
        f"- Node id: {trace.node_id or 'none'}",
        f"- Label: {trace.node_label or 'none'}",
        f"- Depth: {trace.node_depth}",
        f"- Path labels: {' > '.join(trace.node_path_labels) if trace.node_path_labels else 'none'}",
        "",
        "Provider result:",
        f"- Result id: {trace.provider_result_id or 'none'}",
        f"- Result status: {trace.provider_result_status or 'none'}",
        f"- Provider was called: {trace.provider_was_called}",
        f"- Elapsed ms: {trace.provider_elapsed_ms}",
        "",
        "Provider safety:",
        f"- Mapping id: {trace.provider_safety_mapping_id or 'none'}",
        f"- Safety reason: {trace.provider_safety_reason or 'none'}",
        f"- Runtime stop reason: {trace.runtime_stop_reason or 'none'}",
        f"- Safe to continue: {trace.safe_to_continue}",
        f"- Should stop runtime: {trace.should_stop_runtime}",
        f"- Should block trusted state: {trace.should_block_trusted_state}",
        f"- Retryable: {trace.retryable}",
        "",
        "Trace refs:",
        f"- Prompt ref: {trace.prompt_ref or 'none'}",
        f"- Output ref: {trace.output_ref or 'none'}",
        f"- Runtime step id: {trace.runtime_step_id or 'none'}",
        f"- Loop id: {trace.loop_id or 'none'}",
        "",
        "Trace boundary:",
        f"- Records provider budget: {trace.records_provider_budget}",
        f"- Records prompt size: {trace.records_prompt_size}",
        f"- Records token estimate: {trace.records_token_estimate}",
        f"- Records timeout/output limits: {trace.records_timeout_and_output_limits}",
        f"- Records provider result metadata: {trace.records_provider_result_metadata}",
        f"- Records provider safety metadata: {trace.records_provider_safety_metadata}",
        f"- Inspectable without provider call: {trace.inspectable_without_provider_call}",
        f"- Calls live provider: {trace.calls_live_provider}",
        f"- Executes runtime step: {trace.executes_runtime_step}",
        f"- Scans runtime state: {trace.scans_runtime_state}",
        f"- Plans runtime step: {trace.plans_runtime_step}",
        f"- Runs runtime loop: {trace.runs_runtime_loop}",
        f"- Mutates trusted state: {trace.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {trace.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {trace.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {trace.mutates_objective_tree_structure}",
        f"- Recursive execution started: {trace.recursive_execution_started}",
        f"- Routes/controls Judgment: {trace.routes_or_controls_judgment}",
        f"- Organic growth enabled: {trace.organic_growth_enabled}",
    ]

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()