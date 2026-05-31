from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Optional
from uuid import uuid4

from higher_synthesis import (
    HigherSynthesisPacket,
    HigherSynthesisRootDraftPreview,
    build_higher_synthesis_root_draft_preview_from_packet,
    validate_higher_synthesis_packet,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.7
# PROVIDER-BASED HIGHER ROOT DRAFT GENERATION
# ============================================================
#
# Purpose:
# - Convert a ready V5.13.4 HigherSynthesisPacket into a provider prompt.
# - Ask a provider to synthesize a higher/root-level draft candidate from
#   multiple preserved workstream parent artifacts.
# - Preserve workstream identity, source packet refs, and generation provenance.
#
# Boundary:
# - Generates an unattached draft candidate only.
# - No ObjectiveTree mutation.
# - No root artifact attachment.
# - No operator approval/save.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No Production / Cycle Mode resume.


HIGHER_SYNTHESIS_GENERATION_VERSION = (
    "v5_13_7_provider_based_higher_root_draft_generation"
)

HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED = (
    "generated_root_draft_candidate"
)

HIGHER_SYNTHESIS_GENERATION_STATUS_BLOCKED = "blocked"

HIGHER_SYNTHESIS_GENERATED_DRAFT_ARTIFACT_TYPE = (
    "Generated Higher-Level Root Draft Candidate"
)


@dataclass(frozen=True)
class HigherSynthesisGeneratedRootDraft:
    version: str
    draft_id: str
    built: bool
    status: str

    source_packet_id: str
    source_preview_id: str
    root_node_id: str
    root_label: str

    provider_name: str
    provider_run_ref: str

    title: str
    generated_content: str
    synthesis_summary: str
    workstream_source_labels: list[str] = field(default_factory=list)
    source_artifact_ids: list[str] = field(default_factory=list)
    carried_forward_facts: list[str] = field(default_factory=list)

    ready_for_operator_review: bool = False
    attached_to_objective_tree: bool = False
    question_interruption_required: bool = False

    prompt_used: str = ""
    created_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisGenerationResult:
    version: str
    generated: bool
    status: str
    draft: Optional[HigherSynthesisGeneratedRootDraft] = None
    prompt_used: str = ""
    provider_name: str = ""
    provider_run_ref: str = ""
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisGeneratedRootDraftValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _make_draft_id(root_node_id: str) -> str:
    cleaned_root_id = _clean_text(root_node_id) or "root"
    return f"higher_root_generated_draft_{cleaned_root_id}_{uuid4().hex[:12]}"


def _make_provider_run_ref(provider_name: str, root_node_id: str) -> str:
    cleaned_provider = _clean_text(provider_name) or "provider"
    cleaned_root_id = _clean_text(root_node_id) or "root"
    return (
        f"v5_13_7_provider_run_{cleaned_provider}_"
        f"{cleaned_root_id}_{uuid4().hex[:12]}"
    )


def build_higher_synthesis_generation_prompt_from_packet(
    packet: HigherSynthesisPacket,
    *,
    preview: Optional[HigherSynthesisRootDraftPreview] = None,
) -> str:
    """
    Build the provider prompt for higher/root draft generation.

    The prompt preserves each workstream as a distinct source instead of
    flattening the whole ObjectiveTree into anonymous context.
    """

    validation = validate_higher_synthesis_packet(packet)

    if not validation.is_valid or not packet.ready_for_higher_level_draft_preview:
        return ""

    if preview is None:
        preview = build_higher_synthesis_root_draft_preview_from_packet(packet)

    lines = [
        "PROJECT CRANKSHAFT V5.13.7 — HIGHER ROOT DRAFT GENERATION",
        "==========================================================",
        "",
        "Task:",
        "Generate a coherent higher-level/root draft candidate using the preserved",
        "workstream parent artifacts below.",
        "",
        "Root Objective:",
        packet.root_label,
        "",
        "Rules:",
        "- Preserve each workstream's role and source identity.",
        "- Synthesize upward; do not merely list the workstreams.",
        "- Use Story Foundation as premise / promise / theme context when available.",
        "- Use Character System as character / relationship / conflict context when available.",
        "- Use Plot and Chapter Structure as sequence / escalation / payoff context when available.",
        "- Do not invent review questions merely because some details are missing.",
        "- Missing workstreams may be noted briefly, but they must not block this first draft.",
        "- The output is a draft candidate for operator review, not a final approved artifact.",
        "",
        "Available Workstream Inputs:",
    ]

    for index, item in enumerate(packet.workstream_inputs, start=1):
        lines.extend(
            [
                "",
                f"{index}. {item.workstream_label}",
                f"Artifact ID: {item.latest_artifact_id}",
                f"Artifact Title: {item.latest_artifact_title}",
                "Integrated Summary:",
                item.integrated_summary,
            ]
        )

        if item.accepted_facts:
            lines.append("Accepted Facts:")
            lines.extend(f"- {fact}" for fact in item.accepted_facts)

        if item.source_child_packet_refs:
            lines.append("Source Child Packet Refs:")
            lines.extend(f"- {ref}" for ref in item.source_child_packet_refs)

    if packet.missing_workstream_labels:
        lines.extend(
            [
                "",
                "Missing Workstreams:",
            ]
        )
        lines.extend(f"- {label}" for label in packet.missing_workstream_labels)

    lines.extend(
        [
            "",
            "Deterministic Preview Outline:",
        ]
    )

    if preview is not None and preview.integrated_root_outline:
        lines.extend(f"- {line}" for line in preview.integrated_root_outline)
    else:
        lines.append("- No deterministic preview outline available.")

    lines.extend(
        [
            "",
            "Required Output:",
            "Write a root-facing draft candidate with:",
            "1. A concise synthesis title.",
            "2. A readable integrated overview.",
            "3. A section showing how each available workstream contributes.",
            "4. A short note about missing workstreams, if any.",
            "5. A clear statement that this is an operator-review draft candidate.",
        ]
    )

    return "\n".join(lines).strip()


def _provider_text(response: Any) -> str:
    if response is None:
        return ""

    if isinstance(response, str):
        return response.strip()

    for attr in ("text", "content", "message", "generated_content", "response"):
        value = getattr(response, attr, None)

        if value:
            return str(value).strip()

    if isinstance(response, dict):
        for key in ("text", "content", "message", "generated_content", "response"):
            value = response.get(key)

            if value:
                return str(value).strip()

    return str(response).strip()


def _blocking_result(
    *,
    message: str,
    blocking_flags: list[str],
    packet: Optional[HigherSynthesisPacket] = None,
    prompt_used: str = "",
    provider_name: str = "",
    provider_run_ref: str = "",
) -> HigherSynthesisGenerationResult:
    return HigherSynthesisGenerationResult(
        version=HIGHER_SYNTHESIS_GENERATION_VERSION,
        generated=False,
        status=HIGHER_SYNTHESIS_GENERATION_STATUS_BLOCKED,
        draft=None,
        prompt_used=prompt_used,
        provider_name=provider_name,
        provider_run_ref=provider_run_ref,
        message=message,
        blocking_flags=blocking_flags,
    )


def generate_higher_synthesis_root_draft_from_packet(
    *,
    packet: HigherSynthesisPacket,
    provider: Callable[[str], Any],
    provider_name: str = "higher_synthesis_provider",
    draft_id: Optional[str] = None,
    provider_run_ref: Optional[str] = None,
    created_at: Optional[str] = None,
) -> HigherSynthesisGenerationResult:
    """
    Generate a higher/root draft candidate from a ready packet.

    The provider may be a fake test provider or a live model adapter. This
    function does not know or care which one it is. It only requires a callable
    that accepts a prompt string and returns text-like content.
    """

    validation = validate_higher_synthesis_packet(packet)

    if not validation.is_valid:
        return _blocking_result(
            message="Cannot generate higher synthesis draft: packet is invalid.",
            blocking_flags=list(validation.blocking_flags),
            packet=packet,
            provider_name=provider_name,
        )

    if not packet.ready_for_higher_level_draft_preview:
        return _blocking_result(
            message=(
                "Cannot generate higher synthesis draft: packet is not ready "
                "for a higher-level draft preview."
            ),
            blocking_flags=["higher_synthesis_packet_not_ready_for_generation"],
            packet=packet,
            provider_name=provider_name,
        )

    preview = build_higher_synthesis_root_draft_preview_from_packet(packet)
    prompt = build_higher_synthesis_generation_prompt_from_packet(
        packet,
        preview=preview,
    )

    if not prompt:
        return _blocking_result(
            message="Cannot generate higher synthesis draft: prompt could not be built.",
            blocking_flags=["higher_synthesis_generation_prompt_empty"],
            packet=packet,
            prompt_used=prompt,
            provider_name=provider_name,
        )

    if not callable(provider):
        return _blocking_result(
            message="Cannot generate higher synthesis draft: provider is not callable.",
            blocking_flags=["provider_not_callable"],
            packet=packet,
            prompt_used=prompt,
            provider_name=provider_name,
        )

    actual_provider_run_ref = (
        _clean_text(provider_run_ref)
        or _make_provider_run_ref(provider_name, packet.root_node_id)
    )

    try:
        response = provider(prompt)
    except Exception as exc:  # pragma: no cover - defensive runtime boundary
        return _blocking_result(
            message=f"Provider failed during higher synthesis generation: {exc}",
            blocking_flags=["provider_call_failed"],
            packet=packet,
            prompt_used=prompt,
            provider_name=provider_name,
            provider_run_ref=actual_provider_run_ref,
        )

    generated_text = _provider_text(response)

    if not generated_text:
        return _blocking_result(
            message="Provider returned no higher synthesis draft content.",
            blocking_flags=["provider_returned_empty_content"],
            packet=packet,
            prompt_used=prompt,
            provider_name=provider_name,
            provider_run_ref=actual_provider_run_ref,
        )

    workstream_labels = [
        item.workstream_label
        for item in packet.workstream_inputs
    ]
    artifact_ids = [
        item.latest_artifact_id
        for item in packet.workstream_inputs
    ]

    carried_facts: list[str] = []

    for item in packet.workstream_inputs:
        for fact in item.accepted_facts:
            carried_facts.append(f"{item.workstream_label}: {fact}")

    draft = HigherSynthesisGeneratedRootDraft(
        version=HIGHER_SYNTHESIS_GENERATION_VERSION,
        draft_id=_clean_text(draft_id) or _make_draft_id(packet.root_node_id),
        built=True,
        status=HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED,
        source_packet_id=packet.packet_id,
        source_preview_id=preview.preview_id,
        root_node_id=packet.root_node_id,
        root_label=packet.root_label,
        provider_name=provider_name,
        provider_run_ref=actual_provider_run_ref,
        title=f"{packet.root_label} — Generated Higher-Level Draft Candidate",
        generated_content=generated_text,
        synthesis_summary=(
            f"Provider-generated higher/root draft candidate synthesized from "
            f"{len(packet.workstream_inputs)} preserved workstream artifact(s)."
        ),
        workstream_source_labels=workstream_labels,
        source_artifact_ids=artifact_ids,
        carried_forward_facts=carried_facts,
        ready_for_operator_review=True,
        attached_to_objective_tree=False,
        question_interruption_required=False,
        prompt_used=prompt,
        created_at=_clean_text(created_at) or _utc_now_iso(),
        metadata={
            "higher_synthesis_generation_version": HIGHER_SYNTHESIS_GENERATION_VERSION,
            "source_packet_version": packet.version,
            "source_packet_id": packet.packet_id,
            "source_preview_id": preview.preview_id,
            "source_workstream_count": len(packet.workstream_inputs),
            "provider_name": provider_name,
            "provider_run_ref": actual_provider_run_ref,
            "requires_operator_review": True,
            "attached_to_objective_tree": False,
            "does_not_capture_questions": True,
            "does_not_mutate_objective_tree": True,
        },
    )

    return HigherSynthesisGenerationResult(
        version=HIGHER_SYNTHESIS_GENERATION_VERSION,
        generated=True,
        status=HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED,
        draft=draft,
        prompt_used=prompt,
        provider_name=provider_name,
        provider_run_ref=actual_provider_run_ref,
        message=(
            "Generated higher-level root draft candidate from preserved "
            "workstream artifacts. Draft remains unattached until operator approval."
        ),
        blocking_flags=[],
    )


def validate_higher_synthesis_generated_root_draft(
    draft: HigherSynthesisGeneratedRootDraft,
) -> HigherSynthesisGeneratedRootDraftValidationResult:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if draft is None:
        return HigherSynthesisGeneratedRootDraftValidationResult(
            is_valid=False,
            blocking_flags=["missing_higher_synthesis_generated_root_draft"],
        )

    if draft.version != HIGHER_SYNTHESIS_GENERATION_VERSION:
        blocking_flags.append("unexpected_higher_synthesis_generation_version")

    if not draft.built:
        blocking_flags.append("generated_root_draft_not_built")

    if draft.status != HIGHER_SYNTHESIS_GENERATION_STATUS_GENERATED:
        blocking_flags.append("generated_root_draft_status_not_generated")

    if not _clean_text(draft.draft_id):
        blocking_flags.append("missing_generated_root_draft_id")

    if not _clean_text(draft.source_packet_id):
        blocking_flags.append("missing_source_packet_id")

    if not _clean_text(draft.root_node_id):
        blocking_flags.append("missing_root_node_id")

    if not _clean_text(draft.generated_content):
        blocking_flags.append("missing_generated_content")

    if not draft.workstream_source_labels:
        blocking_flags.append("missing_workstream_source_labels")

    if not draft.source_artifact_ids:
        blocking_flags.append("missing_source_artifact_ids")

    if draft.attached_to_objective_tree:
        blocking_flags.append("draft_should_not_be_attached_in_v5_13_7")

    if draft.question_interruption_required:
        blocking_flags.append("question_interruption_required")

    if not draft.ready_for_operator_review:
        warning_flags.append("draft_not_marked_ready_for_operator_review")

    return HigherSynthesisGeneratedRootDraftValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_higher_synthesis_generated_root_draft(
    draft: HigherSynthesisGeneratedRootDraft | None,
) -> str:
    lines = [
        "V5.13.7 PROVIDER-GENERATED HIGHER ROOT DRAFT",
        "============================================",
    ]

    if draft is None:
        lines.extend(
            [
                "",
                "No provider-generated higher/root draft candidate exists yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Version: {draft.version}",
            f"Draft ID: {draft.draft_id}",
            f"Built: {draft.built}",
            f"Status: {draft.status}",
            f"Ready for Operator Review: {draft.ready_for_operator_review}",
            f"Attached to ObjectiveTree: {draft.attached_to_objective_tree}",
            f"Question Interruption Required: {draft.question_interruption_required}",
            "",
            f"Root Objective: {draft.root_label or '(none)'}",
            f"Root Node ID: {draft.root_node_id or '(none)'}",
            f"Source Packet ID: {draft.source_packet_id or '(none)'}",
            f"Provider: {draft.provider_name or '(none)'}",
            f"Provider Run Ref: {draft.provider_run_ref or '(none)'}",
            "",
            "TITLE",
            "-----",
            draft.title,
            "",
            "SYNTHESIS SUMMARY",
            "-----------------",
            draft.synthesis_summary,
            "",
            "WORKSTREAM SOURCES",
            "------------------",
        ]
    )

    if draft.workstream_source_labels:
        lines.extend(f"- {label}" for label in draft.workstream_source_labels)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "GENERATED CONTENT",
            "-----------------",
            draft.generated_content or "(empty)",
            "",
            "BOUNDARY",
            "--------",
            "This is a generated draft candidate only.",
            "It is not attached to the ObjectiveTree, not approved, and not final.",
            "No questions were captured and no RuntimeTask or RuntimeTopology changed.",
        ]
    )

    if draft.warning_flags:
        lines.extend(["", f"Warnings: {draft.warning_flags}"])

    if draft.blocking_flags:
        lines.extend(["", f"Blocking: {draft.blocking_flags}"])

    return "\n".join(lines)


def format_higher_synthesis_generation_result(
    result: HigherSynthesisGenerationResult | None,
) -> str:
    lines = [
        "V5.13.7 HIGHER SYNTHESIS GENERATION RESULT",
        "==========================================",
    ]

    if result is None:
        lines.extend(
            [
                "",
                "No higher synthesis generation has been attempted yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Generated: {result.generated}",
            f"Status: {result.status}",
            f"Message: {result.message}",
            f"Provider: {result.provider_name or '(none)'}",
            f"Provider Run Ref: {result.provider_run_ref or '(none)'}",
        ]
    )

    if result.draft is not None:
        lines.extend(
            [
                "",
                format_higher_synthesis_generated_root_draft(result.draft),
            ]
        )

    if result.warning_flags:
        lines.extend(["", f"Warnings: {result.warning_flags}"])

    if result.blocking_flags:
        lines.extend(["", f"Blocking: {result.blocking_flags}"])

    return "\n".join(lines)