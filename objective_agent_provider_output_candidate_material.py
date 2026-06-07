from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_probe import (
    ObjectiveAgentProviderProbeReport,
    validate_provider_probe_report,
)
from objective_agent_provider_result import (
    OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS,
)
from objective_agent_provider_safety import (
    OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.1
# PROVIDER OUTPUT CANDIDATE MATERIAL CONTRACT
# ============================================================
#
# What this module does:
# - Converts a successful provider probe report into candidate runtime material.
# - Preserves provider result text, structured payload, provider mode, safety,
#   and budget/probe refs for inspection.
# - Marks provider output as untrusted by default.
# - Requires explicit runtime/operator acceptance before trusted state changes.
#
# Boundary:
# - Contract/material only.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION = (
    "v5_31_1_provider_output_candidate_material"
)

OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_KIND = (
    "objective_agent_provider_output_candidate_material"
)

OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT = (
    "provider_output_candidate_material_built"
)
OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BLOCKED = (
    "provider_output_candidate_material_blocked"
)


OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER = (
    "candidate_child_answer_material"
)
OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_UPHILL_ANSWER = (
    "candidate_uphill_answer_material"
)
OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_REVIEW_NOTE = (
    "candidate_review_note_material"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderOutputCandidateMaterial:
    version: str
    built: bool

    material_id: str
    material_kind: str
    status: str

    candidate_role: str = ""

    probe_report_id: str = ""
    probe_report_status: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    runtime_stop_reason: str = ""

    provider_text: str = ""
    structured_payload: dict[str, Any] = field(default_factory=dict)
    raw_output_ref: str = ""

    prompt_ref: str = ""
    output_ref: str = ""
    budget_trace_id: str = ""
    prompt_token_estimate: int = 0
    provider_was_called: bool = False

    safe_to_continue: bool = False
    should_stop_runtime: bool = False
    should_block_trusted_state: bool = True
    retryable: bool = False

    # V5.31.1 intended behavior.
    candidate_material_only: bool = True
    provider_output_untrusted_by_default: bool = True
    requires_runtime_acceptance: bool = True
    requires_operator_or_runtime_review: bool = True
    preserves_provider_result_refs: bool = True
    preserves_provider_safety_refs: bool = True
    preserves_budget_trace_refs: bool = True

    # Explicit non-actions.
    accepted_as_trusted_state: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    executes_runtime_step: bool = False
    scans_runtime_state: bool = False
    plans_runtime_step: bool = False
    runs_runtime_loop: bool = False

    mutates_trusted_state: bool = False
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderOutputCandidateMaterialValidation:
    version: str
    is_valid: bool

    material_id: str = ""
    candidate_role: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _provider_result_text_from_report(
    report: ObjectiveAgentProviderProbeReport,
) -> str:
    if report.provider_result is None:
        return ""

    return _clean_text(getattr(report.provider_result, "text", ""))


def _provider_structured_payload_from_report(
    report: ObjectiveAgentProviderProbeReport,
) -> dict[str, Any]:
    if report.provider_result is None:
        return {}

    payload = getattr(report.provider_result, "structured_payload", {}) or {}

    if isinstance(payload, dict):
        return dict(payload)

    return {"value": payload}


def build_provider_output_candidate_material(
    *,
    material_id: str,
    provider_probe_report: ObjectiveAgentProviderProbeReport,
    candidate_role: str = OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_ROLE_CHILD_ANSWER,
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderOutputCandidateMaterial:
    report_validation = validate_provider_probe_report(provider_probe_report)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"provider_probe_report:{flag}"
            for flag in report_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"provider_probe_report:{flag}"
            for flag in report_validation.blocking_flags
        ],
    ]

    if not _clean_text(material_id):
        merged_blocking_flags.append("missing_provider_output_candidate_material_id")

    if provider_probe_report is None:
        merged_blocking_flags.append("missing_provider_probe_report")
        text = ""
        structured_payload: dict[str, Any] = {}
    else:
        text = _provider_result_text_from_report(provider_probe_report)
        structured_payload = _provider_structured_payload_from_report(
            provider_probe_report
        )

    if not _clean_text(candidate_role):
        merged_blocking_flags.append("missing_provider_output_candidate_role")

    if provider_probe_report.provider_result is None:
        merged_blocking_flags.append("missing_provider_result_for_candidate_material")

    if provider_probe_report.provider_safety_mapping is None:
        merged_blocking_flags.append("missing_provider_safety_for_candidate_material")

    if provider_probe_report.provider_budget_trace is None:
        merged_blocking_flags.append("missing_provider_budget_trace_for_candidate_material")

    if provider_probe_report.provider_result_status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS:
        merged_blocking_flags.append("provider_output_candidate_requires_success_result")

    if provider_probe_report.provider_safety_reason != OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE:
        merged_blocking_flags.append("provider_output_candidate_requires_safe_provider_result")

    if not provider_probe_report.safe_to_continue:
        merged_blocking_flags.append("provider_output_candidate_requires_safe_to_continue")

    if provider_probe_report.should_stop_runtime:
        merged_blocking_flags.append("provider_output_candidate_may_not_use_stop_result")

    if not text and not structured_payload:
        merged_blocking_flags.append("provider_output_candidate_missing_material_payload")

    budget_trace = provider_probe_report.provider_budget_trace

    built = not merged_blocking_flags

    return ObjectiveAgentProviderOutputCandidateMaterial(
        version=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
        built=built,
        material_id=_clean_text(material_id) or "provider_output_candidate_material",
        material_kind=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BLOCKED
        ),
        candidate_role=_clean_text(candidate_role),
        probe_report_id=provider_probe_report.report_id,
        probe_report_status=provider_probe_report.status,
        provider_mode=provider_probe_report.provider_mode,
        provider_name=provider_probe_report.provider_name,
        model_name=provider_probe_report.model_name,
        provider_result_id=provider_probe_report.provider_result_id,
        provider_result_status=provider_probe_report.provider_result_status,
        provider_safety_reason=provider_probe_report.provider_safety_reason,
        runtime_stop_reason=provider_probe_report.runtime_stop_reason,
        provider_text=text,
        structured_payload=structured_payload,
        raw_output_ref=(
            getattr(provider_probe_report.provider_result, "output_ref", "")
            if provider_probe_report.provider_result is not None
            else ""
        ),
        prompt_ref=(
            getattr(provider_probe_report.provider_result, "prompt_ref", "")
            if provider_probe_report.provider_result is not None
            else ""
        ),
        output_ref=(
            getattr(provider_probe_report.provider_result, "output_ref", "")
            if provider_probe_report.provider_result is not None
            else ""
        ),
        budget_trace_id=(
            getattr(budget_trace, "trace_id", "")
            if budget_trace is not None
            else ""
        ),
        prompt_token_estimate=(
            getattr(budget_trace, "prompt_token_estimate", 0)
            if budget_trace is not None
            else 0
        ),
        provider_was_called=provider_probe_report.provider_was_called,
        safe_to_continue=provider_probe_report.safe_to_continue,
        should_stop_runtime=provider_probe_report.should_stop_runtime,
        should_block_trusted_state=True,
        retryable=provider_probe_report.retryable,
        candidate_material_only=True,
        provider_output_untrusted_by_default=True,
        requires_runtime_acceptance=True,
        requires_operator_or_runtime_review=True,
        preserves_provider_result_refs=True,
        preserves_provider_safety_refs=True,
        preserves_budget_trace_refs=True,
        accepted_as_trusted_state=False,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        executes_runtime_step=False,
        scans_runtime_state=False,
        plans_runtime_step=False,
        runs_runtime_loop=False,
        mutates_trusted_state=False,
        mutates_agent_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "Provider output candidate material was built as untrusted review material."
            if built
            else "Provider output candidate material was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_output_candidate_material(
    material: Optional[ObjectiveAgentProviderOutputCandidateMaterial],
) -> ObjectiveAgentProviderOutputCandidateMaterialValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if material is None:
        return ObjectiveAgentProviderOutputCandidateMaterialValidation(
            version=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_output_candidate_material"],
        )

    if material.version != OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION:
        blocking_flags.append("invalid_provider_output_candidate_material_version")

    if not _clean_text(material.material_id):
        blocking_flags.append("missing_provider_output_candidate_material_id")

    if material.material_kind != OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_KIND:
        blocking_flags.append("invalid_provider_output_candidate_material_kind")

    if not _clean_text(material.candidate_role):
        blocking_flags.append("missing_provider_output_candidate_role")

    if not _clean_text(material.probe_report_id):
        blocking_flags.append("missing_provider_output_candidate_probe_report_id")

    if material.provider_result_status != OBJECTIVE_AGENT_PROVIDER_RESULT_STATUS_SUCCESS:
        blocking_flags.append("provider_output_candidate_material_requires_success_result")

    if material.provider_safety_reason != OBJECTIVE_AGENT_PROVIDER_SAFETY_REASON_NONE:
        blocking_flags.append("provider_output_candidate_material_requires_safe_result")

    if not material.safe_to_continue:
        blocking_flags.append("provider_output_candidate_material_requires_safe_to_continue")

    if material.should_stop_runtime:
        blocking_flags.append("provider_output_candidate_material_may_not_use_stop_result")

    if not material.provider_text and not material.structured_payload:
        blocking_flags.append("provider_output_candidate_material_missing_payload")

    if not material.candidate_material_only:
        blocking_flags.append("provider_output_candidate_must_remain_candidate_material_only")

    if not material.provider_output_untrusted_by_default:
        blocking_flags.append("provider_output_candidate_must_be_untrusted_by_default")

    if not material.requires_runtime_acceptance:
        blocking_flags.append("provider_output_candidate_must_require_runtime_acceptance")

    if not material.requires_operator_or_runtime_review:
        blocking_flags.append("provider_output_candidate_must_require_review")

    if not material.preserves_provider_result_refs:
        blocking_flags.append("provider_output_candidate_must_preserve_provider_result_refs")

    if not material.preserves_provider_safety_refs:
        blocking_flags.append("provider_output_candidate_must_preserve_provider_safety_refs")

    if not material.preserves_budget_trace_refs:
        blocking_flags.append("provider_output_candidate_must_preserve_budget_trace_refs")

    if material.accepted_as_trusted_state:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_accept_trusted_state")

    if material.consumes_child_answers:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_consume_child_answers")

    if material.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_31_1_provider_output_candidate_may_not_complete_child_question_prerequisites"
        )

    if material.rolls_prerequisite_readiness:
        blocking_flags.append(
            "v5_31_1_provider_output_candidate_may_not_roll_prerequisite_readiness"
        )

    if material.builds_uphill_answers:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_build_uphill_answers")

    if material.consumes_uphill_answers:
        blocking_flags.append(
            "v5_31_1_provider_output_candidate_may_not_consume_uphill_answers"
        )

    if material.marks_workflow_ready:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mark_workflow_ready")

    if material.executes_runtime_step:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_execute_runtime_step")

    if material.scans_runtime_state:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_scan_runtime_state")

    if material.plans_runtime_step:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_plan_runtime_step")

    if material.runs_runtime_loop:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_run_runtime_loop")

    if material.mutates_trusted_state:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mutate_trusted_state")

    if material.mutates_agent_registry:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mutate_agent_registry")

    if material.mutates_workflow:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mutate_workflow")

    if material.mutates_node_metadata:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mutate_node_metadata")

    if material.creates_runtime_tasks:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_create_runtime_tasks")

    if material.mutates_runtime_topology:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_mutate_runtime_topology")

    if material.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_31_1_provider_output_candidate_may_not_mutate_objective_tree_structure"
        )

    if material.recursive_execution_started:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_start_recursive_execution")

    if material.calls_live_provider:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_call_live_provider")

    if material.routes_or_controls_judgment:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_route_or_control_judgment")

    if material.organic_growth_enabled:
        blocking_flags.append("v5_31_1_provider_output_candidate_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(material.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(material.blocking_flags),
    ]

    return ObjectiveAgentProviderOutputCandidateMaterialValidation(
        version=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
        is_valid=not merged_blocking_flags,
        material_id=material.material_id,
        candidate_role=material.candidate_role,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_output_candidate_material_boundary_summary() -> list[str]:
    return [
        "V5.31.1 defines provider output candidate material.",
        "It converts successful provider probe reports into candidate material.",
        "It preserves provider text, structured payload, provider result refs, provider safety refs, and budget trace refs.",
        "It marks provider output untrusted by default.",
        "It requires explicit runtime acceptance before trusted state changes.",
        "It requires operator or runtime review before provider output can be used as state.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not execute runtime steps.",
        "It does not scan, plan, or run the runtime loop.",
        "It does not mutate ObjectiveAgent state.",
        "It does not mutate workflow or node metadata.",
        "It does not mutate ObjectiveTree structure.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
        "It does not make provider output trusted state.",
    ]


def format_provider_output_candidate_material(
    material: ObjectiveAgentProviderOutputCandidateMaterial,
) -> str:
    validation = validate_provider_output_candidate_material(material)

    lines = [
        "OBJECTIVE AGENT PROVIDER OUTPUT CANDIDATE MATERIAL",
        "==================================================",
        f"Version: {material.version}",
        f"Built: {material.built}",
        f"Status: {material.status}",
        f"Material id: {material.material_id}",
        f"Candidate role: {material.candidate_role}",
        "",
        "Provider probe:",
        f"- Report id: {material.probe_report_id}",
        f"- Report status: {material.probe_report_status}",
        f"- Provider mode: {material.provider_mode}",
        f"- Provider: {material.provider_name or 'none'}",
        f"- Model: {material.model_name or 'none'}",
        f"- Provider was called: {material.provider_was_called}",
        "",
        "Provider result:",
        f"- Result id: {material.provider_result_id}",
        f"- Result status: {material.provider_result_status}",
        f"- Safety reason: {material.provider_safety_reason}",
        f"- Runtime stop reason: {material.runtime_stop_reason or 'none'}",
        f"- Safe to continue: {material.safe_to_continue}",
        f"- Should stop runtime: {material.should_stop_runtime}",
        f"- Should block trusted state: {material.should_block_trusted_state}",
        "",
        "Candidate payload:",
        f"- Text chars: {len(material.provider_text)}",
        f"- Structured payload keys: {len(material.structured_payload)}",
        f"- Prompt ref: {material.prompt_ref or 'none'}",
        f"- Output ref: {material.output_ref or 'none'}",
        f"- Budget trace id: {material.budget_trace_id or 'none'}",
        f"- Rough token estimate: {material.prompt_token_estimate}",
        "",
        "Trust boundary:",
        f"- Candidate material only: {material.candidate_material_only}",
        f"- Untrusted by default: {material.provider_output_untrusted_by_default}",
        f"- Requires runtime acceptance: {material.requires_runtime_acceptance}",
        f"- Requires review: {material.requires_operator_or_runtime_review}",
        f"- Accepted as trusted state: {material.accepted_as_trusted_state}",
        "",
        "Explicit non-actions:",
        f"- Consumes child answers: {material.consumes_child_answers}",
        f"- Completes child-question prerequisites: {material.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {material.rolls_prerequisite_readiness}",
        f"- Builds uphill answers: {material.builds_uphill_answers}",
        f"- Consumes uphill answers: {material.consumes_uphill_answers}",
        f"- Marks workflow ready: {material.marks_workflow_ready}",
        "",
        "Protected boundaries:",
        f"- Executes runtime step: {material.executes_runtime_step}",
        f"- Runs runtime loop: {material.runs_runtime_loop}",
        f"- Mutates trusted state: {material.mutates_trusted_state}",
        f"- Mutates workflow: {material.mutates_workflow}",
        f"- Mutates node metadata: {material.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {material.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {material.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {material.mutates_objective_tree_structure}",
        f"- Calls live provider: {material.calls_live_provider}",
        f"- Routes/controls Judgment: {material.routes_or_controls_judgment}",
        f"- Organic growth enabled: {material.organic_growth_enabled}",
    ]

    if material.message:
        lines.extend(["", "Message:", material.message])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()