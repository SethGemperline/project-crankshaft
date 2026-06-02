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
from level_synthesis import (
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION,
    LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY,
    LevelSynthesisGatheredImmediateChildSource,
    LevelSynthesisRootHigherGateReport,
    build_root_higher_synthesis_gate_report,
    validate_root_higher_synthesis_gate,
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

# ============================================================
# PROJECT CRANKSHAFT V5.14.7
# HIGHER SYNTHESIS PACKET FROM ROOT/HIGHER GATE
# ============================================================
#
# Purpose:
# - Build a HigherSynthesisPacket only from V5.14.6 gate-approved
#   immediate parent/workstream synthesis artifacts.
# - Prevent V5.13 higher synthesis packet construction from treating partial
#   workstream availability as ready in the corrected V5.14 path.
# - Preserve the old V5.13 packet builder for compatibility while creating the
#   explicit repaired V5.14 packet path.
#
# Boundary:
# - Does not generate root artifact.
# - Does not call AI.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not capture review questions.


HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION = (
    "v5_14_7_higher_synthesis_packet_uses_root_higher_gate"
)


def _packet_input_from_v5_14_gate_source(
    source: LevelSynthesisGatheredImmediateChildSource,
) -> HigherSynthesisPacketInput | None:
    if source is None:
        return None

    if source.source_kind != "parent_synthesis_artifact":
        return None

    if not _clean_text(source.source_ref):
        return None

    return HigherSynthesisPacketInput(
        workstream_node_id=source.child_objective_node_id,
        workstream_label=source.child_label,
        latest_artifact_id=source.source_ref,
        latest_artifact_title=source.source_title,
        latest_artifact_type="Parent/Workstream Synthesis Artifact",
        integrated_summary=source.source_summary,
        accepted_facts=list(source.accepted_facts),
        source_child_packet_refs=list(source.source_child_packet_refs),
        attached_at=source.source_timestamp,
        warning_flags=[],
    )


def build_higher_synthesis_packet_from_v5_14_gate_report(
    gate_report: LevelSynthesisRootHigherGateReport,
    *,
    packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisPacket:
    """
    Build a HigherSynthesisPacket from the V5.14.6 root/higher synthesis gate.

    Unlike the V5.13 packet builder, this V5.14 path requires the selected
    root/higher node to have all immediate parent/workstream artifacts ready.
    Partial workstream availability is blocked here.
    """

    if gate_report is None:
        return HigherSynthesisPacket(
            version=HIGHER_SYNTHESIS_PACKET_VERSION,
            packet_id=_make_packet_id("missing_v5_14_gate"),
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
            metadata={
                "higher_synthesis_packet_version": HIGHER_SYNTHESIS_PACKET_VERSION,
                "v5_14_gate_packet_version": HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION,
                "source_gate_version": "",
                "requires_root_higher_gate": True,
                "requires_all_immediate_parent_workstream_artifacts": True,
            },
            blocking_flags=["missing_v5_14_root_higher_gate_report"],
        )

    gate_valid = validate_root_higher_synthesis_gate(gate_report)

    if not gate_valid:
        blocking_flags = list(gate_report.blocking_flags)

        if "v5_14_root_higher_gate_not_ready" not in blocking_flags:
            blocking_flags.append("v5_14_root_higher_gate_not_ready")

        return HigherSynthesisPacket(
            version=HIGHER_SYNTHESIS_PACKET_VERSION,
            packet_id=_clean_text(packet_id) or _make_packet_id(
                gate_report.root_node_id
            ),
            built=False,
            status=HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED,
            root_node_id=gate_report.root_node_id,
            root_label=gate_report.root_label,
            total_workstream_count=gate_report.expected_immediate_child_count,
            available_input_count=gate_report.gathered_source_count,
            missing_input_count=gate_report.missing_immediate_child_count,
            missing_workstream_labels=list(gate_report.missing_child_labels),
            ready_for_higher_level_draft_preview=False,
            question_interruption_required=False,
            workstream_inputs=[],
            synthesis_instructions=_build_synthesis_instructions(
                root_label=gate_report.root_label,
                input_count=gate_report.gathered_source_count,
                missing_labels=list(gate_report.missing_child_labels),
            ),
            recommended_artifact_type="Higher-Level Root Draft Preview",
            created_at=_clean_text(created_at) or _utc_now_iso(),
            metadata={
                "higher_synthesis_packet_version": HIGHER_SYNTHESIS_PACKET_VERSION,
                "v5_14_gate_packet_version": HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION,
                "source_gate_version": gate_report.version,
                "source_gate_status": gate_report.status,
                "requires_root_higher_gate": True,
                "requires_all_immediate_parent_workstream_artifacts": True,
                "immediate_child_only": gate_report.immediate_child_only,
                "raw_descendant_flattening_rejected": (
                    gate_report.raw_descendant_flattening_rejected
                ),
                "no_skipped_levels": gate_report.no_skipped_levels,
                "does_not_capture_questions": True,
                "does_not_generate_root_draft": True,
                "does_not_mutate_objective_tree": True,
            },
            warning_flags=list(gate_report.warning_flags),
            blocking_flags=blocking_flags,
        )

    packet_inputs: list[HigherSynthesisPacketInput] = []

    for source in list(gate_report.gather_result.gathered_sources or []):
        packet_input = _packet_input_from_v5_14_gate_source(source)

        if packet_input is not None:
            packet_inputs.append(packet_input)

    available_count = len(packet_inputs)
    expected_count = int(gate_report.expected_immediate_child_count or 0)

    blocking_flags: list[str] = []

    if available_count != expected_count:
        blocking_flags.append("v5_14_gate_packet_input_count_mismatch")

    if not packet_inputs:
        blocking_flags.append("missing_workstream_inputs")

    ready = not blocking_flags

    return HigherSynthesisPacket(
        version=HIGHER_SYNTHESIS_PACKET_VERSION,
        packet_id=_clean_text(packet_id) or _make_packet_id(gate_report.root_node_id),
        built=ready,
        status=(
            HIGHER_SYNTHESIS_PACKET_STATUS_READY
            if ready
            else HIGHER_SYNTHESIS_PACKET_STATUS_BLOCKED
        ),
        root_node_id=gate_report.root_node_id,
        root_label=gate_report.root_label,
        total_workstream_count=expected_count,
        available_input_count=available_count,
        missing_input_count=0 if ready else max(0, expected_count - available_count),
        missing_workstream_labels=[] if ready else list(gate_report.missing_child_labels),
        ready_for_higher_level_draft_preview=ready,
        question_interruption_required=False,
        workstream_inputs=packet_inputs if ready else [],
        synthesis_instructions=_build_synthesis_instructions(
            root_label=gate_report.root_label,
            input_count=available_count,
            missing_labels=[] if ready else list(gate_report.missing_child_labels),
        ),
        recommended_artifact_type="Higher-Level Root Draft Preview",
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata={
            "higher_synthesis_packet_version": HIGHER_SYNTHESIS_PACKET_VERSION,
            "v5_14_gate_packet_version": HIGHER_SYNTHESIS_PACKET_V5_14_GATE_VERSION,
            "source_gate_version": gate_report.version,
            "source_gate_status": gate_report.status,
            "requires_root_higher_gate": True,
            "requires_all_immediate_parent_workstream_artifacts": True,
            "immediate_child_only": True,
            "raw_descendant_flattening_rejected": True,
            "no_skipped_levels": True,
            "source_workstream_labels": list(gate_report.gathered_source_labels),
            "source_artifact_ids": list(gate_report.gathered_source_refs),
            "does_not_capture_questions": True,
            "does_not_generate_root_draft": True,
            "does_not_mutate_objective_tree": True,
        },
        warning_flags=list(gate_report.warning_flags),
        blocking_flags=blocking_flags,
    )


def build_higher_synthesis_packet_from_v5_14_gate(
    *,
    tree: Any,
    root_node_id: Optional[str] = None,
    packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisPacket:
    gate_report = build_root_higher_synthesis_gate_report(
        tree=tree,
        root_node_id=root_node_id,
    )

    return build_higher_synthesis_packet_from_v5_14_gate_report(
        gate_report,
        packet_id=packet_id,
        created_at=created_at,
    )


def build_higher_synthesis_root_draft_preview_from_v5_14_gate(
    *,
    tree: Any,
    root_node_id: Optional[str] = None,
    packet_id: Optional[str] = None,
    preview_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisRootDraftPreview:
    packet = build_higher_synthesis_packet_from_v5_14_gate(
        tree=tree,
        root_node_id=root_node_id,
        packet_id=packet_id,
        created_at=created_at,
    )

    return build_higher_synthesis_root_draft_preview_from_packet(
        packet,
        preview_id=preview_id,
        created_at=created_at,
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

# ============================================================
# PROJECT CRANKSHAFT V5.13.5
# HIGHER-LEVEL ROOT DRAFT PREVIEW
# ============================================================
#
# Purpose:
# - Convert a validated V5.13.4 HigherSynthesisPacket into a readable
#   higher/root-level draft preview artifact.
# - Preserve workstream identity instead of flattening inputs.
# - Create the first direct proof that multiple completed workstreams can
#   synthesize upward into a larger root-facing artifact.
#
# Boundary:
# - No AI call.
# - No ObjectiveTree mutation.
# - No artifact attachment.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Production / Cycle Mode resume.


HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION = (
    "v5_13_5_higher_level_root_draft_preview"
)

HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY = "ready_for_operator_review"
HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_BLOCKED = "blocked"


@dataclass(frozen=True)
class HigherSynthesisRootDraftPreview:
    version: str
    preview_id: str
    built: bool
    status: str

    source_packet_id: str
    root_node_id: str
    root_label: str

    title: str
    executive_summary: str
    workstream_sections: list[dict[str, Any]] = field(default_factory=list)
    integrated_root_outline: list[str] = field(default_factory=list)
    carried_forward_facts: list[str] = field(default_factory=list)
    missing_workstream_notes: list[str] = field(default_factory=list)

    ready_for_operator_review: bool = False
    question_interruption_required: bool = False
    created_at: str = ""

    metadata: dict[str, Any] = field(default_factory=dict)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisRootDraftPreviewValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _make_root_preview_id(packet: HigherSynthesisPacket) -> str:
    packet_ref = _clean_text(getattr(packet, "packet_id", "")) or "packet"
    return f"higher_root_preview_{packet_ref}_{uuid4().hex[:12]}"


def _root_section_from_packet_input(
    item: HigherSynthesisPacketInput,
) -> dict[str, Any]:
    return {
        "workstream_node_id": item.workstream_node_id,
        "workstream_label": item.workstream_label,
        "artifact_id": item.latest_artifact_id,
        "artifact_title": item.latest_artifact_title,
        "summary": item.integrated_summary,
        "accepted_facts": list(item.accepted_facts),
        "source_child_packet_refs": list(item.source_child_packet_refs),
    }


def _build_integrated_root_outline(
    packet: HigherSynthesisPacket,
) -> list[str]:
    outline: list[str] = []

    if not packet.workstream_inputs:
        return outline

    outline.append(
        f"Root objective '{packet.root_label}' is informed by "
        f"{len(packet.workstream_inputs)} preserved workstream artifact(s)."
    )

    for item in packet.workstream_inputs:
        outline.append(
            f"{item.workstream_label}: {item.integrated_summary}"
        )

    outline.append(
        "Next synthesis pass should combine these workstream sections into a "
        "single coherent root-level artifact while preserving each source role."
    )

    return outline


def _build_root_preview_summary(
    packet: HigherSynthesisPacket,
) -> str:
    if not packet.workstream_inputs:
        return (
            "No preserved workstream artifacts are available yet for a "
            "higher-level/root draft preview."
        )

    labels = ", ".join(
        item.workstream_label
        for item in packet.workstream_inputs
    )

    return (
        f"This higher-level draft preview gathers {packet.available_input_count} "
        f"preserved workstream artifact(s) for '{packet.root_label}': {labels}. "
        "It is a structured preview only; it does not execute final generation, "
        "ask operator questions, or mutate project state."
    )


def build_higher_synthesis_root_draft_preview_from_packet(
    packet: HigherSynthesisPacket,
    *,
    preview_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisRootDraftPreview:
    """
    Build the first root-facing draft preview from a higher synthesis packet.

    This is deterministic/contractual in V5.13.5. It proves upward synthesis
    shape before adding provider-based prose generation later.
    """

    validation = validate_higher_synthesis_packet(packet)

    if (
        packet is not None
        and not getattr(packet, "ready_for_higher_level_draft_preview", False)
    ):
        blocking_flags = list(validation.blocking_flags)

        if "higher_synthesis_packet_not_ready_for_root_preview" not in blocking_flags:
            blocking_flags.append(
                "higher_synthesis_packet_not_ready_for_root_preview"
            )

        return HigherSynthesisRootDraftPreview(
            version=HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
            preview_id=_clean_text(preview_id) or _make_root_preview_id(packet),
            built=False,
            status=HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_BLOCKED,
            source_packet_id=_clean_text(getattr(packet, "packet_id", "")),
            root_node_id=_clean_text(getattr(packet, "root_node_id", "")),
            root_label=_clean_text(getattr(packet, "root_label", "")),
            title="Higher-Level Root Draft Preview — Not Ready",
            executive_summary=(
                "Cannot build root draft preview yet: the higher synthesis "
                "packet does not have enough preserved workstream inputs."
            ),
            ready_for_operator_review=False,
            question_interruption_required=False,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            warning_flags=list(validation.warning_flags),
            blocking_flags=blocking_flags,
        )
        return HigherSynthesisRootDraftPreview(
            version=HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
            preview_id=_clean_text(preview_id) or _make_root_preview_id(packet),
            built=False,
            status=HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_BLOCKED,
            source_packet_id=_clean_text(getattr(packet, "packet_id", "")),
            root_node_id=_clean_text(getattr(packet, "root_node_id", "")),
            root_label=_clean_text(getattr(packet, "root_label", "")),
            title="Higher-Level Root Draft Preview — Not Ready",
            executive_summary=(
                "Cannot build root draft preview yet: the higher synthesis "
                "packet does not have enough preserved workstream inputs."
            ),
            ready_for_operator_review=False,
            question_interruption_required=False,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            warning_flags=list(validation.warning_flags),
            blocking_flags=[
                "higher_synthesis_packet_not_ready_for_root_preview",
            ],
        )

    if not validation.is_valid:
        return HigherSynthesisRootDraftPreview(
            version=HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
            preview_id=_clean_text(preview_id) or _make_root_preview_id(packet),
            built=False,
            status=HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_BLOCKED,
            source_packet_id=_clean_text(getattr(packet, "packet_id", "")),
            root_node_id=_clean_text(getattr(packet, "root_node_id", "")),
            root_label=_clean_text(getattr(packet, "root_label", "")),
            title="Higher-Level Root Draft Preview — Blocked",
            executive_summary="Cannot build root draft preview from invalid higher synthesis packet.",
            ready_for_operator_review=False,
            question_interruption_required=False,
            created_at=_clean_text(created_at) or _utc_now_iso(),
            warning_flags=list(validation.warning_flags),
            blocking_flags=list(validation.blocking_flags),
        )

    sections = [
        _root_section_from_packet_input(item)
        for item in packet.workstream_inputs
    ]

    carried_facts: list[str] = []

    for item in packet.workstream_inputs:
        for fact in item.accepted_facts:
            carried_facts.append(f"{item.workstream_label}: {fact}")

    missing_notes = [
        f"{label}: not yet available for this first preview."
        for label in packet.missing_workstream_labels
    ]

    return HigherSynthesisRootDraftPreview(
        version=HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
        preview_id=_clean_text(preview_id) or _make_root_preview_id(packet),
        built=True,
        status=HIGHER_SYNTHESIS_ROOT_DRAFT_STATUS_READY,
        source_packet_id=packet.packet_id,
        root_node_id=packet.root_node_id,
        root_label=packet.root_label,
        title=f"{packet.root_label} — Higher-Level Root Draft Preview",
        executive_summary=_build_root_preview_summary(packet),
        workstream_sections=sections,
        integrated_root_outline=_build_integrated_root_outline(packet),
        carried_forward_facts=carried_facts,
        missing_workstream_notes=missing_notes,
        ready_for_operator_review=True,
        question_interruption_required=False,
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata={
            "root_draft_preview_version": HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION,
            "source_packet_version": packet.version,
            "source_packet_id": packet.packet_id,
            "source_workstream_count": len(packet.workstream_inputs),
            "does_not_call_ai": True,
            "does_not_capture_questions": True,
            "does_not_attach_artifact": True,
            "does_not_mutate_objective_tree": True,
        },
        warning_flags=list(packet.warning_flags),
        blocking_flags=[],
    )


def build_higher_synthesis_root_draft_preview_from_tree(
    *,
    tree: Any,
    packet_id: Optional[str] = None,
    preview_id: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisRootDraftPreview:
    packet = build_higher_synthesis_packet_from_tree(
        tree=tree,
        packet_id=packet_id,
        created_at=created_at,
    )

    return build_higher_synthesis_root_draft_preview_from_packet(
        packet,
        preview_id=preview_id,
        created_at=created_at,
    )


def validate_higher_synthesis_root_draft_preview(
    preview: HigherSynthesisRootDraftPreview,
) -> HigherSynthesisRootDraftPreviewValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if preview is None:
        return HigherSynthesisRootDraftPreviewValidationResult(
            is_valid=False,
            blocking_flags=["missing_higher_synthesis_root_draft_preview"],
        )

    if preview.version != HIGHER_SYNTHESIS_ROOT_DRAFT_PREVIEW_VERSION:
        blocking_flags.append("unexpected_root_draft_preview_version")

    if not preview.built:
        blocking_flags.append("root_draft_preview_not_built")

    if not _clean_text(preview.preview_id):
        blocking_flags.append("missing_preview_id")

    if not _clean_text(preview.source_packet_id):
        blocking_flags.append("missing_source_packet_id")

    if not _clean_text(preview.root_node_id):
        blocking_flags.append("missing_root_node_id")

    if not _clean_text(preview.title):
        blocking_flags.append("missing_title")

    if not _clean_text(preview.executive_summary):
        blocking_flags.append("missing_executive_summary")

    if not preview.workstream_sections:
        blocking_flags.append("missing_workstream_sections")

    if not preview.integrated_root_outline:
        blocking_flags.append("missing_integrated_root_outline")

    if preview.question_interruption_required:
        blocking_flags.append("question_interruption_required")

    if not preview.ready_for_operator_review:
        warning_flags.append("preview_not_marked_ready_for_operator_review")

    seen_workstream_ids: set[str] = set()

    for section in preview.workstream_sections:
        workstream_id = _clean_text(section.get("workstream_node_id", ""))
        artifact_id = _clean_text(section.get("artifact_id", ""))
        summary = _clean_text(section.get("summary", ""))

        if not workstream_id:
            blocking_flags.append("section_missing_workstream_node_id")

        if workstream_id in seen_workstream_ids:
            blocking_flags.append("duplicate_workstream_section")

        seen_workstream_ids.add(workstream_id)

        if not artifact_id:
            blocking_flags.append("section_missing_artifact_id")

        if not summary:
            warning_flags.append("section_missing_summary")

    return HigherSynthesisRootDraftPreviewValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_higher_synthesis_root_draft_preview(
    preview: HigherSynthesisRootDraftPreview | None,
) -> str:
    lines = [
        "V5.13.5 HIGHER-LEVEL ROOT DRAFT PREVIEW",
        "=======================================",
    ]

    if preview is None:
        lines.extend(
            [
                "",
                "No higher-level root draft preview has been built yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Version: {preview.version}",
            f"Preview ID: {preview.preview_id}",
            f"Built: {preview.built}",
            f"Status: {preview.status}",
            f"Ready for Operator Review: {preview.ready_for_operator_review}",
            f"Question Interruption Required: {preview.question_interruption_required}",
            "",
            f"Root Objective: {preview.root_label or '(none)'}",
            f"Root Node ID: {preview.root_node_id or '(none)'}",
            f"Source Packet ID: {preview.source_packet_id or '(none)'}",
            "",
            "TITLE",
            "-----",
            preview.title,
            "",
            "EXECUTIVE SUMMARY",
            "-----------------",
            preview.executive_summary,
            "",
            "WORKSTREAM SECTIONS",
            "-------------------",
        ]
    )

    if not preview.workstream_sections:
        lines.append("- No workstream sections available.")

    for section in preview.workstream_sections:
        lines.extend(
            [
                f"- {section.get('workstream_label', '(unknown workstream)')}",
                f"  Artifact ID: {section.get('artifact_id', '')}",
                f"  Artifact Title: {section.get('artifact_title', '') or '(untitled)'}",
                f"  Summary: {section.get('summary', '') or '(missing summary)'}",
            ]
        )

        accepted_facts = section.get("accepted_facts", []) or []

        if accepted_facts:
            lines.append("  Accepted Facts:")
            lines.extend(f"    - {fact}" for fact in accepted_facts)

    lines.extend(
        [
            "",
            "INTEGRATED ROOT OUTLINE",
            "-----------------------",
        ]
    )

    if preview.integrated_root_outline:
        lines.extend(f"- {line}" for line in preview.integrated_root_outline)
    else:
        lines.append("- No integrated outline available.")

    if preview.missing_workstream_notes:
        lines.extend(
            [
                "",
                "MISSING WORKSTREAM NOTES",
                "------------------------",
            ]
        )
        lines.extend(f"- {note}" for note in preview.missing_workstream_notes)

    lines.extend(
        [
            "",
            "BOUNDARY",
            "--------",
            "This is a deterministic root-facing draft preview.",
            "It does not call AI, attach artifacts, capture questions, mutate the",
            "ObjectiveTree, create RuntimeTasks, or resume Production / Cycle Mode.",
        ]
    )

    if preview.warning_flags:
        lines.extend(["", f"Warnings: {preview.warning_flags}"])

    if preview.blocking_flags:
        lines.extend(["", f"Blocking: {preview.blocking_flags}"])

    return "\n".join(lines)