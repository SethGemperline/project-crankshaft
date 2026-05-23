from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from collaboration_ai import GroundedNodeAICollaborationTurnResult
from collaboration_context import SelectedNodeCollaborationContextPackage


# ============================================================
# PROJECT CRANKSHAFT V5.12.6
# NODE COLLABORATION CONVERSATION SURFACE CONTRACT
# ============================================================
#
# Purpose:
# - Preserve a readable, multi-turn operator/AI conversation for one selected
#   review issue grounded to one ObjectiveTree collaboration context package.
# - Keep chat history keyed by owning workstream + selected review issue so
#   switching nodes/issues does not erase prior discussion.
# - Supply compact prior-conversation history back to the grounded AI provider.
#
# Boundary:
# - In-memory conversation state only.
# - No approved guidance writeback.
# - No review item status change.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No regeneration.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No autonomous cycle resume.


NODE_COLLABORATION_CONVERSATION_VERSION = (
    "v5_12_6_node_collaboration_conversation_surface"
)

MESSAGE_ROLE_OPERATOR = "operator"
MESSAGE_ROLE_ASSISTANT = "assistant"
MESSAGE_ROLE_SYSTEM = "system"

_ALLOWED_MESSAGE_ROLES = {
    MESSAGE_ROLE_OPERATOR,
    MESSAGE_ROLE_ASSISTANT,
    MESSAGE_ROLE_SYSTEM,
}


@dataclass(frozen=True)
class NodeCollaborationMessage:
    message_ref: str
    role: str
    text: str
    turn_number: int

    grounding_used: list[str] = field(default_factory=list)
    questions_for_operator: list[str] = field(default_factory=list)
    suggested_direction: str = ""
    confidence_note: str = ""
    provider_source: str = ""
    succeeded: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class NodeCollaborationThread:
    version: str
    thread_key: str

    selected_review_item_id: str
    selected_question_or_prompt: str

    context_node_id: str
    context_node_label: str
    owning_parent_node_id: str
    owning_parent_label: str

    lineage_labels: list[str]
    accepted_child_output_available: bool
    source_artifact_available: bool

    messages: list[NodeCollaborationMessage] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return str(value or "").strip()


def build_node_collaboration_thread_key(
    package: SelectedNodeCollaborationContextPackage,
) -> str:
    """
    Conversation is issue-scoped, not globally node-scoped.

    Multiple active questions under one node may eventually require different
    discussions and different approved guidance provenance.
    """

    return "::".join(
        [
            _text(package.owning_parent_node_id),
            _text(package.context_node_id),
            _text(package.selected_review_item_id),
        ]
    )


def build_node_collaboration_thread(
    package: SelectedNodeCollaborationContextPackage,
) -> NodeCollaborationThread:
    if not package.built:
        raise ValueError(
            "Cannot build node collaboration thread without a built context package."
        )

    return NodeCollaborationThread(
        version=NODE_COLLABORATION_CONVERSATION_VERSION,
        thread_key=build_node_collaboration_thread_key(package),
        selected_review_item_id=package.selected_review_item_id,
        selected_question_or_prompt=package.selected_question_or_prompt,
        context_node_id=package.context_node_id,
        context_node_label=package.context_node_label,
        owning_parent_node_id=package.owning_parent_node_id,
        owning_parent_label=package.owning_parent_label,
        lineage_labels=list(package.lineage_labels),
        accepted_child_output_available=package.accepted_child_output_available,
        source_artifact_available=bool(package.source_artifact_id),
        messages=[],
    )


def append_operator_message_to_thread(
    thread: NodeCollaborationThread,
    operator_text: str,
) -> NodeCollaborationThread:
    text = _text(operator_text)

    if not text:
        raise ValueError("Cannot append an empty operator collaboration message.")

    turn_number = len(thread.messages) + 1
    message = NodeCollaborationMessage(
        message_ref=f"{thread.thread_key}::operator::{turn_number}",
        role=MESSAGE_ROLE_OPERATOR,
        text=text,
        turn_number=turn_number,
    )

    return replace(thread, messages=[*thread.messages, message])


def append_ai_result_to_thread(
    thread: NodeCollaborationThread,
    result: GroundedNodeAICollaborationTurnResult,
) -> NodeCollaborationThread:
    turn_number = len(thread.messages) + 1

    if result.succeeded:
        message = NodeCollaborationMessage(
            message_ref=f"{thread.thread_key}::assistant::{turn_number}",
            role=MESSAGE_ROLE_ASSISTANT,
            text=_text(result.response_text),
            turn_number=turn_number,
            grounding_used=list(result.grounding_used),
            questions_for_operator=list(result.questions_for_operator),
            suggested_direction=_text(result.suggested_direction),
            confidence_note=_text(result.confidence_note),
            provider_source=_text(result.provider_source),
            succeeded=True,
        )
    else:
        message = NodeCollaborationMessage(
            message_ref=f"{thread.thread_key}::system::{turn_number}",
            role=MESSAGE_ROLE_SYSTEM,
            text=_text(result.error_message) or "Node AI response unavailable.",
            turn_number=turn_number,
            provider_source=_text(result.provider_source),
            succeeded=False,
        )

    return replace(thread, messages=[*thread.messages, message])


def provider_history_from_thread(
    thread: Optional[NodeCollaborationThread],
) -> list[dict[str, str]]:
    """
    Feed only prior operator/assistant conversational text back into the AI.
    System/provider failures remain visible to the operator but are not treated
    as story/project discussion context.
    """

    if thread is None:
        return []

    history: list[dict[str, str]] = []

    for message in thread.messages:
        if message.role == MESSAGE_ROLE_OPERATOR:
            history.append({"role": "operator", "text": message.text})
        elif message.role == MESSAGE_ROLE_ASSISTANT:
            history.append({"role": "assistant", "text": message.text})

    return history


def format_node_collaboration_compact_header(
    package: SelectedNodeCollaborationContextPackage,
) -> str:
    lineage = (
        " > ".join(package.lineage_labels)
        if package.lineage_labels
        else "(lineage unavailable)"
    )

    grounding_flags = [
        (
            "artifact available"
            if package.source_artifact_id
            else "artifact missing"
        ),
        (
            "accepted child output available"
            if package.accepted_child_output_available
            else "accepted child output missing"
        ),
    ]

    return "\n".join(
        [
            "NODE-GROUNDED COLLABORATION",
            "===========================",
            f"Node: {package.context_node_label}",
            f"Workstream: {package.owning_parent_label}",
            f"Lineage: {lineage}",
            f"Grounding: {'; '.join(grounding_flags)}",
            f"Active Questions At Node: {package.active_question_count_for_context_node}",
            "",
            "ACTIVE ISSUE",
            "------------",
            package.selected_question_or_prompt or "(question unavailable)",
        ]
    )


def format_node_collaboration_thread(
    thread: Optional[NodeCollaborationThread],
) -> str:
    lines = [
        "CONVERSATION",
        "------------",
    ]

    if thread is None or not thread.messages:
        lines.extend(
            [
                "No conversation yet.",
                "",
                "Ask naturally about the selected issue, propose a correction,",
                "or describe the creative decision you want the system to use.",
            ]
        )
        return "\n".join(lines)

    for message in thread.messages:
        if message.role == MESSAGE_ROLE_OPERATOR:
            lines.extend(
                [
                    "",
                    "You",
                    "---",
                    message.text,
                ]
            )
        elif message.role == MESSAGE_ROLE_ASSISTANT:
            lines.extend(
                [
                    "",
                    "Node AI",
                    "-------",
                    message.text,
                ]
            )

            if message.questions_for_operator:
                lines.append("")
                lines.append("Questions still needing your decision:")
                lines.extend(
                    f"- {question}"
                    for question in message.questions_for_operator
                )

            if message.suggested_direction:
                lines.append("")
                lines.append(f"Suggested direction: {message.suggested_direction}")

            if message.confidence_note:
                lines.append(f"Limits: {message.confidence_note}")
        else:
            lines.extend(
                [
                    "",
                    "System",
                    "------",
                    message.text,
                ]
            )

    return "\n".join(lines)