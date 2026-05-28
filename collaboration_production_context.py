from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Optional

from collaboration_consumption import (
    ApprovedGuidanceConsumptionPreview,
    GUIDANCE_CONSUMPTION_READINESS_READY,
    GUIDANCE_CONSUMPTION_ROUTE_NODE_OUTPUT,
    validate_approved_guidance_consumption_preview,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.2
# APPLIED GUIDANCE CONSUMPTION CONTRACT
# ============================================================
#
# Purpose:
# - Convert the V5.12.9 read-only guidance preview into a validated,
#   production-consumable context contract.
# - Preserve issue, node, workstream, guidance, and provenance scope.
# - Make guidance available only to its intended future production target.
# - Provide the clean input boundary later V5.13 production work may consume.
#
# Boundary:
# - Contract/availability only.
# - No AI call.
# - No child generation.
# - No child regeneration.
# - No parent synthesis rebuild.
# - No upward-source write.
# - No artifact attachment.
# - No review-item status update.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Production / Cycle Mode resume.


APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION = (
    "v5_13_2_applied_guidance_consumption_contract"
)

GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE = (
    "available_for_targeted_output_consumption"
)

GUIDANCE_PRODUCTION_CONTEXT_STATUS_CONSUMED = (
    "consumed_by_production"
)

GUIDANCE_PRODUCTION_CONSUMER_TARGETED_CHILD_OUTPUT = (
    "targeted_child_output_generation_or_regeneration"
)

GUIDANCE_PRODUCTION_CONSUMER_PARENT_CARRYFORWARD = (
    "owning_workstream_synthesis_carryforward"
)


@dataclass(frozen=True)
class AppliedGuidanceProductionContext:
    version: str
    built: bool
    availability_status: str
    consumed: bool

    context_ref: str
    guidance_ref: str
    thread_key: str

    source_issue_id: str
    source_question_or_prompt: str
    source_artifact_id: str

    target_node_id: str
    target_node_label: str
    owning_parent_node_id: str
    owning_parent_label: str

    approved_guidance_text: str
    provenance_note: str
    was_direct_operator_answer: bool

    source_preview_version: str
    allowed_consumers: list[str] = field(default_factory=list)
    eligible_target_node_ids: list[str] = field(default_factory=list)

    consumed_by: str = ""
    consumed_for_output_ref: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AppliedGuidanceProductionContextValidationResult:
    is_valid: bool
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return str(value or "").strip()


def _failed_context(
    preview: Optional[ApprovedGuidanceConsumptionPreview],
    blocking_flags: list[str],
) -> AppliedGuidanceProductionContext:
    guidance_ref = _text(getattr(preview, "guidance_ref", ""))

    return AppliedGuidanceProductionContext(
        version=APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION,
        built=False,
        availability_status="not_available",
        consumed=False,
        context_ref=(
            f"production_context_{guidance_ref}"
            if guidance_ref
            else ""
        ),
        guidance_ref=guidance_ref,
        thread_key=_text(getattr(preview, "thread_key", "")),
        source_issue_id=_text(getattr(preview, "source_issue_id", "")),
        source_question_or_prompt=_text(
            getattr(preview, "source_question_or_prompt", "")
        ),
        source_artifact_id=_text(getattr(preview, "source_artifact_id", "")),
        target_node_id=_text(getattr(preview, "target_node_id", "")),
        target_node_label=_text(getattr(preview, "target_node_label", "")),
        owning_parent_node_id=_text(
            getattr(preview, "owning_parent_node_id", "")
        ),
        owning_parent_label=_text(
            getattr(preview, "owning_parent_label", "")
        ),
        approved_guidance_text=_text(
            getattr(preview, "approved_guidance_text", "")
        ),
        provenance_note=_text(getattr(preview, "provenance_note", "")),
        was_direct_operator_answer=bool(
            getattr(preview, "was_direct_operator_answer", False)
        ),
        source_preview_version=_text(getattr(preview, "version", "")),
        allowed_consumers=[],
        eligible_target_node_ids=[],
        consumed_by="",
        consumed_for_output_ref="",
        warning_flags=[],
        blocking_flags=blocking_flags,
    )


def build_applied_guidance_production_context(
    preview: Optional[ApprovedGuidanceConsumptionPreview],
) -> AppliedGuidanceProductionContext:
    """
    Convert an approved-guidance preview into available production context.

    This context is available for later targeted output consumption, but this
    function does not consume it or execute any production behavior.
    """

    if preview is None:
        return _failed_context(
            preview,
            ["missing_approved_guidance_consumption_preview"],
        )

    preview_validation = validate_approved_guidance_consumption_preview(preview)

    blocking_flags = list(preview_validation.blocking_flags)

    if not preview.built:
        blocking_flags.append("consumption_preview_not_built")

    if preview.readiness_status != GUIDANCE_CONSUMPTION_READINESS_READY:
        blocking_flags.append("consumption_preview_not_ready")

    if GUIDANCE_CONSUMPTION_ROUTE_NODE_OUTPUT not in preview.consumption_routes:
        blocking_flags.append("missing_target_node_output_consumption_route")

    if not _text(preview.guidance_ref):
        blocking_flags.append("missing_guidance_ref")

    if not _text(preview.target_node_id):
        blocking_flags.append("missing_target_node_id")

    if not _text(preview.owning_parent_node_id):
        blocking_flags.append("missing_owning_parent_node_id")

    if not _text(preview.approved_guidance_text):
        blocking_flags.append("missing_approved_guidance_text")

    blocking_flags = list(dict.fromkeys(blocking_flags))

    if blocking_flags:
        return _failed_context(preview, blocking_flags)

    return AppliedGuidanceProductionContext(
        version=APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION,
        built=True,
        availability_status=GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE,
        consumed=False,
        context_ref=f"production_context_{preview.guidance_ref}",
        guidance_ref=preview.guidance_ref,
        thread_key=preview.thread_key,
        source_issue_id=preview.source_issue_id,
        source_question_or_prompt=preview.source_question_or_prompt,
        source_artifact_id=preview.source_artifact_id,
        target_node_id=preview.target_node_id,
        target_node_label=preview.target_node_label,
        owning_parent_node_id=preview.owning_parent_node_id,
        owning_parent_label=preview.owning_parent_label,
        approved_guidance_text=preview.approved_guidance_text,
        provenance_note=preview.provenance_note,
        was_direct_operator_answer=preview.was_direct_operator_answer,
        source_preview_version=preview.version,
        allowed_consumers=[
            GUIDANCE_PRODUCTION_CONSUMER_TARGETED_CHILD_OUTPUT,
            GUIDANCE_PRODUCTION_CONSUMER_PARENT_CARRYFORWARD,
        ],
        eligible_target_node_ids=[preview.target_node_id],
        consumed_by="",
        consumed_for_output_ref="",
        warning_flags=[],
        blocking_flags=[],
    )


def validate_applied_guidance_production_context(
    context: AppliedGuidanceProductionContext,
) -> AppliedGuidanceProductionContextValidationResult:
    blocking_flags = list(context.blocking_flags)

    if context.version != APPLIED_GUIDANCE_PRODUCTION_CONTEXT_VERSION:
        blocking_flags.append("unsupported_production_context_version")

    if context.built:
        if (
            context.availability_status
            != GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE
        ):
            blocking_flags.append("unexpected_availability_status")

        if context.consumed:
            blocking_flags.append("context_already_consumed_in_v5_13_2")

        if not context.context_ref:
            blocking_flags.append("missing_context_ref")

        if not context.guidance_ref:
            blocking_flags.append("missing_guidance_ref")

        if not context.target_node_id:
            blocking_flags.append("missing_target_node_id")

        if not context.owning_parent_node_id:
            blocking_flags.append("missing_owning_parent_node_id")

        if not context.approved_guidance_text:
            blocking_flags.append("missing_approved_guidance_text")

        if context.target_node_id not in context.eligible_target_node_ids:
            blocking_flags.append("target_node_not_eligible_for_consumption")

        if (
            GUIDANCE_PRODUCTION_CONSUMER_TARGETED_CHILD_OUTPUT
            not in context.allowed_consumers
        ):
            blocking_flags.append("missing_targeted_output_consumer_route")

    return AppliedGuidanceProductionContextValidationResult(
        is_valid=not blocking_flags,
        blocking_flags=list(dict.fromkeys(blocking_flags)),
    )


def available_production_contexts_for_target_node(
    contexts: Iterable[AppliedGuidanceProductionContext],
    *,
    target_node_id: str,
) -> list[AppliedGuidanceProductionContext]:
    """
    Return only unconsumed guidance contexts scoped to one exact target node.

    V5.13.2 establishes the anti-leakage selection boundary needed before
    V5.13.3 injects guidance into actual productive output prompts.
    """

    requested_target_node_id = _text(target_node_id)

    if not requested_target_node_id:
        return []

    available: list[AppliedGuidanceProductionContext] = []

    for context in list(contexts or []):
        validation = validate_applied_guidance_production_context(context)

        if not validation.is_valid:
            continue

        if context.target_node_id != requested_target_node_id:
            continue

        if context.consumed:
            continue

        if (
            context.availability_status
            != GUIDANCE_PRODUCTION_CONTEXT_STATUS_AVAILABLE
        ):
            continue

        available.append(context)

    return available


def format_applied_guidance_production_context(
    context: Optional[AppliedGuidanceProductionContext],
) -> str:
    lines = [
        "V5.13.2 APPLIED GUIDANCE — PRODUCTION CONTEXT CONTRACT",
        "======================================================",
        "",
    ]

    if context is None:
        lines.extend(
            [
                "No applied-guidance production context is available yet.",
                "",
                "Apply guidance to an issue to create a validated context packet",
                "that later targeted production may consume.",
            ]
        )
        return "\n".join(lines)

    if not context.built:
        lines.extend(
            [
                "Production context could not be built.",
                f"Blocking: {context.blocking_flags or ['unknown']}",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Availability: {context.availability_status}",
            f"Consumed: {context.consumed}",
            f"Context Ref: {context.context_ref}",
            f"Guidance Ref: {context.guidance_ref}",
            "",
            "SCOPED TARGET",
            "-------------",
            f"Node: {context.target_node_label}",
            f"Node ID: {context.target_node_id}",
            f"Owning Workstream: {context.owning_parent_label}",
            f"Owning Workstream ID: {context.owning_parent_node_id}",
            "",
            "SOURCE ISSUE",
            "------------",
            context.source_question_or_prompt or "(source issue unavailable)",
            "",
            "AVAILABLE GUIDANCE",
            "------------------",
            context.approved_guidance_text,
            "",
            "ALLOWED FUTURE CONSUMERS",
            "------------------------",
        ]
    )

    lines.extend(f"- {consumer}" for consumer in context.allowed_consumers)

    lines.extend(
        [
            "",
            "SCOPING RULE",
            "------------",
            (
                "This guidance is available only to production work targeted at "
                f"{context.target_node_label} ({context.target_node_id})."
            ),
            "Sibling or unrelated nodes must not receive this guidance.",
            "",
            "CONSUMPTION STATE",
            "-----------------",
            "Available now as validated context. Not consumed yet.",
            "",
            "BOUNDARY",
            "--------",
            "V5.13.2 creates production-consumable context only. It does not "
            "run child generation, regeneration, parent synthesis rebuild, "
            "upward write, or Production / Cycle Mode.",
        ]
    )

    return "\n".join(lines)