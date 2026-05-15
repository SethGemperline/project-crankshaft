from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


# ============================================================
# PROJECT CRANKSHAFT V5.7.1
# UPWARD OUTPUT PACKET CONTRACT
# ============================================================
#
# Purpose:
# - Begin the upward half of Project Crankshaft.
# - Turn child/leaf/workstream output material into parent-readable packets.
# - Provide the first clean foundation for later selected-parent synthesis.
#
# Boundary:
# - No UI.
# - No AI call.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No ObjectiveTree mutation.
# - No artifact attachment.
# - No autonomous approval.
# - No synthesis execution.
# - No Judgment routing.
# - No global memory flooding.


UPWARD_SYNTHESIS_VERSION = "v5_7_1_upward_output_packet_contract"

UPWARD_COMPLETENESS_PARENT_READY = "parent_ready"
UPWARD_COMPLETENESS_PARTIAL = "partial"
UPWARD_COMPLETENESS_BLOCKED = "blocked"
UPWARD_COMPLETENESS_UNKNOWN = "unknown"

VALID_UPWARD_COMPLETENESS_STATUSES = {
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_COMPLETENESS_PARTIAL,
    UPWARD_COMPLETENESS_BLOCKED,
    UPWARD_COMPLETENESS_UNKNOWN,
}


@dataclass(frozen=True)
class UpwardOutputPacket:
    packet_id: str
    source_objective_node_id: str
    parent_objective_node_id: str
    source_label: str
    source_structural_role: str
    objective_answered: str
    parent_ready_summary: str

    artifact_ref: Optional[str] = None
    artifact_text: str = ""
    key_decisions: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    conflicts_or_risks: list[str] = field(default_factory=list)
    reusable_context: list[str] = field(default_factory=list)
    completeness_status: str = UPWARD_COMPLETENESS_UNKNOWN
    suggested_parent_use: str = ""
    created_at: str = ""
    source_run_ref: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class UpwardOutputPacketValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _clean_string_list(values: Optional[list[Any]]) -> list[str]:
    if not values:
        return []

    cleaned: list[str] = []

    for value in values:
        text = _clean_text(value)

        if text:
            cleaned.append(text)

    return cleaned


def _make_upward_packet_id(source_objective_node_id: str) -> str:
    safe_source = _clean_text(source_objective_node_id) or "unknown_source"
    return f"upward_packet_{safe_source}_{uuid4().hex[:12]}"


def build_upward_output_packet_from_child_summary(
    *,
    source_objective_node_id: str,
    parent_objective_node_id: str,
    source_label: str,
    source_structural_role: str,
    objective_answered: str,
    parent_ready_summary: str,
    artifact_text: str = "",
    artifact_ref: Optional[str] = None,
    key_decisions: Optional[list[Any]] = None,
    assumptions: Optional[list[Any]] = None,
    open_questions: Optional[list[Any]] = None,
    conflicts_or_risks: Optional[list[Any]] = None,
    reusable_context: Optional[list[Any]] = None,
    completeness_status: str = UPWARD_COMPLETENESS_UNKNOWN,
    suggested_parent_use: str = "",
    source_run_ref: Optional[str] = None,
    packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> UpwardOutputPacket:
    """
    Build a parent-readable upward output packet from child-level output text.

    This helper is intentionally generic. It can wrap accepted child artifacts,
    runtime summaries, or operator-provided meaningful child summaries.

    It does not execute synthesis and does not mutate ObjectiveTree.
    """

    cleaned_source_id = _clean_text(source_objective_node_id)
    cleaned_parent_id = _clean_text(parent_objective_node_id)
    cleaned_status = _clean_text(completeness_status) or UPWARD_COMPLETENESS_UNKNOWN

    if cleaned_status not in VALID_UPWARD_COMPLETENESS_STATUSES:
        cleaned_status = UPWARD_COMPLETENESS_UNKNOWN

    return UpwardOutputPacket(
        packet_id=_clean_text(packet_id) or _make_upward_packet_id(cleaned_source_id),
        source_objective_node_id=cleaned_source_id,
        parent_objective_node_id=cleaned_parent_id,
        source_label=_clean_text(source_label),
        source_structural_role=_clean_text(source_structural_role),
        objective_answered=_clean_text(objective_answered),
        artifact_ref=_clean_text(artifact_ref) or None,
        artifact_text=_clean_text(artifact_text),
        parent_ready_summary=_clean_text(parent_ready_summary),
        key_decisions=_clean_string_list(key_decisions),
        assumptions=_clean_string_list(assumptions),
        open_questions=_clean_string_list(open_questions),
        conflicts_or_risks=_clean_string_list(conflicts_or_risks),
        reusable_context=_clean_string_list(reusable_context),
        completeness_status=cleaned_status,
        suggested_parent_use=_clean_text(suggested_parent_use),
        created_at=_clean_text(created_at) or _utc_now_iso(),
        source_run_ref=_clean_text(source_run_ref) or None,
        metadata=dict(metadata or {}),
    )


def validate_upward_output_packet(
    packet: UpwardOutputPacket,
) -> UpwardOutputPacketValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(packet.packet_id):
        blocking_flags.append("missing_packet_id")

    if not _clean_text(packet.source_objective_node_id):
        blocking_flags.append("missing_source_objective_node_id")

    if not _clean_text(packet.parent_objective_node_id):
        blocking_flags.append("missing_parent_objective_node_id")

    if not _clean_text(packet.source_label):
        warning_flags.append("missing_source_label")

    if not _clean_text(packet.source_structural_role):
        warning_flags.append("missing_source_structural_role")

    if not _clean_text(packet.objective_answered):
        warning_flags.append("missing_objective_answered")

    if not _clean_text(packet.parent_ready_summary):
        blocking_flags.append("missing_parent_ready_summary")

    if not _clean_text(packet.artifact_text) and not _clean_text(packet.artifact_ref):
        warning_flags.append("missing_artifact_text_or_ref")

    if packet.completeness_status not in VALID_UPWARD_COMPLETENESS_STATUSES:
        blocking_flags.append("invalid_completeness_status")

    if packet.completeness_status == UPWARD_COMPLETENESS_BLOCKED:
        warning_flags.append("packet_marked_blocked")

    if packet.open_questions and packet.completeness_status == UPWARD_COMPLETENESS_PARENT_READY:
        warning_flags.append("parent_ready_packet_has_open_questions")

    return UpwardOutputPacketValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_upward_output_packet_summary(packet: UpwardOutputPacket) -> str:
    """
    Human-readable packet summary for tests, preview surfaces, and later UI.

    This is not a synthesis artifact. It is a compact inspection format for one
    child output packet.
    """

    lines = [
        "UPWARD OUTPUT PACKET",
        "====================",
        f"Version: {UPWARD_SYNTHESIS_VERSION}",
        f"Packet ID: {packet.packet_id}",
        f"Source: {packet.source_label}",
        f"Source Node ID: {packet.source_objective_node_id}",
        f"Parent Node ID: {packet.parent_objective_node_id}",
        f"Role: {packet.source_structural_role}",
        f"Completeness: {packet.completeness_status}",
        "",
        "Objective Answered:",
        packet.objective_answered or "(none)",
        "",
        "Parent-Ready Summary:",
        packet.parent_ready_summary or "(none)",
        "",
        "Suggested Parent Use:",
        packet.suggested_parent_use or "(none)",
        "",
    ]

    if packet.key_decisions:
        lines.append("Key Decisions:")
        for decision in packet.key_decisions:
            lines.append(f"- {decision}")
        lines.append("")

    if packet.assumptions:
        lines.append("Assumptions:")
        for assumption in packet.assumptions:
            lines.append(f"- {assumption}")
        lines.append("")

    if packet.open_questions:
        lines.append("Open Questions:")
        for question in packet.open_questions:
            lines.append(f"- {question}")
        lines.append("")

    if packet.conflicts_or_risks:
        lines.append("Conflicts / Risks:")
        for risk in packet.conflicts_or_risks:
            lines.append(f"- {risk}")
        lines.append("")

    if packet.reusable_context:
        lines.append("Reusable Context:")
        for context in packet.reusable_context:
            lines.append(f"- {context}")
        lines.append("")

    return "\n".join(lines).rstrip()


def packet_is_parent_ready(packet: UpwardOutputPacket) -> bool:
    validation = validate_upward_output_packet(packet)

    return (
        validation.is_valid
        and packet.completeness_status == UPWARD_COMPLETENESS_PARENT_READY
        and not validation.blocking_flags
    )