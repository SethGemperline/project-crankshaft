from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent_node_family_resolver import (
    OBJECTIVE_AGENT_NODE_FAMILY_RESOLVER_VERSION,
    ObjectiveAgentNodeFamilyResolution,
    resolve_objective_agent_node_family,
)


# ============================================================
# PROJECT CRANKSHAFT V5.21.1
# DOWNHILL QUESTION CONTRACT
# ============================================================
#
# What this module does:
# - Defines a structured downhill question packet.
# - Validates that a parent/higher node can ask an immediate child/workstream
#   node a question.
# - Builds a question packet for later routing.
#
# What this module does NOT do:
# - It does not route the question into child agent state.
# - It does not answer the question.
# - It does not consume an answer.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION = (
    "v5_21_1_downhill_question_contract"
)

OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED = "downhill_question_drafted"
OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_BLOCKED = "downhill_question_blocked"

OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION = "clarification"
OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_COMPARISON = "comparison"
OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_GAP_CHECK = "gap_check"
OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_REVISION_REQUEST = "revision_request"


@dataclass(frozen=True)
class ObjectiveAgentDownhillQuestionPacket:
    version: str
    question_id: str
    status: str

    tree_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_kind: str
    question_text: str

    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    source_depth: int = 0
    target_depth: int = 0

    source_family_role_labels: list[str] = field(default_factory=list)
    target_is_immediate_child: bool = False

    expected_answer_direction: str = "uphill"
    routing_required: bool = True
    answer_required: bool = True

    created_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentDownhillQuestionBuildResult:
    version: str
    built: bool

    tree_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    question_id: str = ""
    question_kind: str = ""
    question_text: str = ""

    source_family_resolved: bool = False
    source_has_children: bool = False
    target_is_immediate_child: bool = False

    packet: Optional[ObjectiveAgentDownhillQuestionPacket] = None
    source_family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.packet is not None:
            payload["packet"] = self.packet.to_dict()

        if self.source_family_resolution is not None:
            payload["source_family_resolution"] = (
                self.source_family_resolution.to_dict()
            )

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)

    return _clean_text(getattr(node, "label", "")) or node_id


def _child_ids(node: Any) -> list[str]:
    return list(getattr(node, "child_objective_node_ids", []) or [])


def _blocked_result(
    *,
    tree: Any = None,
    source_node_id: str = "",
    source_node_label: str = "",
    target_node_id: str = "",
    target_node_label: str = "",
    question_kind: str = "",
    question_text: str = "",
    source_family_resolution: Optional[ObjectiveAgentNodeFamilyResolution] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentDownhillQuestionBuildResult:
    cleaned_source_id = _clean_text(source_node_id)
    cleaned_target_id = _clean_text(target_node_id)

    return ObjectiveAgentDownhillQuestionBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=(
            _clean_text(source_node_label)
            or _node_label(tree, cleaned_source_id)
        ),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _node_label(tree, cleaned_target_id)
        ),
        question_kind=_clean_text(question_kind),
        question_text=_clean_text(question_text),
        source_family_resolved=(
            bool(source_family_resolution.resolved)
            if source_family_resolution is not None
            else False
        ),
        source_has_children=(
            bool(source_family_resolution.immediate_child_count)
            if source_family_resolution is not None
            else False
        ),
        target_is_immediate_child=False,
        source_family_resolution=source_family_resolution,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_downhill_question_kind(question_kind: str) -> bool:
    return _clean_text(question_kind) in {
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_COMPARISON,
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_GAP_CHECK,
        OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_REVISION_REQUEST,
    }


def build_downhill_question_packet(
    *,
    tree: Any,
    source_node_id: str,
    target_node_id: str,
    question_text: str,
    question_kind: str = OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
    reason: str = "",
    requested_output: str = "",
    context_summary: str = "",
    created_at: Optional[str] = None,
    question_id: Optional[str] = None,
) -> ObjectiveAgentDownhillQuestionBuildResult:
    """
    Build a structured downhill question packet.

    The target must be an immediate child/workstream of the source node.
    """

    cleaned_source_id = _clean_text(source_node_id)
    cleaned_target_id = _clean_text(target_node_id)
    cleaned_question_text = _clean_text(question_text)
    cleaned_question_kind = _clean_text(question_kind)
    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            message="Cannot build downhill question: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_source_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            message="Cannot build downhill question: source node missing.",
            blocking_flags=["source_node_missing"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            message="Cannot build downhill question: target node missing.",
            blocking_flags=["target_node_missing"],
        )

    if not cleaned_question_text:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            message="Cannot build downhill question: question text is missing.",
            blocking_flags=["missing_question_text"],
        )

    if not validate_downhill_question_kind(cleaned_question_kind):
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            message="Cannot build downhill question: question kind is invalid.",
            blocking_flags=["invalid_question_kind"],
        )

    source_resolution = resolve_objective_agent_node_family(
        tree=tree,
        selected_node_id=cleaned_source_id,
    )

    if not source_resolution.resolved:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            source_family_resolution=source_resolution,
            message="Cannot build downhill question: source family did not resolve.",
            warning_flags=list(source_resolution.warning_flags),
            blocking_flags=list(
                source_resolution.blocking_flags
                or ["source_family_not_resolved"]
            ),
        )

    source_node = tree.get_node(cleaned_source_id)
    target_is_immediate_child = cleaned_target_id in _child_ids(source_node)

    if not target_is_immediate_child:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_source_id,
            target_node_id=cleaned_target_id,
            question_kind=cleaned_question_kind,
            question_text=cleaned_question_text,
            source_family_resolution=source_resolution,
            message=(
                "Cannot build downhill question: target node is not an immediate "
                "child/workstream of the source node."
            ),
            warning_flags=list(source_resolution.warning_flags),
            blocking_flags=["target_not_immediate_child"],
        )

    source_role_labels: list[str] = []

    if source_resolution.role_profile is not None:
        source_role_labels = list(source_resolution.role_profile.role_labels)

    actual_question_id = _clean_text(question_id) or (
        f"downhill_question_{cleaned_source_id}_{cleaned_target_id}_{uuid4().hex[:8]}"
    )

    packet = ObjectiveAgentDownhillQuestionPacket(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
        question_id=actual_question_id,
        status=OBJECTIVE_AGENT_DOWNHILL_QUESTION_STATUS_DRAFTED,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=_node_label(tree, cleaned_source_id),
        target_node_id=cleaned_target_id,
        target_node_label=_node_label(tree, cleaned_target_id),
        question_kind=cleaned_question_kind,
        question_text=cleaned_question_text,
        reason=_clean_text(reason),
        requested_output=_clean_text(requested_output),
        context_summary=_clean_text(context_summary),
        source_depth=source_resolution.selected_depth,
        target_depth=source_resolution.selected_depth + 1,
        source_family_role_labels=source_role_labels,
        target_is_immediate_child=True,
        expected_answer_direction="uphill",
        routing_required=True,
        answer_required=True,
        created_at=actual_created_at,
        warning_flags=list(source_resolution.warning_flags),
        blocking_flags=[],
    )

    return ObjectiveAgentDownhillQuestionBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
        built=True,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=packet.source_node_label,
        target_node_id=cleaned_target_id,
        target_node_label=packet.target_node_label,
        question_id=packet.question_id,
        question_kind=packet.question_kind,
        question_text=packet.question_text,
        source_family_resolved=True,
        source_has_children=source_resolution.immediate_child_count > 0,
        target_is_immediate_child=True,
        packet=packet,
        source_family_resolution=source_resolution,
        message=(
            f"Downhill question drafted from {packet.source_node_label} "
            f"to immediate child {packet.target_node_label}."
        ),
        warning_flags=list(packet.warning_flags),
        blocking_flags=[],
    )


def format_downhill_question_packet(
    packet: ObjectiveAgentDownhillQuestionPacket,
) -> str:
    lines = [
        "DOWNHILL QUESTION PACKET",
        "========================",
        f"Version: {packet.version}",
        f"Question id: {packet.question_id}",
        f"Status: {packet.status}",
        f"Source: {packet.source_node_label} [{packet.source_node_id}]",
        f"Target: {packet.target_node_label} [{packet.target_node_id}]",
        f"Question kind: {packet.question_kind}",
        f"Expected answer direction: {packet.expected_answer_direction}",
        f"Routing required: {packet.routing_required}",
        f"Answer required: {packet.answer_required}",
        f"Created at: {packet.created_at}",
        "",
        "Question:",
        packet.question_text,
    ]

    if packet.reason:
        lines.extend(["", "Reason:", packet.reason])

    if packet.requested_output:
        lines.extend(["", "Requested output:", packet.requested_output])

    if packet.context_summary:
        lines.extend(["", "Context summary:", packet.context_summary])

    if packet.source_family_role_labels:
        lines.extend(["", "Source role labels:"])
        lines.extend(f"- {label}" for label in packet.source_family_role_labels)

    if packet.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in packet.warning_flags)

    if packet.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in packet.blocking_flags)

    return "\n".join(lines).strip()


def format_downhill_question_build_result(
    result: ObjectiveAgentDownhillQuestionBuildResult,
) -> str:
    lines = [
        "DOWNHILL QUESTION BUILD RESULT",
        "==============================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Target: {result.target_node_label} [{result.target_node_id}]",
        f"Question id: {result.question_id}",
        f"Question kind: {result.question_kind}",
        f"Source family resolved: {result.source_family_resolved}",
        f"Source has children: {result.source_has_children}",
        f"Target is immediate child: {result.target_is_immediate_child}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.question_text:
        lines.extend(["", "Question:", result.question_text])

    if result.packet is not None:
        lines.extend(["", "Packet:", format_downhill_question_packet(result.packet)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()