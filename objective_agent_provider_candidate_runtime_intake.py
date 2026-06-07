from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_candidate_review_gate import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
    ObjectiveAgentProviderCandidateReviewGate,
    validate_provider_candidate_review_gate,
)
from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
    ObjectiveAgentProviderOutputCandidateMaterial,
    validate_provider_output_candidate_material,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.3
# PROVIDER CANDIDATE RUNTIME INTAKE PACKET CONTRACT
# ============================================================
#
# What this module does:
# - Converts accepted provider candidate review into a runtime intake packet.
# - Preserves candidate material refs, review refs, provider refs, safety refs,
#   and budget refs.
# - Marks material as eligible for later runtime handler consideration.
# - Keeps the packet untrusted and non-mutating.
#
# Boundary:
# - Runtime-intake packet only.
# - Does not execute runtime steps.
# - Does not scan, plan, or run the runtime loop.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mutate ObjectiveAgent state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
# - Does not make provider output trusted state.


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION = (
    "v5_31_3_provider_candidate_runtime_intake_packet"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_KIND = (
    "objective_agent_provider_candidate_runtime_intake_packet"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT = (
    "provider_candidate_runtime_intake_built"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED = (
    "provider_candidate_runtime_intake_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER = (
    "runtime_target_child_answer_consideration"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_UPHILL_ANSWER = (
    "runtime_target_uphill_answer_consideration"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_REVIEW_NOTE = (
    "runtime_target_review_note_consideration"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGETS = [
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_UPHILL_ANSWER,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_REVIEW_NOTE,
]


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateRuntimeIntakePacket:
    version: str
    built: bool

    intake_id: str
    intake_kind: str
    status: str

    runtime_target: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    intended_runtime_handler: str = ""
    intake_reason: str = ""
    intake_summary: str = ""

    review_id: str = ""
    review_version: str = ""
    review_decision: str = ""
    reviewer_id: str = ""

    candidate_material_id: str = ""
    candidate_material_version: str = ""
    candidate_role: str = ""

    probe_report_id: str = ""
    provider_mode: str = ""
    provider_name: str = ""
    model_name: str = ""

    provider_result_id: str = ""
    provider_result_status: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    provider_text_preview: str = ""
    structured_payload_keys: list[str] = field(default_factory=list)
    prompt_token_estimate: int = 0
    provider_was_called: bool = False

    candidate_safe_to_continue: bool = False
    candidate_should_stop_runtime: bool = False
    candidate_should_block_trusted_state: bool = True

    accepted_review_required: bool = True
    accepted_review_observed: bool = False

    eligible_for_later_runtime_handler: bool = False
    runtime_handler_required_for_state_change: bool = True
    intake_packet_only: bool = True
    provider_output_remains_untrusted: bool = True

    # V5.31.3 intended behavior.
    preserves_review_refs: bool = True
    preserves_candidate_material_refs: bool = True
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
class ObjectiveAgentProviderCandidateRuntimeIntakeValidation:
    version: str
    is_valid: bool

    intake_id: str = ""
    runtime_target: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _text_preview(text: str, limit: int = 240) -> str:
    cleaned = _clean_text(text)

    if len(cleaned) <= limit:
        return cleaned

    return cleaned[:limit].rstrip() + "..."


def build_provider_candidate_runtime_intake_packet(
    *,
    intake_id: str,
    candidate_material: ObjectiveAgentProviderOutputCandidateMaterial,
    review_gate: ObjectiveAgentProviderCandidateReviewGate,
    runtime_target: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER,
    intended_runtime_handler: str = "",
    intake_reason: str = "",
    intake_summary: str = "",
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderCandidateRuntimeIntakePacket:
    material_validation = validate_provider_output_candidate_material(candidate_material)
    review_validation = validate_provider_candidate_review_gate(review_gate)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"candidate_material:{flag}"
            for flag in material_validation.warning_flags
        ],
        *[
            f"review_gate:{flag}"
            for flag in review_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"candidate_material:{flag}"
            for flag in material_validation.blocking_flags
        ],
        *[
            f"review_gate:{flag}"
            for flag in review_validation.blocking_flags
        ],
    ]

    cleaned_target = _clean_text(runtime_target) or (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGET_CHILD_ANSWER
    )

    if not _clean_text(intake_id):
        merged_blocking_flags.append("missing_provider_candidate_runtime_intake_id")

    if cleaned_target not in OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGETS:
        merged_blocking_flags.append(
            f"unknown_provider_candidate_runtime_target:{cleaned_target}"
        )

    if candidate_material.material_id != review_gate.candidate_material_id:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_material_review_mismatch"
        )

    if review_gate.decision != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_requires_accepted_review"
        )

    if not review_gate.accepted_for_runtime_consideration:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_requires_accept_flag"
        )

    if review_gate.accepted_as_trusted_state:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_review_may_not_be_trusted_state"
        )

    if candidate_material.accepted_as_trusted_state:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_material_may_not_be_trusted_state"
        )

    if candidate_material.mutates_trusted_state or review_gate.mutates_trusted_state:
        merged_blocking_flags.append(
            "provider_candidate_runtime_intake_inputs_may_not_mutate_trusted_state"
        )

    accepted_observed = bool(
        review_gate.decision
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
        and review_gate.accepted_for_runtime_consideration
    )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderCandidateRuntimeIntakePacket(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        built=built,
        intake_id=_clean_text(intake_id) or "provider_candidate_runtime_intake_packet",
        intake_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_STATUS_BLOCKED
        ),
        runtime_target=cleaned_target,
        intended_runtime_handler=_clean_text(intended_runtime_handler),
        intake_reason=_clean_text(intake_reason),
        intake_summary=_clean_text(intake_summary),
        review_id=review_gate.review_id,
        review_version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
        review_decision=review_gate.decision,
        reviewer_id=review_gate.reviewer_id,
        candidate_material_id=candidate_material.material_id,
        candidate_material_version=OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
        candidate_role=candidate_material.candidate_role,
        probe_report_id=candidate_material.probe_report_id,
        provider_mode=candidate_material.provider_mode,
        provider_name=candidate_material.provider_name,
        model_name=candidate_material.model_name,
        provider_result_id=candidate_material.provider_result_id,
        provider_result_status=candidate_material.provider_result_status,
        provider_safety_reason=candidate_material.provider_safety_reason,
        budget_trace_id=candidate_material.budget_trace_id,
        provider_text_preview=_text_preview(candidate_material.provider_text),
        structured_payload_keys=sorted(list(candidate_material.structured_payload.keys())),
        prompt_token_estimate=candidate_material.prompt_token_estimate,
        provider_was_called=candidate_material.provider_was_called,
        candidate_safe_to_continue=candidate_material.safe_to_continue,
        candidate_should_stop_runtime=candidate_material.should_stop_runtime,
        candidate_should_block_trusted_state=True,
        accepted_review_required=True,
        accepted_review_observed=accepted_observed,
        eligible_for_later_runtime_handler=built and accepted_observed,
        runtime_handler_required_for_state_change=True,
        intake_packet_only=True,
        provider_output_remains_untrusted=True,
        preserves_review_refs=True,
        preserves_candidate_material_refs=True,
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
            "Provider candidate runtime intake packet was built; later runtime handler is still required for any state change."
            if built
            else "Provider candidate runtime intake packet was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_candidate_runtime_intake_packet(
    intake: Optional[ObjectiveAgentProviderCandidateRuntimeIntakePacket],
) -> ObjectiveAgentProviderCandidateRuntimeIntakeValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if intake is None:
        return ObjectiveAgentProviderCandidateRuntimeIntakeValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_runtime_intake_packet"],
        )

    if intake.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION:
        blocking_flags.append("invalid_provider_candidate_runtime_intake_version")

    if not _clean_text(intake.intake_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_id")

    if intake.intake_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_KIND:
        blocking_flags.append("invalid_provider_candidate_runtime_intake_kind")

    if intake.runtime_target not in OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_TARGETS:
        blocking_flags.append(
            f"unknown_provider_candidate_runtime_target:{intake.runtime_target}"
        )

    if not _clean_text(intake.review_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_review_id")

    if intake.review_decision != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME:
        blocking_flags.append("provider_candidate_runtime_intake_requires_accepted_review")

    if not intake.accepted_review_observed:
        blocking_flags.append("provider_candidate_runtime_intake_acceptance_not_observed")

    if not _clean_text(intake.candidate_material_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_material_id")

    if not _clean_text(intake.probe_report_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_probe_report_id")

    if not _clean_text(intake.provider_result_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_provider_result_id")

    if not _clean_text(intake.budget_trace_id):
        blocking_flags.append("missing_provider_candidate_runtime_intake_budget_trace_id")

    if not intake.eligible_for_later_runtime_handler:
        blocking_flags.append("provider_candidate_runtime_intake_must_be_later_handler_eligible")

    if not intake.runtime_handler_required_for_state_change:
        blocking_flags.append("provider_candidate_runtime_intake_must_require_later_handler")

    if not intake.intake_packet_only:
        blocking_flags.append("provider_candidate_runtime_intake_must_remain_packet_only")

    if not intake.provider_output_remains_untrusted:
        blocking_flags.append("provider_candidate_runtime_intake_output_must_remain_untrusted")

    if not intake.preserves_review_refs:
        blocking_flags.append("provider_candidate_runtime_intake_must_preserve_review_refs")

    if not intake.preserves_candidate_material_refs:
        blocking_flags.append("provider_candidate_runtime_intake_must_preserve_candidate_refs")

    if not intake.preserves_provider_result_refs:
        blocking_flags.append("provider_candidate_runtime_intake_must_preserve_provider_result_refs")

    if not intake.preserves_provider_safety_refs:
        blocking_flags.append("provider_candidate_runtime_intake_must_preserve_provider_safety_refs")

    if not intake.preserves_budget_trace_refs:
        blocking_flags.append("provider_candidate_runtime_intake_must_preserve_budget_trace_refs")

    if intake.accepted_as_trusted_state:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_accept_trusted_state")

    if intake.consumes_child_answers:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_consume_child_answers")

    if intake.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_31_3_runtime_intake_may_not_complete_child_question_prerequisites"
        )

    if intake.rolls_prerequisite_readiness:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_roll_prerequisite_readiness")

    if intake.builds_uphill_answers:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_build_uphill_answers")

    if intake.consumes_uphill_answers:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_consume_uphill_answers")

    if intake.marks_workflow_ready:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mark_workflow_ready")

    if intake.executes_runtime_step:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_execute_runtime_step")

    if intake.scans_runtime_state:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_scan_runtime_state")

    if intake.plans_runtime_step:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_plan_runtime_step")

    if intake.runs_runtime_loop:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_run_runtime_loop")

    if intake.mutates_trusted_state:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mutate_trusted_state")

    if intake.mutates_agent_registry:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mutate_agent_registry")

    if intake.mutates_workflow:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mutate_workflow")

    if intake.mutates_node_metadata:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mutate_node_metadata")

    if intake.creates_runtime_tasks:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_create_runtime_tasks")

    if intake.mutates_runtime_topology:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_mutate_runtime_topology")

    if intake.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_31_3_runtime_intake_may_not_mutate_objective_tree_structure"
        )

    if intake.recursive_execution_started:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_start_recursive_execution")

    if intake.calls_live_provider:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_call_live_provider")

    if intake.routes_or_controls_judgment:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_route_or_control_judgment")

    if intake.organic_growth_enabled:
        blocking_flags.append("v5_31_3_runtime_intake_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(intake.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(intake.blocking_flags),
    ]

    return ObjectiveAgentProviderCandidateRuntimeIntakeValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_INTAKE_VERSION,
        is_valid=not merged_blocking_flags,
        intake_id=intake.intake_id,
        runtime_target=intake.runtime_target,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_candidate_runtime_intake_boundary_summary() -> list[str]:
    return [
        "V5.31.3 defines a provider candidate runtime intake packet.",
        "It converts accepted provider candidate review into a runtime-intake packet.",
        "It requires accept-for-runtime-consideration review decision.",
        "It marks the packet eligible for a later runtime handler.",
        "It preserves review refs, candidate material refs, provider result refs, provider safety refs, and budget trace refs.",
        "It keeps provider output untrusted.",
        "It requires a later runtime handler for any state change.",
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


def format_provider_candidate_runtime_intake_packet(
    intake: ObjectiveAgentProviderCandidateRuntimeIntakePacket,
) -> str:
    validation = validate_provider_candidate_runtime_intake_packet(intake)

    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE RUNTIME INTAKE PACKET",
        "========================================================",
        f"Version: {intake.version}",
        f"Built: {intake.built}",
        f"Status: {intake.status}",
        f"Intake id: {intake.intake_id}",
        f"Runtime target: {intake.runtime_target}",
        f"Intended runtime handler: {intake.intended_runtime_handler or 'none'}",
        "",
        "Review:",
        f"- Review id: {intake.review_id}",
        f"- Review decision: {intake.review_decision}",
        f"- Accepted review observed: {intake.accepted_review_observed}",
        f"- Reviewer: {intake.reviewer_id or 'none'}",
        "",
        "Candidate material:",
        f"- Material id: {intake.candidate_material_id}",
        f"- Candidate role: {intake.candidate_role}",
        f"- Probe report id: {intake.probe_report_id}",
        f"- Provider mode: {intake.provider_mode}",
        f"- Provider result id: {intake.provider_result_id}",
        f"- Provider result status: {intake.provider_result_status}",
        f"- Provider safety reason: {intake.provider_safety_reason}",
        f"- Budget trace id: {intake.budget_trace_id}",
        f"- Rough token estimate: {intake.prompt_token_estimate}",
        "",
        "Runtime intake boundary:",
        f"- Eligible for later runtime handler: {intake.eligible_for_later_runtime_handler}",
        f"- Runtime handler required for state change: {intake.runtime_handler_required_for_state_change}",
        f"- Intake packet only: {intake.intake_packet_only}",
        f"- Provider output remains untrusted: {intake.provider_output_remains_untrusted}",
        f"- Accepted as trusted state: {intake.accepted_as_trusted_state}",
        "",
        "Payload preview:",
        intake.provider_text_preview or "none",
        "",
        "Explicit non-actions:",
        f"- Consumes child answers: {intake.consumes_child_answers}",
        f"- Completes child-question prerequisites: {intake.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {intake.rolls_prerequisite_readiness}",
        f"- Builds uphill answers: {intake.builds_uphill_answers}",
        f"- Consumes uphill answers: {intake.consumes_uphill_answers}",
        f"- Marks workflow ready: {intake.marks_workflow_ready}",
        "",
        "Protected boundaries:",
        f"- Executes runtime step: {intake.executes_runtime_step}",
        f"- Runs runtime loop: {intake.runs_runtime_loop}",
        f"- Mutates trusted state: {intake.mutates_trusted_state}",
        f"- Mutates workflow: {intake.mutates_workflow}",
        f"- Mutates node metadata: {intake.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {intake.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {intake.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {intake.mutates_objective_tree_structure}",
        f"- Calls live provider: {intake.calls_live_provider}",
        f"- Routes/controls Judgment: {intake.routes_or_controls_judgment}",
        f"- Organic growth enabled: {intake.organic_growth_enabled}",
    ]

    if intake.intake_reason:
        lines.extend(["", "Intake reason:", intake.intake_reason])

    if intake.intake_summary:
        lines.extend(["", "Intake summary:", intake.intake_summary])

    if intake.message:
        lines.extend(["", "Message:", intake.message])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()