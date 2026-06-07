from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_output_candidate_material import (
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT,
    OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_VERSION,
    ObjectiveAgentProviderOutputCandidateMaterial,
    validate_provider_output_candidate_material,
)


# ============================================================
# PROJECT CRANKSHAFT V5.31.2
# PROVIDER CANDIDATE REVIEW GATE CONTRACT
# ============================================================
#
# What this module does:
# - Defines a review gate for provider output candidate material.
# - Allows candidate material to be marked pending review, accepted for
#   runtime consideration, rejected, or deferred.
# - Preserves candidate/provider/probe/safety/budget refs.
# - Keeps accepted candidate material untrusted until a later explicit runtime
#   handler consumes it.
#
# Boundary:
# - Review/decision packet only.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION = (
    "v5_31_2_provider_candidate_review_gate"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_KIND = (
    "objective_agent_provider_candidate_review_gate"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_READY = (
    "provider_candidate_review_gate_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_BLOCKED = (
    "provider_candidate_review_gate_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING = "pending_review"
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME = (
    "accept_for_runtime_consideration"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_REJECT = "reject_candidate_material"
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_DEFER = "defer_candidate_material"


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISIONS = [
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_REJECT,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_DEFER,
]


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateReviewGate:
    version: str
    built: bool

    review_id: str
    review_kind: str
    status: str

    decision: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING
    reviewer_id: str = ""
    review_reason: str = ""
    review_summary: str = ""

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

    accepted_for_runtime_consideration: bool = False
    rejected: bool = False
    deferred: bool = False
    pending_review: bool = True

    # V5.31.2 intended behavior.
    review_gate_only: bool = True
    preserves_candidate_material_refs: bool = True
    preserves_provider_result_refs: bool = True
    preserves_provider_safety_refs: bool = True
    preserves_budget_trace_refs: bool = True
    requires_later_runtime_handler_for_state_change: bool = True
    accepted_candidate_remains_untrusted: bool = True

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
class ObjectiveAgentProviderCandidateReviewGateValidation:
    version: str
    is_valid: bool

    review_id: str = ""
    decision: str = ""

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


def _decision_flags(decision: str) -> dict[str, bool]:
    return {
        "accepted_for_runtime_consideration": (
            decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_ACCEPT_FOR_RUNTIME
        ),
        "rejected": decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_REJECT,
        "deferred": decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_DEFER,
        "pending_review": decision == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    }


def build_provider_candidate_review_gate(
    *,
    review_id: str,
    candidate_material: ObjectiveAgentProviderOutputCandidateMaterial,
    decision: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING,
    reviewer_id: str = "",
    review_reason: str = "",
    review_summary: str = "",
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderCandidateReviewGate:
    material_validation = validate_provider_output_candidate_material(candidate_material)

    merged_warning_flags = [
        *list(warning_flags or []),
        *[
            f"candidate_material:{flag}"
            for flag in material_validation.warning_flags
        ],
    ]

    merged_blocking_flags = [
        *list(blocking_flags or []),
        *[
            f"candidate_material:{flag}"
            for flag in material_validation.blocking_flags
        ],
    ]

    cleaned_decision = _clean_text(decision) or (
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISION_PENDING
    )

    if not _clean_text(review_id):
        merged_blocking_flags.append("missing_provider_candidate_review_id")

    if cleaned_decision not in OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISIONS:
        merged_blocking_flags.append(f"unknown_provider_candidate_review_decision:{cleaned_decision}")

    if candidate_material.status != OBJECTIVE_AGENT_PROVIDER_OUTPUT_CANDIDATE_MATERIAL_STATUS_BUILT:
        merged_blocking_flags.append("provider_candidate_review_requires_built_candidate_material")

    if not candidate_material.built:
        merged_blocking_flags.append("provider_candidate_review_requires_candidate_built_true")

    if candidate_material.accepted_as_trusted_state:
        merged_blocking_flags.append("provider_candidate_review_material_already_trusted")

    if candidate_material.mutates_trusted_state:
        merged_blocking_flags.append("provider_candidate_review_material_mutates_trusted_state")

    flags = _decision_flags(cleaned_decision)
    built = not merged_blocking_flags

    return ObjectiveAgentProviderCandidateReviewGate(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
        built=built,
        review_id=_clean_text(review_id) or "provider_candidate_review_gate",
        review_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_READY
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_STATUS_BLOCKED
        ),
        decision=cleaned_decision,
        reviewer_id=_clean_text(reviewer_id),
        review_reason=_clean_text(review_reason),
        review_summary=_clean_text(review_summary),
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
        accepted_for_runtime_consideration=flags["accepted_for_runtime_consideration"],
        rejected=flags["rejected"],
        deferred=flags["deferred"],
        pending_review=flags["pending_review"],
        review_gate_only=True,
        preserves_candidate_material_refs=True,
        preserves_provider_result_refs=True,
        preserves_provider_safety_refs=True,
        preserves_budget_trace_refs=True,
        requires_later_runtime_handler_for_state_change=True,
        accepted_candidate_remains_untrusted=True,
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
            "Provider candidate review gate was built without mutating trusted state."
            if built
            else "Provider candidate review gate was blocked."
        ),
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_candidate_review_gate(
    review: Optional[ObjectiveAgentProviderCandidateReviewGate],
) -> ObjectiveAgentProviderCandidateReviewGateValidation:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if review is None:
        return ObjectiveAgentProviderCandidateReviewGateValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_review_gate"],
        )

    if review.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION:
        blocking_flags.append("invalid_provider_candidate_review_gate_version")

    if not _clean_text(review.review_id):
        blocking_flags.append("missing_provider_candidate_review_id")

    if review.review_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_KIND:
        blocking_flags.append("invalid_provider_candidate_review_gate_kind")

    if review.decision not in OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_DECISIONS:
        blocking_flags.append(f"unknown_provider_candidate_review_decision:{review.decision}")

    if not _clean_text(review.candidate_material_id):
        blocking_flags.append("missing_provider_candidate_review_material_id")

    if not _clean_text(review.probe_report_id):
        blocking_flags.append("missing_provider_candidate_review_probe_report_id")

    if not _clean_text(review.provider_result_id):
        blocking_flags.append("missing_provider_candidate_review_provider_result_id")

    if not _clean_text(review.budget_trace_id):
        blocking_flags.append("missing_provider_candidate_review_budget_trace_id")

    expected_flags = _decision_flags(review.decision)

    if review.accepted_for_runtime_consideration != expected_flags["accepted_for_runtime_consideration"]:
        blocking_flags.append("provider_candidate_review_accept_flag_mismatch")

    if review.rejected != expected_flags["rejected"]:
        blocking_flags.append("provider_candidate_review_reject_flag_mismatch")

    if review.deferred != expected_flags["deferred"]:
        blocking_flags.append("provider_candidate_review_defer_flag_mismatch")

    if review.pending_review != expected_flags["pending_review"]:
        blocking_flags.append("provider_candidate_review_pending_flag_mismatch")

    if not review.review_gate_only:
        blocking_flags.append("provider_candidate_review_must_remain_review_gate_only")

    if not review.preserves_candidate_material_refs:
        blocking_flags.append("provider_candidate_review_must_preserve_candidate_refs")

    if not review.preserves_provider_result_refs:
        blocking_flags.append("provider_candidate_review_must_preserve_provider_result_refs")

    if not review.preserves_provider_safety_refs:
        blocking_flags.append("provider_candidate_review_must_preserve_provider_safety_refs")

    if not review.preserves_budget_trace_refs:
        blocking_flags.append("provider_candidate_review_must_preserve_budget_trace_refs")

    if not review.requires_later_runtime_handler_for_state_change:
        blocking_flags.append("provider_candidate_review_must_require_later_runtime_handler")

    if not review.accepted_candidate_remains_untrusted:
        blocking_flags.append("provider_candidate_review_acceptance_must_remain_untrusted")

    if review.accepted_as_trusted_state:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_accept_trusted_state")

    if review.consumes_child_answers:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_consume_child_answers")

    if review.completes_child_question_prerequisites:
        blocking_flags.append(
            "v5_31_2_provider_candidate_review_may_not_complete_child_question_prerequisites"
        )

    if review.rolls_prerequisite_readiness:
        blocking_flags.append(
            "v5_31_2_provider_candidate_review_may_not_roll_prerequisite_readiness"
        )

    if review.builds_uphill_answers:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_build_uphill_answers")

    if review.consumes_uphill_answers:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_consume_uphill_answers")

    if review.marks_workflow_ready:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mark_workflow_ready")

    if review.executes_runtime_step:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_execute_runtime_step")

    if review.scans_runtime_state:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_scan_runtime_state")

    if review.plans_runtime_step:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_plan_runtime_step")

    if review.runs_runtime_loop:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_run_runtime_loop")

    if review.mutates_trusted_state:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mutate_trusted_state")

    if review.mutates_agent_registry:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mutate_agent_registry")

    if review.mutates_workflow:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mutate_workflow")

    if review.mutates_node_metadata:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mutate_node_metadata")

    if review.creates_runtime_tasks:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_create_runtime_tasks")

    if review.mutates_runtime_topology:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_mutate_runtime_topology")

    if review.mutates_objective_tree_structure:
        blocking_flags.append(
            "v5_31_2_provider_candidate_review_may_not_mutate_objective_tree_structure"
        )

    if review.recursive_execution_started:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_start_recursive_execution")

    if review.calls_live_provider:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_call_live_provider")

    if review.routes_or_controls_judgment:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_route_or_control_judgment")

    if review.organic_growth_enabled:
        blocking_flags.append("v5_31_2_provider_candidate_review_may_not_enable_organic_growth")

    merged_warning_flags = [
        *warning_flags,
        *list(review.warning_flags),
    ]

    merged_blocking_flags = [
        *blocking_flags,
        *list(review.blocking_flags),
    ]

    return ObjectiveAgentProviderCandidateReviewGateValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REVIEW_GATE_VERSION,
        is_valid=not merged_blocking_flags,
        review_id=review.review_id,
        decision=review.decision,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
    )


def objective_agent_provider_candidate_review_gate_boundary_summary() -> list[str]:
    return [
        "V5.31.2 defines a provider candidate review gate.",
        "It reviews provider output candidate material without accepting it as trusted state.",
        "It supports pending, accept-for-runtime-consideration, reject, and defer decisions.",
        "It preserves candidate material refs, provider result refs, provider safety refs, and budget trace refs.",
        "An accepted candidate remains untrusted and requires a later runtime handler for any state change.",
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


def format_provider_candidate_review_gate(
    review: ObjectiveAgentProviderCandidateReviewGate,
) -> str:
    validation = validate_provider_candidate_review_gate(review)

    lines = [
        "OBJECTIVE AGENT PROVIDER CANDIDATE REVIEW GATE",
        "==============================================",
        f"Version: {review.version}",
        f"Built: {review.built}",
        f"Status: {review.status}",
        f"Review id: {review.review_id}",
        f"Decision: {review.decision}",
        f"Reviewer: {review.reviewer_id or 'none'}",
        "",
        "Candidate material:",
        f"- Material id: {review.candidate_material_id}",
        f"- Candidate role: {review.candidate_role}",
        f"- Probe report id: {review.probe_report_id}",
        f"- Provider mode: {review.provider_mode}",
        f"- Provider result id: {review.provider_result_id}",
        f"- Provider result status: {review.provider_result_status}",
        f"- Provider safety reason: {review.provider_safety_reason}",
        f"- Budget trace id: {review.budget_trace_id}",
        f"- Rough token estimate: {review.prompt_token_estimate}",
        "",
        "Decision flags:",
        f"- Pending review: {review.pending_review}",
        f"- Accepted for runtime consideration: {review.accepted_for_runtime_consideration}",
        f"- Rejected: {review.rejected}",
        f"- Deferred: {review.deferred}",
        f"- Accepted as trusted state: {review.accepted_as_trusted_state}",
        "",
        "Payload preview:",
        review.provider_text_preview or "none",
        "",
        "Explicit non-actions:",
        f"- Consumes child answers: {review.consumes_child_answers}",
        f"- Completes child-question prerequisites: {review.completes_child_question_prerequisites}",
        f"- Rolls prerequisite readiness: {review.rolls_prerequisite_readiness}",
        f"- Builds uphill answers: {review.builds_uphill_answers}",
        f"- Consumes uphill answers: {review.consumes_uphill_answers}",
        f"- Marks workflow ready: {review.marks_workflow_ready}",
        "",
        "Protected boundaries:",
        f"- Executes runtime step: {review.executes_runtime_step}",
        f"- Runs runtime loop: {review.runs_runtime_loop}",
        f"- Mutates trusted state: {review.mutates_trusted_state}",
        f"- Mutates workflow: {review.mutates_workflow}",
        f"- Mutates node metadata: {review.mutates_node_metadata}",
        f"- Creates RuntimeTasks: {review.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {review.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {review.mutates_objective_tree_structure}",
        f"- Calls live provider: {review.calls_live_provider}",
        f"- Routes/controls Judgment: {review.routes_or_controls_judgment}",
        f"- Organic growth enabled: {review.organic_growth_enabled}",
    ]

    if review.review_reason:
        lines.extend(["", "Review reason:", review.review_reason])

    if review.review_summary:
        lines.extend(["", "Review summary:", review.review_summary])

    if review.message:
        lines.extend(["", "Message:", review.message])

    if validation.blocking_flags:
        lines.extend(["", "Validation/blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    if validation.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    return "\n".join(lines).strip()