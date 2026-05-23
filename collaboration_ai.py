from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from collaboration_context import (
    SelectedNodeCollaborationContextPackage,
    format_selected_node_collaboration_context_package,
)


# ============================================================
# PROJECT CRANKSHAFT V5.12.5
# FIRST GROUNDED LIVE AI COLLABORATION TURN
# ============================================================
#
# Purpose:
# - Let the operator ask a freeform question about one selected review item.
# - Ground the live AI response in the V5.12.4 selected-node collaboration
#   context package.
# - Preserve the distinction between conversational assistance and durable
#   approved guidance writeback.
#
# Boundary:
# - Response-only live AI turn.
# - No approved guidance writeback.
# - No review item status change.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No regeneration.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No autonomous cycle resume.


GROUNDED_NODE_AI_COLLABORATION_VERSION = (
    "v5_12_5_first_grounded_live_ai_collaboration_turn"
)


@dataclass(frozen=True)
class GroundedNodeAICollaborationTurnResult:
    version: str
    succeeded: bool
    provider_source: str

    selected_review_item_id: str
    context_node_label: str
    owning_parent_label: str

    operator_query: str
    response_text: str

    grounding_used: list[str] = field(default_factory=list)
    questions_for_operator: list[str] = field(default_factory=list)
    suggested_direction: str = ""
    confidence_note: str = ""

    raw_provider_text: str = ""
    error_message: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def grounded_node_ai_collaboration_response_schema() -> dict[str, Any]:
    """
    Expected response-only provider shape.

    The provider may explain, clarify, or suggest a direction. It may not
    silently convert its response into approved project guidance.
    """

    return {
        "type": "object",
        "properties": {
            "response_text": {"type": "string"},
            "grounding_used": {
                "type": "array",
                "items": {"type": "string"},
            },
            "questions_for_operator": {
                "type": "array",
                "items": {"type": "string"},
            },
            "suggested_direction": {"type": "string"},
            "confidence_note": {"type": "string"},
        },
        "required": [
            "response_text",
            "grounding_used",
            "questions_for_operator",
            "suggested_direction",
            "confidence_note",
        ],
    }


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []

    return [
        _clean_text(item)
        for item in value
        if _clean_text(item)
    ]


def _extract_json_payload(raw_text: str) -> dict[str, Any]:
    text = _clean_text(raw_text)

    if not text:
        raise ValueError("Provider returned an empty collaboration response.")

    if text.startswith("```"):
        lines = text.splitlines()

        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    try:
        parsed = json.loads(text)

        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    start = text.find("{")
    end = text.rfind("}")

    if start >= 0 and end > start:
        parsed = json.loads(text[start : end + 1])

        if isinstance(parsed, dict):
            return parsed

    raise ValueError("Provider response did not contain a valid JSON object.")


def build_grounded_node_ai_collaboration_prompt(
    *,
    context_package: SelectedNodeCollaborationContextPackage,
    operator_query: str,
    conversation_history: Optional[list[dict[str, str]]] = None,
) -> str:
    """
    Build the prompt for one response-only grounded collaboration turn.

    V5.12.6 adds compact prior conversation turns so live collaboration can
    continue naturally instead of behaving like isolated one-shot requests.
    """

    query = _clean_text(operator_query)

    if not context_package.built:
        raise ValueError(
            "Cannot build grounded collaboration prompt without a built "
            "selected-node context package."
        )

    if not query:
        raise ValueError("Operator query is required for grounded collaboration.")

    formatted_context = format_selected_node_collaboration_context_package(
        context_package
    )

    history_lines: list[str] = []
    history = list(conversation_history or [])

    for turn in history:
        if not isinstance(turn, dict):
            continue

        role = _clean_text(turn.get("role", "")).lower()
        text = _clean_text(turn.get("text", ""))

        if not text or role not in {"operator", "assistant"}:
            continue

        label = "Operator" if role == "operator" else "Node AI"
        history_lines.extend([f"{label}: {text}", ""])

    if not history_lines:
        history_lines = ["No prior conversation turns for this issue.", ""]

    return "\n".join(
        [
            "PROJECT CRANKSHAFT V5.12.6 — NODE COLLABORATION CONVERSATION",
            "=============================================================",
            "",
            "ROLE",
            "----",
            "You are the collaboration assistant for the currently selected",
            "ObjectiveTree node and its selected review question.",
            "",
            "OPERATING RULES",
            "---------------",
            "- Answer the operator conversationally and clearly.",
            "- Ground your answer only in the context package and prior conversation below.",
            "- If the package does not establish a fact, identify it as unknown.",
            "- The operator may answer, correct, reject, or redirect the issue naturally.",
            "- You may suggest a creative direction, correction, or clarification.",
            "- Do not claim a suggestion has been approved or saved.",
            "- Do not claim review items were resolved, regenerated, or rebuilt.",
            "- Do not invent unseen project history or character canon.",
            "",
            "PRIOR CONVERSATION FOR THIS ISSUE",
            "---------------------------------",
            *history_lines,
            "CURRENT OPERATOR MESSAGE",
            "------------------------",
            query,
            "",
            "SELECTED-NODE COLLABORATION CONTEXT PACKAGE",
            "-------------------------------------------",
            formatted_context,
            "",
            "RESPONSE INSTRUCTION",
            "--------------------",
            "Return JSON matching the supplied schema. response_text should read",
            "like the next useful conversational reply to the operator. Treat",
            "previous operator statements as discussion unless and until later",
            "UI explicitly applies approved guidance.",
        ]
    )


def _failed_turn(
    *,
    provider_source: str,
    context_package: Optional[SelectedNodeCollaborationContextPackage],
    operator_query: str,
    error_message: str,
) -> GroundedNodeAICollaborationTurnResult:
    return GroundedNodeAICollaborationTurnResult(
        version=GROUNDED_NODE_AI_COLLABORATION_VERSION,
        succeeded=False,
        provider_source=provider_source,
        selected_review_item_id=(
            context_package.selected_review_item_id
            if context_package is not None
            else ""
        ),
        context_node_label=(
            context_package.context_node_label
            if context_package is not None
            else ""
        ),
        owning_parent_label=(
            context_package.owning_parent_label
            if context_package is not None
            else ""
        ),
        operator_query=_clean_text(operator_query),
        response_text="",
        raw_provider_text="",
        error_message=error_message,
    )


def request_grounded_node_ai_collaboration_turn(
    *,
    context_package: Optional[SelectedNodeCollaborationContextPackage],
    operator_query: str,
    response_provider: Optional[Callable[[str, dict], str]],
    provider_source: str,
    conversation_history: Optional[list[dict[str, str]]] = None,
) -> GroundedNodeAICollaborationTurnResult:
    """
    Request one grounded, response-only live collaboration turn.

    This returns conversation content only. It does not perform approved
    guidance writeback or mutate any Project Crankshaft runtime/tree state.
    """

    if context_package is None or not context_package.built:
        return _failed_turn(
            provider_source=provider_source,
            context_package=context_package,
            operator_query=operator_query,
            error_message=(
                "Cannot ask node AI: selected-node collaboration context "
                "package is unavailable."
            ),
        )

    if not _clean_text(operator_query):
        return _failed_turn(
            provider_source=provider_source,
            context_package=context_package,
            operator_query=operator_query,
            error_message="Cannot ask node AI: operator query is empty.",
        )

    if not callable(response_provider):
        return _failed_turn(
            provider_source=provider_source,
            context_package=context_package,
            operator_query=operator_query,
            error_message=(
                "Cannot ask node AI: no collaboration-capable provider is configured."
            ),
        )

    try:
        prompt = build_grounded_node_ai_collaboration_prompt(
            context_package=context_package,
            operator_query=operator_query,
            conversation_history=conversation_history,
        )
        schema = grounded_node_ai_collaboration_response_schema()
        raw_text = str(response_provider(prompt, schema) or "")
        payload = _extract_json_payload(raw_text)

        response_text = _clean_text(payload.get("response_text", ""))

        if not response_text:
            raise ValueError("Provider returned no response_text content.")

        return GroundedNodeAICollaborationTurnResult(
            version=GROUNDED_NODE_AI_COLLABORATION_VERSION,
            succeeded=True,
            provider_source=provider_source,
            selected_review_item_id=context_package.selected_review_item_id,
            context_node_label=context_package.context_node_label,
            owning_parent_label=context_package.owning_parent_label,
            operator_query=_clean_text(operator_query),
            response_text=response_text,
            grounding_used=_string_list(payload.get("grounding_used", [])),
            questions_for_operator=_string_list(
                payload.get("questions_for_operator", [])
            ),
            suggested_direction=_clean_text(
                payload.get("suggested_direction", "")
            ),
            confidence_note=_clean_text(payload.get("confidence_note", "")),
            raw_provider_text=raw_text,
            error_message="",
        )
    except Exception as exc:
        return _failed_turn(
            provider_source=provider_source,
            context_package=context_package,
            operator_query=operator_query,
            error_message=f"Grounded node AI collaboration request failed: {exc}",
        )


def format_grounded_node_ai_collaboration_turn(
    result: Optional[GroundedNodeAICollaborationTurnResult],
) -> str:
    lines = [
        "V5.12.5 GROUNDED NODE AI COLLABORATION",
        "======================================",
        "",
        "Response-only collaboration preview.",
        "No guidance has been approved or written back to the project.",
        "",
    ]

    if result is None:
        lines.extend(
            [
                "No live AI response has been requested for this selected item yet.",
                "",
                "Type a question below and choose Ask Node AI.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Provider Source: {result.provider_source}",
            f"Context Node: {result.context_node_label or '(unavailable)'}",
            f"Owning Workstream: {result.owning_parent_label or '(unavailable)'}",
            "",
            "OPERATOR QUERY",
            "--------------",
            result.operator_query or "(no query)",
            "",
        ]
    )

    if not result.succeeded:
        lines.extend(
            [
                "NODE AI RESPONSE UNAVAILABLE",
                "----------------------------",
                result.error_message or "Unknown provider failure.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "NODE AI RESPONSE",
            "----------------",
            result.response_text,
            "",
            "GROUNDING USED",
            "--------------",
        ]
    )

    if result.grounding_used:
        lines.extend(f"- {item}" for item in result.grounding_used)
    else:
        lines.append("- none reported")

    lines.extend(
        [
            "",
            "QUESTIONS FOR OPERATOR",
            "----------------------",
        ]
    )

    if result.questions_for_operator:
        lines.extend(f"- {item}" for item in result.questions_for_operator)
    else:
        lines.append("- none reported")

    lines.extend(
        [
            "",
            "SUGGESTED DIRECTION",
            "-------------------",
            result.suggested_direction or "(none reported)",
            "",
            "CONFIDENCE / LIMITS",
            "-------------------",
            result.confidence_note or "(none reported)",
        ]
    )

    return "\n".join(lines)