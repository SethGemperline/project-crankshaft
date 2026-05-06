from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    get_latest_child_result_summary_for_assignment,
    require_child_assignment,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.5
# FAMILY-SCOPED CHILD CONTEXT CARRYFORWARD
# ============================================================
#
# Purpose:
# - Carry accepted child output summaries forward to later sibling child work.
# - Restrict carryforward to family scope: same parent unit only.
# - Avoid global context flooding.
# - Avoid raw artifact body loading.
#
# Boundary:
# - This does NOT read full artifact files.
# - This does NOT share context across unrelated parent branches.
# - This does NOT mutate ObjectiveTree.
# - This does NOT mutate RuntimeTopology.
# - This does NOT run Microcycle.
# - This does NOT redraw the center map.
#
# Design principle:
# Context movement through the objective tree is the core of the system.
# Carryforward should behave like chain mail linkage: strong, selective,
# and lightweight, not global memory flooding.


FAMILY_SCOPED_CONTEXT_VERSION = "v4_10_5_family_scoped_child_context_carryforward"


@dataclass
class FamilyScopedContextItem:
    """
    One compact accepted-output summary from a completed sibling child assignment.

    This is deliberately not the raw artifact body.
    """

    context_item_id: str
    parent_unit_ref: str
    source_assignment_ref: str
    source_assignment_label: str
    source_objective_ref: str
    source_runtime_target_ref: str

    result_summary_ref: Optional[str] = None
    runtime_task_ref: Optional[str] = None
    artifact_path: str = ""

    relation_to_target: str = "completed_sibling_same_parent"

    summary_text: str = ""

    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class FamilyScopedContextPacket:
    """
    The bounded context packet passed to a target child assignment.

    This packet should only contain same-parent accepted child summaries.
    """

    packet_id: str
    parent_unit_ref: str
    parent_label: str
    target_assignment_ref: str
    target_assignment_label: str
    target_objective_ref: str

    context_items: List[FamilyScopedContextItem] = field(default_factory=list)

    parent_notes: str = ""
    context_version: str = FAMILY_SCOPED_CONTEXT_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def make_family_scoped_context_item_id() -> str:
    return f"family_context_item_{uuid.uuid4().hex[:8]}"


def make_family_scoped_context_packet_id() -> str:
    return f"family_context_packet_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 900) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


def _build_context_item_from_completed_assignment(
    *,
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
    max_summary_chars: int,
) -> Optional[FamilyScopedContextItem]:
    summary = get_latest_child_result_summary_for_assignment(
        parent_unit,
        assignment.assignment_id,
    )

    if summary is None:
        return None

    return FamilyScopedContextItem(
        context_item_id=make_family_scoped_context_item_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        source_assignment_ref=assignment.assignment_id,
        source_assignment_label=assignment.label,
        source_objective_ref=assignment.objective_ref,
        source_runtime_target_ref=assignment.runtime_target_ref,
        result_summary_ref=summary.result_summary_id,
        runtime_task_ref=summary.runtime_task_ref or assignment.runtime_task_ref,
        artifact_path=summary.artifact_path or assignment.accepted_output_artifact_path,
        summary_text=_preview(summary.summary_text, limit=max_summary_chars),
        metadata={
            "source": FAMILY_SCOPED_CONTEXT_VERSION,
            "raw_artifact_body_loaded": False,
        },
    )


def build_family_scoped_child_context_packet(
    *,
    parent_unit: ParentOrchestrationUnit,
    target_assignment_id: str,
    max_items: int = 8,
    max_summary_chars: int = 900,
    include_parent_notes: bool = True,
) -> FamilyScopedContextPacket:
    """
    Build a bounded carryforward context packet for one child assignment.

    V4.10.5 scope rule:
    - only completed siblings under the same parent unit are eligible
    - target child is excluded
    - raw artifact files are not read
    - unrelated parent branches are not consulted
    """

    target = require_child_assignment(parent_unit, target_assignment_id)

    context_items: List[FamilyScopedContextItem] = []

    for assignment in parent_unit.child_assignments:
        if assignment.assignment_id == target.assignment_id:
            continue

        if assignment.parent_unit_ref != parent_unit.parent_unit_id:
            continue

        if assignment.status != CHILD_ASSIGNMENT_STATUS_COMPLETE:
            continue

        item = _build_context_item_from_completed_assignment(
            parent_unit=parent_unit,
            assignment=assignment,
            max_summary_chars=max_summary_chars,
        )

        if item is not None:
            context_items.append(item)

    if max_items > 0:
        context_items = context_items[:max_items]

    return FamilyScopedContextPacket(
        packet_id=make_family_scoped_context_packet_id(),
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_label=parent_unit.label,
        target_assignment_ref=target.assignment_id,
        target_assignment_label=target.label,
        target_objective_ref=target.objective_ref,
        context_items=context_items,
        parent_notes=_preview(parent_unit.notes, limit=max_summary_chars)
        if include_parent_notes
        else "",
        metadata={
            "source": FAMILY_SCOPED_CONTEXT_VERSION,
            "scope_rule": "same_parent_completed_siblings_only",
            "raw_artifact_body_loaded": False,
            "context_item_count": len(context_items),
        },
    )


def get_family_scoped_context_summary_refs(
    packet: FamilyScopedContextPacket,
) -> List[str]:
    refs: List[str] = []

    for item in packet.context_items:
        if item.result_summary_ref:
            refs.append(item.result_summary_ref)

    return refs


def format_family_scoped_child_context_packet(
    packet: FamilyScopedContextPacket,
) -> str:
    lines = [
        "FAMILY-SCOPED ACCEPTED CHILD CONTEXT CARRYFORWARD",
        "=================================================",
        f"Context Packet ID: {packet.packet_id}",
        f"Parent Unit Ref: {packet.parent_unit_ref}",
        f"Parent Label: {packet.parent_label}",
        f"Target Child Assignment Ref: {packet.target_assignment_ref}",
        f"Target Child Assignment Label: {packet.target_assignment_label}",
        f"Target Objective Ref: {packet.target_objective_ref}",
        f"Context Version: {packet.context_version}",
        "",
        "BOUNDARY RULES",
        "--------------",
        "- This packet is limited to accepted child summaries under the same parent unit.",
        "- This packet does not include unrelated parent branches.",
        "- This packet does not include raw artifact bodies.",
        "- This packet should guide the target child without overwhelming it.",
        "",
        "PARENT NOTES",
        "------------",
        packet.parent_notes or "none",
        "",
        "ACCEPTED SIBLING CHILD SUMMARIES",
        "--------------------------------",
    ]

    if not packet.context_items:
        lines.append("No accepted sibling context is available yet.")
    else:
        for item in packet.context_items:
            lines.extend(
                [
                    f"- Source Child: {item.source_assignment_label}",
                    f"  Source Assignment Ref: {item.source_assignment_ref}",
                    f"  Source Objective Ref: {item.source_objective_ref}",
                    f"  Result Summary Ref: {item.result_summary_ref or 'none'}",
                    f"  Runtime Task Ref: {item.runtime_task_ref or 'none'}",
                    f"  Artifact Path: {item.artifact_path or 'none'}",
                    f"  Summary: {item.summary_text or 'none'}",
                ]
            )

    return "\n".join(lines)


def validate_family_scoped_context_packet(
    *,
    packet: FamilyScopedContextPacket,
    parent_unit: ParentOrchestrationUnit,
) -> list[str]:
    """
    Return warning flags for obvious family-scope violations.

    This is intentionally lightweight for V4.10.5.
    """

    warnings: list[str] = []

    if packet.parent_unit_ref != parent_unit.parent_unit_id:
        warnings.append("packet_parent_ref_mismatch")

    target = require_child_assignment(parent_unit, packet.target_assignment_ref)

    if target.parent_unit_ref != parent_unit.parent_unit_id:
        warnings.append("target_parent_ref_mismatch")

    allowed_assignment_refs = {
        assignment.assignment_id
        for assignment in parent_unit.child_assignments
    }

    for item in packet.context_items:
        if item.parent_unit_ref != parent_unit.parent_unit_id:
            warnings.append("context_item_parent_ref_mismatch")

        if item.source_assignment_ref not in allowed_assignment_refs:
            warnings.append("context_item_source_assignment_not_in_parent")

        if item.source_assignment_ref == packet.target_assignment_ref:
            warnings.append("context_item_includes_target_assignment")

        if item.metadata.get("raw_artifact_body_loaded"):
            warnings.append("context_item_loaded_raw_artifact_body")

    return sorted(set(warnings))