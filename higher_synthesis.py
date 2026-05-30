from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from higher_synthesis_readiness import (
    HigherSynthesisReadinessReport,
    HigherSynthesisWorkstreamInput,
    WORKSTREAM_INPUT_STATUS_AVAILABLE,
    build_higher_synthesis_readiness_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.4
# HIGHER-LEVEL SYNTHESIS PACKET CONTRACT
# ============================================================
#
# Purpose:
# - Gather multiple preserved workstream parent artifacts into one
#   higher-level synthesis packet.
# - Preserve each workstream artifact's identity, role, summary, accepted
#   facts, and source refs.
# - Prepare the next slice to generate an operator-controlled root/higher
#   draft preview from real workstream material.
#
# Boundary:
# - No AI call.
# - No root draft generation.
# - No parent artifact generation.
# - No artifact attachment.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.


HIGHER_SYNTHESIS_PACKET_VERSION = (
    "v5_13_4_higher_level_synthesis_packet_contract"
)

HIGHER_SYNTHESIS_PACKET_STATUS_READY = (
    "ready_for_higher_level_draft_preview"
)
HIGHER_SYNTHESIS_PACKET_STATUS_INSUFFICIENT_INPUTS = (
    "insufficient_workstream_inputs"
)
HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED = "blocked"

HIGHER_SYNTHESIS_PACKET_MINIMUM_INPUT_COUNT = 3


@dataclass(frozen=True)
class HigherSynthesisPacketInput:
    workstream_node_id: str
    workstream_label: str
    latest_artifact_id: str
    latest_artifact_title: str
    latest_artifact_type: str
    integrated_summary: str
    accepted_facts: list[str] = field(default_factory=list)
    source_child_packet_refs: list[str] = field(default_factory=list)
    attached_at: str = ""
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisPacket:
    version: str
    packet_id: str
    built: bool
    status: str

    root_node_id: str
    root_label: str

    total_workstream_count: int
    available_input_count: int
    missing_input_count: int
    missing_workstream_labels: list[str]

    ready_for_higher_level_draft_preview: bool
    question_interruption_required: bool

    workstream_inputs: list[HigherSynthesisPacketInput] = field(
        default_factory=list
    )
    synthesis_instructions: str = ""
    recommended_artifact_type: str = "Higher-Level Root Draft Preview"
    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisPacketValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_packet_id(root_node_id: str) -> str:
    cleaned_root_id = _clean_text(root_node_id) or "root"
    return f"higher_synthesis_packet_{cleaned_root_id}_{uuid4().hex[:12]}"


def _packet_input_from_workstream_input(
    item: HigherSynthesisWorkstreamInput,
) -> HigherSynthesisPacketInput | None:
    if item.status != WORKSTREAM_INPUT_STATUS_AVAILABLE:
        return None

    if not item.artifact_available:
        return None

    if not _clean_text(item.latest_artifact_id):
        return None

    return HigherSynthesisPacketInput(
        workstream_node_id=item.workstream_node_id,
        workstream_label=item.workstream_label,
        latest_artifact_id=item.latest_artifact_id,
        latest_artifact_title=item.latest_artifact_title,
        latest_artifact_type=item.latest_artifact_type,
        integrated_summary=item.integrated_summary,
        accepted_facts=list(item.accepted_facts),
        source_child_packet_refs=list(item.source_child_packet_refs),
        attached_at=item.attached_at,
        warning_flags=list(item.warning_flags),
    )


def _build_synthesis_instructions(
    *,
    root_label: str,
    input_count: int,
    missing_labels: list[str],
) -> str:
    lines = [
        "Build a higher-level/root draft preview from the preserved workstream artifacts.",
        "",
        "Use each workstream as a distinct source of truth:",
        "- preserve Story Foundation as premise / promise / theme context;",
        "- preserve Character System as character and relationship context;",
        "- preserve Plot and Chapter Structure as sequence / escalation / payoff context;",
        "- preserve other available workstreams according to their labels and summaries.",
        "",
        "Do not flatten all inputs into one anonymous blob.",
        "Do not manufacture review questions merely because synthesis occurred.",
        "Only surface conflicts or missing material if they genuinely block or distort the higher artifact.",
        "",
        f"Target root objective: {root_label or '(root objective unavailable)'}",
        f"Available workstream artifacts: {input_count}",
    ]

    if missing_labels:
        lines.extend(
            [
                "",
                "Missing workstreams are visible but do not block the first preview:",
            ]
        )
        lines.extend(f"- {label}" for label in missing_labels)

    return "\n".join(lines).strip()


def build_higher_synthesis_packet_from_readiness_report(
    report: HigherSynthesisReadinessReport,
    *,
    packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
    minimum_input_count: int = HIGHER_SYNTHESIS_PACKET_MINIMUM_INPUT_COUNT,
) -> HigherSynthesisPacket:
    """
    Build a higher-level packet from the V5.13.3 readiness report.

    This packet is the bridge between:
    - preserved workstream parent artifacts, and
    - a later root/higher-level draft preview.

    It does not generate the draft itself.
    """

    if report is None:
        return HigherSynthesisPacket(
            version=HIGHER_SYNTHESIS_PACKET_VERSION,
            packet_id=_make_packet_id("missing_report"),
            built=False,
            status=HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED,
            root_node_id="",
            root_label="",
            total_workstream_count=0,
            available_input_count=0,
            missing_input_count=0,
            missing_workstream_labels=[],
            ready_for_higher_level_draft_preview=False,
            question_interruption_required=False,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            blocking_flags=["missing_higher_synthesis_readiness_report"],
        )

    if not report.built:
        return HigherSynthesisPacket(
            version=HIGHER_SYNTHESIS_PACKET_VERSION,
            packet_id=_clean_text(packet_id) or _make_packet_id(
                report.root_node_id
            ),
            built=False,
            status=HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED,
            root_node_id=report.root_node_id,
            root_label=report.root_label,
            total_workstream_count=report.total_workstream_count,
            available_input_count=report.available_input_count,
            missing_input_count=report.missing_input_count,
            missing_workstream_labels=list(report.missing_workstream_labels),
            ready_for_higher_level_draft_preview=False,
            question_interruption_required=False,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            warning_flags=list(report.warning_flags),
            blocking_flags=list(report.blocking_flags or ["readiness_report_not_built"]),
        )

    packet_inputs = []

    for item in list(report.workstream_inputs or []):
        packet_input = _packet_input_from_workstream_input(item)

        if packet_input is not None:
            packet_inputs.append(packet_input)

    available_count = len(packet_inputs)
    ready = available_count >= minimum_input_count
    status = (
        HIGHER_SYNTHESIS_PACKET_STATUS_READY
        if ready
        else HIGHER_SYNTHESIS_PACKET_STATUS_INSUFFICIENT_INPUTS
    )

    warning_flags: list[str] = []

    for item in packet_inputs:
        for warning in item.warning_flags:
            warning_flags.append(
                f"{item.workstream_label}:{warning}"
            )

        if not _clean_text(item.integrated_summary):
            warning_flags.append(
                f"{item.workstream_label}:missing_integrated_summary"
            )

    return HigherSynthesisPacket(
        version=HIGHER_SYNTHESIS_PACKET_VERSION,
        packet_id=_clean_text(packet_id) or _make_packet_id(report.root_node_id),
        built=True,
        status=status,
        root_node_id=report.root_node_id,
        root_label=report.root_label,
        total_workstream_count=report.total_workstream_count,
        available_input_count=available_count,
        missing_input_count=report.total_workstream_count - available_count,
        missing_workstream_labels=list(report.missing_workstream_labels),
        ready_for_higher_level_draft_preview=ready,
        question_interruption_required=False,
        workstream_inputs=packet_inputs,
        synthesis_instructions=_build_synthesis_instructions(
            root_label=report.root_label,
            input_count=available_count,
            missing_labels=list(report.missing_workstream_labels),
        ),
        recommended_artifact_type="Higher-Level Root Draft Preview",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata={
            "higher_synthesis_packet_version": HIGHER_SYNTHESIS_PACKET_VERSION,
            "source_readiness_version": report.version,
            "minimum_input_count": minimum_input_count,
            "does_not_capture_questions": True,
            "does_not_generate_root_draft": True,
            "does_not_mutate_objective_tree": True,
        },
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def build_higher_synthesis_packet_from_tree(
    *,
    tree: Any,
    packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
    minimum_input_count: int = HIGHER_SYNTHESIS_PACKET_MINIMUM_INPUT_COUNT,
) -> HigherSynthesisPacket:
    report = build_higher_synthesis_readiness_report(tree=tree)

    return build_higher_synthesis_packet_from_readiness_report(
        report,
        packet_id=packet_id,
        created_at=created_at,
        minimum_input_count=minimum_input_count,
    )


def validate_higher_synthesis_packet(
    packet: HigherSynthesisPacket,
) -> HigherSynthesisPacketValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if packet is None:
        return HigherSynthesisPacketValidationResult(
            is_valid=False,
            blocking_flags=["missing_higher_synthesis_packet"],
        )

    if packet.version != HIGHER_SYNTHESIS_PACKET_VERSION:
        blocking_flags.append("unexpected_higher_synthesis_packet_version")

    if not packet.built:
        blocking_flags.append("packet_not_built")

    if not _clean_text(packet.packet_id):
        blocking_flags.append("missing_packet_id")

    if not _clean_text(packet.root_node_id):
        blocking_flags.append("missing_root_node_id")

    if not _clean_text(packet.root_label):
        warning_flags.append("missing_root_label")

    if packet.question_interruption_required:
        blocking_flags.append("question_interruption_required")

    if packet.ready_for_higher_level_draft_preview:
        if packet.available_input_count < HIGHER_SYNTHESIS_PACKET_MINIMUM_INPUT_COUNT:
            blocking_flags.append("ready_packet_has_insufficient_inputs")

    if not packet.workstream_inputs:
        blocking_flags.append("missing_workstream_inputs")

    if packet.available_input_count != len(packet.workstream_inputs):
        blocking_flags.append("available_count_mismatch")

    seen_workstream_ids: set[str] = set()
    seen_artifact_ids: set[str] = set()

    for item in packet.workstream_inputs:
        if not _clean_text(item.workstream_node_id):
            blocking_flags.append("input_missing_workstream_node_id")

        if item.workstream_node_id in seen_workstream_ids:
            blocking_flags.append("duplicate_workstream_input")

        seen_workstream_ids.add(item.workstream_node_id)

        if not _clean_text(item.latest_artifact_id):
            blocking_flags.append("input_missing_artifact_id")

        if item.latest_artifact_id in seen_artifact_ids:
            blocking_flags.append("duplicate_artifact_input")

        seen_artifact_ids.add(item.latest_artifact_id)

        if not _clean_text(item.integrated_summary):
            warning_flags.append(
                f"{item.workstream_label}:missing_integrated_summary"
            )

        if not item.source_child_packet_refs:
            warning_flags.append(
                f"{item.workstream_label}:missing_source_child_packet_refs"
            )

    return HigherSynthesisPacketValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_higher_synthesis_packet(packet: HigherSynthesisPacket | None) -> str:
    lines = [
        "V5.13.4 HIGHER-LEVEL SYNTHESIS PACKET",
        "=====================================",
    ]

    if packet is None:
        lines.extend(
            [
                "",
                "No higher-level synthesis packet has been built yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Version: {packet.version}",
            f"Packet ID: {packet.packet_id}",
            f"Built: {packet.built}",
            f"Status: {packet.status}",
            "",
            f"Root Objective: {packet.root_label or '(none)'}",
            f"Root Node ID: {packet.root_node_id or '(none)'}",
            (
                "Available Workstream Inputs: "
                f"{packet.available_input_count}/{packet.total_workstream_count}"
            ),
            (
                "Ready for Higher-Level Draft Preview: "
                f"{packet.ready_for_higher_level_draft_preview}"
            ),
            (
                "Question Interruption Required: "
                f"{packet.question_interruption_required}"
            ),
            "",
            "WORKSTREAM ARTIFACT INPUTS",
            "--------------------------",
        ]
    )

    if not packet.workstream_inputs:
        lines.append("- No available workstream artifacts.")

    for item in packet.workstream_inputs:
        lines.extend(
            [
                f"- {item.workstream_label}",
                f"  Workstream Node ID: {item.workstream_node_id}",
                f"  Artifact ID: {item.latest_artifact_id}",
                f"  Artifact Title: {item.latest_artifact_title or '(untitled)'}",
                f"  Artifact Type: {item.latest_artifact_type or '(unspecified)'}",
                f"  Summary: {item.integrated_summary or '(missing summary)'}",
            ]
        )

        if item.accepted_facts:
            lines.append("  Accepted Facts:")
            lines.extend(f"    - {fact}" for fact in item.accepted_facts)

        if item.source_child_packet_refs:
            lines.append("  Source Child Packet Refs:")
            lines.extend(f"    - {ref}" for ref in item.source_child_packet_refs)

    if packet.missing_workstream_labels:
        lines.extend(
            [
                "",
                "MISSING WORKSTREAMS",
                "-------------------",
            ]
        )
        lines.extend(f"- {label}" for label in packet.missing_workstream_labels)

    lines.extend(
        [
            "",
            "SYNTHESIS INSTRUCTIONS",
            "----------------------",
            packet.synthesis_instructions or "(none)",
            "",
            "BOUNDARY",
            "--------",
            "This packet gathers preserved workstream artifacts only.",
            "It does not generate a root draft, capture questions, mutate the",
            "ObjectiveTree, create RuntimeTasks, or resume Production / Cycle Mode.",
        ]
    )

    if packet.warning_flags:
        lines.extend(["", f"Warnings: {packet.warning_flags}"])

    if packet.blocking_flags:
        lines.extend(["", f"Blocking: {packet.blocking_flags}"])

    return "\n".join(lines)