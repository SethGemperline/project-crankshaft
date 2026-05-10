from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List
import re

from objective_tree import (
    OBJECTIVE_NODE_STATUS_PROPOSED,
    ObjectiveTree,
    ObjectiveTreeNode,
)

from objective_decomposer import (
    ObjectiveDecompositionProposal,
    ProposedChildObjective,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
    ObjectiveTreeNodeMetadataContract,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.2
# PROPOSAL -> OBJECTIVETREE PREVIEW MODEL
# ============================================================
#
# Purpose:
# - Convert an edited ObjectiveDecompositionProposal into a non-mutating
#   ObjectiveTree preview.
# - Show what child ObjectiveTree nodes would be created under a selected
#   parent objective node before the operator applies anything.
# - Preserve proposal/proposed-child provenance and V4.12.1 metadata previews.
#
# Boundary:
# - Does NOT create ObjectiveTree nodes.
# - Does NOT mutate ObjectiveTree.
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignments.
# - Does NOT create RuntimeTasks.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute work.
# - Does NOT approve proposals.
# - Does NOT redraw the center map.


OBJECTIVE_TREE_PREVIEW_VERSION = "v4_12_2_proposal_to_tree_preview"


@dataclass
class ObjectiveTreePreviewChildNode:
    """
    Non-mutating preview of one future ObjectiveTree child node.

    This is not an ObjectiveTreeNode yet. V4.12.3 will decide how operator
    approval turns previews into real nodes.
    """

    preview_node_id: str
    source_proposed_child_id: str
    parent_objective_node_id: str

    label: str
    description: str = ""
    artifact_target: str = ""
    instructions: str = ""
    scope_notes: str = ""
    context_policy_notes: str = ""

    status: str = OBJECTIVE_NODE_STATUS_PROPOSED
    depth: int = 0

    dependency_proposed_child_refs: List[str] = field(default_factory=list)
    dependency_preview_node_refs: List[str] = field(default_factory=list)

    metadata_preview: Dict[str, Any] = field(default_factory=dict)

    preview_version: str = OBJECTIVE_TREE_PREVIEW_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreePreview:
    """
    Non-mutating preview of proposed ObjectiveTree child nodes.

    This is the bridge object between V4.11 editable proposals and future
    V4.12.3 operator-approved tree mutation.
    """

    preview_id: str

    source_tree_id: str
    source_tree_label: str

    source_parent_node_id: str
    source_parent_label: str
    source_parent_depth: int

    source_proposal_id: str
    source_proposal_status: str
    source_objective_label: str

    child_previews: List[ObjectiveTreePreviewChildNode] = field(default_factory=list)
    source_child_to_preview_node_ref_map: Dict[str, str] = field(default_factory=dict)

    created_by: str = OBJECTIVE_TREE_PREVIEW_VERSION
    notes: str = ""
    preview_version: str = OBJECTIVE_TREE_PREVIEW_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreePreviewValidationResult:
    is_valid: bool
    warning_flags: List[str] = field(default_factory=list)
    checks_passed: int = 0
    checks_failed: int = 0
    explanation_summary: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _slug(value: Any, *, fallback: str) -> str:
    text = _clean_text(value).lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")

    return text or fallback


def make_objective_tree_preview_id(proposal: ObjectiveDecompositionProposal) -> str:
    proposal_id = _clean_text(getattr(proposal, "proposal_id", ""))

    if proposal_id:
        return f"objective_tree_preview_from_{proposal_id}"

    return "objective_tree_preview_from_decomposition_proposal"


def make_preview_objective_node_id(
    *,
    proposed_child: ProposedChildObjective,
    index: int,
) -> str:
    proposed_child_id = _clean_text(
        getattr(proposed_child, "proposed_child_id", "")
    )

    if proposed_child_id:
        return f"preview_objective_node_from_{proposed_child_id}"

    return f"preview_objective_node_{index:03d}_{_slug(proposed_child.label, fallback='child')}"


def _lineage_for_existing_parent(
    tree: ObjectiveTree,
    parent_node: ObjectiveTreeNode,
) -> tuple[List[str], List[str]]:
    refs: List[str] = []
    labels: List[str] = []
    seen: set[str] = set()

    current_ref = parent_node.objective_node_id

    while current_ref:
        if current_ref in seen:
            break

        seen.add(current_ref)

        if current_ref not in tree.nodes_by_id:
            break

        current = tree.get_node(current_ref)

        refs.append(current.objective_node_id)
        labels.append(current.label)

        current_ref = current.parent_objective_node_id

    refs.reverse()
    labels.reverse()

    return refs, labels


def _safe_to_dict(value: Any) -> Dict[str, Any]:
    if value is None:
        return {}

    if isinstance(value, dict):
        return dict(value)

    if hasattr(value, "to_dict"):
        try:
            result = value.to_dict()
            if isinstance(result, dict):
                return result
        except Exception:
            return {}

    return {}


def _build_preview_metadata_contract(
    *,
    tree: ObjectiveTree,
    parent_node: ObjectiveTreeNode,
    proposal: ObjectiveDecompositionProposal,
    proposed_child: ProposedChildObjective,
    preview_node_id: str,
    child_label: str,
    depth: int,
    creation_method: str,
    created_from_edited_proposal: bool,
) -> ObjectiveTreeNodeMetadataContract:
    parent_refs, parent_labels = _lineage_for_existing_parent(
        tree,
        parent_node,
    )

    return ObjectiveTreeNodeMetadataContract(
        metadata_version=OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
        source_layer="objective_tree_preview",
        creation_method=_clean_text(creation_method) or "proposal_to_tree_preview",
        created_by=OBJECTIVE_TREE_PREVIEW_VERSION,
        source_proposal_id=_clean_text(getattr(proposal, "proposal_id", "")),
        source_proposed_child_id=_clean_text(
            getattr(proposed_child, "proposed_child_id", "")
        ),
        source_proposal_status_snapshot=_clean_text(
            getattr(proposal, "proposal_status", "")
        ),
        source_objective_label=_clean_text(
            getattr(proposal, "source_objective_label", "")
        ),
        source_objective_description=_clean_text(
            getattr(proposal, "source_objective_description", "")
        ),
        source_artifact_target=_clean_text(
            getattr(proposal, "source_artifact_target", "")
        ),
        source_constraints=_clean_text(
            getattr(proposal, "source_constraints", "")
        ),
        child_label_snapshot=_clean_text(child_label),
        child_description_snapshot=_clean_text(
            getattr(proposed_child, "description", "")
        ),
        child_artifact_target_snapshot=_clean_text(
            getattr(proposed_child, "suggested_artifact_target", "")
        ),
        child_instructions_snapshot=_clean_text(
            getattr(proposed_child, "instructions", "")
        ),
        child_scope_notes_snapshot=_clean_text(
            getattr(proposed_child, "scope_notes", "")
        ),
        child_context_policy_notes_snapshot=_clean_text(
            getattr(proposed_child, "context_policy_notes", "")
        ),
        child_dependency_refs_snapshot=list(
            getattr(proposed_child, "suggested_dependency_refs", []) or []
        ),
        context_policy_snapshot=_safe_to_dict(
            getattr(proposal, "context_policy", None)
        ),
        revision_policy_snapshot=_safe_to_dict(
            getattr(proposal, "revision_policy", None)
        ),
        dependency_plan_snapshot=_safe_to_dict(
            getattr(proposal, "dependency_plan", None)
        ),
        created_from_edited_proposal=bool(created_from_edited_proposal),
        operator_approved=False,
        operator_approval_ref="",
        parent_objective_node_id=parent_node.objective_node_id,
        objective_lineage_refs=parent_refs + [preview_node_id],
        objective_lineage_labels=parent_labels + [_clean_text(child_label)],
        linked_parent_orchestration_unit_ref="",
        linked_child_assignment_refs=[],
        linked_artifact_refs=[],
        future_judgment_objective_field_ref=f"future_judgment_objective_field::{preview_node_id}",
        future_judgment_lineage_ref=f"future_judgment_lineage::{preview_node_id}",
        future_judgment_context_policy_ref=f"future_judgment_context_policy::{preview_node_id}",
        judgment_metadata_notes=(
            "Preview-only Judgment metadata placeholder. "
            "No Judgment control or runtime routing is active in V4.12.2."
        ),
        notes=(
            "V4.12.2 non-mutating preview metadata. "
            f"Preview child depth would be {depth}."
        ),
    )


def build_objective_tree_preview_from_decomposition_proposal(
    *,
    tree: ObjectiveTree,
    parent_objective_node_id: str,
    proposal: ObjectiveDecompositionProposal,
    creation_method: str = "proposal_to_tree_preview",
    created_from_edited_proposal: bool = True,
    notes: str = "",
) -> ObjectiveTreePreview:
    """
    Build a non-mutating preview of ObjectiveTree child nodes from a proposal.

    This function reads the current tree and proposal, then returns a preview.
    It does not modify tree.nodes_by_id, child_objective_node_ids, parent
    pointers, parent orchestration, RuntimeTasks, or RuntimeTopology.
    """

    if tree is None:
        raise ValueError("tree is required.")

    if proposal is None:
        raise ValueError("proposal is required.")

    parent_objective_node_id = _clean_text(parent_objective_node_id)

    if not parent_objective_node_id:
        raise ValueError("parent_objective_node_id is required.")

    if parent_objective_node_id not in tree.nodes_by_id:
        raise KeyError(
            f"Cannot build preview under missing objective node: {parent_objective_node_id}"
        )

    parent_node = tree.get_node(parent_objective_node_id)

    source_child_to_preview_node_ref_map: Dict[str, str] = {}

    for index, proposed_child in enumerate(proposal.proposed_children, start=1):
        source_child_to_preview_node_ref_map[proposed_child.proposed_child_id] = (
            make_preview_objective_node_id(
                proposed_child=proposed_child,
                index=index,
            )
        )

    child_previews: List[ObjectiveTreePreviewChildNode] = []

    for index, proposed_child in enumerate(proposal.proposed_children, start=1):
        preview_node_id = source_child_to_preview_node_ref_map[
            proposed_child.proposed_child_id
        ]

        dependency_proposed_child_refs = list(
            getattr(proposed_child, "suggested_dependency_refs", []) or []
        )

        dependency_preview_node_refs = [
            source_child_to_preview_node_ref_map[dependency_ref]
            for dependency_ref in dependency_proposed_child_refs
            if dependency_ref in source_child_to_preview_node_ref_map
        ]

        depth = parent_node.depth + 1

        metadata_contract = _build_preview_metadata_contract(
            tree=tree,
            parent_node=parent_node,
            proposal=proposal,
            proposed_child=proposed_child,
            preview_node_id=preview_node_id,
            child_label=proposed_child.label,
            depth=depth,
            creation_method=creation_method,
            created_from_edited_proposal=created_from_edited_proposal,
        )

        child_previews.append(
            ObjectiveTreePreviewChildNode(
                preview_node_id=preview_node_id,
                source_proposed_child_id=proposed_child.proposed_child_id,
                parent_objective_node_id=parent_node.objective_node_id,
                label=_clean_text(proposed_child.label),
                description=_clean_text(proposed_child.description),
                artifact_target=_clean_text(
                    proposed_child.suggested_artifact_target
                ),
                instructions=_clean_text(proposed_child.instructions),
                scope_notes=_clean_text(proposed_child.scope_notes),
                context_policy_notes=_clean_text(
                    proposed_child.context_policy_notes
                ),
                status=OBJECTIVE_NODE_STATUS_PROPOSED,
                depth=depth,
                dependency_proposed_child_refs=dependency_proposed_child_refs,
                dependency_preview_node_refs=dependency_preview_node_refs,
                metadata_preview=metadata_contract.to_dict(),
            )
        )

    return ObjectiveTreePreview(
        preview_id=make_objective_tree_preview_id(proposal),
        source_tree_id=tree.tree_id,
        source_tree_label=tree.label,
        source_parent_node_id=parent_node.objective_node_id,
        source_parent_label=parent_node.label,
        source_parent_depth=parent_node.depth,
        source_proposal_id=proposal.proposal_id,
        source_proposal_status=proposal.proposal_status,
        source_objective_label=proposal.source_objective_label,
        child_previews=child_previews,
        source_child_to_preview_node_ref_map=source_child_to_preview_node_ref_map,
        notes=_clean_text(notes),
    )


def validate_objective_tree_preview(
    preview: ObjectiveTreePreview,
) -> ObjectiveTreePreviewValidationResult:
    checks_passed = 0
    checks_failed = 0
    warning_flags: List[str] = []

    def check(name: str, passed: bool) -> None:
        nonlocal checks_passed
        nonlocal checks_failed

        if passed:
            checks_passed += 1
        else:
            checks_failed += 1
            warning_flags.append(name)

    check("preview_has_id", bool(_clean_text(preview.preview_id)))
    check("preview_has_tree_ref", bool(_clean_text(preview.source_tree_id)))
    check("preview_has_parent_node_ref", bool(_clean_text(preview.source_parent_node_id)))
    check("preview_has_proposal_ref", bool(_clean_text(preview.source_proposal_id)))
    check("preview_has_children", bool(preview.child_previews))
    check(
        "child_map_matches_child_count",
        len(preview.source_child_to_preview_node_ref_map) == len(preview.child_previews),
    )

    seen_preview_refs: set[str] = set()

    for child in preview.child_previews:
        check(
            f"{child.preview_node_id}_has_preview_node_id",
            bool(_clean_text(child.preview_node_id)),
        )
        check(
            f"{child.preview_node_id}_has_source_child_ref",
            bool(_clean_text(child.source_proposed_child_id)),
        )
        check(
            f"{child.preview_node_id}_has_label",
            bool(_clean_text(child.label)),
        )
        check(
            f"{child.preview_node_id}_has_parent_ref",
            child.parent_objective_node_id == preview.source_parent_node_id,
        )
        check(
            f"{child.preview_node_id}_has_expected_depth",
            child.depth == preview.source_parent_depth + 1,
        )
        check(
            f"{child.preview_node_id}_metadata_preview_is_dict",
            isinstance(child.metadata_preview, dict),
        )
        check(
            f"{child.preview_node_id}_metadata_source_proposal_matches",
            child.metadata_preview.get("source_proposal_id")
            == preview.source_proposal_id,
        )
        check(
            f"{child.preview_node_id}_metadata_source_child_matches",
            child.metadata_preview.get("source_proposed_child_id")
            == child.source_proposed_child_id,
        )

        if child.preview_node_id in seen_preview_refs:
            check(f"{child.preview_node_id}_unique_preview_ref", False)
        else:
            check(f"{child.preview_node_id}_unique_preview_ref", True)

        seen_preview_refs.add(child.preview_node_id)

        unknown_dependency_preview_refs = [
            dependency_ref
            for dependency_ref in child.dependency_preview_node_refs
            if dependency_ref not in preview.source_child_to_preview_node_ref_map.values()
        ]

        check(
            f"{child.preview_node_id}_dependency_preview_refs_known",
            not unknown_dependency_preview_refs,
        )

    is_valid = checks_failed == 0

    return ObjectiveTreePreviewValidationResult(
        is_valid=is_valid,
        warning_flags=warning_flags,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        explanation_summary=(
            "ObjectiveTree preview is structurally valid."
            if is_valid
            else "ObjectiveTree preview is missing required structure."
        ),
    )


def format_objective_tree_preview(preview: ObjectiveTreePreview) -> str:
    validation = validate_objective_tree_preview(preview)

    lines = [
        "OBJECTIVETREE PREVIEW",
        "=====================",
        f"Preview ID: {preview.preview_id}",
        f"Preview Version: {preview.preview_version}",
        "",
        "BOUNDARY",
        "--------",
        "Preview only. No ObjectiveTree nodes have been created.",
        "No ParentOrchestrationUnit, ChildWorkAssignment, RuntimeTask, RuntimeTopology, execution, or map redraw is created here.",
        "",
        "SOURCE",
        "------",
        f"Tree: {preview.source_tree_label} ({preview.source_tree_id})",
        f"Parent Node: {preview.source_parent_label} ({preview.source_parent_node_id})",
        f"Parent Depth: {preview.source_parent_depth}",
        f"Proposal: {preview.source_proposal_id}",
        f"Proposal Status: {preview.source_proposal_status}",
        f"Source Objective: {preview.source_objective_label}",
        "",
        "VALIDATION",
        "----------",
        f"Valid: {validation.is_valid}",
        f"Checks Passed: {validation.checks_passed}",
        f"Checks Failed: {validation.checks_failed}",
        f"Warnings: {validation.warning_flags if validation.warning_flags else 'none'}",
        "",
        "PROPOSED CHILD NODE PREVIEWS",
        "----------------------------",
    ]

    if not preview.child_previews:
        lines.append("none")
    else:
        for index, child in enumerate(preview.child_previews, start=1):
            lines.extend(
                [
                    f"{index}. {child.label}",
                    f"   Preview Node ID: {child.preview_node_id}",
                    f"   Source Proposed Child: {child.source_proposed_child_id}",
                    f"   Parent Node: {child.parent_objective_node_id}",
                    f"   Depth: {child.depth}",
                    f"   Artifact Target: {child.artifact_target or 'none'}",
                    f"   Dependency Proposed Child Refs: {child.dependency_proposed_child_refs or 'none'}",
                    f"   Dependency Preview Node Refs: {child.dependency_preview_node_refs or 'none'}",
                ]
            )

    return "\n".join(lines)