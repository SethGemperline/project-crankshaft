from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_modes import (
    OBJECTIVE_AGENT_PROVIDER_MODES_VERSION,
    ObjectiveAgentProviderModeConfig,
    make_provider_disabled_mode_config,
    validate_provider_mode_config,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED,
)


# ============================================================
# PROJECT CRANKSHAFT V5.29.4
# PROVIDER PROMPT SNAPSHOT CONTRACT
# ============================================================
#
# What this module does:
# - Defines an inspectable provider prompt snapshot envelope.
# - Records the prompt text that would be sent to a provider.
# - Records ObjectiveTree node id, label, depth, and path.
# - Records source refs, target refs, workflow refs, provider mode metadata,
#   expected output shape, budget hints, and trace refs.
# - Supports deterministic inspection before any live provider call exists.
#
# Boundary:
# - Contract/model only.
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


OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION = (
    "v5_29_4_provider_prompt_snapshot"
)

OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_KIND = (
    "objective_agent_provider_prompt_snapshot"
)

OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BUILT = "provider_prompt_snapshot_built"
OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BLOCKED = (
    "provider_prompt_snapshot_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderPromptRef:
    ref_type: str
    ref_id: str
    label: str = ""
    role: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderPromptSnapshot:
    version: str
    built: bool

    snapshot_id: str
    snapshot_kind: str
    status: str

    prompt_text: str = ""
    prompt_purpose: str = ""

    provider_mode: str = OBJECTIVE_AGENT_PROVIDER_MODE_DISABLED
    provider_name: str = ""
    model_name: str = ""
    provider_mode_config_id: str = ""

    objective_tree_id: str = ""
    node_id: str = ""
    node_label: str = ""
    node_depth: int = 0
    node_path: list[str] = field(default_factory=list)
    node_path_labels: list[str] = field(default_factory=list)

    source_refs: list[ObjectiveAgentProviderPromptRef] = field(default_factory=list)
    target_refs: list[ObjectiveAgentProviderPromptRef] = field(default_factory=list)
    workflow_refs: list[ObjectiveAgentProviderPromptRef] = field(default_factory=list)
    artifact_refs: list[ObjectiveAgentProviderPromptRef] = field(default_factory=list)

    context_summary: str = ""
    constraints_summary: str = ""
    expected_output_shape: str = ""
    validation_contract_ref: str = ""

    max_output_chars: int = 0
    timeout_ms: int = 0
    max_provider_calls_per_step: int = 0
    max_provider_calls_per_loop: int = 0

    prompt_token_estimate: int = 0
    context_char_count: int = 0
    prompt_char_count: int = 0

    trace_id: str = ""
    runtime_step_id: str = ""
    loop_id: str = ""

    created_at: str = ""

    # V5.29.4 intended behavior.
    records_provider_prompt: bool = True
    records_node_depth_and_path: bool = True
    records_provider_mode_metadata: bool = True
    records_budget_hints: bool = True
    records_trace_refs: bool = True
    inspectable_before_provider_call: bool = True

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
        payload = asdict(self)

        payload["source_refs"] = [
            ref.to_dict()
            for ref in self.source_refs
        ]
        payload["target_refs"] = [
            ref.to_dict()
            for ref in self.target_refs
        ]
        payload["workflow_refs"] = [
            ref.to_dict()
            for ref in self.workflow_refs
        ]
        payload["artifact_refs"] = [
            ref.to_dict()
            for ref in self.artifact_refs
        ]

        return payload


@dataclass(frozen=True)
class ObjectiveAgentProviderPromptSnapshotValidation:
    version: str
    is_valid: bool

    snapshot_id: str = ""
    node_id: str = ""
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


def estimate_prompt_tokens_roughly(prompt_text: str) -> int:
    """
    Deterministic rough estimate only.

    This is intentionally not provider-specific tokenization. V5.29.4 only
    needs cheap visibility for traces and budget inspection.
    """

    cleaned = _clean_text(prompt_text)

    if not cleaned:
        return 0

    return max(1, int((len(cleaned) + 3) / 4))


def make_provider_prompt_ref(
    *,
    ref_type: str,
    ref_id: str,
    label: str = "",
    role: str = "",
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderPromptRef:
    return ObjectiveAgentProviderPromptRef(
        ref_type=_clean_text(ref_type),
        ref_id=_clean_text(ref_id),
        label=_clean_text(label),
        role=_clean_text(role),
        metadata=dict(metadata or {}),
    )


def build_provider_prompt_snapshot(
    *,
    snapshot_id: str,
    prompt_text: str,
    prompt_purpose: str = "",
    provider_mode_config: Optional[ObjectiveAgentProviderModeConfig] = None,
    objective_tree_id: str = "",
    node_id: str = "",
    node_label: str = "",
    node_depth: int = 0,
    node_path: Optional[list[str]] = None,
    node_path_labels: Optional[list[str]] = None,
    source_refs: Optional[list[ObjectiveAgentProviderPromptRef]] = None,
    target_refs: Optional[list[ObjectiveAgentProviderPromptRef]] = None,
    workflow_refs: Optional[list[ObjectiveAgentProviderPromptRef]] = None,
    artifact_refs: Optional[list[ObjectiveAgentProviderPromptRef]] = None,
    context_summary: str = "",
    constraints_summary: str = "",
    expected_output_shape: str = "",
    validation_contract_ref: str = "",
    trace_id: str = "",
    runtime_step_id: str = "",
    loop_id: str = "",
    created_at: str = "",
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ObjectiveAgentProviderPromptSnapshot:
    selected_config = provider_mode_config or make_provider_disabled_mode_config()

    config_validation = validate_provider_mode_config(selected_config)

    cleaned_prompt = str(prompt_text or "")
    cleaned_context = _clean_text(context_summary)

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

    if not _clean_text(snapshot_id):
        merged_blocking_flags.append("missing_provider_prompt_snapshot_id")

    if not _clean_text(cleaned_prompt):
        merged_blocking_flags.append("missing_provider_prompt_text")

    if not _clean_text(node_id):
        merged_blocking_flags.append("missing_provider_prompt_node_id")

    if not _clean_text(node_label):
        merged_blocking_flags.append("missing_provider_prompt_node_label")

    cleaned_node_path = list(node_path or [])
    cleaned_node_path_labels = list(node_path_labels or [])

    if not cleaned_node_path:
        merged_warning_flags.append("provider_prompt_snapshot_missing_node_path")

    if not cleaned_node_path_labels:
        merged_warning_flags.append("provider_prompt_snapshot_missing_node_path_labels")

    built = not merged_blocking_flags

    return ObjectiveAgentProviderPromptSnapshot(
        version=OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
        built=built,
        snapshot_id=_clean_text(snapshot_id) or "provider_prompt_snapshot",
        snapshot_kind=OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_STATUS_BLOCKED
        ),
        prompt_text=cleaned_prompt,
        prompt_purpose=_clean_text(prompt_purpose),
        provider_mode=selected_config.provider_mode,
        provider_name=selected_config.provider_name,
        model_name=selected_config.model_name,
        provider_mode_config_id=selected_config.config_id,
        objective_tree_id=_clean_text(objective_tree_id),
        node_id=_clean_text(node_id),
        node_label=_clean_text(node_label),
        node_depth=_non_negative_int(node_depth),
        node_path=cleaned_node_path,
        node_path_labels=cleaned_node_path_labels,
        source_refs=list(source_refs or []),
        target_refs=list(target_refs or []),
        workflow_refs=list(workflow_refs or []),
        artifact_refs=list(artifact_refs or []),
        context_summary=cleaned_context,
        constraints_summary=_clean_text(constraints_summary),
        expected_output_shape=_clean_text(expected_output_shape),
        validation_contract_ref=_clean_text(validation_contract_ref),
        max_output_chars=selected_config.max_output_chars,
        timeout_ms=selected_config.timeout_ms,
        max_provider_calls_per_step=selected_config.max_provider_calls_per_step,
        max_provider_calls_per_loop=selected_config.max_provider_calls_per_loop,
        prompt_token_estimate=estimate_prompt_tokens_roughly(cleaned_prompt),
        context_char_count=len(cleaned_context),
        prompt_char_count=len(cleaned_prompt),
        trace_id=_clean_text(trace_id),
        runtime_step_id=_clean_text(runtime_step_id),
        loop_id=_clean_text(loop_id),
        created_at=_clean_text(created_at),
        records_provider_prompt=True,
        records_node_depth_and_path=True,
        records_provider_mode_metadata=True,
        records_budget_hints=True,
        records_trace_refs=True,
        inspectable_before_provider_call=True,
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


def validate_provider_prompt_snapshot(
    snapshot: Optional[ObjectiveAgentProviderPromptSnapshot],
) -> ObjectiveAgentProviderPromptSnapshotValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if snapshot is None:
        return ObjectiveAgentProviderPromptSnapshotValidation(
            version=OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_prompt_snapshot"],
        )

    if snapshot.version != OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION:
        blocking_flags.append("invalid_provider_prompt_snapshot_version")

    if not _clean_text(snapshot.snapshot_id):
        blocking_flags.append("missing_provider_prompt_snapshot_id")

    if snapshot.snapshot_kind != OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_KIND:
        blocking_flags.append("invalid_provider_prompt_snapshot_kind")

    if not _clean_text(snapshot.prompt_text):
        blocking_flags.append("missing_provider_prompt_text")

    if not _clean_text(snapshot.node_id):
        blocking_flags.append("missing_provider_prompt_node_id")

    if not _clean_text(snapshot.node_label):
        blocking_flags.append("missing_provider_prompt_node_label")

    if snapshot.node_depth < 0:
        blocking_flags.append("provider_prompt_node_depth_must_not_be_negative")

    if snapshot.prompt_char_count != len(snapshot.prompt_text):
        blocking_flags.append("provider_prompt_char_count_mismatch")

    if snapshot.context_char_count != len(snapshot.context_summary):
        blocking_flags.append("provider_context_char_count_mismatch")

    if snapshot.prompt_token_estimate < 0:
        blocking_flags.append("provider_prompt_token_estimate_must_not_be_negative")

    if snapshot.prompt_text and snapshot.prompt_token_estimate < 1:
        blocking_flags.append("provider_prompt_token_estimate_missing_for_prompt")

    if not snapshot.records_provider_prompt:
        blocking_flags.append("provider_prompt_snapshot_must_record_provider_prompt")

    if not snapshot.records_node_depth_and_path:
        blocking_flags.append("provider_prompt_snapshot_must_record_node_depth_and_path")

    if not snapshot.records_provider_mode_metadata:
        blocking_flags.append("provider_prompt_snapshot_must_record_provider_mode_metadata")

    if not snapshot.records_budget_hints:
        blocking_flags.append("provider_prompt_snapshot_must_record_budget_hints")

    if not snapshot.records_trace_refs:
        blocking_flags.append("provider_prompt_snapshot_must_record_trace_refs")

    if not snapshot.inspectable_before_provider_call:
        blocking_flags.append("provider_prompt_snapshot_must_be_inspectable_before_provider_call")

    if snapshot.calls_live_provider:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_call_live_provider")

    if snapshot.executes_runtime_step:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_execute_runtime_step")

    if snapshot.scans_runtime_state:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_scan_runtime_state")

    if snapshot.plans_runtime_step:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_plan_runtime_step")

    if snapshot.runs_runtime_loop:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_run_runtime_loop")

    if snapshot.mutates_trusted_state:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_mutate_trusted_state")

    if snapshot.creates_runtime_tasks:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_create_runtime_tasks")

    if snapshot.mutates_runtime_topology:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_mutate_runtime_topology")

    if snapshot.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_29_4_prompt_snapshot_may_not_mutate_objective_tree_structure"
        )

    if snapshot.recursive_execution_started:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_start_recursive_execution")

    if snapshot.routes_or_controls_judgment:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_route_or_control_judgment")

    if snapshot.organic_growth_enabled:
        blocking_flags.append("v5_29_4_prompt_snapshot_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(snapshot.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(snapshot.blocking_flags),
    ]

    return ObjectiveAgentProviderPromptSnapshotValidation(
        version=OBJECTIVE_AGENT_PROVIDER_PROMPT_SNAPSHOT_VERSION,
        is_valid=not merged_blocking_flags,
        snapshot_id=snapshot.snapshot_id,
        node_id=snapshot.node_id,
        provider_mode=snapshot.provider_mode,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_prompt_snapshot_boundary_summary() -> list[str]:
    return [
        "V5.29.4 defines an inspectable provider prompt snapshot contract.",
        "It records the prompt text that would be sent to a provider.",
        "It records ObjectiveTree node id, label, depth, and path.",
        "It records provider mode metadata, provider name, and model name.",
        "It records source refs, target refs, workflow refs, and artifact refs.",
        "It records context summary, constraints summary, expected output shape, and validation contract ref.",
        "It records budget hints including timeout, max output chars, and provider-call budgets.",
        "It records a rough prompt token estimate and prompt/context character counts.",
        "It records trace refs including trace id, runtime step id, and loop id.",
        "It is inspectable before any provider call.",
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


def format_provider_prompt_snapshot(
    snapshot: ObjectiveAgentProviderPromptSnapshot,
) -> str:
    validation = validate_provider_prompt_snapshot(snapshot)

    lines = [
        "OBJECTIVE AGENT PROVIDER PROMPT SNAPSHOT",
        "========================================",
        f"Version: {snapshot.version}",
        f"Built: {snapshot.built}",
        f"Status: {snapshot.status}",
        f"Snapshot id: {snapshot.snapshot_id}",
        f"Purpose: {snapshot.prompt_purpose or 'none'}",
        "",
        "Provider:",
        f"- Mode: {snapshot.provider_mode}",
        f"- Config id: {snapshot.provider_mode_config_id or 'none'}",
        f"- Provider: {snapshot.provider_name or 'none'}",
        f"- Model: {snapshot.model_name or 'none'}",
        "",
        "ObjectiveTree node:",
        f"- Tree id: {snapshot.objective_tree_id or 'none'}",
        f"- Node id: {snapshot.node_id or 'none'}",
        f"- Label: {snapshot.node_label or 'none'}",
        f"- Depth: {snapshot.node_depth}",
        f"- Path ids: {' > '.join(snapshot.node_path) if snapshot.node_path else 'none'}",
        f"- Path labels: {' > '.join(snapshot.node_path_labels) if snapshot.node_path_labels else 'none'}",
        "",
        "Prompt size:",
        f"- Prompt chars: {snapshot.prompt_char_count}",
        f"- Context chars: {snapshot.context_char_count}",
        f"- Rough token estimate: {snapshot.prompt_token_estimate}",
        "",
        "Budget hints:",
        f"- Max output chars: {snapshot.max_output_chars}",
        f"- Timeout ms: {snapshot.timeout_ms}",
        f"- Max provider calls per step: {snapshot.max_provider_calls_per_step}",
        f"- Max provider calls per loop: {snapshot.max_provider_calls_per_loop}",
        "",
        "Refs:",
        f"- Source refs: {len(snapshot.source_refs)}",
        f"- Target refs: {len(snapshot.target_refs)}",
        f"- Workflow refs: {len(snapshot.workflow_refs)}",
        f"- Artifact refs: {len(snapshot.artifact_refs)}",
        f"- Trace id: {snapshot.trace_id or 'none'}",
        f"- Runtime step id: {snapshot.runtime_step_id or 'none'}",
        f"- Loop id: {snapshot.loop_id or 'none'}",
        "",
        "Prompt boundary:",
        f"- Records provider prompt: {snapshot.records_provider_prompt}",
        f"- Records node depth/path: {snapshot.records_node_depth_and_path}",
        f"- Records provider mode metadata: {snapshot.records_provider_mode_metadata}",
        f"- Records budget hints: {snapshot.records_budget_hints}",
        f"- Records trace refs: {snapshot.records_trace_refs}",
        f"- Inspectable before provider call: {snapshot.inspectable_before_provider_call}",
        f"- Calls live provider: {snapshot.calls_live_provider}",
        f"- Executes runtime step: {snapshot.executes_runtime_step}",
        f"- Scans runtime state: {snapshot.scans_runtime_state}",
        f"- Plans runtime step: {snapshot.plans_runtime_step}",
        f"- Runs runtime loop: {snapshot.runs_runtime_loop}",
        f"- Mutates trusted state: {snapshot.mutates_trusted_state}",
        f"- Creates RuntimeTasks: {snapshot.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {snapshot.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {snapshot.mutates_objective_tree_structure}",
        f"- Recursive execution started: {snapshot.recursive_execution_started}",
        f"- Routes/controls Judgment: {snapshot.routes_or_controls_judgment}",
        f"- Organic growth enabled: {snapshot.organic_growth_enabled}",
    ]

    if snapshot.expected_output_shape:
        lines.extend(["", "Expected output shape:", snapshot.expected_output_shape])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()