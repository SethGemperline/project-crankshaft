from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Callable, Dict, List, Optional

from objective_tree import (
    ObjectiveTree,
    ObjectiveTreeNode,
    validate_objective_tree,
)

from objective_decomposer import (
    ObjectiveDecompositionProposal,
    DecompositionProposalValidationResult,
    build_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)

from ai_decomposition_adapter import (
    AIObjectiveDecompositionInputBundle,
    AIDecompositionAdapterResult,
    request_ai_decomposition_proposal,
)

from objective_tree_preview import (
    ObjectiveTreePreview,
    build_objective_tree_preview_from_decomposition_proposal,
    validate_objective_tree_preview,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.5
# SELECTED-NODE SUB-DECOMPOSITION
# ============================================================
#
# Purpose:
# - Use one selected ObjectiveTree node as the source objective for a new
#   decomposition proposal.
# - Allow iterative root -> child -> grandchild expansion without asking AI
#   to generate an entire deep tree in one uncontrolled pass.
# - Reuse the existing proposal/edit/preview/application pipeline.
#
# Boundary:
# - Does NOT recursively decompose the whole tree.
# - Does NOT create ObjectiveTree nodes by itself.
# - Does NOT mutate ObjectiveTree during proposal generation.
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignments.
# - Does NOT create RuntimeTasks.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute work.
# - Does NOT auto-approve proposals.
# - Does NOT give Judgment control authority.


OBJECTIVE_TREE_SUBDECOMPOSITION_VERSION = (
    "v4_12_5_selected_node_subdecomposition"
)


@dataclass
class SelectedObjectiveNodeDecompositionResult:
    selected_objective_node_id: str
    selected_objective_label: str
    selected_objective_depth: int

    source: str
    message: str

    proposal: Optional[ObjectiveDecompositionProposal]
    validation: Optional[DecompositionProposalValidationResult]

    ai_result: Optional[AIDecompositionAdapterResult] = None

    tree_id: str = ""
    root_objective_node_id: str = ""
    parent_objective_node_id: str = ""

    lineage_refs: List[str] = field(default_factory=list)
    lineage_labels: List[str] = field(default_factory=list)

    used_ai_provider: bool = False
    used_fallback: bool = False

    created_by: str = OBJECTIVE_TREE_SUBDECOMPOSITION_VERSION
    notes: str = ""

    def is_usable(self) -> bool:
        return (
            self.proposal is not None
            and self.validation is not None
            and self.validation.is_valid
        )

    def to_dict(self) -> dict:
        data = asdict(self)

        if self.proposal is not None:
            data["proposal"] = self.proposal.to_dict()

        if self.validation is not None:
            data["validation"] = self.validation.to_dict()

        if self.ai_result is not None:
            data["ai_result"] = self.ai_result.to_dict()

        return data


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _path_for_node(
    tree: ObjectiveTree,
    node: ObjectiveTreeNode,
) -> List[ObjectiveTreeNode]:
    if hasattr(tree, "get_path_from_root"):
        try:
            return list(tree.get_path_from_root(node.objective_node_id))
        except Exception:
            pass

    path: List[ObjectiveTreeNode] = []
    seen: set[str] = set()
    current_ref: Optional[str] = node.objective_node_id

    while current_ref:
        if current_ref in seen:
            break

        seen.add(current_ref)

        if current_ref not in tree.nodes_by_id:
            break

        current = tree.get_node(current_ref)
        path.append(current)
        current_ref = current.parent_objective_node_id

    path.reverse()

    return path


def _lineage_refs_and_labels(
    tree: ObjectiveTree,
    node: ObjectiveTreeNode,
) -> tuple[List[str], List[str]]:
    path = _path_for_node(
        tree,
        node,
    )

    return (
        [path_node.objective_node_id for path_node in path],
        [path_node.label for path_node in path],
    )


def _selected_node_context_description(
    *,
    tree: ObjectiveTree,
    selected_node: ObjectiveTreeNode,
    lineage_labels: List[str],
) -> str:
    parts = [
        "SELECTED OBJECTIVE NODE",
        f"Node ID: {selected_node.objective_node_id}",
        f"Node Label: {selected_node.label}",
        f"Node Depth: {selected_node.depth}",
        "",
        "Selected Node Description:",
        selected_node.description or "none",
        "",
        "Objective Lineage:",
        " -> ".join(lineage_labels) if lineage_labels else selected_node.label,
    ]

    if selected_node.notes:
        parts.extend(
            [
                "",
                "Selected Node Notes:",
                selected_node.notes,
            ]
        )

    if selected_node.metadata:
        metadata_keys = sorted(str(key) for key in selected_node.metadata.keys())
        parts.extend(
            [
                "",
                "Selected Node Metadata Keys:",
                ", ".join(metadata_keys) if metadata_keys else "none",
            ]
        )

    parts.extend(
        [
            "",
            "Sub-Decomposition Instruction:",
            (
                "Decompose only the selected objective node into immediate "
                "sub-objectives. Do not decompose the entire project tree. "
                "Do not generate grandchildren beyond the immediate children "
                "of this selected node in this pass."
            ),
        ]
    )

    return "\n".join(parts)


def _selected_node_constraints_context(
    *,
    tree: ObjectiveTree,
    selected_node: ObjectiveTreeNode,
    lineage_labels: List[str],
    operator_notes: str = "",
) -> str:
    parts = [
        "Selected-node sub-decomposition constraints:",
        "- Propose immediate children for the selected node only.",
        "- Do not rewrite sibling branches.",
        "- Do not mutate the ObjectiveTree from proposal generation.",
        "- Do not create RuntimeTasks or execute work.",
        "- Operator review/edit/approval is required before any tree nodes are created.",
        "",
        "Current lineage:",
        " -> ".join(lineage_labels) if lineage_labels else selected_node.label,
    ]

    if operator_notes:
        parts.extend(
            [
                "",
                "Operator notes:",
                operator_notes,
            ]
        )

    return "\n".join(parts)


def build_selected_node_decomposition_input_bundle(
    *,
    tree: ObjectiveTree,
    selected_objective_node_id: str,
    triad_ref: str = "triad_001",
    audience_notes: str = "",
    avoid_notes: str = "",
    operator_notes: str = "",
) -> AIObjectiveDecompositionInputBundle:
    """
    Build an AI adapter input bundle from one selected ObjectiveTree node.

    This is read-only. It does not generate a proposal, create tree nodes, or
    mutate runtime structures.
    """

    if tree is None:
        raise ValueError("tree is required.")

    selected_objective_node_id = _clean_text(selected_objective_node_id)

    if not selected_objective_node_id:
        raise ValueError("selected_objective_node_id is required.")

    if selected_objective_node_id not in tree.nodes_by_id:
        raise KeyError(
            f"Selected objective node not found: {selected_objective_node_id}"
        )

    selected_node = tree.get_node(selected_objective_node_id)
    lineage_refs, lineage_labels = _lineage_refs_and_labels(
        tree,
        selected_node,
    )

    return AIObjectiveDecompositionInputBundle(
        objective_label=selected_node.label,
        objective_description=_selected_node_context_description(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
        ),
        artifact_target=f"{selected_node.label} sub-objective package",
        audience_notes=_clean_text(audience_notes),
        avoid_notes=_clean_text(avoid_notes),
        constraints=_selected_node_constraints_context(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
            operator_notes=operator_notes,
        ),
        operator_notes=(
            "V4.12.5 selected-node sub-decomposition. "
            "AI should draft immediate sub-objectives for the selected node only. "
            "Operator edit/approval is required before any tree mutation."
        ),
        triad_ref=_clean_text(triad_ref) or "triad_001",
    )


def _deterministic_selected_node_fallback_proposal(
    *,
    tree: ObjectiveTree,
    selected_node: ObjectiveTreeNode,
    lineage_labels: List[str],
    reason: str,
    operator_notes: str = "",
) -> ObjectiveDecompositionProposal:
    proposal = build_objective_decomposition_proposal(
        objective_label=selected_node.label,
        objective_description=_selected_node_context_description(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
        ),
        artifact_target=f"{selected_node.label} sub-objective package",
        constraints=_selected_node_constraints_context(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
            operator_notes=operator_notes,
        ),
        notes=(
            "V4.12.5 selected-node deterministic fallback proposal. "
            f"Reason: {reason}"
        ),
    )

    proposal.created_by = "v4_12_5_selected_node_deterministic_fallback"

    return proposal


def request_selected_objective_node_decomposition(
    *,
    tree: ObjectiveTree,
    selected_objective_node_id: str,
    response_provider: Optional[Callable[[str, dict], str]] = None,
    allow_deterministic_fallback: bool = True,
    triad_ref: str = "triad_001",
    audience_notes: str = "",
    avoid_notes: str = "",
    operator_notes: str = "",
    notes: str = "",
) -> SelectedObjectiveNodeDecompositionResult:
    """
    Build a decomposition proposal for one selected ObjectiveTree node.

    If response_provider is supplied, this uses the AI decomposition adapter.
    If no provider is supplied, it uses a visible selected-node deterministic
    fallback proposal.

    This does not mutate ObjectiveTree. Preview/application remain separate.
    """

    if tree is None:
        raise ValueError("tree is required.")

    selected_objective_node_id = _clean_text(selected_objective_node_id)

    if selected_objective_node_id not in tree.nodes_by_id:
        raise KeyError(
            f"Selected objective node not found: {selected_objective_node_id}"
        )

    selected_node = tree.get_node(selected_objective_node_id)
    lineage_refs, lineage_labels = _lineage_refs_and_labels(
        tree,
        selected_node,
    )

    if response_provider is None:
        proposal = _deterministic_selected_node_fallback_proposal(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
            reason="no_provider_configured",
            operator_notes=operator_notes,
        )
        validation = validate_decomposition_proposal_model(proposal)

        return SelectedObjectiveNodeDecompositionResult(
            selected_objective_node_id=selected_node.objective_node_id,
            selected_objective_label=selected_node.label,
            selected_objective_depth=selected_node.depth,
            source="selected_node_deterministic_fallback",
            message=(
                "No AI decomposition provider configured. "
                "Using selected-node deterministic fallback proposal."
            ),
            proposal=proposal,
            validation=validation,
            ai_result=None,
            tree_id=tree.tree_id,
            root_objective_node_id=tree.root_objective_node_id or "",
            parent_objective_node_id=selected_node.parent_objective_node_id or "",
            lineage_refs=lineage_refs,
            lineage_labels=lineage_labels,
            used_ai_provider=False,
            used_fallback=True,
            notes=_clean_text(notes),
        )

    input_bundle = build_selected_node_decomposition_input_bundle(
        tree=tree,
        selected_objective_node_id=selected_node.objective_node_id,
        triad_ref=triad_ref,
        audience_notes=audience_notes,
        avoid_notes=avoid_notes,
        operator_notes=operator_notes,
    )

    ai_result = request_ai_decomposition_proposal(
        input_bundle=input_bundle,
        response_provider=response_provider,
        allow_deterministic_fallback=allow_deterministic_fallback,
        notes=(
            "V4.12.5 selected-node AI decomposition proposal. "
            "This proposal targets only the selected ObjectiveTree node. "
            + _clean_text(notes)
        ),
    )

    proposal = ai_result.proposal
    validation = ai_result.validation

    if proposal is None:
        if not allow_deterministic_fallback:
            return SelectedObjectiveNodeDecompositionResult(
                selected_objective_node_id=selected_node.objective_node_id,
                selected_objective_label=selected_node.label,
                selected_objective_depth=selected_node.depth,
                source="selected_node_ai_failed",
                message=ai_result.raw_result.error_message or "AI result missing proposal.",
                proposal=None,
                validation=None,
                ai_result=ai_result,
                tree_id=tree.tree_id,
                root_objective_node_id=tree.root_objective_node_id or "",
                parent_objective_node_id=selected_node.parent_objective_node_id or "",
                lineage_refs=lineage_refs,
                lineage_labels=lineage_labels,
                used_ai_provider=True,
                used_fallback=False,
                notes=_clean_text(notes),
            )

        proposal = _deterministic_selected_node_fallback_proposal(
            tree=tree,
            selected_node=selected_node,
            lineage_labels=lineage_labels,
            reason=ai_result.raw_result.error_message or "ai_result_missing_proposal",
            operator_notes=operator_notes,
        )
        validation = validate_decomposition_proposal_model(proposal)

    if ai_result.used_fallback:
        source = "selected_node_ai_adapter_deterministic_fallback"
        message = (
            "AI selected-node decomposition unavailable or invalid. "
            "Using deterministic fallback proposal."
        )
    elif (
        ai_result.repair_report is not None
        and (
            ai_result.repair_report.filled_missing_fields
            or ai_result.repair_report.removed_unknown_dependency_refs
            or ai_result.repair_report.removed_self_dependency_refs
            or ai_result.repair_report.removed_duplicate_dependency_refs
            or ai_result.repair_report.removed_cycle_edges
        )
    ):
        source = "selected_node_ai_adapter_repaired"
        message = (
            "AI selected-node proposal generated with repairs. "
            "Review before preview/application."
        )
    elif validation is not None and validation.is_valid:
        source = "selected_node_ai_adapter"
        message = "AI selected-node decomposition proposal generated."
    else:
        source = "selected_node_ai_adapter_invalid"
        message = (
            "AI selected-node proposal generated but validation failed. "
            "Review before preview/application."
        )

    if proposal is not None:
        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                message,
                "V4.12.5 selected-node sub-decomposition source node: "
                f"{selected_node.objective_node_id} / {selected_node.label}",
            ]
            if part
        )

    return SelectedObjectiveNodeDecompositionResult(
        selected_objective_node_id=selected_node.objective_node_id,
        selected_objective_label=selected_node.label,
        selected_objective_depth=selected_node.depth,
        source=source,
        message=message,
        proposal=proposal,
        validation=validation,
        ai_result=ai_result,
        tree_id=tree.tree_id,
        root_objective_node_id=tree.root_objective_node_id or "",
        parent_objective_node_id=selected_node.parent_objective_node_id or "",
        lineage_refs=lineage_refs,
        lineage_labels=lineage_labels,
        used_ai_provider=True,
        used_fallback=bool(ai_result.used_fallback),
        notes=_clean_text(notes),
    )


def build_selected_node_subdecomposition_preview(
    *,
    tree: ObjectiveTree,
    selected_objective_node_id: str,
    proposal: ObjectiveDecompositionProposal,
    notes: str = "",
) -> ObjectiveTreePreview:
    """
    Build a non-mutating ObjectiveTree preview under the selected node.

    This reuses V4.12.2 preview behavior and keeps ObjectiveTree mutation
    separated from proposal generation.
    """

    return build_objective_tree_preview_from_decomposition_proposal(
        tree=tree,
        parent_objective_node_id=selected_objective_node_id,
        proposal=proposal,
        creation_method="selected_node_subdecomposition_preview",
        created_from_edited_proposal=True,
        notes=(
            "V4.12.5 selected-node sub-decomposition preview. "
            + _clean_text(notes)
        ),
    )


def format_selected_objective_node_decomposition_result(
    result: SelectedObjectiveNodeDecompositionResult,
) -> str:
    lines = [
        "SELECTED OBJECTIVE NODE SUB-DECOMPOSITION RESULT",
        "================================================",
        f"Selected Node: {result.selected_objective_label} ({result.selected_objective_node_id})",
        f"Selected Depth: {result.selected_objective_depth}",
        f"Source: {result.source}",
        f"Message: {result.message}",
        f"Usable: {result.is_usable()}",
        f"Used AI Provider: {result.used_ai_provider}",
        f"Used Fallback: {result.used_fallback}",
        "",
        "BOUNDARY",
        "--------",
        "Proposal/preview only. No ObjectiveTree nodes, ParentOrchestrationUnit, ChildWorkAssignment, RuntimeTask, RuntimeTopology, execution, or map redraw is created by proposal generation.",
        "",
        "LINEAGE",
        "-------",
        " -> ".join(result.lineage_labels) if result.lineage_labels else "none",
        "",
        "PROPOSAL",
        "--------",
    ]

    if result.proposal is None:
        lines.append("none")
    else:
        lines.extend(
            [
                f"Proposal ID: {result.proposal.proposal_id}",
                f"Proposal Status: {result.proposal.proposal_status}",
                f"Source Objective: {result.proposal.source_objective_label}",
                f"Proposed Children: {len(result.proposal.proposed_children)}",
            ]
        )

    if result.validation is not None:
        lines.extend(
            [
                "",
                "VALIDATION",
                "----------",
                f"Valid: {result.validation.is_valid}",
                f"Warnings: {result.validation.warning_flags if result.validation.warning_flags else 'none'}",
            ]
        )

    if result.ai_result is not None:
        lines.extend(
            [
                "",
                "AI RESULT",
                "---------",
                f"AI Usable: {result.ai_result.is_usable()}",
                f"AI Used Fallback: {result.ai_result.used_fallback}",
                f"AI Fallback Reason: {result.ai_result.fallback_reason or 'none'}",
            ]
        )

    return "\n".join(lines)