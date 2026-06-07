from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_budget_trace import (
    OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
    build_provider_budget_trace,
    validate_provider_budget_trace,
)
from objective_agent_provider_modes import (
    OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
    make_deterministic_provider_mode_config,
    make_live_ollama_provider_mode_config,
    make_provider_disabled_mode_config,
    validate_provider_mode_config,
)
from objective_agent_provider_prompt_snapshot import (
    OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
    build_provider_prompt_snapshot,
    validate_provider_prompt_snapshot,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
    make_provider_success_result,
    make_provider_timeout_result,
    validate_provider_result,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT,
    OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
    map_provider_result_to_safety,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.6
# PROVIDER READINESS BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.29 provider-readiness boundary.
# - Confirms provider result envelopes exist.
# - Confirms provider mode config remains provider-disabled by default.
# - Confirms provider failure/error mapping exists.
# - Confirms provider prompt snapshots include node depth/path.
# - Confirms provider budget traces include prompt size and rough token estimate.
# - Confirms live provider configuration can be inspected without calling provider.
#
# Boundary:
# - Freeze/report validation only.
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


OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_VERSION = (
    "v5_29_6_provider_readiness_boundary_freeze"
)

OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_KIND = (
    "objective_agent_v5_29_provider_readiness_boundary_freeze"
)

OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_PASSED = (
    "v5_29_provider_readiness_freeze_passed"
)
OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_BLOCKED = (
    "v5_29_provider_readiness_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV529ProviderReadinessFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV529ProviderReadinessFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV529ProviderReadinessFreezeModuleRecord] = field(
        default_factory=list
    )

    provider_disabled_config_valid: bool = False
    deterministic_config_valid: bool = False
    live_config_inspectable_without_call: bool = False

    provider_success_result_valid: bool = False
    provider_success_status: str = ""
    provider_success_safe_to_continue: bool = False
    provider_success_safety_reason: str = ""

    provider_timeout_status: str = ""
    provider_timeout_safety_reason: str = ""
    provider_timeout_retryable: bool = False
    provider_timeout_blocks_trust: bool = True

    prompt_snapshot_valid: bool = False
    prompt_snapshot_id: str = ""
    prompt_node_depth: int = 0
    prompt_node_path_labels: list[str] = field(default_factory=list)
    prompt_token_estimate: int = 0
    prompt_char_count: int = 0
    context_char_count: int = 0

    budget_trace_valid: bool = False
    budget_trace_id: str = ""
    budget_provider_mode: str = ""
    budget_prompt_token_estimate: int = 0
    budget_max_output_chars: int = 0
    budget_timeout_ms: int = 0
    budget_provider_call_budget_available: bool = False

    live_budget_trace_valid: bool = False
    live_budget_provider_call_budget_available: bool = False
    live_budget_timeout_ms: int = 0
    live_budget_max_output_chars: int = 0

    # V5.29 intended behavior.
    freezes_provider_result_envelope: bool = True
    freezes_provider_mode_config: bool = True
    freezes_provider_safety_mapping: bool = True
    freezes_provider_prompt_snapshot: bool = True
    freezes_provider_budget_trace: bool = True
    provider_disabled_by_default: bool = True
    provider_neutral_runtime: bool = True
    normal_smoke_requires_provider: bool = False
    prompt_snapshots_record_node_depth_and_path: bool = True
    budget_traces_record_token_estimate: bool = True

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

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["module_records"] = [
            record.to_dict()
            for record in self.module_records
        ]

        return payload


def build_objective_agent_v5_29_provider_readiness_module_inventory() -> list[
    ObjectiveAgentV529ProviderReadinessFreezeModuleRecord
]:
    return [
        ObjectiveAgentV529ProviderReadinessFreezeModuleRecord(
            slice_label="V5.29.1",
            module_name="objective_agent_provider_result.py",
            version=OBJECTIVE_AGENT_PROVIDER_RESULT_VERSION,
            purpose="Defines normalized ProviderResult envelope for provider-shaped success and failure outcomes.",
        ),
        ObjectiveAgentV529ProviderReadinessFreezeModuleRecord(
            slice_label="V5.29.2",
            module_name="objective_agent_provider_modes.py",
            version=OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
            purpose="Defines provider mode configuration with provider_disabled as safe default.",
        ),
        ObjectiveAgentV529ProviderReadinessFreezeModuleRecord(
            slice_label="V5.29.3",
            module_name="objective_agent_provider_safety.py",
            version=OBJECTIVE_AGENT_PROVIDER_SAFETY_VERSION,
            purpose="Maps provider-shaped errors and timeouts to deterministic safety outcomes.",
        ),
        ObjectiveAgentV529ProviderReadinessFreezeModuleRecord(
            slice_label="V5.29.4",
            module_name="objective_agent_provider_prompt_snapshot.py",
            version=OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
            purpose="Defines inspectable provider prompt snapshots with node depth/path and trace refs.",
        ),
        ObjectiveAgentV529ProviderReadinessFreezeModuleRecord(
            slice_label="V5.29.5",
            module_name="objective_agent_provider_budget_trace.py",
            version=OBJECTIVE_AGENT_PROVIDER_BUDGET_TRACE_VERSION,
            purpose="Defines inspectable provider budget traces with call budget, timeout/output limits, and token estimate.",
        ),
    ]


def objective_agent_v5_29_provider_readiness_freeze_boundary_summary() -> list[str]:
    return [
        "V5.29.6 freezes the provider-readiness boundary.",
        "It confirms ProviderResult envelopes exist.",
        "It confirms provider mode configuration keeps provider_disabled as the safe default.",
        "It confirms deterministic fixture mode does not call live providers.",
        "It confirms live provider mode is inspectable only when explicitly configured.",
        "It confirms provider error/timeout mapping exists.",
        "It confirms prompt snapshots record ObjectiveTree node id, label, depth, and path.",
        "It confirms budget traces record prompt chars, context chars, and rough token estimate.",
        "It confirms budget traces record timeout, output limits, and provider-call budget visibility.",
        "It keeps the runtime provider-neutral rather than Ollama-specific.",
        "It keeps normal smoke tests provider-disabled and deterministic.",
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


def run_objective_agent_v5_29_provider_readiness_freeze_validation(
    *,
    report_id: str = "v5_29_6_provider_readiness_boundary_freeze",
) -> ObjectiveAgentV529ProviderReadinessFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_29_provider_readiness_module_inventory()

    expected_labels = [
        "V5.29.1",
        "V5.29.2",
        "V5.29.3",
        "V5.29.4",
        "V5.29.5",
    ]

    observed_labels = [
        record.slice_label
        for record in inventory
    ]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_29_provider_readiness_inventory_order_mismatch")

    disabled_config = make_provider_disabled_mode_config(
        config_id="v5_29_6_disabled_provider_config",
    )
    deterministic_config = make_deterministic_provider_mode_config(
        config_id="v5_29_6_deterministic_provider_config",
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        max_output_chars=2500,
    )
    live_config = make_live_ollama_provider_mode_config(
        config_id="v5_29_6_live_ollama_inspection_config",
        model_name="llama_fixture",
        max_provider_calls_per_step=1,
        max_provider_calls_per_loop=1,
        timeout_ms=15000,
        max_output_chars=1200,
        explicit_live_opt_in=True,
    )

    disabled_validation = validate_provider_mode_config(disabled_config)
    deterministic_validation = validate_provider_mode_config(deterministic_config)
    live_validation = validate_provider_mode_config(live_config)

    blocking_flags.extend(
        f"disabled_config:{flag}"
        for flag in disabled_validation.blocking_flags
    )
    blocking_flags.extend(
        f"deterministic_config:{flag}"
        for flag in deterministic_validation.blocking_flags
    )
    blocking_flags.extend(
        f"live_config:{flag}"
        for flag in live_validation.blocking_flags
    )

    success_result = make_provider_success_result(
        result_id="v5_29_6_success_provider_result",
        provider_mode=OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC,
        provider_name="deterministic_fixture",
        model_name="fixture_model",
        prompt_ref="v5_29_6_prompt_ref",
        output_ref="v5_29_6_output_ref",
        text="Deterministic provider-shaped success.",
        structured_payload={"answer": "safe fixture output"},
        validation_passed=True,
        trusted_state_update_allowed=True,
        provider_was_called=False,
        elapsed_ms=4,
    )

    success_validation = validate_provider_result(success_result)
    success_safety = map_provider_result_to_safety(
        provider_result=success_result,
        mapping_id="v5_29_6_success_provider_safety",
    )

    blocking_flags.extend(
        f"success_provider_result:{flag}"
        for flag in success_validation.blocking_flags
    )

    timeout_result = make_provider_timeout_result(
        result_id="v5_29_6_timeout_provider_result",
        model_name="llama_fixture",
        prompt_ref="v5_29_6_timeout_prompt_ref",
        output_ref="v5_29_6_timeout_output_ref",
        elapsed_ms=15000,
    )

    timeout_safety = map_provider_result_to_safety(
        provider_result=timeout_result,
        mapping_id="v5_29_6_timeout_provider_safety",
    )

    prompt_snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_6_character_system_prompt_snapshot",
        prompt_text=(
            "You are answering as Character System. Summarize how the child "
            "character answers support the Story Outline."
        ),
        prompt_purpose="Freeze provider prompt snapshot boundary.",
        provider_mode_config=deterministic_config,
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
        validation_contract_ref="v5_29_provider_validation_future",
        trace_id="trace_v5_29_6_character_system",
        runtime_step_id="runtime_step_answer_uphill",
        loop_id="loop_v5_29_6_provider_readiness",
        created_at="2026-06-06T19:30:00+00:00",
    )

    prompt_validation = validate_provider_prompt_snapshot(prompt_snapshot)

    blocking_flags.extend(
        f"prompt_snapshot:{flag}"
        for flag in prompt_validation.blocking_flags
    )
    warning_flags.extend(
        f"prompt_snapshot:{flag}"
        for flag in prompt_validation.warning_flags
    )

    budget_trace = build_provider_budget_trace(
        trace_id="v5_29_6_success_budget_trace",
        provider_mode_config=deterministic_config,
        prompt_snapshot=prompt_snapshot,
        provider_result=success_result,
        provider_safety_mapping=success_safety,
    )

    budget_validation = validate_provider_budget_trace(budget_trace)

    blocking_flags.extend(
        f"budget_trace:{flag}"
        for flag in budget_validation.blocking_flags
    )
    warning_flags.extend(
        f"budget_trace:{flag}"
        for flag in budget_validation.warning_flags
    )

    live_prompt_snapshot = build_provider_prompt_snapshot(
        snapshot_id="v5_29_6_live_prompt_snapshot",
        prompt_text="This live-mode prompt is inspectable, but this freeze does not call a provider.",
        prompt_purpose="Freeze live provider budget visibility without provider call.",
        provider_mode_config=live_config,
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
        trace_id="trace_v5_29_6_live_budget",
    )

    live_budget_trace = build_provider_budget_trace(
        trace_id="v5_29_6_live_budget_trace",
        provider_mode_config=live_config,
        prompt_snapshot=live_prompt_snapshot,
    )

    live_budget_validation = validate_provider_budget_trace(live_budget_trace)

    blocking_flags.extend(
        f"live_budget_trace:{flag}"
        for flag in live_budget_validation.blocking_flags
    )
    warning_flags.extend(
        f"live_budget_trace:{flag}"
        for flag in live_budget_validation.warning_flags
    )

    provider_boundary_ok = all(
        [
            not budget_trace.calls_live_provider,
            not budget_trace.executes_runtime_step,
            not budget_trace.scans_runtime_state,
            not budget_trace.plans_runtime_step,
            not budget_trace.runs_runtime_loop,
            not budget_trace.mutates_trusted_state,
            not budget_trace.creates_runtime_tasks,
            not budget_trace.mutates_runtime_topology,
            not budget_trace.mutates_objective_tree_structure,
            not budget_trace.recursive_execution_started,
            not budget_trace.routes_or_controls_judgment,
            not budget_trace.organic_growth_enabled,
            not live_budget_trace.calls_live_provider,
            not live_budget_trace.executes_runtime_step,
            not live_budget_trace.runs_runtime_loop,
            not live_budget_trace.mutates_trusted_state,
        ]
    )

    if not provider_boundary_ok:
        blocking_flags.append("v5_29_provider_readiness_boundary_check_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 5
        and disabled_validation.is_valid
        and deterministic_validation.is_valid
        and live_validation.is_valid
        and success_validation.is_valid
        and success_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS
        and success_safety.safe_to_continue
        and success_safety.safety_reason == OBJECTIVE_AGENT_SAFETY_REASON_NONE_COMPAT()
        and timeout_result.status == OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_TIMEOUT
        and timeout_safety.safety_reason == OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_PROVIDER_TIMEOUT
        and timeout_safety.retryable
        and timeout_safety.should_block_trusted_state
        and prompt_validation.is_valid
        and prompt_snapshot.node_depth == 2
        and prompt_snapshot.node_path_labels == [
            "Novel Project",
            "Story Outline",
            "Character System",
        ]
        and prompt_snapshot.prompt_token_estimate > 0
        and budget_validation.is_valid
        and budget_trace.provider_mode == OBJECTIVE_AGENT_PROVIDER_MODE_DETERMINISTIC
        and budget_trace.prompt_token_estimate == prompt_snapshot.prompt_token_estimate
        and budget_trace.max_output_chars == 2500
        and not budget_trace.provider_call_budget_available
        and live_budget_validation.is_valid
        and live_budget_trace.provider_call_budget_available
        and live_budget_trace.timeout_ms == 15000
        and live_budget_trace.max_output_chars == 1200
        and provider_boundary_ok
    )

    report = ObjectiveAgentV529ProviderReadinessFreezeReport(
        version=OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_29_PROVIDER_READINESS_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        provider_disabled_config_valid=disabled_validation.is_valid,
        deterministic_config_valid=deterministic_validation.is_valid,
        live_config_inspectable_without_call=(
            live_validation.is_valid
            and live_budget_validation.is_valid
            and not live_budget_trace.calls_live_provider
        ),
        provider_success_result_valid=success_validation.is_valid,
        provider_success_status=success_result.status,
        provider_success_safe_to_continue=success_safety.safe_to_continue,
        provider_success_safety_reason=success_safety.safety_reason,
        provider_timeout_status=timeout_result.status,
        provider_timeout_safety_reason=timeout_safety.safety_reason,
        provider_timeout_retryable=timeout_safety.retryable,
        provider_timeout_blocks_trust=timeout_safety.should_block_trusted_state,
        prompt_snapshot_valid=prompt_validation.is_valid,
        prompt_snapshot_id=prompt_snapshot.snapshot_id,
        prompt_node_depth=prompt_snapshot.node_depth,
        prompt_node_path_labels=list(prompt_snapshot.node_path_labels),
        prompt_token_estimate=prompt_snapshot.prompt_token_estimate,
        prompt_char_count=prompt_snapshot.prompt_char_count,
        context_char_count=prompt_snapshot.context_char_count,
        budget_trace_valid=budget_validation.is_valid,
        budget_trace_id=budget_trace.trace_id,
        budget_provider_mode=budget_trace.provider_mode,
        budget_prompt_token_estimate=budget_trace.prompt_token_estimate,
        budget_max_output_chars=budget_trace.max_output_chars,
        budget_timeout_ms=budget_trace.timeout_ms,
        budget_provider_call_budget_available=budget_trace.provider_call_budget_available,
        live_budget_trace_valid=live_budget_validation.is_valid,
        live_budget_provider_call_budget_available=(
            live_budget_trace.provider_call_budget_available
        ),
        live_budget_timeout_ms=live_budget_trace.timeout_ms,
        live_budget_max_output_chars=live_budget_trace.max_output_chars,
        freezes_provider_result_envelope=True,
        freezes_provider_mode_config=True,
        freezes_provider_safety_mapping=True,
        freezes_provider_prompt_snapshot=True,
        freezes_provider_budget_trace=True,
        provider_disabled_by_default=True,
        provider_neutral_runtime=True,
        normal_smoke_requires_provider=False,
        prompt_snapshots_record_node_depth_and_path=True,
        budget_traces_record_token_estimate=True,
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
            "V5.29 provider-readiness freeze passed: provider envelopes, modes, safety mapping, prompt snapshots, and budget traces are inspectable without live provider calls."
            if passed
            else "V5.29 provider-readiness freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return report


def OBJECTIVE_AGENT_SAFETY_REASON_NONE_COMPAT() -> str:
    return OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE


def format_objective_agent_v5_29_provider_readiness_freeze_report(
    report: ObjectiveAgentV529ProviderReadinessFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.29 PROVIDER READINESS BOUNDARY FREEZE",
        "========================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Module inventory:",
        f"- Count: {report.module_inventory_count}",
    ]

    for record in report.module_records:
        lines.append(
            f"- {record.slice_label}: {record.module_name} "
            f"({record.version})"
        )

    lines.extend(
        [
            "",
            "Provider modes:",
            f"- Disabled config valid: {report.provider_disabled_config_valid}",
            f"- Deterministic config valid: {report.deterministic_config_valid}",
            f"- Live config inspectable without call: {report.live_config_inspectable_without_call}",
            "",
            "Provider result / safety:",
            f"- Success result valid: {report.provider_success_result_valid}",
            f"- Success status: {report.provider_success_status}",
            f"- Success safe to continue: {report.provider_success_safe_to_continue}",
            f"- Success safety reason: {report.provider_success_safety_reason}",
            f"- Timeout status: {report.provider_timeout_status}",
            f"- Timeout safety reason: {report.provider_timeout_safety_reason}",
            f"- Timeout retryable: {report.provider_timeout_retryable}",
            f"- Timeout blocks trust: {report.provider_timeout_blocks_trust}",
            "",
            "Prompt snapshot:",
            f"- Valid: {report.prompt_snapshot_valid}",
            f"- Snapshot id: {report.prompt_snapshot_id}",
            f"- Node depth: {report.prompt_node_depth}",
            f"- Node path labels: {' > '.join(report.prompt_node_path_labels)}",
            f"- Prompt chars: {report.prompt_char_count}",
            f"- Context chars: {report.context_char_count}",
            f"- Rough token estimate: {report.prompt_token_estimate}",
            "",
            "Budget trace:",
            f"- Valid: {report.budget_trace_valid}",
            f"- Trace id: {report.budget_trace_id}",
            f"- Provider mode: {report.budget_provider_mode}",
            f"- Rough token estimate: {report.budget_prompt_token_estimate}",
            f"- Max output chars: {report.budget_max_output_chars}",
            f"- Timeout ms: {report.budget_timeout_ms}",
            f"- Provider call budget available: {report.budget_provider_call_budget_available}",
            "",
            "Live budget inspection:",
            f"- Trace valid: {report.live_budget_trace_valid}",
            f"- Call budget available: {report.live_budget_provider_call_budget_available}",
            f"- Timeout ms: {report.live_budget_timeout_ms}",
            f"- Max output chars: {report.live_budget_max_output_chars}",
            "",
            "Freeze behavior:",
            f"- Freezes ProviderResult envelope: {report.freezes_provider_result_envelope}",
            f"- Freezes provider mode config: {report.freezes_provider_mode_config}",
            f"- Freezes provider safety mapping: {report.freezes_provider_safety_mapping}",
            f"- Freezes provider prompt snapshot: {report.freezes_provider_prompt_snapshot}",
            f"- Freezes provider budget trace: {report.freezes_provider_budget_trace}",
            f"- Provider disabled by default: {report.provider_disabled_by_default}",
            f"- Provider-neutral runtime: {report.provider_neutral_runtime}",
            f"- Normal smoke requires provider: {report.normal_smoke_requires_provider}",
            f"- Prompt snapshots record node depth/path: {report.prompt_snapshots_record_node_depth_and_path}",
            f"- Budget traces record token estimate: {report.budget_traces_record_token_estimate}",
            "",
            "Protected boundaries:",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Executes runtime step: {report.executes_runtime_step}",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Plans runtime step: {report.plans_runtime_step}",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Mutates trusted state: {report.mutates_trusted_state}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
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