from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from collaboration_guidance import ConversationGuidanceCaptureResult


# ============================================================
# PROJECT CRANKSHAFT V5.12.9
# APPROVED GUIDANCE CONSUMPTION PREVIEW
# ============================================================
#
# Purpose:
# - Convert approved Node Chat guidance into a read-only preview of the
#   controlled context later Production / Cycle Mode may consume.
# - Show target node, owning workstream, source issue, approved decision,
#   provenance, and intended future production routes.
# - Prove the collaboration decision can re-enter production architecture
#   without executing any work yet.
#
# Boundary:
# - Preview only.
# - No child regeneration.
# - No child-output prompt injection.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No artifact attachment.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No autonomous Production / Cycle Mode resume.


APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION = (
    "v5_12_9_approved_guidance_consumption_preview"
)

GUIDANCE_CONSUMPTION_READINESS_READY = (
    "ready_for_future_production_consumption"
)

GUIDANCE_CONSUMPTION_ROUTE_NODE_OUTPUT = (
    "target_node_output_context"
)

GUIDANCE_CONSUMPTION_ROUTE_PARENT_SYNTHESIS = (
    "owning_workstream_synthesis_carryforward"
)

GUIDANCE_CONSUMPTION_ROUTE_PROVENANCE = (
    "issue_and_operator_approval_provenance"
)


@dataclass(frozen=True)
class ApprovedGuidanceConsumptionPreview:
    version: str
    built: bool
    readiness_status: str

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

    conversation_message_count: int
    was_direct_operator_answer: bool

    consumption_routes: list[str] = field(default_factory=list)
    production_context_lines: list[str] = field(default_factory=list)
    not_yet_executed: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ApprovedGuidanceConsumptionPreviewValidationResult:
    is_valid: bool
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return str(value or "").strip()


def _approved_record_for_result(result: ConversationGuidanceCaptureResult) -> Any:
    session = getattr(result, "maintenance_session", None)
    approved_guidance = getattr(session, "approved_guidance", []) if session else []

    for record in list(approved_guidance or []):
        if _text(getattr(record, "guidance_ref", "")) == _text(
            result.approved_guidance_ref
        ):
            return record

    return None


def _failed_preview(
    result: Optional[ConversationGuidanceCaptureResult],
    blocking_flags: list[str],
) -> ApprovedGuidanceConsumptionPreview:
    return ApprovedGuidanceConsumptionPreview(
        version=APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION,
        built=False,
        readiness_status="not_ready",
        guidance_ref=_text(getattr(result, "approved_guidance_ref", "")),
        thread_key=_text(getattr(result, "thread_key", "")),
        source_issue_id=_text(getattr(result, "selected_review_item_id", "")),
        source_question_or_prompt=_text(
            getattr(result, "source_question_or_prompt", "")
        ),
        source_artifact_id=_text(getattr(result, "source_artifact_id", "")),
        target_node_id=_text(getattr(result, "context_node_id", "")),
        target_node_label=_text(getattr(result, "context_node_label", "")),
        owning_parent_node_id=_text(
            getattr(result, "owning_parent_node_id", "")
        ),
        owning_parent_label=_text(getattr(result, "owning_parent_label", "")),
        approved_guidance_text=_text(
            getattr(result, "approved_guidance_text", "")
        ),
        provenance_note="",
        conversation_message_count=int(
            getattr(result, "conversation_message_count", 0) or 0
        ),
        was_direct_operator_answer=False,
        consumption_routes=[],
        production_context_lines=[],
        not_yet_executed=[],
        blocking_flags=blocking_flags,
    )


def build_approved_guidance_consumption_preview(
    result: Optional[ConversationGuidanceCaptureResult],
) -> ApprovedGuidanceConsumptionPreview:
    """
    Build a read-only future-production context preview from applied guidance.

    The packet is not a regeneration request or synthesis command. It is proof
    that the approved collaboration decision has a controlled target and may
    later be consumed by production work.
    """

    if result is None or not bool(getattr(result, "captured", False)):
        return _failed_preview(
            result,
            ["missing_captured_guidance_result"],
        )

    blocking_flags: list[str] = []

    if not _text(result.approved_guidance_ref):
        blocking_flags.append("missing_approved_guidance_ref")

    if not _text(result.approved_guidance_text):
        blocking_flags.append("missing_approved_guidance_text")

    if not _text(result.context_node_id):
        blocking_flags.append("missing_target_node_id")

    if not _text(result.owning_parent_node_id):
        blocking_flags.append("missing_owning_parent_node_id")

    approved_record = _approved_record_for_result(result)

    if approved_record is None:
        blocking_flags.append("missing_approved_guidance_provenance_record")

    if blocking_flags:
        return _failed_preview(result, blocking_flags)

    provenance_note = _text(getattr(approved_record, "provenance_note", ""))
    direct_answer = int(result.conversation_message_count or 0) == 0

    return ApprovedGuidanceConsumptionPreview(
        version=APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION,
        built=True,
        readiness_status=GUIDANCE_CONSUMPTION_READINESS_READY,
        guidance_ref=_text(result.approved_guidance_ref),
        thread_key=_text(result.thread_key),
        source_issue_id=_text(result.selected_review_item_id),
        source_question_or_prompt=_text(result.source_question_or_prompt),
        source_artifact_id=_text(result.source_artifact_id),
        target_node_id=_text(result.context_node_id),
        target_node_label=_text(result.context_node_label),
        owning_parent_node_id=_text(result.owning_parent_node_id),
        owning_parent_label=_text(result.owning_parent_label),
        approved_guidance_text=_text(result.approved_guidance_text),
        provenance_note=provenance_note,
        conversation_message_count=int(result.conversation_message_count or 0),
        was_direct_operator_answer=direct_answer,
        consumption_routes=[
            GUIDANCE_CONSUMPTION_ROUTE_NODE_OUTPUT,
            GUIDANCE_CONSUMPTION_ROUTE_PARENT_SYNTHESIS,
            GUIDANCE_CONSUMPTION_ROUTE_PROVENANCE,
        ],
        production_context_lines=[
            (
                "Make this approved guidance available to future output work "
                f"targeted at {result.context_node_label}."
            ),
            (
                "Carry this approved decision upward when "
                f"{result.owning_parent_label} synthesis is next rebuilt."
            ),
            (
                "Preserve the originating issue and operator-approval "
                "provenance in later production context."
            ),
        ],
        not_yet_executed=[
            "No child output has been regenerated from this guidance.",
            "No parent synthesis has been rebuilt from this guidance.",
            "No Production / Cycle Mode run has consumed this guidance.",
        ],
        blocking_flags=[],
    )


def validate_approved_guidance_consumption_preview(
    preview: ApprovedGuidanceConsumptionPreview,
) -> ApprovedGuidanceConsumptionPreviewValidationResult:
    blocking_flags = list(preview.blocking_flags)

    if preview.version != APPROVED_GUIDANCE_CONSUMPTION_PREVIEW_VERSION:
        blocking_flags.append("unsupported_consumption_preview_version")

    if preview.built:
        if preview.readiness_status != GUIDANCE_CONSUMPTION_READINESS_READY:
            blocking_flags.append("unexpected_consumption_readiness_status")

        if not preview.guidance_ref:
            blocking_flags.append("missing_guidance_ref")

        if not preview.approved_guidance_text:
            blocking_flags.append("missing_approved_guidance_text")

        if not preview.target_node_id:
            blocking_flags.append("missing_target_node_id")

        if not preview.owning_parent_node_id:
            blocking_flags.append("missing_owning_parent_node_id")

        if not preview.provenance_note:
            blocking_flags.append("missing_provenance_note")

    return ApprovedGuidanceConsumptionPreviewValidationResult(
        is_valid=not blocking_flags,
        blocking_flags=blocking_flags,
    )


def format_approved_guidance_consumption_preview(
    preview: Optional[ApprovedGuidanceConsumptionPreview],
) -> str:
    lines = [
        "LATEST APPLIED GUIDANCE — FUTURE PRODUCTION CONSUMPTION PREVIEW",
        "================================================================",
        "",
        "Read-only preview. This describes the latest handled issue,",
        "not the currently selected unresolved issue above.",
        "",
    ]

    if preview is None:
        lines.extend(
            [
                "No applied guidance consumption preview is available yet.",
                "",
                "Apply guidance to an issue to preview what later production",
                "may receive as controlled context.",
            ]
        )
        return "\n".join(lines)

    if not preview.built:
        lines.extend(
            [
                "Consumption preview is not ready.",
                f"Blocking: {preview.blocking_flags or ['unknown']}",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Readiness: {preview.readiness_status}",
            f"Guidance Ref: {preview.guidance_ref}",
            "",
            "TARGET",
            "------",
            f"Node: {preview.target_node_label}",
            f"Owning Workstream: {preview.owning_parent_label}",
            "",
            "SOURCE ADDRESSED ISSUE",
            "----------------------",
            preview.source_question_or_prompt or "(source issue unavailable)",
            "",
            "APPROVED GUIDANCE",
            "-----------------",
            preview.approved_guidance_text,
            "",
            "PROVENANCE",
            "----------",
            preview.provenance_note or "(provenance unavailable)",
            (
                "Direct operator answer: True"
                if preview.was_direct_operator_answer
                else (
                    "Conversation messages reviewed: "
                    f"{preview.conversation_message_count}"
                )
            ),
            "",
            "FUTURE PRODUCTION CONTEXT",
            "-------------------------",
        ]
    )

    lines.extend(f"- {line}" for line in preview.production_context_lines)

    lines.extend(
        [
            "",
            "NOT YET EXECUTED",
            "----------------",
        ]
    )
    lines.extend(f"- {line}" for line in preview.not_yet_executed)

    return "\n".join(lines)