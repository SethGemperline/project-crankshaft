from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
)


# ============================================================
# PROJECT CRANKSHAFT V5.12.4
# SELECTED-NODE COLLABORATION CONTEXT PACKAGE
# ============================================================
#
# Purpose:
# - Build the read-only grounding package for future node-centered AI
#   collaboration.
# - Connect one selected review question to its inferred/explicit target node,
#   owning parent/workstream, ObjectiveTree lineage, parent synthesis artifact,
#   and accepted child upward-source context when available.
# - Make missing grounding explicit so the operator may later ask for context
#   rather than being forced to answer unexplained model assumptions.
#
# Boundary:
# - Read-only context package only.
# - No UI controls.
# - No AI/provider calls.
# - No approved guidance writeback.
# - No review item status change.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No regeneration.
# - No upward synthesis write.
# - No parent synthesis rebuild.
# - No autonomous resume.


SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION = (
    "v5_12_4_selected_node_collaboration_context_package"
)

_ACTIVE_REVIEW_ITEM_STATUSES = {
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
}


@dataclass(frozen=True)
class SelectedNodeCollaborationContextPackage:
    context_version: str
    built: bool

    operator_selected_node_id: str
    operator_selected_node_label: str

    context_node_id: str
    context_node_label: str
    context_node_description: str
    context_node_depth: int

    owning_parent_node_id: str
    owning_parent_label: str

    lineage_labels: list[str]

    selected_review_item_id: str
    selected_review_item_status: str
    selected_question_or_prompt: str

    source_artifact_id: str
    source_artifact_title: str
    source_artifact_summary: str

    active_question_count_for_context_node: int

    accepted_child_output_available: bool
    accepted_child_output_source_id: str
    accepted_child_output_summary: str
    accepted_child_output_objective: str

    available_grounding: list[str] = field(default_factory=list)
    missing_grounding: list[str] = field(default_factory=list)
    future_collaboration_affordances: list[str] = field(default_factory=list)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SelectedNodeCollaborationContextValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return str(value or "").strip()


def _value(record: Any, name: str, default: Any = "") -> Any:
    if isinstance(record, dict):
        return record.get(name, default)

    return getattr(record, name, default)


def _metadata(record: Any) -> dict[str, Any]:
    metadata = _value(record, "metadata", {})

    if not isinstance(metadata, dict):
        return {}

    return metadata


def _review_item_id(item: Any) -> str:
    return _text(
        _value(item, "review_item_id", "")
        or _value(item, "item_id", "")
        or _value(item, "id", "")
    )


def _review_item_status(item: Any) -> str:
    return _text(_value(item, "status", ""))


def _review_item_question(item: Any) -> str:
    return _text(
        _value(item, "question_or_prompt", "")
        or _value(item, "prompt", "")
        or _value(item, "question", "")
    )


def _review_item_target_parts(item: Any) -> dict[str, str]:
    metadata = _metadata(item)

    return {
        "target_type": _text(
            _value(item, "target_type", "")
            or metadata.get("target_type", "")
        ).lower(),
        "target_node_id": _text(
            _value(item, "target_node_id", "")
            or metadata.get("target_node_id", "")
        ),
        "target_label": _text(
            _value(item, "target_label", "")
            or _value(item, "target_node_label", "")
            or metadata.get("target_label", "")
            or metadata.get("target_node_label", "")
        ),
    }


def _node_metadata(node: Any) -> dict[str, Any]:
    metadata = getattr(node, "metadata", {})

    if not isinstance(metadata, dict):
        return {}

    return metadata


def _find_attached_parent_artifact_payload(
    parent_node: Any,
    artifact_id: str,
) -> dict[str, Any]:
    metadata = _node_metadata(parent_node)
    attachments = metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

    if not isinstance(attachments, list):
        return {}

    for attachment in attachments:
        if not isinstance(attachment, dict):
            continue

        if _text(attachment.get("artifact_id", "")) != artifact_id:
            continue

        artifact = attachment.get("artifact", {})

        if isinstance(artifact, dict):
            return artifact

    return {}


def _child_upward_source_payload(node: Any) -> dict[str, Any]:
    metadata = _node_metadata(node)
    payload = metadata.get(UPWARD_OUTPUT_SOURCE_METADATA_KEY, {})

    if not isinstance(payload, dict):
        return {}

    return payload


def _resolve_context_node(
    *,
    tree: Any,
    parent_node: Any,
    review_item: Any,
    operator_selected_node_id: str,
) -> Any:
    """
    Resolve which node the selected question is actually about.

    Priority:
    - explicit parent target
    - explicit target node ID
    - explicit child label
    - prompt label inference such as "Protagonist:"
    - operator-selected immediate child
    - owning parent/workstream fallback
    """

    target_parts = _review_item_target_parts(review_item)
    target_type = target_parts["target_type"]
    target_node_id = target_parts["target_node_id"]
    target_label = target_parts["target_label"].lower()
    question = _review_item_question(review_item).lower()

    if target_type == "parent":
        return parent_node

    if (
        target_node_id
        and target_node_id in getattr(tree, "nodes_by_id", {})
    ):
        return tree.get_node(target_node_id)

    child_nodes = list(tree.get_children(parent_node.objective_node_id))

    for child in child_nodes:
        child_label = _text(getattr(child, "label", "")).lower()

        if target_label and child_label == target_label:
            return child

    for child in child_nodes:
        child_label = _text(getattr(child, "label", "")).lower()

        if child_label and f"{child_label}:" in question:
            return child

    if (
        operator_selected_node_id
        and operator_selected_node_id in getattr(tree, "nodes_by_id", {})
    ):
        operator_node = tree.get_node(operator_selected_node_id)

        if (
            operator_node.objective_node_id == parent_node.objective_node_id
            or operator_node.parent_objective_node_id
            == parent_node.objective_node_id
        ):
            return operator_node

    return parent_node


def _count_active_questions_for_context_node(
    *,
    tree: Any,
    parent_node: Any,
    context_node: Any,
    review_items: list[Any],
) -> int:
    count = 0

    for item in review_items:
        if _review_item_status(item) not in _ACTIVE_REVIEW_ITEM_STATUSES:
            continue

        resolved_node = _resolve_context_node(
            tree=tree,
            parent_node=parent_node,
            review_item=item,
            operator_selected_node_id="",
        )

        if (
            resolved_node.objective_node_id
            == context_node.objective_node_id
        ):
            count += 1

    return count


def _failed_package(
    *,
    operator_selected_node_id: str,
    blocking_flags: list[str],
) -> SelectedNodeCollaborationContextPackage:
    return SelectedNodeCollaborationContextPackage(
        context_version=SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION,
        built=False,
        operator_selected_node_id=operator_selected_node_id,
        operator_selected_node_label="",
        context_node_id="",
        context_node_label="",
        context_node_description="",
        context_node_depth=0,
        owning_parent_node_id="",
        owning_parent_label="",
        lineage_labels=[],
        selected_review_item_id="",
        selected_review_item_status="",
        selected_question_or_prompt="",
        source_artifact_id="",
        source_artifact_title="",
        source_artifact_summary="",
        active_question_count_for_context_node=0,
        accepted_child_output_available=False,
        accepted_child_output_source_id="",
        accepted_child_output_summary="",
        accepted_child_output_objective="",
        available_grounding=[],
        missing_grounding=[],
        future_collaboration_affordances=[],
        warning_flags=[],
        blocking_flags=blocking_flags,
    )


def build_selected_node_collaboration_context_package(
    *,
    tree: Any,
    capture_result: Any,
    review_item: Any,
    operator_selected_node_id: str = "",
) -> SelectedNodeCollaborationContextPackage:
    """
    Build read-only grounding for one active collaboration question.

    This package is intentionally usable before live AI collaboration exists:
    the Review / Collaboration panel can preview exactly what future AI chat
    would know about the selected question.
    """

    normalized_operator_selected_node_id = _text(operator_selected_node_id)
    blocking_flags: list[str] = []
    warning_flags: list[str] = []
    available_grounding: list[str] = []
    missing_grounding: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if capture_result is None or not bool(_value(capture_result, "captured", False)):
        blocking_flags.append("missing_captured_review_set")

    if review_item is None:
        blocking_flags.append("missing_selected_review_item")

    if blocking_flags:
        return _failed_package(
            operator_selected_node_id=normalized_operator_selected_node_id,
            blocking_flags=blocking_flags,
        )

    parent_node_id = _text(_value(capture_result, "objective_node_id", ""))

    if parent_node_id not in tree.nodes_by_id:
        return _failed_package(
            operator_selected_node_id=normalized_operator_selected_node_id,
            blocking_flags=["owning_parent_node_missing_from_tree"],
        )

    parent_node = tree.get_node(parent_node_id)
    context_node = _resolve_context_node(
        tree=tree,
        parent_node=parent_node,
        review_item=review_item,
        operator_selected_node_id=normalized_operator_selected_node_id,
    )

    operator_selected_node_label = ""

    if normalized_operator_selected_node_id in tree.nodes_by_id:
        operator_selected_node_label = _text(
            tree.get_node(normalized_operator_selected_node_id).label
        )

    lineage_labels: list[str] = []

    try:
        lineage_labels = [
            _text(getattr(node, "label", ""))
            for node in tree.get_path_from_root(context_node.objective_node_id)
            if _text(getattr(node, "label", ""))
        ]
    except Exception:
        warning_flags.append("context_node_lineage_unavailable")

    if lineage_labels:
        available_grounding.append("ObjectiveTree lineage is available.")
    else:
        missing_grounding.append("ObjectiveTree lineage is unavailable.")

    artifact_id = _text(_value(capture_result, "artifact_id", ""))
    artifact_payload = _find_attached_parent_artifact_payload(
        parent_node,
        artifact_id,
    )

    artifact_title = _text(artifact_payload.get("title", ""))
    artifact_summary = _text(artifact_payload.get("integrated_summary", ""))

    if artifact_payload:
        available_grounding.append(
            "Source parent synthesis artifact is available."
        )
    else:
        missing_grounding.append(
            "Source parent synthesis artifact payload is unavailable."
        )

    upward_source = _child_upward_source_payload(context_node)
    accepted_child_output_available = bool(upward_source)
    accepted_child_output_source_id = _text(
        upward_source.get("child_output_source_id", "")
    )
    accepted_child_output_summary = _text(
        upward_source.get("parent_ready_summary", "")
    )
    accepted_child_output_objective = _text(
        upward_source.get("objective_answered", "")
    )

    if context_node.objective_node_id == parent_node.objective_node_id:
        available_grounding.append(
            "Question is grounded at the owning parent/workstream level."
        )
    elif accepted_child_output_available:
        available_grounding.append(
            "Accepted child upward-source context is available."
        )
    else:
        missing_grounding.append(
            "Accepted child upward-source context is unavailable for this node."
        )

    review_items = list(_value(capture_result, "review_items", []) or [])
    active_count = _count_active_questions_for_context_node(
        tree=tree,
        parent_node=parent_node,
        context_node=context_node,
        review_items=review_items,
    )

    if not _review_item_question(review_item):
        warning_flags.append("selected_question_text_missing")

    if not artifact_id:
        warning_flags.append("source_artifact_id_missing")

    return SelectedNodeCollaborationContextPackage(
        context_version=SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION,
        built=True,
        operator_selected_node_id=normalized_operator_selected_node_id,
        operator_selected_node_label=operator_selected_node_label,
        context_node_id=_text(context_node.objective_node_id),
        context_node_label=_text(context_node.label),
        context_node_description=_text(getattr(context_node, "description", "")),
        context_node_depth=int(getattr(context_node, "depth", 0) or 0),
        owning_parent_node_id=_text(parent_node.objective_node_id),
        owning_parent_label=_text(parent_node.label),
        lineage_labels=lineage_labels,
        selected_review_item_id=_review_item_id(review_item),
        selected_review_item_status=_review_item_status(review_item),
        selected_question_or_prompt=_review_item_question(review_item),
        source_artifact_id=artifact_id,
        source_artifact_title=artifact_title,
        source_artifact_summary=artifact_summary,
        active_question_count_for_context_node=active_count,
        accepted_child_output_available=accepted_child_output_available,
        accepted_child_output_source_id=accepted_child_output_source_id,
        accepted_child_output_summary=accepted_child_output_summary,
        accepted_child_output_objective=accepted_child_output_objective,
        available_grounding=available_grounding,
        missing_grounding=missing_grounding,
        future_collaboration_affordances=[
            "Ask for an explanation of the selected question.",
            "Ask where a premise or character assumption came from.",
            "Propose a correction or new creative direction.",
            "Approve guidance for later Production / Cycle Mode consumption.",
        ],
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def validate_selected_node_collaboration_context_package(
    package: SelectedNodeCollaborationContextPackage,
) -> SelectedNodeCollaborationContextValidationResult:
    warning_flags = list(package.warning_flags)
    blocking_flags = list(package.blocking_flags)

    if package.context_version != SELECTED_NODE_COLLABORATION_CONTEXT_PACKAGE_VERSION:
        blocking_flags.append("unsupported_context_package_version")

    if package.built:
        if not package.context_node_id:
            blocking_flags.append("missing_context_node_id")

        if not package.owning_parent_node_id:
            blocking_flags.append("missing_owning_parent_node_id")

        if not package.selected_review_item_id:
            blocking_flags.append("missing_selected_review_item_id")

        if not package.selected_question_or_prompt:
            warning_flags.append("missing_selected_question_or_prompt")

    return SelectedNodeCollaborationContextValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_selected_node_collaboration_context_package(
    package: SelectedNodeCollaborationContextPackage,
) -> str:
    lines = [
        "V5.12.4 SELECTED-NODE COLLABORATION CONTEXT PACKAGE",
        "===================================================",
        "",
        f"Built: {package.built}",
    ]

    if not package.built:
        lines.extend(
            [
                f"Blocking: {package.blocking_flags or 'none'}",
                "",
                "No collaboration grounding package is available yet.",
            ]
        )
        return "\n".join(lines)

    lineage = " > ".join(package.lineage_labels) if package.lineage_labels else "(unavailable)"

    lines.extend(
        [
            f"Context Node: {package.context_node_label}",
            f"Context Node ID: {package.context_node_id}",
            f"Owning Workstream: {package.owning_parent_label}",
            f"Owning Workstream ID: {package.owning_parent_node_id}",
            f"Lineage: {lineage}",
            f"Active Questions For Context Node: {package.active_question_count_for_context_node}",
            "",
            "SELECTED QUESTION",
            "-----------------",
            f"Status: {package.selected_review_item_status or '(unknown)'}",
            package.selected_question_or_prompt or "(question text unavailable)",
            "",
            "SOURCE PARENT ARTIFACT",
            "----------------------",
            f"Artifact ID: {package.source_artifact_id or '(unavailable)'}",
            f"Title: {package.source_artifact_title or '(unavailable)'}",
            (
                package.source_artifact_summary
                or "Source parent synthesis summary is not available."
            ),
            "",
            "ACCEPTED CHILD OUTPUT GROUNDING",
            "-------------------------------",
            f"Available: {package.accepted_child_output_available}",
        ]
    )

    if package.accepted_child_output_available:
        lines.extend(
            [
                f"Source ID: {package.accepted_child_output_source_id or '(unavailable)'}",
                (
                    package.accepted_child_output_summary
                    or "Accepted child summary is not available."
                ),
            ]
        )
    else:
        lines.append("No accepted child upward-source context is available.")

    lines.extend(
        [
            "",
            "AVAILABLE GROUNDING",
            "-------------------",
        ]
    )

    if package.available_grounding:
        lines.extend(f"- {item}" for item in package.available_grounding)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "MISSING GROUNDING",
            "-----------------",
        ]
    )

    if package.missing_grounding:
        lines.extend(f"- {item}" for item in package.missing_grounding)
    else:
        lines.append("- none")

    lines.extend(
        [
            "",
            "FUTURE AI COLLABORATION",
            "-----------------------",
        ]
    )

    lines.extend(
        f"- {item}" for item in package.future_collaboration_affordances
    )

    return "\n".join(lines)