from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from higher_synthesis_generation import (
    HigherSynthesisGeneratedRootDraft,
    validate_higher_synthesis_generated_root_draft,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.9
# HIGHER ROOT CANDIDATE ATTACHMENT CONTRACT
# ============================================================
#
# Purpose:
# - Attach an operator-approved generated higher/root draft candidate to the
#   existing root ObjectiveTree node metadata.
# - Preserve source packet, provider, workstream source labels, and approval refs.
# - Create the first durable root-level generated artifact reference.
#
# Boundary:
# - No AI call.
# - No generation.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No child regeneration.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - Metadata attachment only on the existing root node.


HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION = (
    "v5_13_9_higher_root_candidate_attachment_contract"
)

HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY = (
    "v5_13_higher_root_draft_candidates"
)

HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY = (
    "v5_13_latest_higher_root_draft_candidate"
)


@dataclass(frozen=True)
class HigherSynthesisRootDraftAttachmentResult:
    version: str
    attached: bool
    message: str

    objective_node_id: str
    objective_node_label: str
    draft_id: str
    metadata_key: str
    latest_metadata_key: str
    operator_approval_ref: str

    attached_draft_refs: list[str] = field(default_factory=list)
    source_packet_id: str = ""
    provider_run_ref: str = ""
    attached_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _node_metadata(node: Any) -> dict[str, Any]:
    metadata = getattr(node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}
        try:
            node.metadata = metadata
        except Exception:
            return {}

    return metadata


def _result_blocked(
    *,
    message: str,
    objective_node_id: str = "",
    objective_node_label: str = "",
    draft_id: str = "",
    operator_approval_ref: str = "",
    blocking_flags: Optional[list[str]] = None,
    warning_flags: Optional[list[str]] = None,
) -> HigherSynthesisRootDraftAttachmentResult:
    return HigherSynthesisRootDraftAttachmentResult(
        version=HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION,
        attached=False,
        message=message,
        objective_node_id=objective_node_id,
        objective_node_label=objective_node_label,
        draft_id=draft_id,
        metadata_key=HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
        latest_metadata_key=HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY,
        operator_approval_ref=operator_approval_ref,
        attached_draft_refs=[],
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )


def _draft_payload(
    *,
    draft: HigherSynthesisGeneratedRootDraft,
    operator_approval_ref: str,
    notes: str,
    attached_at: str,
) -> dict[str, Any]:
    return {
        "attachment_version": HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION,
        "draft_id": draft.draft_id,
        "root_node_id": draft.root_node_id,
        "root_label": draft.root_label,
        "title": draft.title,
        "source_packet_id": draft.source_packet_id,
        "source_preview_id": draft.source_preview_id,
        "provider_name": draft.provider_name,
        "provider_run_ref": draft.provider_run_ref,
        "workstream_source_labels": list(draft.workstream_source_labels),
        "source_artifact_ids": list(draft.source_artifact_ids),
        "ready_for_operator_review": draft.ready_for_operator_review,
        "attached_to_objective_tree": True,
        "question_interruption_required": draft.question_interruption_required,
        "operator_approval_ref": operator_approval_ref,
        "attached_at": attached_at,
        "notes": notes,
        "draft": draft.to_dict(),
    }


def attach_higher_synthesis_root_draft_to_objective_node(
    *,
    tree: Any,
    objective_node_id: str,
    draft: HigherSynthesisGeneratedRootDraft,
    operator_approval_ref: str,
    notes: str = "",
    attached_at: Optional[str] = None,
) -> HigherSynthesisRootDraftAttachmentResult:
    """
    Attach a generated higher/root draft candidate to the existing root node.

    This is an operator-approved metadata attachment only. It does not generate,
    mutate ObjectiveTree structure, capture questions, or create RuntimeTasks.
    """

    cleaned_node_id = _clean_text(objective_node_id)
    cleaned_approval_ref = _clean_text(operator_approval_ref)
    actual_attached_at = _clean_text(attached_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _result_blocked(
            message="Cannot attach higher root draft: no ObjectiveTree is available.",
            objective_node_id=cleaned_node_id,
            draft_id=_clean_text(getattr(draft, "draft_id", "")),
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["missing_objective_tree"],
        )

    if not cleaned_node_id:
        return _result_blocked(
            message="Cannot attach higher root draft: objective_node_id is missing.",
            draft_id=_clean_text(getattr(draft, "draft_id", "")),
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["missing_objective_node_id"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return _result_blocked(
            message="Cannot attach higher root draft: target node does not exist.",
            objective_node_id=cleaned_node_id,
            draft_id=_clean_text(getattr(draft, "draft_id", "")),
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["target_objective_node_not_found"],
        )

    node = tree.get_node(cleaned_node_id)
    node_label = _clean_text(getattr(node, "label", "")) or cleaned_node_id

    if draft is None:
        return _result_blocked(
            message="Cannot attach higher root draft: draft candidate is missing.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["missing_higher_root_draft_candidate"],
        )

    validation = validate_higher_synthesis_generated_root_draft(draft)

    if not validation.is_valid:
        return _result_blocked(
            message="Cannot attach higher root draft: draft candidate is invalid.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            draft_id=_clean_text(getattr(draft, "draft_id", "")),
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=list(validation.blocking_flags),
            warning_flags=list(validation.warning_flags),
        )

    if cleaned_node_id != _clean_text(draft.root_node_id):
        return _result_blocked(
            message="Cannot attach higher root draft: selected node does not match draft root node.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            draft_id=draft.draft_id,
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["selected_node_does_not_match_draft_root_node"],
        )

    if not cleaned_approval_ref:
        return _result_blocked(
            message="Cannot attach higher root draft: operator approval ref is missing.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            draft_id=draft.draft_id,
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["missing_operator_approval_ref"],
        )

    metadata = _node_metadata(node)

    existing_payloads = metadata.get(
        HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
        [],
    )

    if not isinstance(existing_payloads, list):
        existing_payloads = []

    existing_refs = [
        _clean_text(payload.get("draft_id", ""))
        for payload in existing_payloads
        if isinstance(payload, dict)
    ]

    if draft.draft_id in existing_refs:
        return _result_blocked(
            message="Cannot attach higher root draft: draft is already attached to this node.",
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            draft_id=draft.draft_id,
            operator_approval_ref=cleaned_approval_ref,
            blocking_flags=["duplicate_higher_root_draft_attachment"],
        )

    payload = _draft_payload(
        draft=draft,
        operator_approval_ref=cleaned_approval_ref,
        notes=notes,
        attached_at=actual_attached_at,
    )

    updated_payloads = list(existing_payloads)
    updated_payloads.append(payload)

    metadata[HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY] = updated_payloads
    metadata[HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY] = payload
    node.metadata = metadata

    attached_refs = [
        _clean_text(item.get("draft_id", ""))
        for item in updated_payloads
        if isinstance(item, dict) and _clean_text(item.get("draft_id", ""))
    ]

    return HigherSynthesisRootDraftAttachmentResult(
        version=HIGHER_SYNTHESIS_ROOT_DRAFT_ATTACHMENT_VERSION,
        attached=True,
        message=(
            f"Attached generated higher/root draft candidate {draft.draft_id} "
            f"to {node_label}."
        ),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        draft_id=draft.draft_id,
        metadata_key=HIGHER_SYNTHESIS_ROOT_DRAFT_METADATA_KEY,
        latest_metadata_key=HIGHER_SYNTHESIS_LATEST_ROOT_DRAFT_METADATA_KEY,
        operator_approval_ref=cleaned_approval_ref,
        attached_draft_refs=attached_refs,
        source_packet_id=draft.source_packet_id,
        provider_run_ref=draft.provider_run_ref,
        attached_at=actual_attached_at,
        warning_flags=[],
        blocking_flags=[],
    )


def format_higher_synthesis_root_draft_attachment_result(
    result: HigherSynthesisRootDraftAttachmentResult | None,
) -> str:
    lines = [
        "V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT",
        "========================================",
    ]

    if result is None:
        lines.extend(
            [
                "",
                "No generated higher/root draft candidate has been attached yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Attached: {result.attached}",
            f"Message: {result.message}",
            f"Root Node: {result.objective_node_label or '(none)'}",
            f"Root Node ID: {result.objective_node_id or '(none)'}",
            f"Draft ID: {result.draft_id or '(none)'}",
            f"Source Packet ID: {result.source_packet_id or '(none)'}",
            f"Provider Run Ref: {result.provider_run_ref or '(none)'}",
            f"Operator Approval Ref: {result.operator_approval_ref or '(none)'}",
            f"Metadata Key: {result.metadata_key}",
            f"Latest Metadata Key: {result.latest_metadata_key}",
            "",
            "ATTACHED DRAFT REFS",
            "-------------------",
        ]
    )

    if result.attached_draft_refs:
        lines.extend(f"- {ref}" for ref in result.attached_draft_refs)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "BOUNDARY",
            "--------",
            "Attachment stores the generated draft candidate on the existing root node metadata.",
            "It does not generate content, capture questions, mutate ObjectiveTree structure,",
            "create RuntimeTasks, mutate RuntimeTopology, or resume Production / Cycle Mode.",
        ]
    )

    if result.warning_flags:
        lines.extend(["", f"Warnings: {result.warning_flags}"])

    if result.blocking_flags:
        lines.extend(["", f"Blocking: {result.blocking_flags}"])

    return "\n".join(lines)