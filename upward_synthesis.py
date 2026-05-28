from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4
from objective_tree_metadata import OBJECTIVE_TREE_METADATA_KEY


# ============================================================
# PROJECT CRANKSHAFT V5.7.1 / V5.7.2 / V5.7.4
# UPWARD SYNTHESIS CONTRACTS
# ============================================================
#
# V5.7.1:
# - Begin the upward half of Project Crankshaft.
# - Turn child/leaf/workstream output material into parent-readable packets.
#
# V5.7.2:
# - Gather immediate child upward packets for a selected parent/workstream node.
# - Build a previewable ParentSynthesisPacket.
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
PARENT_SYNTHESIS_PACKET_VERSION = "v5_7_2_selected_parent_synthesis_packet_builder"
PARENT_SYNTHESIS_ARTIFACT_VERSION = "v5_7_4_parent_synthesis_artifact_generation"
PARENT_SYNTHESIS_ARTIFACT_ATTACHMENT_VERSION = (
    "v5_7_5_attach_synthesis_artifact_to_objective_node"
)

PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY = "v5_7_parent_synthesis_artifacts"
PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY = (
    "v5_7_latest_parent_synthesis_artifact"
)
PARENT_SYNTHESIS_REVIEW_CAPTURE_VERSION = (
    "v5_7_6_human_question_revision_request_capture"
)

PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION = (
    "v5_8_8_review_capture_cleanup"
)

PARENT_SYNTHESIS_REVIEW_SUMMARY_METADATA_KEY = (
    "v5_8_review_capture_summary"
)

PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION = (
    "v5_9_5_review_item_status_model"
)

PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY = (
    "v5_9_review_item_status_history"
)

PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION = (
    "v5_9_6_review_to_revision_regeneration_bridge"
)

PARENT_SYNTHESIS_REVIEW_REGENERATION_FEEDBACK_METADATA_KEY = (
    "v5_9_review_item_regeneration_feedback"
)

PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY = (
    "v5_7_latest_parent_synthesis_review_capture"
)

UPWARD_OUTPUT_SOURCE_METADATA_KEY = "v5_7_upward_output_source"
CHILD_OUTPUT_SOURCE_CONTRACT_VERSION = (
    "v5_8_1_accepted_child_output_source_contract"
)

CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION = (
    "v5_8_3_child_output_review_acceptance_ui"
)

CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION = (
    "v5_8_4_accepted_output_upward_source_bridge"
)

CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY = (
    "v5_8_child_output_upward_source_bridge"
)

PARENT_SYNTHESIS_READINESS_GATE_VERSION = (
    "v5_8_5_parent_synthesis_readiness_gate"
)

PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY = (
    "v5_8_parent_synthesis_readiness_gate"
)

ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION = (
    "v5_8_6_readiness_gated_parent_synthesis_from_accepted_outputs"
)

ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY = (
    "v5_8_accepted_output_parent_synthesis"
)

PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION = (
    "v5_9_7_parent_synthesis_rebuild_from_revised_outputs"
)

PARENT_SYNTHESIS_REBUILD_METADATA_KEY = (
    "v5_9_parent_synthesis_rebuild"
)

CHILD_OUTPUT_PROMPT_CONTEXT_VERSION = (
    "v5_9_1_child_output_prompt_context_contract"
)

CHILD_OUTPUT_ROLE_AWARE_PROMPT_VERSION = (
    "v5_9_2_node_role_aware_child_output_prompting"
)

CHILD_OUTPUT_QUALITY_VALIDATION_VERSION = (
    "v5_9_3_child_output_quality_validation_repair"
)

CHILD_OUTPUT_QUALITY_METADATA_KEY = "v5_9_child_output_quality_validation"

CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION = (
    "v5_9_4_regeneration_with_operator_notes"
)

CHILD_OUTPUT_REGENERATION_METADATA_KEY = (
    "v5_9_child_output_regeneration"
)

CHILD_OUTPUT_SOURCE_METADATA_KEY = "v5_8_child_output_source"

CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED = "generated"
CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED = "accepted"
CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED = "rejected"

VALID_CHILD_OUTPUT_ACCEPTANCE_STATUSES = {
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
}

PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION = "open_question"
PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST = "revision_request"
PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK = "conflict_or_risk"

PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN = "open"
PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED = "resolved"
PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED = "deferred"
PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED = "ignored"
PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED = "revision_requested"

VALID_PARENT_SYNTHESIS_REVIEW_ITEM_TYPES = {
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST,
    PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK,
}

VALID_PARENT_SYNTHESIS_REVIEW_ITEM_STATUSES = {
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
}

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

PARENT_SYNTHESIS_STATUS_DRAFT = "draft"
PARENT_SYNTHESIS_STATUS_REVIEWED = "reviewed"
PARENT_SYNTHESIS_STATUS_READY_TO_RUN = "ready_to_run"
PARENT_SYNTHESIS_STATUS_SYNTHESIZED = "synthesized"
PARENT_SYNTHESIS_STATUS_APPROVED = "approved"
PARENT_SYNTHESIS_STATUS_ATTACHED = "attached"

VALID_PARENT_SYNTHESIS_STATUSES = {
    PARENT_SYNTHESIS_STATUS_DRAFT,
    PARENT_SYNTHESIS_STATUS_REVIEWED,
    PARENT_SYNTHESIS_STATUS_READY_TO_RUN,
    PARENT_SYNTHESIS_STATUS_SYNTHESIZED,
    PARENT_SYNTHESIS_STATUS_APPROVED,
    PARENT_SYNTHESIS_STATUS_ATTACHED,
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


@dataclass(frozen=True)
class ParentSynthesisPacket:
    synthesis_packet_id: str
    selected_parent_node_id: str
    selected_parent_label: str
    selected_parent_objective: str
    parent_lineage: list[str]
    child_packet_refs: list[str]
    child_packet_summaries: list[str]
    detected_conflicts: list[str]
    detected_gaps: list[str]
    detected_open_questions: list[str]
    operator_notes: list[str]
    synthesis_instructions: str
    recommended_synthesis_artifact_type: str
    status: str = PARENT_SYNTHESIS_STATUS_DRAFT
    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ParentSynthesisPacketValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisArtifact:
    artifact_id: str
    owner_objective_node_id: str
    artifact_type: str
    title: str
    integrated_summary: str
    accepted_facts: list[str]
    resolved_conflicts: list[str]
    unresolved_questions: list[str]
    revision_requests: list[str]
    recommended_next_actions: list[str]
    source_child_packet_refs: list[str]
    operator_approval_ref: Optional[str] = None
    created_at: str = ""
    provider_run_ref: Optional[str] = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ParentSynthesisArtifactValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisArtifactAttachmentResult:
    attached: bool
    message: str
    objective_node_id: str
    objective_node_label: str
    artifact_id: str
    metadata_key: str
    operator_approval_ref: str
    attached_artifact_refs: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    attached_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisReviewItem:
    review_item_id: str
    item_type: str
    status: str
    owner_objective_node_id: str
    source_artifact_id: str
    source_field: str
    prompt: str
    reason: str
    priority: str = "normal"
    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisReviewItemRegenerationFeedback:
    feedback_version: str
    review_item_id: str
    review_item_type: str
    review_item_status: str
    source_artifact_id: str
    owner_objective_node_id: str
    target_child_label: str
    source_prompt: str
    source_reason: str
    source_priority: str
    regeneration_notes: str
    operator_bridge_ref: str
    created_at: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisReviewCaptureResult:
    captured: bool
    message: str
    objective_node_id: str
    objective_node_label: str
    artifact_id: str
    operator_capture_ref: str
    review_item_count: int
    open_item_count: int
    review_items: list[ParentSynthesisReviewItem] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    captured_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ChildOutputQualityValidationResult:
    validation_version: str
    source_id: str
    child_label: str
    parent_label: str
    is_valid: bool
    acceptable_for_operator_review: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    suggested_repairs: list[str] = field(default_factory=list)
    evaluated_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ChildOutputSource:
    source_id: str
    child_objective_node_id: str
    parent_objective_node_id: str
    child_label: str
    child_structural_role: str
    objective_answered: str
    generated_content: str
    parent_ready_summary: str

    artifact_ref: Optional[str] = None
    key_decisions: list[str] = field(default_factory=list)
    assumptions: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    conflicts_or_risks: list[str] = field(default_factory=list)
    reusable_context: list[str] = field(default_factory=list)
    provider_name: str = ""
    provider_run_ref: Optional[str] = None
    generation_prompt_ref: Optional[str] = None
    acceptance_status: str = CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    operator_acceptance_ref: Optional[str] = None
    accepted_at: str = ""
    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ChildOutputPromptSiblingContext:
    objective_node_id: str
    label: str
    description: str = ""
    structural_role: str = ""
    status: str = ""
    has_accepted_upward_source: bool = False
    parent_ready_summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ChildOutputPromptContext:
    context_version: str
    role_prompt_version: str

    root_objective_node_id: str
    root_label: str
    root_description: str = ""
    root_notes: str = ""

    parent_objective_node_id: str = ""
    parent_label: str = ""
    parent_description: str = ""
    parent_notes: str = ""
    parent_structural_role: str = ""

    child_objective_node_id: str = ""
    child_label: str = ""
    child_description: str = ""
    child_notes: str = ""
    child_structural_role: str = ""
    child_depth: int = 0

    lineage_labels: list[str] = field(default_factory=list)
    sibling_contexts: list[ChildOutputPromptSiblingContext] = field(default_factory=list)
    accepted_sibling_context: list[str] = field(default_factory=list)

    family_scope_notes: list[str] = field(default_factory=list)
    output_expectations: list[str] = field(default_factory=list)
    role_guidance: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ChildOutputSourceValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ChildOutputUpwardSourceBridgeResult:
    bridged: bool
    message: str
    child_objective_node_id: str
    child_label: str
    parent_objective_node_id: str
    source_id: str
    upward_metadata_key: str
    child_output_metadata_key: str
    operator_bridge_ref: str
    synthesis_ready: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    bridged_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisReadinessChildStatus:
    child_objective_node_id: str
    child_label: str
    has_upward_source: bool
    source_kind: str
    source_id: str
    acceptance_status: str
    synthesis_ready: bool
    ready_for_parent_synthesis: bool
    blocking_reason: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisRebuildResult:
    rebuild_version: str
    rebuilt: bool
    message: str

    parent_objective_node_id: str
    parent_label: str

    previous_packet_id: str = ""
    rebuilt_packet_id: str = ""
    previous_artifact_id: str = ""
    rebuilt_artifact_id: str = ""

    total_child_count: int = 0
    accepted_child_count: int = 0

    previous_child_source_ids: list[str] = field(default_factory=list)
    rebuilt_child_source_ids: list[str] = field(default_factory=list)
    changed_child_source_ids: list[str] = field(default_factory=list)
    unchanged_child_source_ids: list[str] = field(default_factory=list)

    rebuild_index: int = 1
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    rebuilt_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass(frozen=True)
class ParentSynthesisReadinessGateResult:
    ready: bool
    message: str
    parent_objective_node_id: str
    parent_label: str
    total_child_count: int
    accepted_child_count: int
    missing_child_count: int
    child_statuses: list[ParentSynthesisReadinessChildStatus] = field(default_factory=list)
    accepted_child_labels: list[str] = field(default_factory=list)
    missing_child_labels: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    evaluated_at: str = ""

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


def _dedupe_strings(values: list[str]) -> list[str]:
    seen: set[str] = set()
    deduped: list[str] = []

    for value in values:
        text = _clean_text(value)

        if not text:
            continue

        key = text.lower()

        if key in seen:
            continue

        seen.add(key)
        deduped.append(text)

    return deduped


def _make_upward_packet_id(source_objective_node_id: str) -> str:
    safe_source = _clean_text(source_objective_node_id) or "unknown_source"
    return f"upward_packet_{safe_source}_{uuid4().hex[:12]}"


def _make_parent_synthesis_packet_id(selected_parent_node_id: str) -> str:
    safe_parent = _clean_text(selected_parent_node_id) or "unknown_parent"
    return f"parent_synthesis_packet_{safe_parent}_{uuid4().hex[:12]}"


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


def _packet_summary_for_parent(packet: UpwardOutputPacket) -> str:
    status = packet.completeness_status
    summary = packet.parent_ready_summary or "(missing parent-ready summary)"

    return f"{packet.source_label} [{status}]: {summary}"


def _detect_parent_synthesis_gaps(
    child_packets: list[UpwardOutputPacket],
) -> list[str]:
    gaps: list[str] = []

    if not child_packets:
        gaps.append("No child upward packets were provided.")

    for packet in child_packets:
        validation = validate_upward_output_packet(packet)

        if validation.blocking_flags:
            gaps.append(
                f"{packet.source_label or packet.source_objective_node_id}: "
                f"blocking packet issues={validation.blocking_flags}"
            )

        if packet.completeness_status == UPWARD_COMPLETENESS_UNKNOWN:
            gaps.append(
                f"{packet.source_label or packet.source_objective_node_id}: "
                "completeness status is unknown."
            )

        if packet.completeness_status == UPWARD_COMPLETENESS_BLOCKED:
            gaps.append(
                f"{packet.source_label or packet.source_objective_node_id}: "
                "child output is blocked."
            )

        if not packet.artifact_text and not packet.artifact_ref:
            gaps.append(
                f"{packet.source_label or packet.source_objective_node_id}: "
                "missing source artifact text/ref."
            )

    return _dedupe_strings(gaps)


def _detect_parent_synthesis_open_questions(
    child_packets: list[UpwardOutputPacket],
) -> list[str]:
    questions: list[str] = []

    for packet in child_packets:
        for question in packet.open_questions:
            questions.append(f"{packet.source_label}: {question}")

    return _dedupe_strings(questions)


def _detect_parent_synthesis_conflicts(
    child_packets: list[UpwardOutputPacket],
) -> list[str]:
    conflicts: list[str] = []

    for packet in child_packets:
        for conflict in packet.conflicts_or_risks:
            conflicts.append(f"{packet.source_label}: {conflict}")

    return _dedupe_strings(conflicts)


def build_parent_synthesis_packet_for_selected_node(
    *,
    selected_parent_node_id: str,
    selected_parent_label: str,
    selected_parent_objective: str,
    parent_lineage: Optional[list[Any]] = None,
    child_packets: Optional[list[UpwardOutputPacket]] = None,
    operator_notes: Optional[list[Any]] = None,
    synthesis_instructions: str = "",
    recommended_synthesis_artifact_type: str = "Parent Synthesis Artifact",
    status: str = PARENT_SYNTHESIS_STATUS_DRAFT,
    synthesis_packet_id: Optional[str] = None,
    created_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ParentSynthesisPacket:
    """
    Build a previewable selected-parent synthesis packet.

    The packet gathers immediate child upward packets under the selected parent.
    It does not synthesize, approve, attach artifacts, mutate ObjectiveTree, or
    create RuntimeTasks.
    """

    cleaned_parent_id = _clean_text(selected_parent_node_id)
    cleaned_status = _clean_text(status) or PARENT_SYNTHESIS_STATUS_DRAFT

    if cleaned_status not in VALID_PARENT_SYNTHESIS_STATUSES:
        cleaned_status = PARENT_SYNTHESIS_STATUS_DRAFT

    packets = list(child_packets or [])

    child_packet_refs = [
        packet.packet_id
        for packet in packets
        if _clean_text(packet.packet_id)
    ]

    child_packet_summaries = [
        _packet_summary_for_parent(packet)
        for packet in packets
    ]

    return ParentSynthesisPacket(
        synthesis_packet_id=(
            _clean_text(synthesis_packet_id)
            or _make_parent_synthesis_packet_id(cleaned_parent_id)
        ),
        selected_parent_node_id=cleaned_parent_id,
        selected_parent_label=_clean_text(selected_parent_label),
        selected_parent_objective=_clean_text(selected_parent_objective),
        parent_lineage=_clean_string_list(parent_lineage),
        child_packet_refs=child_packet_refs,
        child_packet_summaries=child_packet_summaries,
        detected_conflicts=_detect_parent_synthesis_conflicts(packets),
        detected_gaps=_detect_parent_synthesis_gaps(packets),
        detected_open_questions=_detect_parent_synthesis_open_questions(packets),
        operator_notes=_clean_string_list(operator_notes),
        synthesis_instructions=_clean_text(synthesis_instructions),
        recommended_synthesis_artifact_type=_clean_text(
            recommended_synthesis_artifact_type
        ) or "Parent Synthesis Artifact",
        status=cleaned_status,
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata=dict(metadata or {}),
    )


def validate_parent_synthesis_packet(
    packet: ParentSynthesisPacket,
) -> ParentSynthesisPacketValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(packet.synthesis_packet_id):
        blocking_flags.append("missing_synthesis_packet_id")

    if not _clean_text(packet.selected_parent_node_id):
        blocking_flags.append("missing_selected_parent_node_id")

    if not _clean_text(packet.selected_parent_label):
        warning_flags.append("missing_selected_parent_label")

    if not _clean_text(packet.selected_parent_objective):
        warning_flags.append("missing_selected_parent_objective")

    if packet.status not in VALID_PARENT_SYNTHESIS_STATUSES:
        blocking_flags.append("invalid_parent_synthesis_status")

    if not packet.child_packet_refs:
        blocking_flags.append("missing_child_packet_refs")

    if not packet.child_packet_summaries:
        blocking_flags.append("missing_child_packet_summaries")

    if not _clean_text(packet.synthesis_instructions):
        warning_flags.append("missing_synthesis_instructions")

    if packet.detected_gaps:
        warning_flags.append("packet_has_detected_gaps")

    if packet.detected_conflicts:
        warning_flags.append("packet_has_detected_conflicts")

    if packet.detected_open_questions:
        warning_flags.append("packet_has_detected_open_questions")

    return ParentSynthesisPacketValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_parent_synthesis_packet_preview(packet: ParentSynthesisPacket) -> str:
    """
    Human-readable preview for a selected-parent synthesis packet.

    This is still pre-synthesis. It is for operator inspection/review before
    later synthesis execution.
    """

    lines = [
        "PARENT SYNTHESIS PACKET PREVIEW",
        "===============================",
        f"Version: {PARENT_SYNTHESIS_PACKET_VERSION}",
        f"Synthesis Packet ID: {packet.synthesis_packet_id}",
        f"Selected Parent: {packet.selected_parent_label}",
        f"Selected Parent Node ID: {packet.selected_parent_node_id}",
        f"Status: {packet.status}",
        f"Recommended Artifact Type: {packet.recommended_synthesis_artifact_type}",
        "",
        "Selected Parent Objective:",
        packet.selected_parent_objective or "(none)",
        "",
    ]

    if packet.parent_lineage:
        lines.append("Parent Lineage:")
        for lineage_item in packet.parent_lineage:
            lines.append(f"- {lineage_item}")
        lines.append("")

    lines.append("Child Packet Summaries:")
    if packet.child_packet_summaries:
        for summary in packet.child_packet_summaries:
            lines.append(f"- {summary}")
    else:
        lines.append("- (none)")
    lines.append("")

    if packet.detected_conflicts:
        lines.append("Detected Conflicts / Risks:")
        for conflict in packet.detected_conflicts:
            lines.append(f"- {conflict}")
        lines.append("")

    if packet.detected_gaps:
        lines.append("Detected Gaps:")
        for gap in packet.detected_gaps:
            lines.append(f"- {gap}")
        lines.append("")

    if packet.detected_open_questions:
        lines.append("Detected Open Questions:")
        for question in packet.detected_open_questions:
            lines.append(f"- {question}")
        lines.append("")

    if packet.operator_notes:
        lines.append("Operator Notes:")
        for note in packet.operator_notes:
            lines.append(f"- {note}")
        lines.append("")

    lines.extend(
        [
            "Synthesis Instructions:",
            packet.synthesis_instructions or "(none)",
        ]
    )

    return "\n".join(lines).rstrip()


def parent_synthesis_packet_is_review_ready(packet: ParentSynthesisPacket) -> bool:
    validation = validate_parent_synthesis_packet(packet)

    return validation.is_valid and not validation.blocking_flags


def _make_parent_synthesis_artifact_id(owner_objective_node_id: str) -> str:
    safe_owner = _clean_text(owner_objective_node_id) or "unknown_owner"
    return f"parent_synthesis_artifact_{safe_owner}_{uuid4().hex[:12]}"


def _build_integrated_summary_from_packet(packet: ParentSynthesisPacket) -> str:
    summary_lines = [
        f"This draft synthesis artifact integrates child upward packets for {packet.selected_parent_label}.",
        "",
        "Selected parent objective:",
        packet.selected_parent_objective or "(none)",
        "",
        "Synthesis instructions:",
        packet.synthesis_instructions or "(none)",
        "",
        "Child material integrated:",
    ]

    if packet.child_packet_summaries:
        for summary in packet.child_packet_summaries:
            summary_lines.append(f"- {summary}")
    else:
        summary_lines.append("- No child packet summaries were available.")

    if packet.operator_notes:
        summary_lines.append("")
        summary_lines.append("Operator notes considered:")
        for note in packet.operator_notes:
            summary_lines.append(f"- {note}")

    return "\n".join(summary_lines).strip()


def _accepted_facts_from_packet(packet: ParentSynthesisPacket) -> list[str]:
    facts: list[str] = []

    for summary in packet.child_packet_summaries:
        facts.append(summary)

    return _dedupe_strings(facts)


def _revision_requests_from_packet(packet: ParentSynthesisPacket) -> list[str]:
    """
    V5.13.1 synthesis question calibration correction.

    Create active revision requests only when the synthesis packet contains a
    meaningful detected conflict, gap, or unresolved question.

    Ordinary operator approval/review of a draft artifact remains part of the
    workflow, but it is not itself an unresolved issue and must not create an
    active collaboration question merely because the artifact exists.
    """

    requests: list[str] = []

    for conflict in packet.detected_conflicts:
        requests.append(f"Resolve conflict/risk before final approval: {conflict}")

    for gap in packet.detected_gaps:
        requests.append(f"Fill detected gap before final approval: {gap}")

    for question in packet.detected_open_questions:
        requests.append(f"Answer open question before final approval: {question}")

    return _dedupe_strings(requests)


def build_parent_synthesis_artifact_from_packet(
    *,
    packet: ParentSynthesisPacket,
    artifact_id: Optional[str] = None,
    operator_approval_ref: Optional[str] = None,
    provider_run_ref: Optional[str] = None,
    created_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ParentSynthesisArtifact:
    """
    Build a draft parent synthesis artifact from a ParentSynthesisPacket.

    V5.7.4 intentionally creates a draft artifact only:
    - does not attach it to ObjectiveTree
    - does not approve it
    - does not create RuntimeTasks
    - does not call AI
    - does not mutate RuntimeTopology

    Later V5.7 slices can replace or augment this deterministic draft builder
    with provider-backed synthesis while preserving the same artifact contract.
    """

    artifact_metadata = dict(metadata or {})
    artifact_metadata.update(
        {
            "upward_synthesis_version": PARENT_SYNTHESIS_ARTIFACT_VERSION,
            "source_synthesis_packet_id": packet.synthesis_packet_id,
            "source_packet_status": packet.status,
            "draft_only": True,
            "attached_to_objective_tree": False,
            "requires_operator_approval": True,
        }
    )

    revision_requests = _revision_requests_from_packet(packet)

    recommended_next_actions = [
        "Review the draft parent synthesis artifact.",
        "Resolve revision requests and open questions.",
        "Approve the artifact before attachment in a later V5.7 slice.",
        "Attach only to the selected parent ObjectiveTree node after approval.",
    ]

    return ParentSynthesisArtifact(
        artifact_id=(
            _clean_text(artifact_id)
            or _make_parent_synthesis_artifact_id(packet.selected_parent_node_id)
        ),
        owner_objective_node_id=packet.selected_parent_node_id,
        artifact_type=packet.recommended_synthesis_artifact_type,
        title=f"{packet.selected_parent_label} — {packet.recommended_synthesis_artifact_type}",
        integrated_summary=_build_integrated_summary_from_packet(packet),
        accepted_facts=_accepted_facts_from_packet(packet),
        resolved_conflicts=[],
        unresolved_questions=list(packet.detected_open_questions),
        revision_requests=revision_requests,
        recommended_next_actions=recommended_next_actions,
        source_child_packet_refs=list(packet.child_packet_refs),
        operator_approval_ref=_clean_text(operator_approval_ref) or None,
        created_at=_clean_text(created_at) or _utc_now_iso(),
        provider_run_ref=_clean_text(provider_run_ref) or None,
        metadata=artifact_metadata,
    )


def validate_parent_synthesis_artifact(
    artifact: ParentSynthesisArtifact,
) -> ParentSynthesisArtifactValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(artifact.artifact_id):
        blocking_flags.append("missing_artifact_id")

    if not _clean_text(artifact.owner_objective_node_id):
        blocking_flags.append("missing_owner_objective_node_id")

    if not _clean_text(artifact.artifact_type):
        blocking_flags.append("missing_artifact_type")

    if not _clean_text(artifact.title):
        warning_flags.append("missing_title")

    if not _clean_text(artifact.integrated_summary):
        blocking_flags.append("missing_integrated_summary")

    if not artifact.source_child_packet_refs:
        blocking_flags.append("missing_source_child_packet_refs")

    if not artifact.accepted_facts:
        warning_flags.append("missing_accepted_facts")

    if artifact.unresolved_questions:
        warning_flags.append("artifact_has_unresolved_questions")

    if artifact.revision_requests:
        warning_flags.append("artifact_has_revision_requests")

    if not _clean_text(artifact.operator_approval_ref):
        warning_flags.append("missing_operator_approval_ref")

    if not _clean_text(artifact.provider_run_ref):
        warning_flags.append("missing_provider_run_ref")

    return ParentSynthesisArtifactValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_parent_synthesis_artifact_preview(
    artifact: ParentSynthesisArtifact,
) -> str:
    lines = [
        "PARENT SYNTHESIS ARTIFACT DRAFT",
        "===============================",
        f"Version: {PARENT_SYNTHESIS_ARTIFACT_VERSION}",
        f"Artifact ID: {artifact.artifact_id}",
        f"Owner Objective Node ID: {artifact.owner_objective_node_id}",
        f"Artifact Type: {artifact.artifact_type}",
        f"Title: {artifact.title}",
        "",
        "Integrated Summary:",
        artifact.integrated_summary or "(none)",
        "",
    ]

    if artifact.accepted_facts:
        lines.append("Accepted Facts:")
        for fact in artifact.accepted_facts:
            lines.append(f"- {fact}")
        lines.append("")

    if artifact.resolved_conflicts:
        lines.append("Resolved Conflicts:")
        for conflict in artifact.resolved_conflicts:
            lines.append(f"- {conflict}")
        lines.append("")

    if artifact.unresolved_questions:
        lines.append("Unresolved Questions:")
        for question in artifact.unresolved_questions:
            lines.append(f"- {question}")
        lines.append("")

    if artifact.revision_requests:
        lines.append("Revision Requests:")
        for request in artifact.revision_requests:
            lines.append(f"- {request}")
        lines.append("")

    if artifact.recommended_next_actions:
        lines.append("Recommended Next Actions:")
        for action in artifact.recommended_next_actions:
            lines.append(f"- {action}")
        lines.append("")

    lines.append("Source Child Packet Refs:")
    if artifact.source_child_packet_refs:
        for ref in artifact.source_child_packet_refs:
            lines.append(f"- {ref}")
    else:
        lines.append("- (none)")

    return "\n".join(lines).rstrip()


def parent_synthesis_artifact_is_reviewable(
    artifact: ParentSynthesisArtifact,
) -> bool:
    validation = validate_parent_synthesis_artifact(artifact)

    return validation.is_valid and not validation.blocking_flags


def _unique_preserve_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []

    for value in values:
        text = _clean_text(value)

        if not text:
            continue

        if text in seen:
            continue

        seen.add(text)
        result.append(text)

    return result


def _artifact_attachment_payload(
    *,
    artifact: ParentSynthesisArtifact,
    objective_node_id: str,
    objective_node_label: str,
    operator_approval_ref: str,
    attached_at: str,
    notes: str = "",
) -> dict[str, Any]:
    return {
        "attachment_version": PARENT_SYNTHESIS_ARTIFACT_ATTACHMENT_VERSION,
        "artifact_id": artifact.artifact_id,
        "artifact_type": artifact.artifact_type,
        "title": artifact.title,
        "owner_objective_node_id": artifact.owner_objective_node_id,
        "attached_objective_node_id": objective_node_id,
        "attached_objective_node_label": objective_node_label,
        "operator_approval_ref": operator_approval_ref,
        "attached_at": attached_at,
        "source_child_packet_refs": list(artifact.source_child_packet_refs),
        "source_synthesis_packet_id": artifact.metadata.get(
            "source_synthesis_packet_id",
            "",
        ),
        "artifact": artifact.to_dict(),
        "notes": _clean_text(notes),
    }


def attach_parent_synthesis_artifact_to_objective_node(
    *,
    tree,
    objective_node_id: str,
    artifact: ParentSynthesisArtifact,
    operator_approval_ref: str,
    notes: str = "",
    attached_at: Optional[str] = None,
) -> ParentSynthesisArtifactAttachmentResult:
    """
    V5.7.5 attach an approved parent synthesis artifact to one ObjectiveTree node.

    This is the first upward-synthesis write-back path.

    Boundary:
    - mutates only the selected ObjectiveTreeNode.metadata payload
    - does not create ObjectiveTree nodes
    - does not mutate ObjectiveTree shape
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not run AI
    - does not synthesize
    - does not attach to unrelated branches
    """

    cleaned_node_id = _clean_text(objective_node_id)
    cleaned_approval_ref = _clean_text(operator_approval_ref)
    attached_time = _clean_text(attached_at) or _utc_now_iso()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if not cleaned_node_id:
        blocking_flags.append("missing_objective_node_id")

    if not cleaned_approval_ref:
        blocking_flags.append("missing_operator_approval_ref")

    if artifact is None:
        blocking_flags.append("missing_parent_synthesis_artifact")

    if blocking_flags:
        return ParentSynthesisArtifactAttachmentResult(
            attached=False,
            message="Cannot attach parent synthesis artifact.",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            artifact_id=getattr(artifact, "artifact_id", "") if artifact is not None else "",
            metadata_key=PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
            operator_approval_ref=cleaned_approval_ref,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            attached_at=attached_time,
        )

    if cleaned_node_id not in getattr(tree, "nodes_by_id", {}):
        blocking_flags.append("selected_objective_node_missing")

    if artifact.owner_objective_node_id != cleaned_node_id:
        blocking_flags.append("artifact_owner_objective_node_mismatch")

    artifact_validation = validate_parent_synthesis_artifact(artifact)

    for blocking in artifact_validation.blocking_flags:
        blocking_flags.append(f"artifact_validation:{blocking}")

    for warning in artifact_validation.warning_flags:
        if warning in {
            "missing_operator_approval_ref",
            "missing_provider_run_ref",
        }:
            continue

        warning_flags.append(f"artifact_validation:{warning}")

    if blocking_flags:
        return ParentSynthesisArtifactAttachmentResult(
            attached=False,
            message="Cannot attach parent synthesis artifact.",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            artifact_id=artifact.artifact_id,
            metadata_key=PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
            operator_approval_ref=cleaned_approval_ref,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            attached_at=attached_time,
        )

    node = tree.get_node(cleaned_node_id)
    node_label = getattr(node, "label", "") or cleaned_node_id

    if not isinstance(getattr(node, "metadata", None), dict):
        node.metadata = {}

    existing_attachments = node.metadata.get(
        PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
        [],
    )

    if not isinstance(existing_attachments, list):
        existing_attachments = []
        warning_flags.append("replaced_malformed_existing_artifact_metadata")

    previous_count = len(existing_attachments)
    existing_attachments = [
        attachment
        for attachment in existing_attachments
        if not (
            isinstance(attachment, dict)
            and attachment.get("artifact_id") == artifact.artifact_id
        )
    ]

    if len(existing_attachments) != previous_count:
        warning_flags.append("replaced_existing_artifact_attachment")

    payload = _artifact_attachment_payload(
        artifact=artifact,
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        operator_approval_ref=cleaned_approval_ref,
        attached_at=attached_time,
        notes=notes,
    )

    updated_attachments = existing_attachments + [payload]

    node.metadata[PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY] = updated_attachments
    node.metadata[PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY] = payload

    objective_metadata = node.metadata.get(OBJECTIVE_TREE_METADATA_KEY)

    if isinstance(objective_metadata, dict):
        existing_refs = list(objective_metadata.get("linked_artifact_refs", []) or [])
        objective_metadata["linked_artifact_refs"] = _unique_preserve_order(
            existing_refs + [artifact.artifact_id]
        )
        node.metadata[OBJECTIVE_TREE_METADATA_KEY] = objective_metadata

    attached_refs = [
        attachment.get("artifact_id", "")
        for attachment in updated_attachments
        if isinstance(attachment, dict)
    ]

    return ParentSynthesisArtifactAttachmentResult(
        attached=True,
        message=(
            f"Attached parent synthesis artifact {artifact.artifact_id} "
            f"to ObjectiveTree node {node_label}."
        ),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        artifact_id=artifact.artifact_id,
        metadata_key=PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
        operator_approval_ref=cleaned_approval_ref,
        attached_artifact_refs=_unique_preserve_order(attached_refs),
        warning_flags=warning_flags,
        blocking_flags=[],
        attached_at=attached_time,
    )


def format_parent_synthesis_artifact_attachment_result(
    result: ParentSynthesisArtifactAttachmentResult,
) -> str:
    lines = [
        "PARENT SYNTHESIS ARTIFACT ATTACHMENT",
        "====================================",
        f"Version: {PARENT_SYNTHESIS_ARTIFACT_ATTACHMENT_VERSION}",
        f"Attached: {result.attached}",
        f"Message: {result.message}",
        f"Objective Node: {result.objective_node_label}",
        f"Objective Node ID: {result.objective_node_id}",
        f"Artifact ID: {result.artifact_id}",
        f"Metadata Key: {result.metadata_key}",
        f"Operator Approval Ref: {result.operator_approval_ref}",
        f"Attached At: {result.attached_at}",
        "",
        "Attached Artifact Refs:",
    ]

    if result.attached_artifact_refs:
        for ref in result.attached_artifact_refs:
            lines.append(f"- {ref}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)


def _make_parent_synthesis_review_item_id(
    *,
    artifact_id: str,
    item_type: str,
    index: int,
) -> str:
    safe_artifact = _clean_text(artifact_id) or "unknown_artifact"
    safe_type = _clean_text(item_type) or "review_item"
    return f"review_item_{safe_type}_{safe_artifact}_{index + 1}"


def _build_parent_synthesis_review_item(
    *,
    artifact: ParentSynthesisArtifact,
    item_type: str,
    source_field: str,
    prompt: str,
    reason: str,
    index: int,
    priority: str = "normal",
    status: str = PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    metadata: Optional[dict[str, Any]] = None,
) -> ParentSynthesisReviewItem:
    cleaned_type = _clean_text(item_type)

    if cleaned_type not in VALID_PARENT_SYNTHESIS_REVIEW_ITEM_TYPES:
        cleaned_type = PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST

    cleaned_status = _clean_text(status)

    if cleaned_status not in VALID_PARENT_SYNTHESIS_REVIEW_ITEM_STATUSES:
        cleaned_status = PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN

    return ParentSynthesisReviewItem(
        review_item_id=_make_parent_synthesis_review_item_id(
            artifact_id=artifact.artifact_id,
            item_type=cleaned_type,
            index=index,
        ),
        item_type=cleaned_type,
        status=cleaned_status,
        owner_objective_node_id=artifact.owner_objective_node_id,
        source_artifact_id=artifact.artifact_id,
        source_field=_clean_text(source_field),
        prompt=_clean_text(prompt),
        reason=_clean_text(reason),
        priority=_clean_text(priority) or "normal",
        created_at=_utc_now_iso(),
        metadata=dict(metadata or {}),
    )

def _normalize_review_text(value: Any) -> str:
    return " ".join(_clean_text(value).lower().split())


def _strip_known_review_prefix(value: str, prefix: str) -> str:
    text = _clean_text(value)

    if text.lower().startswith(prefix.lower()):
        return _clean_text(text[len(prefix):])

    return text


def _open_question_text_from_revision_request(value: str) -> str:
    return _strip_known_review_prefix(
        value,
        "Answer open question before final approval:",
    )


def _conflict_text_from_revision_request(value: str) -> str:
    return _strip_known_review_prefix(
        value,
        "Resolve conflict/risk before final approval:",
    )


def _review_item_child_label(prompt: str) -> str:
    text = _clean_text(prompt)

    text = _strip_known_review_prefix(
        text,
        "Resolve conflict/risk before final approval:",
    )
    text = _strip_known_review_prefix(
        text,
        "Answer open question before final approval:",
    )

    if ":" not in text:
        return "General"

    return _clean_text(text.split(":", 1)[0]) or "General"


def _review_item_kind_label(item_type: str) -> str:
    if item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION:
        return "Open Questions"

    if item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK:
        return "Conflicts / Risks"

    if item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST:
        return "Revision Requests"

    return "Other Review Items"


def summarize_parent_synthesis_review_items(
    review_items: list[ParentSynthesisReviewItem],
) -> dict[str, Any]:
    summary = {
        "summary_version": PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION,
        "total_review_items": len(review_items),
        "open_item_count": len(
            [
                item
                for item in review_items
                if item.status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN
            ]
        ),
        "open_question_count": 0,
        "conflict_or_risk_count": 0,
        "revision_request_count": 0,
        "child_source_count": 0,
        "child_sources": [],
        "items_by_child": {},
    }

    child_order: list[str] = []

    for item in review_items:
        child_label = _review_item_child_label(item.prompt)

        if child_label not in child_order:
            child_order.append(child_label)

        child_summary = summary["items_by_child"].setdefault(
            child_label,
            {
                "open_question_count": 0,
                "conflict_or_risk_count": 0,
                "revision_request_count": 0,
                "total_review_items": 0,
            },
        )

        child_summary["total_review_items"] += 1

        if item.item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION:
            summary["open_question_count"] += 1
            child_summary["open_question_count"] += 1
        elif item.item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK:
            summary["conflict_or_risk_count"] += 1
            child_summary["conflict_or_risk_count"] += 1
        elif item.item_type == PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST:
            summary["revision_request_count"] += 1
            child_summary["revision_request_count"] += 1

    summary["child_sources"] = child_order
    summary["child_source_count"] = len(child_order)

    return summary

def summarize_parent_synthesis_review_item_statuses(
    review_items: list[ParentSynthesisReviewItem],
) -> dict[str, Any]:
    """
    V5.9.5 summarize review item statuses.

    Status model only:
    - does not answer questions
    - does not start revision loops
    - does not mutate ObjectiveTree by itself
    """

    status_counts = {
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN: 0,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED: 0,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED: 0,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED: 0,
        PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED: 0,
    }

    for item in review_items:
        status = _clean_text(getattr(item, "status", ""))

        if status not in status_counts:
            status = PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN

        status_counts[status] += 1

    return {
        "status_model_version": PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
        "total_review_items": len(review_items),
        "status_counts": status_counts,
        "open_item_count": status_counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN],
        "resolved_item_count": status_counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED],
        "deferred_item_count": status_counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED],
        "ignored_item_count": status_counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED],
        "revision_requested_item_count": status_counts[
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED
        ],
    }


def update_parent_synthesis_review_item_status(
    item: ParentSynthesisReviewItem,
    *,
    new_status: str,
    operator_status_ref: str,
    reason: str = "",
    updated_at: Optional[str] = None,
) -> ParentSynthesisReviewItem:
    """
    V5.9.5 update one review item status.

    Explicit operator status action only:
    - does not answer the item
    - does not regenerate child output
    - does not start revision loops
    - does not mutate ObjectiveTree by itself
    """

    if item is None:
        raise ValueError("Cannot update missing review item.")

    cleaned_status = _clean_text(new_status)
    cleaned_ref = _clean_text(operator_status_ref)
    cleaned_reason = _clean_text(reason)
    update_time = _clean_text(updated_at) or _utc_now_iso()

    if cleaned_status not in VALID_PARENT_SYNTHESIS_REVIEW_ITEM_STATUSES:
        raise ValueError(f"Unsupported review item status: {new_status}")

    if not cleaned_ref:
        raise ValueError("Cannot update review item status without operator_status_ref.")

    metadata = dict(item.metadata or {})
    history = list(
        metadata.get(PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY, [])
        or []
    )

    history.append(
        {
            "status_model_version": PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
            "review_item_id": item.review_item_id,
            "previous_status": item.status,
            "new_status": cleaned_status,
            "operator_status_ref": cleaned_ref,
            "reason": cleaned_reason,
            "updated_at": update_time,
            "operator_controlled": True,
            "automatic_revision_loop": False,
            "automation_allowed": False,
        }
    )

    metadata[PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY] = history
    metadata["latest_review_item_status_update"] = history[-1]

    return replace(
        item,
        status=cleaned_status,
        metadata=metadata,
    )


def update_parent_synthesis_review_capture_item_status(
    result: ParentSynthesisReviewCaptureResult,
    *,
    review_item_id: str,
    new_status: str,
    operator_status_ref: str,
    reason: str = "",
    updated_at: Optional[str] = None,
) -> ParentSynthesisReviewCaptureResult:
    """
    V5.9.5 update one item inside a captured review result.

    Returns a new ParentSynthesisReviewCaptureResult with recalculated
    open_item_count. Does not mutate ObjectiveTree by itself.
    """

    if result is None:
        raise ValueError("Cannot update missing review capture result.")

    cleaned_item_id = _clean_text(review_item_id)

    if not cleaned_item_id:
        raise ValueError("Cannot update review item status without review_item_id.")

    updated_items: list[ParentSynthesisReviewItem] = []
    matched = False

    for item in result.review_items:
        if item.review_item_id == cleaned_item_id:
            updated_items.append(
                update_parent_synthesis_review_item_status(
                    item,
                    new_status=new_status,
                    operator_status_ref=operator_status_ref,
                    reason=reason,
                    updated_at=updated_at,
                )
            )
            matched = True
        else:
            updated_items.append(item)

    if not matched:
        raise ValueError(f"No review item found: {cleaned_item_id}")

    status_summary = summarize_parent_synthesis_review_item_statuses(updated_items)

    return replace(
        result,
        message=(
            f"Updated review item {cleaned_item_id} to "
            f"{_clean_text(new_status)}."
        ),
        review_item_count=len(updated_items),
        open_item_count=status_summary["open_item_count"],
        review_items=updated_items,
    )


def first_parent_synthesis_review_item_id_with_status(
    result: ParentSynthesisReviewCaptureResult,
    *,
    status: str = PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
) -> str:
    if result is None:
        return ""

    cleaned_status = _clean_text(status)

    for item in result.review_items:
        if item.status == cleaned_status:
            return item.review_item_id

    return ""


def format_parent_synthesis_review_status_summary(
    review_items: list[ParentSynthesisReviewItem],
) -> str:
    summary = summarize_parent_synthesis_review_item_statuses(review_items)
    counts = summary["status_counts"]

    return "\n".join(
        [
            "Review Item Status Summary:",
            f"- Open: {counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN]}",
            f"- Resolved: {counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED]}",
            f"- Deferred: {counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED]}",
            f"- Ignored: {counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED]}",
            f"- Revision Requested: {counts[PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED]}",
        ]
    )

def build_parent_synthesis_review_items_from_artifact(
    artifact: ParentSynthesisArtifact,
) -> list[ParentSynthesisReviewItem]:
    """
    V5.7.6 / V5.8.8 extract human review items from a parent synthesis artifact.

    V5.7.6:
    - captured unresolved questions
    - captured revision requests
    - captured conflict/risk revision requests

    V5.8.8 cleanup:
    - keeps unresolved questions as open_question items
    - keeps conflict/risk requests as conflict_or_risk items
    - skips duplicate "Answer open question..." revision requests when they
      merely wrap an already captured open question
    - preserves true revision requests when they are not duplicate question wrappers

    This does not automate answers or start revision loops.
    """

    review_items: list[ParentSynthesisReviewItem] = []
    index = 0

    normalized_open_questions: set[str] = set()

    for question in artifact.unresolved_questions:
        cleaned_question = _clean_text(question)

        if not cleaned_question:
            continue

        normalized_open_questions.add(_normalize_review_text(cleaned_question))

        review_items.append(
            _build_parent_synthesis_review_item(
                artifact=artifact,
                item_type=PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_OPEN_QUESTION,
                source_field="unresolved_questions",
                prompt=cleaned_question,
                reason="Unresolved synthesis question requires operator review.",
                index=index,
                priority="high",
                metadata={
                    "requires_human_answer": True,
                    "automation_allowed": False,
                    "review_cleanup_version": (
                        PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION
                    ),
                },
            )
        )
        index += 1

    for request in artifact.revision_requests:
        cleaned_request = _clean_text(request)

        if not cleaned_request:
            continue

        lowered = cleaned_request.lower()

        open_question_text = _open_question_text_from_revision_request(
            cleaned_request
        )
        normalized_wrapped_question = _normalize_review_text(open_question_text)

        if (
            lowered.startswith("answer open question before final approval:")
            and normalized_wrapped_question in normalized_open_questions
        ):
            continue

        request_type = PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_REVISION_REQUEST
        priority = "normal"
        reason = "Revision request requires operator review before final approval."
        prompt = cleaned_request
        metadata = {
            "requires_human_review": True,
            "automation_allowed": False,
            "review_cleanup_version": PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION,
        }

        if "conflict" in lowered or "risk" in lowered:
            request_type = PARENT_SYNTHESIS_REVIEW_ITEM_TYPE_CONFLICT_OR_RISK
            priority = "high"
            reason = "Detected conflict/risk requires operator judgment."
            prompt = cleaned_request
            metadata["requires_operator_judgment"] = True

        review_items.append(
            _build_parent_synthesis_review_item(
                artifact=artifact,
                item_type=request_type,
                source_field="revision_requests",
                prompt=prompt,
                reason=reason,
                index=index,
                priority=priority,
                metadata=metadata,
            )
        )
        index += 1

    return review_items


def capture_parent_synthesis_review_items_on_attached_artifact(
    *,
    tree,
    objective_node_id: str,
    artifact: ParentSynthesisArtifact,
    review_items: list[ParentSynthesisReviewItem],
    operator_capture_ref: str,
    captured_at: Optional[str] = None,
) -> ParentSynthesisReviewCaptureResult:
    """
    V5.7.6 capture review items on an already-attached synthesis artifact.

    Boundary:
    - mutates only selected ObjectiveTreeNode.metadata
    - requires artifact to already be attached to the selected node
    - does not answer questions
    - does not start revision loops
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    """

    cleaned_node_id = _clean_text(objective_node_id)
    cleaned_capture_ref = _clean_text(operator_capture_ref)
    captured_time = _clean_text(captured_at) or _utc_now_iso()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if not cleaned_node_id:
        blocking_flags.append("missing_objective_node_id")

    if artifact is None:
        blocking_flags.append("missing_parent_synthesis_artifact")

    if not cleaned_capture_ref:
        blocking_flags.append("missing_operator_capture_ref")

    if not review_items:
        warning_flags.append("no_review_items_to_capture")

    if blocking_flags:
        return ParentSynthesisReviewCaptureResult(
            captured=False,
            message="Cannot capture parent synthesis review items.",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            artifact_id=getattr(artifact, "artifact_id", "") if artifact is not None else "",
            operator_capture_ref=cleaned_capture_ref,
            review_item_count=0,
            open_item_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            captured_at=captured_time,
        )

    if cleaned_node_id not in getattr(tree, "nodes_by_id", {}):
        blocking_flags.append("selected_objective_node_missing")

    if artifact.owner_objective_node_id != cleaned_node_id:
        blocking_flags.append("artifact_owner_objective_node_mismatch")

    if blocking_flags:
        return ParentSynthesisReviewCaptureResult(
            captured=False,
            message="Cannot capture parent synthesis review items.",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            artifact_id=artifact.artifact_id,
            operator_capture_ref=cleaned_capture_ref,
            review_item_count=0,
            open_item_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            captured_at=captured_time,
        )

    node = tree.get_node(cleaned_node_id)
    node_label = getattr(node, "label", "") or cleaned_node_id

    if not isinstance(getattr(node, "metadata", None), dict):
        node.metadata = {}

    attachments = node.metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

    if not isinstance(attachments, list):
        attachments = []
        blocking_flags.append("missing_or_malformed_artifact_attachments")

    matching_attachment = None

    for attachment in attachments:
        if (
            isinstance(attachment, dict)
            and attachment.get("artifact_id") == artifact.artifact_id
        ):
            matching_attachment = attachment
            break

    if matching_attachment is None:
        blocking_flags.append("attached_artifact_not_found")

    if blocking_flags:
        return ParentSynthesisReviewCaptureResult(
            captured=False,
            message="Cannot capture parent synthesis review items.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            artifact_id=artifact.artifact_id,
            operator_capture_ref=cleaned_capture_ref,
            review_item_count=0,
            open_item_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            captured_at=captured_time,
        )

    open_items = [
        item
        for item in review_items
        if item.status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN
    ]

    review_summary = summarize_parent_synthesis_review_items(review_items)
    status_summary = summarize_parent_synthesis_review_item_statuses(review_items)

    capture_payload = {
        "capture_version": PARENT_SYNTHESIS_REVIEW_CAPTURE_VERSION,
        "cleanup_version": PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION,
        "artifact_id": artifact.artifact_id,
        "objective_node_id": cleaned_node_id,
        "objective_node_label": node_label,
        "operator_capture_ref": cleaned_capture_ref,
        "captured_at": captured_time,
        "review_item_count": len(review_items),
        "open_item_count": len(open_items),
        "review_items": [item.to_dict() for item in review_items],
        "review_summary": review_summary,
        "status_summary": status_summary,
        "automation_allowed": False,
        "revision_loop_started": False,
    }

    matching_attachment["review_capture"] = capture_payload

    attached_artifact = matching_attachment.get("artifact")

    if isinstance(attached_artifact, dict):
        artifact_metadata = dict(attached_artifact.get("metadata", {}) or {})
        artifact_metadata["review_capture"] = capture_payload
        attached_artifact["metadata"] = artifact_metadata
        matching_attachment["artifact"] = attached_artifact

    node.metadata[PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY] = capture_payload

    return ParentSynthesisReviewCaptureResult(
        captured=True,
        message=(
            f"Captured {len(review_items)} synthesis review item(s) for "
            f"artifact {artifact.artifact_id} on ObjectiveTree node {node_label}."
        ),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        artifact_id=artifact.artifact_id,
        operator_capture_ref=cleaned_capture_ref,
        review_item_count=len(review_items),
        open_item_count=len(open_items),
        review_items=list(review_items),
        warning_flags=warning_flags,
        blocking_flags=[],
        captured_at=captured_time,
    )


def format_parent_synthesis_review_capture_result(
    result: ParentSynthesisReviewCaptureResult,
) -> str:
    summary = summarize_parent_synthesis_review_items(result.review_items)

    lines = [
        "PARENT SYNTHESIS REVIEW CAPTURE",
        "===============================",
        f"Version: {PARENT_SYNTHESIS_REVIEW_CAPTURE_VERSION}",
        f"Cleanup: {PARENT_SYNTHESIS_REVIEW_CAPTURE_CLEANUP_VERSION}",
        f"Status Model: {PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION}",
        f"Captured: {result.captured}",
        f"Message: {result.message}",
        f"Objective Node: {result.objective_node_label}",
        f"Objective Node ID: {result.objective_node_id}",
        f"Artifact ID: {result.artifact_id}",
        f"Operator Capture Ref: {result.operator_capture_ref}",
        f"Review Items: {result.review_item_count}",
        f"Open Items: {result.open_item_count}",
        f"Captured At: {result.captured_at}",
        "",
        "Review Summary:",
        f"- Child Sources Reviewed: {summary['child_source_count']}",
        f"- Open Questions: {summary['open_question_count']}",
        f"- Conflicts / Risks: {summary['conflict_or_risk_count']}",
        f"- Revision Requests: {summary['revision_request_count']}",
        "",
        format_parent_synthesis_review_status_summary(result.review_items),
        "",
        "Review Items:",
    ]

    if result.review_items:
        current_child = None
        current_kind = None

        for item in result.review_items:
            child_label = _review_item_child_label(item.prompt)
            kind_label = _review_item_kind_label(item.item_type)

            if child_label != current_child:
                current_child = child_label
                current_kind = None
                lines.extend(
                    [
                        "",
                        f"{child_label}",
                        "-" * len(child_label),
                    ]
                )

            if kind_label != current_kind:
                current_kind = kind_label
                lines.append(f"{kind_label}:")

            lines.append(f"- [{item.status}] {item.prompt}")
            lines.append(f"  Review Item ID: {item.review_item_id}")
            lines.append(f"  Reason: {item.reason}")
            lines.append(f"  Priority: {item.priority}")

            status_history = dict(item.metadata or {}).get(
                PARENT_SYNTHESIS_REVIEW_STATUS_HISTORY_METADATA_KEY,
                [],
            )

            if status_history:
                latest_status = status_history[-1]
                lines.append(
                    "  Latest Status Update: "
                    f"{latest_status.get('previous_status')} -> "
                    f"{latest_status.get('new_status')} "
                    f"({latest_status.get('reason') or 'no reason'})"
                )
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)


def parent_synthesis_review_capture_has_open_items(
    result: ParentSynthesisReviewCaptureResult,
) -> bool:
    return result.captured and result.open_item_count > 0


def _make_child_output_source_id(child_objective_node_id: str) -> str:
    safe_child = _clean_text(child_objective_node_id) or "unknown_child"
    return f"child_output_source_{safe_child}_{uuid4().hex[:12]}"


def build_child_output_source_from_generated_content(
    *,
    child_objective_node_id: str,
    parent_objective_node_id: str,
    child_label: str,
    child_structural_role: str,
    objective_answered: str,
    generated_content: str,
    parent_ready_summary: str,
    artifact_ref: Optional[str] = None,
    key_decisions: Optional[list[Any]] = None,
    assumptions: Optional[list[Any]] = None,
    open_questions: Optional[list[Any]] = None,
    conflicts_or_risks: Optional[list[Any]] = None,
    reusable_context: Optional[list[Any]] = None,
    provider_name: str = "",
    provider_run_ref: Optional[str] = None,
    generation_prompt_ref: Optional[str] = None,
    acceptance_status: str = CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    operator_acceptance_ref: Optional[str] = None,
    accepted_at: Optional[str] = None,
    source_id: Optional[str] = None,
    created_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ChildOutputSource:
    """
    V5.8.1 build a child output source from generated child content.

    This contract represents real/generated child output before and after
    operator acceptance.

    Boundary:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not attach artifacts
    - does not synthesize parent output
    """

    cleaned_child_id = _clean_text(child_objective_node_id)
    cleaned_status = (
        _clean_text(acceptance_status)
        or CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
    )

    if cleaned_status not in VALID_CHILD_OUTPUT_ACCEPTANCE_STATUSES:
        cleaned_status = CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED

    cleaned_acceptance_ref = _clean_text(operator_acceptance_ref) or None

    if (
        cleaned_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        and _clean_text(accepted_at)
    ):
        resolved_accepted_at = _clean_text(accepted_at)
    elif cleaned_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED:
        resolved_accepted_at = _utc_now_iso()
    else:
        resolved_accepted_at = ""

    return ChildOutputSource(
        source_id=(
            _clean_text(source_id)
            or _make_child_output_source_id(cleaned_child_id)
        ),
        child_objective_node_id=cleaned_child_id,
        parent_objective_node_id=_clean_text(parent_objective_node_id),
        child_label=_clean_text(child_label),
        child_structural_role=_clean_text(child_structural_role),
        objective_answered=_clean_text(objective_answered),
        generated_content=_clean_text(generated_content),
        parent_ready_summary=_clean_text(parent_ready_summary),
        artifact_ref=_clean_text(artifact_ref) or None,
        key_decisions=_clean_string_list(key_decisions),
        assumptions=_clean_string_list(assumptions),
        open_questions=_clean_string_list(open_questions),
        conflicts_or_risks=_clean_string_list(conflicts_or_risks),
        reusable_context=_clean_string_list(reusable_context),
        provider_name=_clean_text(provider_name),
        provider_run_ref=_clean_text(provider_run_ref) or None,
        generation_prompt_ref=_clean_text(generation_prompt_ref) or None,
        acceptance_status=cleaned_status,
        operator_acceptance_ref=cleaned_acceptance_ref,
        accepted_at=resolved_accepted_at,
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata=dict(metadata or {}),
    )


def validate_child_output_source(
    source: ChildOutputSource,
) -> ChildOutputSourceValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not _clean_text(source.source_id):
        blocking_flags.append("missing_source_id")

    if not _clean_text(source.child_objective_node_id):
        blocking_flags.append("missing_child_objective_node_id")

    if not _clean_text(source.parent_objective_node_id):
        blocking_flags.append("missing_parent_objective_node_id")

    if not _clean_text(source.child_label):
        warning_flags.append("missing_child_label")

    if not _clean_text(source.child_structural_role):
        warning_flags.append("missing_child_structural_role")

    if not _clean_text(source.objective_answered):
        warning_flags.append("missing_objective_answered")

    if not _clean_text(source.generated_content):
        blocking_flags.append("missing_generated_content")

    if not _clean_text(source.parent_ready_summary):
        blocking_flags.append("missing_parent_ready_summary")

    if source.acceptance_status not in VALID_CHILD_OUTPUT_ACCEPTANCE_STATUSES:
        blocking_flags.append("invalid_acceptance_status")

    if source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED:
        warning_flags.append("child_output_not_yet_accepted")

    if source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED:
        warning_flags.append("child_output_rejected")

    if source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED:
        if not _clean_text(source.operator_acceptance_ref):
            blocking_flags.append("accepted_child_output_missing_operator_acceptance_ref")

        if not _clean_text(source.accepted_at):
            blocking_flags.append("accepted_child_output_missing_accepted_at")

    if not _clean_text(source.provider_name):
        warning_flags.append("missing_provider_name")

    if not _clean_text(source.provider_run_ref):
        warning_flags.append("missing_provider_run_ref")

    return ChildOutputSourceValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def child_output_source_is_synthesis_ready(source: ChildOutputSource) -> bool:
    validation = validate_child_output_source(source)

    return (
        validation.is_valid
        and source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        and not validation.blocking_flags
    )


def child_output_source_to_v5_7_upward_source_metadata(
    source: ChildOutputSource,
) -> dict[str, Any]:
    """
    Convert a V5.8 child-output source into V5.7-compatible upward source metadata.

    This is the bridge shape currently read by:
    - ui_shell._get_v5_7_upward_output_source_metadata
    - ui_shell._build_preview_upward_packets_for_selected_parent

    Not synthesis-ready sources are still representable, but they remain partial.
    Later V5.8 gates will decide whether parent synthesis can proceed.
    """

    synthesis_ready = child_output_source_is_synthesis_ready(source)

    return {
        "source_version": CHILD_OUTPUT_SOURCE_CONTRACT_VERSION,
        "source_kind": "accepted_child_output_source"
        if synthesis_ready
        else "unaccepted_child_output_source",
        "child_output_source_id": source.source_id,
        "child_objective_node_id": source.child_objective_node_id,
        "parent_objective_node_id": source.parent_objective_node_id,
        "child_label": source.child_label,
        "objective_answered": source.objective_answered,
        "artifact_text": source.generated_content,
        "artifact_ref": source.artifact_ref,
        "parent_ready_summary": source.parent_ready_summary,
        "key_decisions": list(source.key_decisions),
        "assumptions": list(source.assumptions),
        "open_questions": list(source.open_questions),
        "conflicts_or_risks": list(source.conflicts_or_risks),
        "reusable_context": list(source.reusable_context),
        "completeness_status": (
            UPWARD_COMPLETENESS_PARENT_READY
            if synthesis_ready
            else UPWARD_COMPLETENESS_PARTIAL
        ),
        "suggested_parent_use": (
            f"Use accepted child output from {source.child_label} as parent synthesis material."
            if synthesis_ready
            else f"Do not use {source.child_label} for final parent synthesis until accepted."
        ),
        "source_run_ref": source.provider_run_ref
        or source.generation_prompt_ref
        or source.source_id,
        "provider_name": source.provider_name,
        "provider_run_ref": source.provider_run_ref,
        "generation_prompt_ref": source.generation_prompt_ref,
        "acceptance_status": source.acceptance_status,
        "operator_acceptance_ref": source.operator_acceptance_ref,
        "accepted_at": source.accepted_at,
        "synthesis_ready": synthesis_ready,
        "metadata": dict(source.metadata),
    }


def format_child_output_source_summary(source: ChildOutputSource) -> str:
    validation = validate_child_output_source(source)
    synthesis_ready = child_output_source_is_synthesis_ready(source)

    lines = [
        "CHILD OUTPUT SOURCE",
        "===================",
        f"Version: {CHILD_OUTPUT_SOURCE_CONTRACT_VERSION}",
        f"Source ID: {source.source_id}",
        f"Child: {source.child_label}",
        f"Child Node ID: {source.child_objective_node_id}",
        f"Parent Node ID: {source.parent_objective_node_id}",
        f"Role: {source.child_structural_role}",
        f"Acceptance Status: {source.acceptance_status}",
        f"Synthesis Ready: {synthesis_ready}",
        f"Provider: {source.provider_name or '(none)'}",
        f"Provider Run Ref: {source.provider_run_ref or '(none)'}",
        f"Operator Acceptance Ref: {source.operator_acceptance_ref or '(none)'}",
        f"Accepted At: {source.accepted_at or '(not accepted)'}",
        "",
        "Objective Answered:",
        source.objective_answered or "(none)",
        "",
        "Parent-Ready Summary:",
        source.parent_ready_summary or "(none)",
        "",
        "Generated Content:",
        source.generated_content or "(none)",
        "",
        f"Validation Valid: {validation.is_valid}",
        f"Warnings: {validation.warning_flags or 'none'}",
        f"Blocking: {validation.blocking_flags or 'none'}",
    ]

    quality_payload = dict(source.metadata or {}).get(
        CHILD_OUTPUT_QUALITY_METADATA_KEY
    )

    regeneration_payload = dict(source.metadata or {}).get(
        CHILD_OUTPUT_REGENERATION_METADATA_KEY
    )

    if isinstance(regeneration_payload, dict):
        lines.extend(
            [
                "",
                "Regeneration:",
                f"Version: {regeneration_payload.get('regeneration_version', '(unknown)')}",
                f"Previous Source ID: {regeneration_payload.get('previous_source_id') or '(none)'}",
                f"Regeneration Index: {regeneration_payload.get('regeneration_index', 1)}",
                f"Requires Operator Acceptance: {regeneration_payload.get('requires_operator_acceptance', True)}",
            ]
        )

    if isinstance(quality_payload, dict):
        lines.extend(
            [
                "",
                "Quality Validation:",
                f"Version: {quality_payload.get('validation_version', '(unknown)')}",
                f"Acceptable For Operator Review: {quality_payload.get('acceptable_for_operator_review', False)}",
                f"Warnings: {quality_payload.get('warning_flags', []) or 'none'}",
                f"Blocking: {quality_payload.get('blocking_flags', []) or 'none'}",
            ]
        )

    return "\n".join(lines).rstrip()

def accept_child_output_source_for_upward_synthesis(
    source: ChildOutputSource,
    *,
    operator_acceptance_ref: str,
    accepted_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ChildOutputSource:
    """
    V5.8.3 mark generated child output as operator-accepted.

    Acceptance makes the ChildOutputSource synthesis-ready according to the
    V5.8.1 contract, but this helper does not write ObjectiveTree metadata.
    V5.8.4 will bridge accepted output into upward-source metadata.

    Boundary:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not write UPWARD_OUTPUT_SOURCE_METADATA_KEY
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not synthesize parent output
    """

    if source is None:
        raise ValueError("Cannot accept missing child output source.")

    cleaned_ref = _clean_text(operator_acceptance_ref)

    if not cleaned_ref:
        raise ValueError("Cannot accept child output without operator_acceptance_ref.")

    review_metadata = dict(source.metadata or {})
    review_metadata.update(
        {
            "child_output_review_acceptance_version": CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION,
            "v5_8_3_review_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
            "operator_acceptance_ref": cleaned_ref,
            "accepted_for_upward_synthesis": True,
            "upward_source_metadata_written": False,
        }
    )

    review_metadata.update(dict(metadata or {}))

    return replace(
        source,
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
        operator_acceptance_ref=cleaned_ref,
        accepted_at=_clean_text(accepted_at) or _utc_now_iso(),
        metadata=review_metadata,
    )


def reject_child_output_source_for_upward_synthesis(
    source: ChildOutputSource,
    *,
    operator_rejection_ref: str,
    rejection_reason: str = "",
    rejected_at: Optional[str] = None,
    metadata: Optional[dict[str, Any]] = None,
) -> ChildOutputSource:
    """
    V5.8.3 mark generated child output as rejected.

    Rejected output is not synthesis-ready and should not feed upward synthesis.

    Boundary:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not write upward-source metadata
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    """

    if source is None:
        raise ValueError("Cannot reject missing child output source.")

    review_metadata = dict(source.metadata or {})
    review_metadata.update(
        {
            "child_output_review_acceptance_version": CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION,
            "v5_8_3_review_status": CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
            "operator_rejection_ref": _clean_text(operator_rejection_ref),
            "rejection_reason": _clean_text(rejection_reason),
            "rejected_at": _clean_text(rejected_at) or _utc_now_iso(),
            "accepted_for_upward_synthesis": False,
            "upward_source_metadata_written": False,
        }
    )

    review_metadata.update(dict(metadata or {}))

    return replace(
        source,
        acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
        operator_acceptance_ref=None,
        accepted_at="",
        metadata=review_metadata,
    )


def write_child_output_source_to_upward_source_metadata(
    *,
    tree,
    child_objective_node_id: str,
    source: ChildOutputSource,
    operator_bridge_ref: str,
    bridged_at: Optional[str] = None,
    notes: str = "",
) -> ChildOutputUpwardSourceBridgeResult:
    """
    V5.8.4 write accepted child output into the upward-source path.

    This is the bridge from:
    - V5.8 ChildOutputSource

    into:
    - V5.7 UPWARD_OUTPUT_SOURCE_METADATA_KEY metadata consumed by
      selected-parent synthesis packet building.

    Boundary:
    - mutates only the selected child ObjectiveTreeNode.metadata
    - writes only accepted/synthesis-ready child output
    - does not create ObjectiveTree nodes
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not synthesize parent output
    - does not attach parent synthesis artifacts
    """

    cleaned_child_id = _clean_text(child_objective_node_id)
    cleaned_bridge_ref = _clean_text(operator_bridge_ref)
    bridge_time = _clean_text(bridged_at) or _utc_now_iso()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if not cleaned_child_id:
        blocking_flags.append("missing_child_objective_node_id")

    if source is None:
        blocking_flags.append("missing_child_output_source")

    if not cleaned_bridge_ref:
        blocking_flags.append("missing_operator_bridge_ref")

    if blocking_flags:
        return ChildOutputUpwardSourceBridgeResult(
            bridged=False,
            message="Cannot bridge child output source into upward metadata.",
            child_objective_node_id=cleaned_child_id,
            child_label=getattr(source, "child_label", "") if source is not None else "",
            parent_objective_node_id=(
                getattr(source, "parent_objective_node_id", "")
                if source is not None
                else ""
            ),
            source_id=getattr(source, "source_id", "") if source is not None else "",
            upward_metadata_key=UPWARD_OUTPUT_SOURCE_METADATA_KEY,
            child_output_metadata_key=CHILD_OUTPUT_SOURCE_METADATA_KEY,
            operator_bridge_ref=cleaned_bridge_ref,
            synthesis_ready=False,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            bridged_at=bridge_time,
        )

    if cleaned_child_id not in getattr(tree, "nodes_by_id", {}):
        blocking_flags.append("selected_child_objective_node_missing")

    if source.child_objective_node_id != cleaned_child_id:
        blocking_flags.append("source_child_objective_node_mismatch")

    source_validation = validate_child_output_source(source)
    synthesis_ready = child_output_source_is_synthesis_ready(source)

    for blocking in source_validation.blocking_flags:
        blocking_flags.append(f"source_validation:{blocking}")

    for warning in source_validation.warning_flags:
        warning_flags.append(f"source_validation:{warning}")

    if not synthesis_ready:
        blocking_flags.append("child_output_source_not_synthesis_ready")

    if blocking_flags:
        return ChildOutputUpwardSourceBridgeResult(
            bridged=False,
            message="Cannot bridge child output source into upward metadata.",
            child_objective_node_id=cleaned_child_id,
            child_label=source.child_label,
            parent_objective_node_id=source.parent_objective_node_id,
            source_id=source.source_id,
            upward_metadata_key=UPWARD_OUTPUT_SOURCE_METADATA_KEY,
            child_output_metadata_key=CHILD_OUTPUT_SOURCE_METADATA_KEY,
            operator_bridge_ref=cleaned_bridge_ref,
            synthesis_ready=synthesis_ready,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            bridged_at=bridge_time,
        )

    node = tree.get_node(cleaned_child_id)
    node_label = getattr(node, "label", "") or cleaned_child_id

    if node.parent_objective_node_id != source.parent_objective_node_id:
        blocking_flags.append("source_parent_objective_node_mismatch")

    if blocking_flags:
        return ChildOutputUpwardSourceBridgeResult(
            bridged=False,
            message="Cannot bridge child output source into upward metadata.",
            child_objective_node_id=cleaned_child_id,
            child_label=node_label,
            parent_objective_node_id=source.parent_objective_node_id,
            source_id=source.source_id,
            upward_metadata_key=UPWARD_OUTPUT_SOURCE_METADATA_KEY,
            child_output_metadata_key=CHILD_OUTPUT_SOURCE_METADATA_KEY,
            operator_bridge_ref=cleaned_bridge_ref,
            synthesis_ready=synthesis_ready,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            bridged_at=bridge_time,
        )

    if not isinstance(getattr(node, "metadata", None), dict):
        node.metadata = {}

    source_payload = source.to_dict()
    source_metadata = dict(source_payload.get("metadata", {}) or {})
    source_metadata.update(
        {
            "child_output_upward_source_bridge_version": (
                CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION
            ),
            "upward_source_metadata_written": True,
            "operator_bridge_ref": cleaned_bridge_ref,
            "bridged_at": bridge_time,
        }
    )
    source_payload["metadata"] = source_metadata

    upward_payload = child_output_source_to_v5_7_upward_source_metadata(source)
    upward_payload.update(
        {
            "bridge_version": CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION,
            "operator_bridge_ref": cleaned_bridge_ref,
            "bridged_at": bridge_time,
            "notes": _clean_text(notes),
        }
    )

    bridge_payload = {
        "bridge_version": CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION,
        "child_objective_node_id": cleaned_child_id,
        "child_label": node_label,
        "parent_objective_node_id": source.parent_objective_node_id,
        "source_id": source.source_id,
        "upward_metadata_key": UPWARD_OUTPUT_SOURCE_METADATA_KEY,
        "child_output_metadata_key": CHILD_OUTPUT_SOURCE_METADATA_KEY,
        "operator_bridge_ref": cleaned_bridge_ref,
        "bridged_at": bridge_time,
        "synthesis_ready": synthesis_ready,
        "notes": _clean_text(notes),
    }

    node.metadata[CHILD_OUTPUT_SOURCE_METADATA_KEY] = source_payload
    node.metadata[UPWARD_OUTPUT_SOURCE_METADATA_KEY] = upward_payload
    node.metadata[CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY] = bridge_payload

    return ChildOutputUpwardSourceBridgeResult(
        bridged=True,
        message=(
            f"Bridged accepted child output for {node_label} into upward-source metadata."
        ),
        child_objective_node_id=cleaned_child_id,
        child_label=node_label,
        parent_objective_node_id=source.parent_objective_node_id,
        source_id=source.source_id,
        upward_metadata_key=UPWARD_OUTPUT_SOURCE_METADATA_KEY,
        child_output_metadata_key=CHILD_OUTPUT_SOURCE_METADATA_KEY,
        operator_bridge_ref=cleaned_bridge_ref,
        synthesis_ready=synthesis_ready,
        warning_flags=warning_flags,
        blocking_flags=[],
        bridged_at=bridge_time,
    )


def format_child_output_upward_source_bridge_result(
    result: ChildOutputUpwardSourceBridgeResult,
) -> str:
    lines = [
        "CHILD OUTPUT UPWARD SOURCE BRIDGE",
        "=================================",
        f"Version: {CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION}",
        f"Bridged: {result.bridged}",
        f"Message: {result.message}",
        f"Child: {result.child_label}",
        f"Child Node ID: {result.child_objective_node_id}",
        f"Parent Node ID: {result.parent_objective_node_id}",
        f"Source ID: {result.source_id}",
        f"Upward Metadata Key: {result.upward_metadata_key}",
        f"Child Output Metadata Key: {result.child_output_metadata_key}",
        f"Operator Bridge Ref: {result.operator_bridge_ref}",
        f"Synthesis Ready: {result.synthesis_ready}",
        f"Bridged At: {result.bridged_at}",
        "",
        f"Warnings: {result.warning_flags or 'none'}",
        f"Blocking: {result.blocking_flags or 'none'}",
    ]

    return "\n".join(lines)


def _readiness_child_status_from_upward_metadata(
    *,
    child_node,
) -> ParentSynthesisReadinessChildStatus:
    child_id = _clean_text(getattr(child_node, "objective_node_id", ""))
    child_label = _clean_text(getattr(child_node, "label", "")) or child_id
    metadata = getattr(child_node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}

    upward_source = metadata.get(UPWARD_OUTPUT_SOURCE_METADATA_KEY)

    if not isinstance(upward_source, dict) or not upward_source:
        return ParentSynthesisReadinessChildStatus(
            child_objective_node_id=child_id,
            child_label=child_label,
            has_upward_source=False,
            source_kind="missing",
            source_id="",
            acceptance_status="missing",
            synthesis_ready=False,
            ready_for_parent_synthesis=False,
            blocking_reason="missing_accepted_child_output",
        )

    source_kind = _clean_text(upward_source.get("source_kind", ""))
    source_id = _clean_text(
        upward_source.get("child_output_source_id", "")
        or upward_source.get("source_id", "")
    )
    acceptance_status = _clean_text(upward_source.get("acceptance_status", ""))
    synthesis_ready = bool(upward_source.get("synthesis_ready", False))

    ready = (
        source_kind == "accepted_child_output_source"
        and acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        and synthesis_ready
    )

    if ready:
        blocking_reason = ""
    elif source_kind == "unaccepted_child_output_source":
        blocking_reason = "child_output_not_accepted"
    elif source_kind:
        blocking_reason = f"unsupported_upward_source_kind:{source_kind}"
    elif not synthesis_ready:
        blocking_reason = "upward_source_not_synthesis_ready"
    else:
        blocking_reason = "missing_accepted_child_output"

    return ParentSynthesisReadinessChildStatus(
        child_objective_node_id=child_id,
        child_label=child_label,
        has_upward_source=True,
        source_kind=source_kind,
        source_id=source_id,
        acceptance_status=acceptance_status or "unknown",
        synthesis_ready=synthesis_ready,
        ready_for_parent_synthesis=ready,
        blocking_reason=blocking_reason,
    )


def evaluate_parent_synthesis_readiness_gate(
    *,
    tree,
    parent_objective_node_id: str,
) -> ParentSynthesisReadinessGateResult:
    """
    V5.8.5 readiness gate for selected parent/workstream synthesis.

    For the first serious V5.8 proof, selected-parent synthesis is ready only
    when every immediate child has accepted child output bridged into the
    V5.7 upward source metadata path.

    Boundary:
    - read-only evaluation
    - does not mutate ObjectiveTree
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not synthesize parent output
    - does not attach artifacts
    """

    cleaned_parent_id = _clean_text(parent_objective_node_id)
    evaluated_at = _utc_now_iso()

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if not cleaned_parent_id:
        blocking_flags.append("missing_parent_objective_node_id")

    if blocking_flags:
        return ParentSynthesisReadinessGateResult(
            ready=False,
            message="Parent synthesis is not ready.",
            parent_objective_node_id=cleaned_parent_id,
            parent_label="",
            total_child_count=0,
            accepted_child_count=0,
            missing_child_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            evaluated_at=evaluated_at,
        )

    if cleaned_parent_id not in getattr(tree, "nodes_by_id", {}):
        blocking_flags.append("parent_objective_node_missing")

        return ParentSynthesisReadinessGateResult(
            ready=False,
            message="Parent synthesis is not ready.",
            parent_objective_node_id=cleaned_parent_id,
            parent_label="",
            total_child_count=0,
            accepted_child_count=0,
            missing_child_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            evaluated_at=evaluated_at,
        )

    parent_node = tree.get_node(cleaned_parent_id)
    parent_label = _clean_text(getattr(parent_node, "label", "")) or cleaned_parent_id
    child_nodes = list(tree.get_children(cleaned_parent_id))

    if not child_nodes:
        blocking_flags.append("selected_parent_has_no_immediate_children")

        return ParentSynthesisReadinessGateResult(
            ready=False,
            message=(
                f"Parent synthesis is not ready for {parent_label}: "
                "selected node has no immediate children."
            ),
            parent_objective_node_id=cleaned_parent_id,
            parent_label=parent_label,
            total_child_count=0,
            accepted_child_count=0,
            missing_child_count=0,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            evaluated_at=evaluated_at,
        )

    child_statuses = [
        _readiness_child_status_from_upward_metadata(child_node=child)
        for child in child_nodes
    ]

    accepted_statuses = [
        status
        for status in child_statuses
        if status.ready_for_parent_synthesis
    ]
    missing_statuses = [
        status
        for status in child_statuses
        if not status.ready_for_parent_synthesis
    ]

    for status in missing_statuses:
        blocking_flags.append(
            f"{status.blocking_reason}:{status.child_label}"
        )

    ready = not missing_statuses and not blocking_flags

    if ready:
        message = (
            f"Parent synthesis is READY for {parent_label}: "
            f"{len(accepted_statuses)}/{len(child_statuses)} immediate child outputs accepted."
        )
    else:
        message = (
            f"Parent synthesis is NOT READY for {parent_label}: "
            f"{len(accepted_statuses)}/{len(child_statuses)} immediate child outputs accepted; "
            f"missing={', '.join(status.child_label for status in missing_statuses)}."
        )

    return ParentSynthesisReadinessGateResult(
        ready=ready,
        message=message,
        parent_objective_node_id=cleaned_parent_id,
        parent_label=parent_label,
        total_child_count=len(child_statuses),
        accepted_child_count=len(accepted_statuses),
        missing_child_count=len(missing_statuses),
        child_statuses=child_statuses,
        accepted_child_labels=[status.child_label for status in accepted_statuses],
        missing_child_labels=[status.child_label for status in missing_statuses],
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        evaluated_at=evaluated_at,
    )


def format_parent_synthesis_readiness_gate_result(
    result: ParentSynthesisReadinessGateResult,
) -> str:
    lines = [
        "PARENT SYNTHESIS READINESS GATE",
        "================================",
        f"Version: {PARENT_SYNTHESIS_READINESS_GATE_VERSION}",
        f"Ready: {result.ready}",
        f"Message: {result.message}",
        f"Parent: {result.parent_label}",
        f"Parent Node ID: {result.parent_objective_node_id}",
        f"Accepted Child Outputs: {result.accepted_child_count}/{result.total_child_count}",
        f"Missing Child Outputs: {result.missing_child_count}",
        f"Evaluated At: {result.evaluated_at}",
        "",
        "Child Output Status:",
    ]

    if result.child_statuses:
        for status in result.child_statuses:
            marker = "READY" if status.ready_for_parent_synthesis else "MISSING"
            lines.append(
                f"- [{marker}] {status.child_label}: "
                f"source_kind={status.source_kind}; "
                f"acceptance={status.acceptance_status}; "
                f"synthesis_ready={status.synthesis_ready}"
            )

            if status.blocking_reason:
                lines.append(f"  Blocking: {status.blocking_reason}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            f"Accepted Children: {result.accepted_child_labels or 'none'}",
            f"Missing Children: {result.missing_child_labels or 'none'}",
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)


def _objective_node_text(value: Any) -> str:
    return _clean_text(value)


def _objective_node_structural_role(node) -> str:
    depth = int(getattr(node, "depth", 0) or 0)

    if depth <= 0:
        return "Root Objective"

    if depth == 1:
        return "Workstream"

    if depth == 2:
        return "Child Objective"

    return "Leaf / Candidate"


def _objective_node_lineage_labels(*, tree, node) -> list[str]:
    labels: list[str] = []
    seen: set[str] = set()
    current = node

    while current is not None:
        current_id = _objective_node_text(
            getattr(current, "objective_node_id", "")
        )

        if not current_id or current_id in seen:
            break

        seen.add(current_id)
        labels.append(
            _objective_node_text(getattr(current, "label", ""))
            or current_id
        )

        parent_id = getattr(current, "parent_objective_node_id", None)

        if not parent_id or parent_id not in getattr(tree, "nodes_by_id", {}):
            break

        current = tree.get_node(parent_id)

    labels.reverse()
    return labels


def _accepted_upward_summary_from_node(node) -> tuple[bool, str]:
    metadata = getattr(node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False, ""

    upward_source = metadata.get(UPWARD_OUTPUT_SOURCE_METADATA_KEY)

    if not isinstance(upward_source, dict):
        return False, ""

    source_kind = _clean_text(upward_source.get("source_kind", ""))
    acceptance_status = _clean_text(upward_source.get("acceptance_status", ""))
    synthesis_ready = bool(upward_source.get("synthesis_ready", False))

    has_accepted = (
        source_kind == "accepted_child_output_source"
        and acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        and synthesis_ready
    )

    summary = _clean_text(upward_source.get("parent_ready_summary", ""))

    return has_accepted, summary


def _sibling_contexts_for_child_prompt(
    *,
    tree,
    child_node,
    parent_node,
) -> list[ChildOutputPromptSiblingContext]:
    siblings: list[ChildOutputPromptSiblingContext] = []

    for sibling in tree.get_children(parent_node.objective_node_id):
        sibling_id = _objective_node_text(
            getattr(sibling, "objective_node_id", "")
        )

        if sibling_id == getattr(child_node, "objective_node_id", ""):
            continue

        has_accepted, parent_ready_summary = _accepted_upward_summary_from_node(
            sibling
        )

        siblings.append(
            ChildOutputPromptSiblingContext(
                objective_node_id=sibling_id,
                label=_objective_node_text(getattr(sibling, "label", ""))
                or sibling_id,
                description=_objective_node_text(
                    getattr(sibling, "description", "")
                ),
                structural_role=_objective_node_structural_role(sibling),
                status=_objective_node_text(getattr(sibling, "status", "")),
                has_accepted_upward_source=has_accepted,
                parent_ready_summary=parent_ready_summary,
            )
        )

    return siblings


def _role_guidance_for_child_output_context(
    context: ChildOutputPromptContext,
) -> list[str]:
    role = context.child_structural_role

    if role == "Workstream":
        return [
            "Generate workstream-level material that helps the root objective move forward.",
            "Do not try to complete the whole root objective.",
            "Define the workstream's usable contribution, constraints, decisions, risks, and parent-ready summary.",
        ]

    if role == "Child Objective":
        return [
            "Generate child-objective material that the immediate parent/workstream can synthesize.",
            "Include concrete artifact text, key decisions, assumptions, conflicts/risks, and reusable context.",
            "Do not produce generic standalone prose; every section should help the parent synthesize this branch.",
        ]

    if role == "Leaf / Candidate":
        return [
            "Generate bounded, concrete material for this leaf/candidate objective.",
            "Do not create leaf execution semantics or RuntimeTasks.",
            "Keep the output compact and directly reusable by the parent objective.",
        ]

    return [
        "Generate output useful to the immediate parent objective.",
        "Do not summarize the whole tree.",
        "Keep the work family-scoped and parent-synthesis-ready.",
    ]


def build_child_output_prompt_context(
    *,
    tree,
    child_node,
    parent_node=None,
) -> ChildOutputPromptContext:
    """
    V5.9.1 child-output prompt context contract.

    Builds compact family-scoped context for selected child output generation.

    Boundary:
    - read-only
    - does not call AI
    - does not mutate ObjectiveTree
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not synthesize parent output
    """

    if tree is None or not getattr(tree, "nodes_by_id", None):
        raise ValueError("Cannot build child output prompt context without ObjectiveTree.")

    if child_node is None:
        raise ValueError("Cannot build child output prompt context without child node.")

    child_parent_id = getattr(child_node, "parent_objective_node_id", None)

    if parent_node is None and child_parent_id:
        parent_node = tree.get_node(child_parent_id)

    if parent_node is None:
        raise ValueError("Cannot build child output prompt context for root/no-parent node.")

    root_node = tree.get_root_node()

    if root_node is None:
        raise ValueError("Cannot build child output prompt context without root node.")

    sibling_contexts = _sibling_contexts_for_child_prompt(
        tree=tree,
        child_node=child_node,
        parent_node=parent_node,
    )

    accepted_sibling_context = [
        f"{sibling.label}: {sibling.parent_ready_summary}"
        for sibling in sibling_contexts
        if sibling.has_accepted_upward_source and sibling.parent_ready_summary
    ]

    child_depth = int(getattr(child_node, "depth", 0) or 0)

    context = ChildOutputPromptContext(
        context_version=CHILD_OUTPUT_PROMPT_CONTEXT_VERSION,
        role_prompt_version=CHILD_OUTPUT_ROLE_AWARE_PROMPT_VERSION,
        root_objective_node_id=_objective_node_text(
            getattr(root_node, "objective_node_id", "")
        ),
        root_label=_objective_node_text(getattr(root_node, "label", "")),
        root_description=_objective_node_text(
            getattr(root_node, "description", "")
        ),
        root_notes=_objective_node_text(getattr(root_node, "notes", "")),
        parent_objective_node_id=_objective_node_text(
            getattr(parent_node, "objective_node_id", "")
        ),
        parent_label=_objective_node_text(getattr(parent_node, "label", "")),
        parent_description=_objective_node_text(
            getattr(parent_node, "description", "")
        ),
        parent_notes=_objective_node_text(getattr(parent_node, "notes", "")),
        parent_structural_role=_objective_node_structural_role(parent_node),
        child_objective_node_id=_objective_node_text(
            getattr(child_node, "objective_node_id", "")
        ),
        child_label=_objective_node_text(getattr(child_node, "label", "")),
        child_description=_objective_node_text(
            getattr(child_node, "description", "")
        ),
        child_notes=_objective_node_text(getattr(child_node, "notes", "")),
        child_structural_role=_objective_node_structural_role(child_node),
        child_depth=child_depth,
        lineage_labels=_objective_node_lineage_labels(
            tree=tree,
            node=child_node,
        ),
        sibling_contexts=sibling_contexts,
        accepted_sibling_context=accepted_sibling_context,
        family_scope_notes=[
            "Keep this prompt family-scoped: use only the selected node, immediate parent/workstream, root frame, lineage, siblings, and accepted sibling context.",
            "Do not flood this prompt with unrelated branches or the whole ObjectiveTree.",
            "Do not create RuntimeTasks, mutate RuntimeTopology, or synthesize the parent artifact here.",
        ],
        output_expectations=[
            "objective_answered should state the selected child objective being answered.",
            "generated_content should be specific, concrete, and usable by the immediate parent/workstream.",
            "parent_ready_summary should explain how this child output helps the parent synthesize the branch.",
            "key_decisions should capture concrete decisions made by this child output.",
            "assumptions should state assumptions the parent should inherit or verify.",
            "open_questions should list unresolved issues that matter to the parent.",
            "conflicts_or_risks should list risks, contradictions, or weak spots.",
            "reusable_context should list facts or context the parent can carry upward.",
        ],
        role_guidance=[],
    )

    return replace(
        context,
        role_guidance=_role_guidance_for_child_output_context(context),
    )


def format_child_output_prompt_context(
    context: ChildOutputPromptContext,
) -> str:
    lines = [
        "CHILD OUTPUT PROMPT CONTEXT",
        "===========================",
        f"Context Version: {context.context_version}",
        f"Role Prompt Version: {context.role_prompt_version}",
        "",
        "ROOT OBJECTIVE / TOP FRAME",
        "--------------------------",
        f"Label: {context.root_label}",
        f"Node ID: {context.root_objective_node_id}",
        f"Description: {context.root_description or '(none)'}",
        f"Notes: {context.root_notes or '(none)'}",
        "",
        "IMMEDIATE PARENT / WORKSTREAM",
        "-----------------------------",
        f"Label: {context.parent_label}",
        f"Node ID: {context.parent_objective_node_id}",
        f"Role: {context.parent_structural_role}",
        f"Description: {context.parent_description or '(none)'}",
        f"Notes: {context.parent_notes or '(none)'}",
        "",
        "SELECTED CHILD OBJECTIVE",
        "------------------------",
        f"Label: {context.child_label}",
        f"Node ID: {context.child_objective_node_id}",
        f"Role: {context.child_structural_role}",
        f"Depth: {context.child_depth}",
        f"Description: {context.child_description or '(none)'}",
        f"Notes: {context.child_notes or '(none)'}",
        "",
        "LINEAGE",
        "-------",
        " > ".join(context.lineage_labels) if context.lineage_labels else "(none)",
        "",
        "SIBLING OBJECTIVES UNDER SAME PARENT",
        "------------------------------------",
    ]

    if context.sibling_contexts:
        for sibling in context.sibling_contexts:
            lines.append(
                f"- {sibling.label} [{sibling.structural_role}; status={sibling.status or 'unknown'}]"
            )
            if sibling.description:
                lines.append(f"  Description: {sibling.description}")
            if sibling.has_accepted_upward_source:
                lines.append("  Accepted upward source: yes")
                if sibling.parent_ready_summary:
                    lines.append(
                        f"  Parent-ready summary: {sibling.parent_ready_summary}"
                    )
            else:
                lines.append("  Accepted upward source: no")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "ACCEPTED SIBLING CONTEXT",
            "------------------------",
        ]
    )

    if context.accepted_sibling_context:
        for item in context.accepted_sibling_context:
            lines.append(f"- {item}")
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "ROLE-AWARE GENERATION GUIDANCE",
            "------------------------------",
        ]
    )

    for item in context.role_guidance:
        lines.append(f"- {item}")

    lines.extend(
        [
            "",
            "OUTPUT EXPECTATIONS",
            "-------------------",
        ]
    )

    for item in context.output_expectations:
        lines.append(f"- {item}")

    lines.extend(
        [
            "",
            "FAMILY-SCOPED CONTEXT RULES",
            "---------------------------",
        ]
    )

    for item in context.family_scope_notes:
        lines.append(f"- {item}")

    return "\n".join(lines).rstrip()


def format_child_output_generation_prompt_from_context(
    context: ChildOutputPromptContext,
) -> str:
    """
    V5.9.2 role-aware child-output prompt.

    This keeps the V5.8 provider response shape, but gives the provider better
    root/parent/sibling/lineage grounding before generation.
    """

    return "\n".join(
        [
            "PROJECT CRANKSHAFT V5.9.1 / V5.9.2 — CONTEXT-GROUNDED CHILD OUTPUT GENERATION",
            "Legacy compatibility: PROJECT CRANKSHAFT V5.8.2 child output generation path.",
            "",
            "You are generating real child-level content for one selected ObjectiveTree node.",
            "Do not generate scaffold text.",
            "Do not generate a parent synthesis artifact.",
            "Do not summarize the whole tree.",
            "Produce useful content for this child objective only.",
            "The output must be useful to the immediate parent/workstream during upward synthesis.",
            "",
            format_child_output_prompt_context(context),
            "",
            "Return JSON only with these fields:",
            "- objective_answered: string",
            "- generated_content: string",
            "- parent_ready_summary: string",
            "- key_decisions: list of strings",
            "- assumptions: list of strings",
            "- open_questions: list of strings",
            "- conflicts_or_risks: list of strings",
            "- reusable_context: list of strings",
            "",
            "JSON field guidance:",
            "- objective_answered: name the selected child objective and the parent/workstream it serves.",
            "- generated_content: produce concrete child output, not a meta-commentary about the process.",
            "- parent_ready_summary: make this directly usable as a child packet summary for the parent.",
            "- key_decisions: include decisions the parent should preserve.",
            "- assumptions: include assumptions the parent should inherit or verify.",
            "- open_questions: include only questions that affect parent synthesis.",
            "- conflicts_or_risks: include contradictions, weak spots, or risks the parent should know.",
            "- reusable_context: include compact facts the parent can carry upward.",
        ]
    )


def _quality_text_contains_label_words(*, text: str, label: str) -> bool:
    cleaned_text = _normalize_review_text(text)
    cleaned_label = _normalize_review_text(label)

    if not cleaned_text or not cleaned_label:
        return False

    label_words = [
        word
        for word in cleaned_label.replace("/", " ").split()
        if len(word) >= 4
    ]

    if not label_words:
        return cleaned_label in cleaned_text

    return any(word in cleaned_text for word in label_words)


def _quality_join_source_text(source: ChildOutputSource) -> str:
    return "\n".join(
        [
            source.objective_answered,
            source.generated_content,
            source.parent_ready_summary,
            "\n".join(source.key_decisions),
            "\n".join(source.assumptions),
            "\n".join(source.reusable_context),
        ]
    )


def validate_child_output_quality(
    source: ChildOutputSource,
    *,
    prompt_context: Optional[ChildOutputPromptContext] = None,
) -> ChildOutputQualityValidationResult:
    """
    V5.9.3 validate generated child output quality before operator acceptance.

    This is deliberately lightweight:
    - detects missing / empty core fields
    - warns about weak parent-use material
    - warns about generic drift away from selected child / parent
    - produces suggested repairs for the operator or later regeneration

    Boundary:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    - does not synthesize parent output
    """

    warning_flags: list[str] = []
    blocking_flags: list[str] = []
    suggested_repairs: list[str] = []

    if source is None:
        return ChildOutputQualityValidationResult(
            validation_version=CHILD_OUTPUT_QUALITY_VALIDATION_VERSION,
            source_id="",
            child_label="",
            parent_label="",
            is_valid=False,
            acceptable_for_operator_review=False,
            blocking_flags=["missing_child_output_source"],
            suggested_repairs=["Generate child output before attempting quality validation."],
            evaluated_at=_utc_now_iso(),
        )

    child_label = _clean_text(
        getattr(prompt_context, "child_label", "")
        if prompt_context is not None
        else source.child_label
    ) or source.child_label

    parent_label = _clean_text(
        getattr(prompt_context, "parent_label", "")
        if prompt_context is not None
        else ""
    )

    if not parent_label:
        parent_label = _clean_text(source.parent_objective_node_id) or "Parent"

    if not _clean_text(source.generated_content):
        blocking_flags.append("missing_generated_content")
        suggested_repairs.append("Generate concrete child output content.")

    if not _clean_text(source.parent_ready_summary):
        blocking_flags.append("missing_parent_ready_summary")
        suggested_repairs.append("Add a parent-ready summary explaining how this child output helps the parent/workstream.")

    if not _clean_text(source.objective_answered):
        warning_flags.append("missing_objective_answered")
        suggested_repairs.append("State which selected child objective the output answers.")

    if len(_clean_text(source.generated_content)) < 80:
        warning_flags.append("generated_content_may_be_too_short")
        suggested_repairs.append("Expand generated_content with concrete child-level material.")

    if len(_clean_text(source.parent_ready_summary)) < 40:
        warning_flags.append("parent_ready_summary_may_be_too_short")
        suggested_repairs.append("Strengthen parent_ready_summary so it can become an upward packet summary.")

    if not source.key_decisions:
        warning_flags.append("missing_key_decisions")
        suggested_repairs.append("Add at least one key decision the parent should preserve.")

    if not source.assumptions:
        warning_flags.append("missing_assumptions")
        suggested_repairs.append("Add assumptions the parent should inherit or verify.")

    if not source.reusable_context:
        warning_flags.append("missing_reusable_context")
        suggested_repairs.append("Add reusable context the parent can carry upward.")

    combined_text = _quality_join_source_text(source)

    if child_label and not _quality_text_contains_label_words(
        text=combined_text,
        label=child_label,
    ):
        warning_flags.append("output_may_not_reference_selected_child")
        suggested_repairs.append(
            f"Ground the output more clearly in the selected child objective: {child_label}."
        )

    if parent_label and not _quality_text_contains_label_words(
        text=combined_text,
        label=parent_label,
    ):
        warning_flags.append("output_may_not_reference_parent_workstream")
        suggested_repairs.append(
            f"Explain how the output supports the parent/workstream: {parent_label}."
        )

    generic_phrases = [
        "this child objective",
        "the selected node",
        "generic output",
        "standalone prose",
        "scaffold",
        "placeholder",
    ]

    normalized_content = _normalize_review_text(source.generated_content)

    if any(phrase in normalized_content for phrase in generic_phrases):
        warning_flags.append("output_may_contain_generic_or_scaffold_language")
        suggested_repairs.append("Replace generic/scaffold language with concrete child-specific material.")

    return ChildOutputQualityValidationResult(
        validation_version=CHILD_OUTPUT_QUALITY_VALIDATION_VERSION,
        source_id=source.source_id,
        child_label=source.child_label,
        parent_label=parent_label,
        is_valid=not blocking_flags,
        acceptable_for_operator_review=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        suggested_repairs=suggested_repairs,
        evaluated_at=_utc_now_iso(),
    )


def child_output_source_with_quality_validation_metadata(
    source: ChildOutputSource,
    quality_result: ChildOutputQualityValidationResult,
) -> ChildOutputSource:
    metadata = dict(source.metadata or {})
    metadata[CHILD_OUTPUT_QUALITY_METADATA_KEY] = quality_result.to_dict()

    return replace(
        source,
        metadata=metadata,
    )


def format_child_output_quality_validation_result(
    result: ChildOutputQualityValidationResult,
) -> str:
    lines = [
        "CHILD OUTPUT QUALITY VALIDATION",
        "===============================",
        f"Version: {result.validation_version}",
        f"Source ID: {result.source_id}",
        f"Child: {result.child_label}",
        f"Parent: {result.parent_label}",
        f"Valid: {result.is_valid}",
        f"Acceptable For Operator Review: {result.acceptable_for_operator_review}",
        f"Evaluated At: {result.evaluated_at}",
        "",
        f"Warnings: {result.warning_flags or 'none'}",
        f"Blocking: {result.blocking_flags or 'none'}",
        "",
        "Suggested Repairs:",
    ]

    if result.suggested_repairs:
        for repair in result.suggested_repairs:
            lines.append(f"- {repair}")
    else:
        lines.append("- none")

    return "\n".join(lines).rstrip()

def _clean_operator_note_lines(notes: Any) -> list[str]:
    if notes is None:
        return []

    if isinstance(notes, str):
        raw_lines = notes.splitlines()
    elif isinstance(notes, (list, tuple)):
        raw_lines = [str(item) for item in notes]
    else:
        raw_lines = [str(notes)]

    cleaned: list[str] = []

    for line in raw_lines:
        value = _clean_text(line)

        if value:
            cleaned.append(value)

    return cleaned


def format_child_output_regeneration_prompt_from_context(
    context: ChildOutputPromptContext,
    *,
    operator_notes: Any = None,
    previous_source: Optional[ChildOutputSource] = None,
) -> str:
    """
    V5.9.4 regeneration prompt with operator notes.

    Keeps the V5.9.1/V5.9.2 context-grounded prompt, then adds explicit
    operator correction notes and optional previous-output context.

    Boundary:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not accept output
    - does not write upward-source metadata
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    """

    note_lines = _clean_operator_note_lines(operator_notes)
    base_prompt = format_child_output_generation_prompt_from_context(context)

    lines = [
        base_prompt,
        "",
        "PROJECT CRANKSHAFT V5.9.4 — REGENERATION WITH OPERATOR NOTES",
        "------------------------------------------------------------",
        "This is a manual regeneration request for the same selected ObjectiveTree node.",
        "Use the operator notes as correction guidance.",
        "Do not treat this as automatic revision looping.",
        "Do not accept the output automatically.",
        "Do not write upward-source metadata.",
        "",
        "OPERATOR REGENERATION NOTES",
        "---------------------------",
    ]

    if note_lines:
        for note in note_lines:
            lines.append(f"- {note}")
    else:
        lines.append("- none provided")

    if previous_source is not None:
        lines.extend(
            [
                "",
                "PREVIOUS GENERATED OUTPUT CONTEXT",
                "---------------------------------",
                f"Previous Source ID: {previous_source.source_id}",
                f"Previous Acceptance Status: {previous_source.acceptance_status}",
                "",
                "Previous Parent-Ready Summary:",
                previous_source.parent_ready_summary or "(none)",
                "",
                "Previous Generated Content:",
                previous_source.generated_content or "(none)",
                "",
                "Regeneration instruction:",
                "Improve or replace the previous generated output according to the operator notes while preserving the selected child objective, parent/workstream objective, lineage, and sibling context.",
            ]
        )
    else:
        lines.extend(
            [
                "",
                "PREVIOUS GENERATED OUTPUT CONTEXT",
                "---------------------------------",
                "No previous child output source is available. Generate fresh output using the operator notes and prompt context.",
            ]
        )

    return "\n".join(lines).rstrip()


def child_output_source_with_regeneration_metadata(
    source: ChildOutputSource,
    *,
    operator_notes: Any = None,
    previous_source_id: str = "",
    regeneration_index: int = 1,
) -> ChildOutputSource:
    """
    Attach V5.9.4 regeneration metadata to a generated ChildOutputSource.

    This does not accept the output and does not write upward-source metadata.
    """

    metadata = dict(source.metadata or {})
    note_lines = _clean_operator_note_lines(operator_notes)

    metadata[CHILD_OUTPUT_REGENERATION_METADATA_KEY] = {
        "regeneration_version": CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION,
        "regenerated_with_operator_notes": bool(note_lines),
        "operator_notes": note_lines,
        "previous_source_id": _clean_text(previous_source_id),
        "regeneration_index": int(regeneration_index or 1),
        "regenerated_at": _utc_now_iso(),
        "automatic_revision_loop": False,
        "operator_controlled": True,
        "requires_operator_acceptance": True,
        "upward_source_metadata_written": False,
    }

    return replace(
        source,
        metadata=metadata,
    )


def format_child_output_regeneration_metadata(
    source: Optional[ChildOutputSource],
) -> str:
    lines = [
        "CHILD OUTPUT REGENERATION",
        "=========================",
        f"Version: {CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION}",
    ]

    if source is None:
        lines.extend(
            [
                "Regenerated: False",
                "Message: No child output source is available.",
            ]
        )
        return "\n".join(lines)

    metadata = dict(source.metadata or {})
    payload = metadata.get(CHILD_OUTPUT_REGENERATION_METADATA_KEY)

    if not isinstance(payload, dict):
        lines.extend(
            [
                "Regenerated: False",
                "Message: Latest child output was not produced by V5.9.4 regeneration.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "Regenerated: True",
            f"Previous Source ID: {payload.get('previous_source_id') or '(none)'}",
            f"Regeneration Index: {payload.get('regeneration_index', 1)}",
            f"Regenerated At: {payload.get('regenerated_at') or '(unknown)'}",
            f"Requires Operator Acceptance: {payload.get('requires_operator_acceptance', True)}",
            f"Automatic Revision Loop: {payload.get('automatic_revision_loop', False)}",
            "",
            "Operator Notes:",
        ]
    )

    notes = list(payload.get("operator_notes", []) or [])

    if notes:
        for note in notes:
            lines.append(f"- {note}")
    else:
        lines.append("- none")

    return "\n".join(lines).rstrip()

def parent_synthesis_review_item_targets_child_label(
    item: ParentSynthesisReviewItem,
    *,
    child_label: str,
) -> bool:
    """
    V5.9.6 check whether a review item appears to target a selected child.

    This is intentionally conservative:
    - it uses the existing review-item child-label parser
    - it does not choose a branch automatically
    - the caller still decides which selected child is active
    """

    if item is None:
        return False

    parsed_child_label = _normalize_review_text(
        _review_item_child_label(getattr(item, "prompt", ""))
    )
    requested_child_label = _normalize_review_text(child_label)

    if not parsed_child_label or not requested_child_label:
        return False

    return parsed_child_label == requested_child_label


def build_regeneration_feedback_from_review_item(
    item: ParentSynthesisReviewItem,
    *,
    target_child_label: str,
    operator_bridge_ref: str,
    created_at: Optional[str] = None,
) -> ParentSynthesisReviewItemRegenerationFeedback:
    """
    V5.9.6 convert one revision-requested review item into operator regeneration notes.

    Bridge only:
    - does not regenerate child output
    - does not answer the review item
    - does not mutate ObjectiveTree
    - does not write upward-source metadata
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    """

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if item is None:
        blocking_flags.append("missing_review_item")

    cleaned_child_label = _clean_text(target_child_label)
    cleaned_bridge_ref = _clean_text(operator_bridge_ref)
    bridge_time = _clean_text(created_at) or _utc_now_iso()

    if not cleaned_child_label:
        blocking_flags.append("missing_target_child_label")

    if not cleaned_bridge_ref:
        blocking_flags.append("missing_operator_bridge_ref")

    if item is not None:
        if item.status != PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
            blocking_flags.append("review_item_not_revision_requested")

        if not parent_synthesis_review_item_targets_child_label(
            item,
            child_label=cleaned_child_label,
        ):
            blocking_flags.append("review_item_does_not_target_selected_child")

    if blocking_flags:
        return ParentSynthesisReviewItemRegenerationFeedback(
            feedback_version=PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION,
            review_item_id=getattr(item, "review_item_id", "") if item is not None else "",
            review_item_type=getattr(item, "item_type", "") if item is not None else "",
            review_item_status=getattr(item, "status", "") if item is not None else "",
            source_artifact_id=getattr(item, "source_artifact_id", "") if item is not None else "",
            owner_objective_node_id=getattr(item, "owner_objective_node_id", "") if item is not None else "",
            target_child_label=cleaned_child_label,
            source_prompt=getattr(item, "prompt", "") if item is not None else "",
            source_reason=getattr(item, "reason", "") if item is not None else "",
            source_priority=getattr(item, "priority", "") if item is not None else "",
            regeneration_notes="",
            operator_bridge_ref=cleaned_bridge_ref,
            created_at=bridge_time,
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    prompt = _clean_text(item.prompt)
    reason = _clean_text(item.reason)
    priority = _clean_text(item.priority) or "normal"

    regeneration_notes = "\n".join(
        [
            f"Review item targeted for regeneration: {item.review_item_id}",
            f"Target child: {cleaned_child_label}",
            f"Review type: {item.item_type}",
            f"Priority: {priority}",
            f"Review prompt: {prompt}",
            f"Review reason: {reason}",
            "",
            "Regeneration instruction:",
            (
                "Regenerate the selected child output so it addresses this review item. "
                "Preserve the selected child objective, immediate parent/workstream, "
                "lineage, sibling context, and parent-synthesis usefulness."
            ),
        ]
    ).strip()

    return ParentSynthesisReviewItemRegenerationFeedback(
        feedback_version=PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION,
        review_item_id=item.review_item_id,
        review_item_type=item.item_type,
        review_item_status=item.status,
        source_artifact_id=item.source_artifact_id,
        owner_objective_node_id=item.owner_objective_node_id,
        target_child_label=cleaned_child_label,
        source_prompt=prompt,
        source_reason=reason,
        source_priority=priority,
        regeneration_notes=regeneration_notes,
        operator_bridge_ref=cleaned_bridge_ref,
        created_at=bridge_time,
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def first_revision_requested_review_item_for_child(
    result: ParentSynthesisReviewCaptureResult,
    *,
    child_label: str,
) -> Optional[ParentSynthesisReviewItem]:
    """
    V5.9.6 find the first revision-requested item matching the selected child.

    This does not choose a branch. The caller must provide the selected child label.
    """

    if result is None:
        return None

    for item in result.review_items:
        if item.status != PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
            continue

        if parent_synthesis_review_item_targets_child_label(
            item,
            child_label=child_label,
        ):
            return item

    return None


def format_parent_synthesis_review_item_regeneration_feedback(
    feedback: Optional[ParentSynthesisReviewItemRegenerationFeedback],
) -> str:
    lines = [
        "REVIEW ITEM → REGENERATION FEEDBACK",
        "===================================",
        f"Version: {PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION}",
    ]

    if feedback is None:
        lines.extend(
            [
                "Feedback Built: False",
                "Message: No review item regeneration feedback has been built yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Feedback Built: {not feedback.blocking_flags}",
            f"Review Item ID: {feedback.review_item_id}",
            f"Review Item Type: {feedback.review_item_type}",
            f"Review Item Status: {feedback.review_item_status}",
            f"Target Child: {feedback.target_child_label}",
            f"Source Artifact ID: {feedback.source_artifact_id}",
            f"Owner Objective Node ID: {feedback.owner_objective_node_id}",
            f"Operator Bridge Ref: {feedback.operator_bridge_ref}",
            f"Created At: {feedback.created_at}",
            "",
            f"Warnings: {feedback.warning_flags or 'none'}",
            f"Blocking: {feedback.blocking_flags or 'none'}",
            "",
            "Regeneration Notes:",
        ]
    )

    if feedback.regeneration_notes:
        lines.append(feedback.regeneration_notes)
    else:
        lines.append("(none)")

    return "\n".join(lines).rstrip()

def _child_source_ids_from_parent_synthesis_packet(
    packet: Optional[ParentSynthesisPacket],
) -> list[str]:
    if packet is None:
        return []

    metadata = dict(getattr(packet, "metadata", {}) or {})
    accepted_metadata = metadata.get(ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY)

    source_ids: list[str] = []

    if isinstance(accepted_metadata, dict):
        readiness_gate = accepted_metadata.get("readiness_gate", {})

        if isinstance(readiness_gate, dict):
            child_statuses = readiness_gate.get("child_statuses", [])

            if isinstance(child_statuses, list):
                for status in child_statuses:
                    if not isinstance(status, dict):
                        continue

                    source_id = _clean_text(status.get("source_id", ""))

                    if source_id:
                        source_ids.append(source_id)

    if source_ids:
        return _dedupe_strings(source_ids)

    return _dedupe_strings(list(getattr(packet, "child_packet_refs", []) or []))


def build_parent_synthesis_rebuild_result(
    *,
    previous_packet: Optional[ParentSynthesisPacket],
    previous_artifact: Optional[ParentSynthesisArtifact],
    rebuilt_packet: Optional[ParentSynthesisPacket],
    rebuilt_artifact: Optional[ParentSynthesisArtifact],
    readiness_result: Optional[ParentSynthesisReadinessGateResult],
    rebuild_index: int = 1,
    metadata: Optional[dict[str, Any]] = None,
) -> ParentSynthesisRebuildResult:
    """
    V5.9.7 summarize an explicit parent synthesis rebuild from accepted outputs.

    Rebuild result only:
    - does not call AI
    - does not mutate ObjectiveTree
    - does not attach artifacts
    - does not capture review items
    - does not create RuntimeTasks
    - does not mutate RuntimeTopology
    """

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if previous_packet is None:
        warning_flags.append("missing_previous_parent_synthesis_packet")

    if previous_artifact is None:
        warning_flags.append("missing_previous_parent_synthesis_artifact")

    if rebuilt_packet is None:
        blocking_flags.append("missing_rebuilt_parent_synthesis_packet")

    if rebuilt_artifact is None:
        blocking_flags.append("missing_rebuilt_parent_synthesis_artifact")

    if readiness_result is None:
        blocking_flags.append("missing_parent_synthesis_readiness_result")
    elif not getattr(readiness_result, "ready", False):
        blocking_flags.append("parent_synthesis_not_ready")

    previous_packet_id = _clean_text(
        getattr(previous_packet, "synthesis_packet_id", "")
    )
    rebuilt_packet_id = _clean_text(
        getattr(rebuilt_packet, "synthesis_packet_id", "")
    )
    previous_artifact_id = _clean_text(
        getattr(previous_artifact, "artifact_id", "")
    )
    rebuilt_artifact_id = _clean_text(
        getattr(rebuilt_artifact, "artifact_id", "")
    )

    previous_child_source_ids = _child_source_ids_from_parent_synthesis_packet(
        previous_packet
    )
    rebuilt_child_source_ids = _child_source_ids_from_parent_synthesis_packet(
        rebuilt_packet
    )

    changed_child_source_ids = [
        source_id
        for source_id in rebuilt_child_source_ids
        if source_id not in previous_child_source_ids
    ]
    unchanged_child_source_ids = [
        source_id
        for source_id in rebuilt_child_source_ids
        if source_id in previous_child_source_ids
    ]

    if previous_child_source_ids and not changed_child_source_ids:
        warning_flags.append("no_changed_child_source_ids_detected")

    if not previous_child_source_ids:
        warning_flags.append("missing_previous_child_source_ids")

    if not rebuilt_child_source_ids:
        warning_flags.append("missing_rebuilt_child_source_ids")

    parent_id = _clean_text(
        getattr(readiness_result, "parent_objective_node_id", "")
        if readiness_result is not None
        else getattr(rebuilt_packet, "selected_parent_node_id", "")
    )
    parent_label = _clean_text(
        getattr(readiness_result, "parent_label", "")
        if readiness_result is not None
        else getattr(rebuilt_packet, "selected_parent_label", "")
    )

    accepted_count = int(
        getattr(readiness_result, "accepted_child_count", 0)
        if readiness_result is not None
        else 0
    )
    total_count = int(
        getattr(readiness_result, "total_child_count", 0)
        if readiness_result is not None
        else 0
    )

    rebuilt = not blocking_flags

    if rebuilt:
        message = (
            f"Rebuilt V5.9.7 parent synthesis draft for {parent_label} from "
            f"{accepted_count}/{total_count} accepted child output(s); "
            f"changed child source refs={len(changed_child_source_ids)}."
        )
    else:
        message = (
            f"Cannot rebuild V5.9.7 parent synthesis draft for "
            f"{parent_label or parent_id or 'selected parent'}: {blocking_flags}."
        )

    return ParentSynthesisRebuildResult(
        rebuild_version=PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION,
        rebuilt=rebuilt,
        message=message,
        parent_objective_node_id=parent_id,
        parent_label=parent_label,
        previous_packet_id=previous_packet_id,
        rebuilt_packet_id=rebuilt_packet_id,
        previous_artifact_id=previous_artifact_id,
        rebuilt_artifact_id=rebuilt_artifact_id,
        total_child_count=total_count,
        accepted_child_count=accepted_count,
        previous_child_source_ids=previous_child_source_ids,
        rebuilt_child_source_ids=rebuilt_child_source_ids,
        changed_child_source_ids=changed_child_source_ids,
        unchanged_child_source_ids=unchanged_child_source_ids,
        rebuild_index=max(1, int(rebuild_index or 1)),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        rebuilt_at=_utc_now_iso(),
        metadata=dict(metadata or {}),
    )


def format_parent_synthesis_rebuild_result(
    result: Optional[ParentSynthesisRebuildResult],
) -> str:
    lines = [
        "PARENT SYNTHESIS REBUILD",
        "========================",
        f"Version: {PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION}",
    ]

    if result is None:
        lines.extend(
            [
                "Rebuilt: False",
                "Message: No parent synthesis rebuild has been performed yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            f"Rebuilt: {result.rebuilt}",
            f"Message: {result.message}",
            f"Parent: {result.parent_label}",
            f"Parent Node ID: {result.parent_objective_node_id}",
            f"Previous Packet ID: {result.previous_packet_id or '(none)'}",
            f"Rebuilt Packet ID: {result.rebuilt_packet_id or '(none)'}",
            f"Previous Artifact ID: {result.previous_artifact_id or '(none)'}",
            f"Rebuilt Artifact ID: {result.rebuilt_artifact_id or '(none)'}",
            f"Accepted Child Outputs: {result.accepted_child_count}/{result.total_child_count}",
            f"Rebuild Index: {result.rebuild_index}",
            f"Rebuilt At: {result.rebuilt_at}",
            "",
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
            "",
            "Child Source Refs:",
            f"- Previous: {result.previous_child_source_ids or 'none'}",
            f"- Rebuilt: {result.rebuilt_child_source_ids or 'none'}",
            f"- Changed: {result.changed_child_source_ids or 'none'}",
            f"- Unchanged: {result.unchanged_child_source_ids or 'none'}",
        ]
    )

    return "\n".join(lines).rstrip()