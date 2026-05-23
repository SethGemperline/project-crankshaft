from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Optional

from collaboration_context import SelectedNodeCollaborationContextPackage
from collaboration_conversation import (
    MESSAGE_ROLE_ASSISTANT,
    MESSAGE_ROLE_OPERATOR,
    NodeCollaborationThread,
    build_node_collaboration_thread_key,
)
from collaboration_maintenance import (
    COLLABORATION_ISSUE_STATUS_ADDRESSED,
    GUIDANCE_DECISION_CREATIVE_DECISION,
    ApprovedCollaborationGuidance,
    MaintenanceCollaborationSession,
    approve_collaboration_guidance,
    begin_maintenance_collaboration_session,
    build_collaboration_issue_ref,
)


# ============================================================
# PROJECT CRANKSHAFT V5.12.7
# CONVERSATION-TO-GUIDANCE CAPTURE
# ============================================================
#
# Purpose:
# - Convert an operator-approved decision from Node Chat into durable,
#   provenance-linked collaboration guidance.
# - Reuse the V5.12.2 maintenance/collaboration backend contract rather than
#   inventing a second guidance model.
# - Preserve the thread, selected issue, node, workstream, source artifact,
#   and operator approval boundary.
#
# Boundary:
# - Explicit operator approval required.
# - No AI-generated guidance is silently accepted.
# - No visible "Reconcile Origin" action.
# - No review-item/map badge reduction yet; V5.12.8 owns visible addressed-
#   issue integration.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No child regeneration.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No autonomous Production / Cycle Mode resume.


CONVERSATION_GUIDANCE_CAPTURE_VERSION = (
    "v5_12_7_conversation_to_guidance_capture"
)

GUIDANCE_CAPTURE_STATUS_APPROVED = (
    "approved_for_future_production_consumption"
)


@dataclass(frozen=True)
class ConversationGuidanceCaptureResult:
    version: str
    captured: bool
    status: str

    thread_key: str
    selected_review_item_id: str
    source_question_or_prompt: str

    context_node_id: str
    context_node_label: str
    owning_parent_node_id: str
    owning_parent_label: str
    source_artifact_id: str

    approved_guidance_text: str
    conversation_message_count: int
    operator_message_count: int
    assistant_message_count: int

    maintenance_session: Optional[MaintenanceCollaborationSession]
    approved_guidance_ref: str

    message: str
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.maintenance_session is not None:
            payload["maintenance_session"] = self.maintenance_session.to_dict()

        return payload


def _text(value: Any) -> str:
    return str(value or "").strip()


def _failed_capture(
    *,
    package: Optional[SelectedNodeCollaborationContextPackage],
    thread: Optional[NodeCollaborationThread],
    approved_guidance_text: str,
    error_message: str,
) -> ConversationGuidanceCaptureResult:
    return ConversationGuidanceCaptureResult(
        version=CONVERSATION_GUIDANCE_CAPTURE_VERSION,
        captured=False,
        status="not_captured",
        thread_key=thread.thread_key if thread is not None else "",
        selected_review_item_id=(
            package.selected_review_item_id if package is not None else ""
        ),
        source_question_or_prompt=(
            package.selected_question_or_prompt if package is not None else ""
        ),
        context_node_id=package.context_node_id if package is not None else "",
        context_node_label=package.context_node_label if package is not None else "",
        owning_parent_node_id=(
            package.owning_parent_node_id if package is not None else ""
        ),
        owning_parent_label=(
            package.owning_parent_label if package is not None else ""
        ),
        source_artifact_id=package.source_artifact_id if package is not None else "",
        approved_guidance_text=_text(approved_guidance_text),
        conversation_message_count=len(thread.messages) if thread is not None else 0,
        operator_message_count=0,
        assistant_message_count=0,
        maintenance_session=None,
        approved_guidance_ref="",
        message="Approved guidance was not captured.",
        error_message=error_message,
    )


def _message_counts(thread: NodeCollaborationThread) -> tuple[int, int]:
    operator_count = sum(
        1 for message in thread.messages
        if message.role == MESSAGE_ROLE_OPERATOR
    )
    assistant_count = sum(
        1 for message in thread.messages
        if message.role == MESSAGE_ROLE_ASSISTANT
    )

    return operator_count, assistant_count


def _build_guidance_session(
    package: SelectedNodeCollaborationContextPackage,
    thread: NodeCollaborationThread,
) -> MaintenanceCollaborationSession:
    issue = build_collaboration_issue_ref(
        issue_ref=package.selected_review_item_id,
        question_or_prompt=package.selected_question_or_prompt,
        source_node_id=package.owning_parent_node_id,
        source_node_label=package.owning_parent_label,
        source_artifact_ref=package.source_artifact_id,
        target_node_id=package.context_node_id,
        target_node_label=package.context_node_label,
    )

    return begin_maintenance_collaboration_session(
        selected_node_id=package.context_node_id,
        selected_node_label=package.context_node_label,
        issues=[issue],
        session_ref=f"node_chat_guidance_session::{thread.thread_key}",
    )


def capture_approved_guidance_from_conversation(
    *,
    package: Optional[SelectedNodeCollaborationContextPackage],
    thread: Optional[NodeCollaborationThread],
    approved_guidance_text: str,
    existing_session: Optional[MaintenanceCollaborationSession] = None,
    guidance_ref: Optional[str] = None,
) -> ConversationGuidanceCaptureResult:
    """
    Capture one explicit operator-approved Node Chat decision.

    The conversation may inform the decision, but only the text deliberately
    approved by the operator becomes durable guidance.
    """

    guidance_text = _text(approved_guidance_text)

    if package is None or not package.built:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message=(
                "Cannot approve guidance: selected-node grounding package "
                "is unavailable."
            ),
        )

    if thread is None:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message="Cannot approve guidance: no Node Chat thread exists.",
        )

    expected_thread_key = build_node_collaboration_thread_key(package)

    if thread.thread_key != expected_thread_key:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message=(
                "Cannot approve guidance: visible Node Chat thread does not "
                "belong to the selected issue."
            ),
        )

    if not guidance_text:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message="Cannot approve guidance: guidance text is empty.",
        )

    operator_count, assistant_count = _message_counts(thread)

    # V5.12.8 operator-direct guidance correction:
    #
    # A grounded issue may be answered directly by the operator without first
    # requiring a performative AI conversation. Prior Node Chat turns remain
    # useful provenance when they exist, but explicit operator-written guidance
    # is itself sufficient for controlled writeback.
    session = existing_session or _build_guidance_session(package, thread)

    existing_guidance = [
        guidance
        for guidance in session.approved_guidance
        if guidance.originating_issue_ref == package.selected_review_item_id
    ]

    if existing_guidance:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message=(
                "Approved guidance already exists for this selected issue. "
                "Editing/replacing guidance is reserved for a later slice."
            ),
        )

    if thread.messages:
        provenance_note = (
            "Operator applied guidance from Node Chat thread "
            f"{thread.thread_key} after {len(thread.messages)} visible "
            "conversation message(s)."
        )
    else:
        provenance_note = (
            "Operator applied direct guidance for grounded Node Chat issue "
            f"{thread.thread_key} without requiring an AI discussion turn."
        )

    updated_session = approve_collaboration_guidance(
        session,
        issue_ref=package.selected_review_item_id,
        operator_response=guidance_text,
        approved_guidance_text=guidance_text,
        decision_type=GUIDANCE_DECISION_CREATIVE_DECISION,
        addresses_originating_issue=True,
        target_node_id=package.context_node_id,
        target_node_label=package.context_node_label,
        provenance_note=provenance_note,
        guidance_ref=guidance_ref,
    )

    approved_record: ApprovedCollaborationGuidance = (
        updated_session.approved_guidance[-1]
    )

    if updated_session.issues[0].status != COLLABORATION_ISSUE_STATUS_ADDRESSED:
        return _failed_capture(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            error_message=(
                "Approved guidance was recorded but its backend issue "
                "provenance was not marked addressed."
            ),
        )

    return ConversationGuidanceCaptureResult(
        version=CONVERSATION_GUIDANCE_CAPTURE_VERSION,
        captured=True,
        status=GUIDANCE_CAPTURE_STATUS_APPROVED,
        thread_key=thread.thread_key,
        selected_review_item_id=package.selected_review_item_id,
        source_question_or_prompt=package.selected_question_or_prompt,
        context_node_id=package.context_node_id,
        context_node_label=package.context_node_label,
        owning_parent_node_id=package.owning_parent_node_id,
        owning_parent_label=package.owning_parent_label,
        source_artifact_id=package.source_artifact_id,
        approved_guidance_text=guidance_text,
        conversation_message_count=len(thread.messages),
        operator_message_count=operator_count,
        assistant_message_count=assistant_count,
        maintenance_session=updated_session,
        approved_guidance_ref=approved_record.guidance_ref,
        message=(
            "Approved guidance captured for future Production / Cycle Mode "
            "consumption."
        ),
        error_message="",
    )


def format_conversation_guidance_capture_result(
    result: Optional[ConversationGuidanceCaptureResult],
) -> str:
    lines = [
        "APPROVED GUIDANCE",
        "-----------------",
    ]

    if result is None:
        lines.extend(
            [
                "No approved guidance has been captured for this issue.",
                "",
                "After discussing the issue, enter a concise decision below",
                "and explicitly approve it for later production use.",
            ]
        )
        return "\n".join(lines)

    if not result.captured:
        lines.extend(
            [
                "No approved guidance has been captured for this issue.",
                "",
                result.error_message or "Guidance capture did not succeed.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Status: {result.status}",
            f"Node: {result.context_node_label}",
            f"Workstream: {result.owning_parent_label}",
            f"Conversation Messages Reviewed: {result.conversation_message_count}",
            f"Guidance Ref: {result.approved_guidance_ref}",
            "",
            "Approved Decision:",
            result.approved_guidance_text,
            "",
            "Provenance:",
            "Stored from the selected Node Chat issue and conversation thread.",
            "",
            "Addressed issue status:",
            "Approved guidance marks the originating collaboration issue addressed.",
            "V5.12.8 removes that addressed issue from active map/question counts.",
            "",
            "Boundary:",
            "No regeneration, parent rebuild, or cycle resume has run.",
        ]
    )

    return "\n".join(lines)