from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from objective_tree import (
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
    ObjectiveTreeNode,
    validate_objective_tree,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
)

from objective_tree_preview import (
    ObjectiveTreePreview,
    ObjectiveTreePreviewChildNode,
    validate_objective_tree_preview,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.3
# OPERATOR-APPROVED OBJECTIVETREE NODE CREATION
# ============================================================
#
# Purpose:
# - Apply a V4.12.2 ObjectiveTreePreview to the live ObjectiveTree only after
#   explicit operator approval.
# - Create real ObjectiveTree child nodes under the preview parent node.
# - Preserve V4.12.1 metadata/provenance on each created node.
#
# Boundary:
# - Does NOT generate proposals.
# - Does NOT approve proposals by itself.
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignments.
# - Does NOT create RuntimeTasks.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute work.
# - Does NOT redraw the center map.
# - Does NOT give Judgment control authority.


OBJECTIVE_TREE_APPLICATION_VERSION = (
    "v4_12_3_operator_approved_objective_tree_node_creation"
)


@dataclass
class ObjectiveTreePreviewApplicationResult:
    """
    Result returned after applying one non-mutating preview to ObjectiveTree.

    This is the audit record for the operator-approved tree mutation.
    """

    applied: bool

    preview_id: str
    tree_id: str
    parent_objective_node_id: str
    parent_label: str

    created_node_count: int = 0
    created_objective_node_refs: List[str] = field(default_factory=list)

    preview_node_to_objective_node_ref_map: Dict[str, str] = field(default_factory=dict)
    proposed_child_to_objective_node_ref_map: Dict[str, str] = field(default_factory=dict)

    tree_validation_valid: bool = True
    tree_validation_warnings: List[str] = field(default_factory=list)

    operator_approval_ref: str = ""
    created_by: str = OBJECTIVE_TREE_APPLICATION_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _path_refs_and_labels(
    tree: ObjectiveTree,
    node: ObjectiveTreeNode,
) -> tuple[List[str], List[str]]:
    path = tree.get_path_from_root(node.objective_node_id)

    return (
        [path_node.objective_node_id for path_node in path],
        [path_node.label for path_node in path],
    )


def _replace_preview_node_ref(
    value: Any,
    *,
    preview_node_id: str,
    objective_node_id: str,
) -> str:
    text = _clean_text(value)

    if not text:
        return ""

    return text.replace(preview_node_id, objective_node_id)


def _existing_source_child_refs_under_parent(
    *,
    tree: ObjectiveTree,
    parent_objective_node_id: str,
    source_proposal_id: str,
) -> set[str]:
    existing: set[str] = set()

    for child in tree.get_children(parent_objective_node_id):
        metadata = child.metadata.get(OBJECTIVE_TREE_METADATA_KEY, {})

        if not isinstance(metadata, dict):
            continue

        if metadata.get("source_proposal_id") != source_proposal_id:
            continue

        source_child_ref = _clean_text(metadata.get("source_proposed_child_id"))

        if source_child_ref:
            existing.add(source_child_ref)

    return existing


def _preflight_preview_application(
    *,
    tree: ObjectiveTree,
    preview: ObjectiveTreePreview,
    allow_duplicate_source_children: bool,
) -> None:
    preview_validation = validate_objective_tree_preview(preview)

    if not preview_validation.is_valid:
        raise ValueError(
            "Cannot apply invalid ObjectiveTree preview. "
            f"Warnings: {preview_validation.warning_flags}"
        )

    if preview.source_parent_node_id not in tree.nodes_by_id:
        raise KeyError(
            "Cannot apply ObjectiveTree preview because parent node is missing: "
            f"{preview.source_parent_node_id}"
        )

    if not preview.child_previews:
        raise ValueError("Cannot apply ObjectiveTree preview with no child previews.")

    if allow_duplicate_source_children:
        return

    existing_source_child_refs = _existing_source_child_refs_under_parent(
        tree=tree,
        parent_objective_node_id=preview.source_parent_node_id,
        source_proposal_id=preview.source_proposal_id,
    )

    duplicate_source_child_refs = [
        child.source_proposed_child_id
        for child in preview.child_previews
        if child.source_proposed_child_id in existing_source_child_refs
    ]

    if duplicate_source_child_refs:
        raise ValueError(
            "Cannot apply ObjectiveTree preview because source proposed children "
            "already exist under this parent: "
            + ", ".join(duplicate_source_child_refs)
        )


def _metadata_for_applied_node(
    *,
    tree: ObjectiveTree,
    node: ObjectiveTreeNode,
    preview: ObjectiveTreePreview,
    child_preview: ObjectiveTreePreviewChildNode,
    dependency_objective_node_refs: List[str],
    operator_approval_ref: str,
    notes: str = "",
) -> Dict[str, Any]:
    metadata = dict(child_preview.metadata_preview or {})

    lineage_refs, lineage_labels = _path_refs_and_labels(
        tree,
        node,
    )

    metadata.update(
        {
            "metadata_version": OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
            "source_layer": "objective_tree",
            "creation_method": "operator_approved_tree_preview_application",
            "created_by": OBJECTIVE_TREE_APPLICATION_VERSION,
            "operator_approved": True,
            "operator_approval_ref": _clean_text(operator_approval_ref),
            "parent_objective_node_id": _clean_text(
                node.parent_objective_node_id or ""
            ),
            "objective_lineage_refs": lineage_refs,
            "objective_lineage_labels": lineage_labels,
            "source_preview_id": preview.preview_id,
            "source_preview_node_id": child_preview.preview_node_id,
            "applied_to_objective_node_id": node.objective_node_id,
            "dependency_objective_node_refs_snapshot": list(
                dependency_objective_node_refs
            ),
            "future_judgment_objective_field_ref": _replace_preview_node_ref(
                metadata.get("future_judgment_objective_field_ref", ""),
                preview_node_id=child_preview.preview_node_id,
                objective_node_id=node.objective_node_id,
            )
            or f"future_judgment_objective_field::{node.objective_node_id}",
            "future_judgment_lineage_ref": _replace_preview_node_ref(
                metadata.get("future_judgment_lineage_ref", ""),
                preview_node_id=child_preview.preview_node_id,
                objective_node_id=node.objective_node_id,
            )
            or f"future_judgment_lineage::{node.objective_node_id}",
            "future_judgment_context_policy_ref": _replace_preview_node_ref(
                metadata.get("future_judgment_context_policy_ref", ""),
                preview_node_id=child_preview.preview_node_id,
                objective_node_id=node.objective_node_id,
            )
            or f"future_judgment_context_policy::{node.objective_node_id}",
            "notes": (
                _clean_text(metadata.get("notes", ""))
                + "\n"
                + _clean_text(notes)
            ).strip(),
        }
    )

    return metadata


def apply_objective_tree_preview_to_tree(
    *,
    tree: ObjectiveTree,
    preview: ObjectiveTreePreview,
    operator_approval_ref: str,
    notes: str = "",
    allow_duplicate_source_children: bool = False,
) -> ObjectiveTreePreviewApplicationResult:
    """
    Apply a preview to the live ObjectiveTree after explicit operator approval.

    This is the first V4.12 step that intentionally mutates ObjectiveTree.
    It only creates child ObjectiveTreeNodes under the preview parent node.

    It does not create parent orchestration, child assignments, runtime tasks,
    runtime topology changes, execution, or map redraws.
    """

    if tree is None:
        raise ValueError("tree is required.")

    if preview is None:
        raise ValueError("preview is required.")

    operator_approval_ref = _clean_text(operator_approval_ref)

    if not operator_approval_ref:
        raise ValueError("operator_approval_ref is required.")

    _preflight_preview_application(
        tree=tree,
        preview=preview,
        allow_duplicate_source_children=allow_duplicate_source_children,
    )

    parent = tree.get_node(preview.source_parent_node_id)

    created_nodes: List[ObjectiveTreeNode] = []
    preview_to_node_ref: Dict[str, str] = {}
    proposed_child_to_node_ref: Dict[str, str] = {}

    # First pass: create nodes.
    for child_preview in preview.child_previews:
        node = tree.add_child_node(
            parent_objective_node_id=parent.objective_node_id,
            label=child_preview.label,
            objective_field_ref=None,
            description=child_preview.description,
            status=OBJECTIVE_NODE_STATUS_PROPOSED,
            assigned_triad_ref=None,
            created_by=OBJECTIVE_TREE_APPLICATION_VERSION,
            notes=(
                "Created from V4.12.3 operator-approved ObjectiveTree preview. "
                f"Preview node ref: {child_preview.preview_node_id}."
            ),
            metadata={},
        )

        created_nodes.append(node)
        preview_to_node_ref[child_preview.preview_node_id] = node.objective_node_id
        proposed_child_to_node_ref[child_preview.source_proposed_child_id] = (
            node.objective_node_id
        )

    # Second pass: attach metadata with actual node IDs and translated dependencies.
    child_preview_by_preview_ref = {
        child_preview.preview_node_id: child_preview
        for child_preview in preview.child_previews
    }

    for node in created_nodes:
        child_preview = next(
            child
            for child in preview.child_previews
            if preview_to_node_ref[child.preview_node_id] == node.objective_node_id
        )

        dependency_objective_node_refs = [
            preview_to_node_ref[dependency_preview_ref]
            for dependency_preview_ref in child_preview.dependency_preview_node_refs
            if dependency_preview_ref in preview_to_node_ref
        ]

        node.metadata[OBJECTIVE_TREE_METADATA_KEY] = _metadata_for_applied_node(
            tree=tree,
            node=node,
            preview=preview,
            child_preview=child_preview,
            dependency_objective_node_refs=dependency_objective_node_refs,
            operator_approval_ref=operator_approval_ref,
            notes=_clean_text(notes),
        )

        # Preserve a small easy-to-find application wrapper outside the formal
        # metadata contract for future linkage/debugging.
        node.metadata["v4_12_3_tree_application"] = {
            "application_version": OBJECTIVE_TREE_APPLICATION_VERSION,
            "preview_id": preview.preview_id,
            "preview_node_id": child_preview.preview_node_id,
            "operator_approval_ref": operator_approval_ref,
            "dependency_objective_node_refs": dependency_objective_node_refs,
        }

    tree_validation = validate_objective_tree(tree)

    return ObjectiveTreePreviewApplicationResult(
        applied=True,
        preview_id=preview.preview_id,
        tree_id=tree.tree_id,
        parent_objective_node_id=parent.objective_node_id,
        parent_label=parent.label,
        created_node_count=len(created_nodes),
        created_objective_node_refs=[
            node.objective_node_id
            for node in created_nodes
        ],
        preview_node_to_objective_node_ref_map=preview_to_node_ref,
        proposed_child_to_objective_node_ref_map=proposed_child_to_node_ref,
        tree_validation_valid=tree_validation.is_valid,
        tree_validation_warnings=tree_validation.warning_flags,
        operator_approval_ref=operator_approval_ref,
        notes=_clean_text(notes),
        metadata={
            "source_proposal_id": preview.source_proposal_id,
            "source_proposal_status": preview.source_proposal_status,
            "source_objective_label": preview.source_objective_label,
            "created_child_labels": [
                node.label
                for node in created_nodes
            ],
        },
    )


def format_objective_tree_preview_application_result(
    result: ObjectiveTreePreviewApplicationResult,
) -> str:
    lines = [
        "OBJECTIVETREE PREVIEW APPLICATION RESULT",
        "========================================",
        f"Applied: {result.applied}",
        f"Preview ID: {result.preview_id}",
        f"Tree ID: {result.tree_id}",
        f"Parent Node: {result.parent_label} ({result.parent_objective_node_id})",
        f"Created Node Count: {result.created_node_count}",
        f"Operator Approval Ref: {result.operator_approval_ref or 'none'}",
        "",
        "BOUNDARY",
        "--------",
        "Created ObjectiveTree nodes only.",
        "No ParentOrchestrationUnit, ChildWorkAssignment, RuntimeTask, RuntimeTopology, execution, or map redraw was created here.",
        "",
        "TREE VALIDATION",
        "---------------",
        f"Valid: {result.tree_validation_valid}",
        f"Warnings: {result.tree_validation_warnings if result.tree_validation_warnings else 'none'}",
        "",
        "CREATED OBJECTIVE NODES",
        "-----------------------",
    ]

    if not result.created_objective_node_refs:
        lines.append("none")
    else:
        for index, node_ref in enumerate(result.created_objective_node_refs, start=1):
            lines.append(f"{index}. {node_ref}")

    lines.extend(
        [
            "",
            "PREVIEW -> OBJECTIVE NODE MAP",
            "-----------------------------",
        ]
    )

    if not result.preview_node_to_objective_node_ref_map:
        lines.append("none")
    else:
        for preview_ref, node_ref in result.preview_node_to_objective_node_ref_map.items():
            lines.append(f"- {preview_ref} -> {node_ref}")

    return "\n".join(lines)