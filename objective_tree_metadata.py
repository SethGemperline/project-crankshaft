from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional

from objective_tree import (
    ObjectiveTree,
    ObjectiveTreeNode,
)

from objective_decomposer import (
    ObjectiveDecompositionProposal,
    ProposedChildObjective,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.1
# OBJECTIVETREE METADATA / PROVENANCE CONTRACT
# ============================================================
#
# Purpose:
# - Define the metadata/provenance shape that ObjectiveTree nodes can carry
#   as V4.11 decomposition proposals begin becoming durable tree structure.
# - Preserve source proposal, proposed child, objective lineage, policy
#   snapshots, future Judgment references, and future runtime linkage slots.
#
# Boundary:
# - Does NOT create ObjectiveTree nodes by itself.
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignments.
# - Does NOT create RuntimeTasks.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute work.
# - Does NOT approve proposals.
# - Does NOT give Judgment control authority.


OBJECTIVE_TREE_METADATA_CONTRACT_VERSION = (
    "v4_12_1_objective_tree_metadata_contract"
)

OBJECTIVE_TREE_METADATA_KEY = "v4_12_objective_metadata"


@dataclass
class ObjectiveTreeNodeMetadataContract:
    """
    Structured metadata payload stored inside ObjectiveTreeNode.metadata.

    This is intentionally a contract layer, not a replacement for
    ObjectiveTreeNode. The existing ObjectiveTreeNode.metadata dict remains the
    carrier so V4.0 tree behavior stays stable.
    """

    metadata_version: str = OBJECTIVE_TREE_METADATA_CONTRACT_VERSION

    # Where did this objective node come from?
    source_layer: str = "objective_tree"
    creation_method: str = "operator"
    created_by: str = OBJECTIVE_TREE_METADATA_CONTRACT_VERSION

    # Proposal provenance.
    source_proposal_id: str = ""
    source_proposed_child_id: str = ""
    source_proposal_status_snapshot: str = ""

    # Source objective snapshot.
    source_objective_label: str = ""
    source_objective_description: str = ""
    source_artifact_target: str = ""
    source_constraints: str = ""

    # Proposed child snapshot.
    child_label_snapshot: str = ""
    child_description_snapshot: str = ""
    child_artifact_target_snapshot: str = ""
    child_instructions_snapshot: str = ""
    child_scope_notes_snapshot: str = ""
    child_context_policy_notes_snapshot: str = ""
    child_dependency_refs_snapshot: List[str] = field(default_factory=list)

    # Policy snapshots for future inspection / Judgment context.
    context_policy_snapshot: Dict[str, Any] = field(default_factory=dict)
    revision_policy_snapshot: Dict[str, Any] = field(default_factory=dict)
    dependency_plan_snapshot: Dict[str, Any] = field(default_factory=dict)

    # Operator/provenance decision flags.
    created_from_edited_proposal: bool = False
    operator_approved: bool = False
    operator_approval_ref: str = ""

    # Tree lineage.
    parent_objective_node_id: str = ""
    objective_lineage_refs: List[str] = field(default_factory=list)
    objective_lineage_labels: List[str] = field(default_factory=list)

    # Future runtime/orchestration links. V4.12.1 does not fill these yet.
    linked_parent_orchestration_unit_ref: str = ""
    linked_child_assignment_refs: List[str] = field(default_factory=list)
    linked_artifact_refs: List[str] = field(default_factory=list)

    # Future Judgment-ready references. V4.12.1 stores them only.
    future_judgment_objective_field_ref: str = ""
    future_judgment_lineage_ref: str = ""
    future_judgment_context_policy_ref: str = ""
    judgment_metadata_notes: str = ""

    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeNodeMetadataValidationResult:
    is_valid: bool
    warning_flags: List[str] = field(default_factory=list)
    checks_passed: int = 0
    checks_failed: int = 0
    explanation_summary: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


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


def _lineage_for_node(
    tree: Optional[ObjectiveTree],
    node: ObjectiveTreeNode,
) -> tuple[List[str], List[str]]:
    if tree is None:
        return [node.objective_node_id], [node.label]

    refs: List[str] = []
    labels: List[str] = []
    seen: set[str] = set()

    current_ref: Optional[str] = node.objective_node_id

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


def build_objective_tree_node_metadata_contract(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    proposal: Optional[ObjectiveDecompositionProposal] = None,
    proposed_child: Optional[ProposedChildObjective] = None,
    creation_method: str = "operator",
    created_from_edited_proposal: bool = False,
    operator_approved: bool = False,
    operator_approval_ref: str = "",
    linked_parent_orchestration_unit_ref: str = "",
    linked_child_assignment_refs: Optional[List[str]] = None,
    linked_artifact_refs: Optional[List[str]] = None,
    future_judgment_objective_field_ref: str = "",
    future_judgment_lineage_ref: str = "",
    future_judgment_context_policy_ref: str = "",
    judgment_metadata_notes: str = "",
    notes: str = "",
) -> ObjectiveTreeNodeMetadataContract:
    """
    Build the V4.12.1 metadata contract for one ObjectiveTreeNode.

    This only builds metadata. It does not create tree nodes, parent units,
    child assignments, RuntimeTasks, or RuntimeTopology changes.
    """

    lineage_refs, lineage_labels = _lineage_for_node(tree, node)

    source_proposal_id = ""
    source_proposal_status_snapshot = ""
    source_objective_label = ""
    source_objective_description = ""
    source_artifact_target = ""
    source_constraints = ""
    context_policy_snapshot: Dict[str, Any] = {}
    revision_policy_snapshot: Dict[str, Any] = {}
    dependency_plan_snapshot: Dict[str, Any] = {}

    if proposal is not None:
        source_proposal_id = _clean_text(getattr(proposal, "proposal_id", ""))
        source_proposal_status_snapshot = _clean_text(
            getattr(proposal, "proposal_status", "")
        )
        source_objective_label = _clean_text(
            getattr(proposal, "source_objective_label", "")
        )
        source_objective_description = _clean_text(
            getattr(proposal, "source_objective_description", "")
        )
        source_artifact_target = _clean_text(
            getattr(proposal, "source_artifact_target", "")
        )
        source_constraints = _clean_text(
            getattr(proposal, "source_constraints", "")
        )
        context_policy_snapshot = _safe_to_dict(
            getattr(proposal, "context_policy", None)
        )
        revision_policy_snapshot = _safe_to_dict(
            getattr(proposal, "revision_policy", None)
        )
        dependency_plan_snapshot = _safe_to_dict(
            getattr(proposal, "dependency_plan", None)
        )

    source_proposed_child_id = ""
    child_label_snapshot = ""
    child_description_snapshot = ""
    child_artifact_target_snapshot = ""
    child_instructions_snapshot = ""
    child_scope_notes_snapshot = ""
    child_context_policy_notes_snapshot = ""
    child_dependency_refs_snapshot: List[str] = []

    if proposed_child is not None:
        source_proposed_child_id = _clean_text(
            getattr(proposed_child, "proposed_child_id", "")
        )
        child_label_snapshot = _clean_text(
            getattr(proposed_child, "label", "")
        )
        child_description_snapshot = _clean_text(
            getattr(proposed_child, "description", "")
        )
        child_artifact_target_snapshot = _clean_text(
            getattr(proposed_child, "suggested_artifact_target", "")
        )
        child_instructions_snapshot = _clean_text(
            getattr(proposed_child, "instructions", "")
        )
        child_scope_notes_snapshot = _clean_text(
            getattr(proposed_child, "scope_notes", "")
        )
        child_context_policy_notes_snapshot = _clean_text(
            getattr(proposed_child, "context_policy_notes", "")
        )
        child_dependency_refs_snapshot = list(
            getattr(proposed_child, "suggested_dependency_refs", []) or []
        )

    return ObjectiveTreeNodeMetadataContract(
        source_layer="objective_tree",
        creation_method=_clean_text(creation_method) or "operator",
        source_proposal_id=source_proposal_id,
        source_proposed_child_id=source_proposed_child_id,
        source_proposal_status_snapshot=source_proposal_status_snapshot,
        source_objective_label=source_objective_label,
        source_objective_description=source_objective_description,
        source_artifact_target=source_artifact_target,
        source_constraints=source_constraints,
        child_label_snapshot=child_label_snapshot,
        child_description_snapshot=child_description_snapshot,
        child_artifact_target_snapshot=child_artifact_target_snapshot,
        child_instructions_snapshot=child_instructions_snapshot,
        child_scope_notes_snapshot=child_scope_notes_snapshot,
        child_context_policy_notes_snapshot=child_context_policy_notes_snapshot,
        child_dependency_refs_snapshot=child_dependency_refs_snapshot,
        context_policy_snapshot=context_policy_snapshot,
        revision_policy_snapshot=revision_policy_snapshot,
        dependency_plan_snapshot=dependency_plan_snapshot,
        created_from_edited_proposal=bool(created_from_edited_proposal),
        operator_approved=bool(operator_approved),
        operator_approval_ref=_clean_text(operator_approval_ref),
        parent_objective_node_id=_clean_text(node.parent_objective_node_id or ""),
        objective_lineage_refs=lineage_refs,
        objective_lineage_labels=lineage_labels,
        linked_parent_orchestration_unit_ref=_clean_text(
            linked_parent_orchestration_unit_ref
        ),
        linked_child_assignment_refs=list(linked_child_assignment_refs or []),
        linked_artifact_refs=list(linked_artifact_refs or []),
        future_judgment_objective_field_ref=_clean_text(
            future_judgment_objective_field_ref
        ),
        future_judgment_lineage_ref=_clean_text(future_judgment_lineage_ref),
        future_judgment_context_policy_ref=_clean_text(
            future_judgment_context_policy_ref
        ),
        judgment_metadata_notes=_clean_text(judgment_metadata_notes),
        notes=_clean_text(notes),
    )


def attach_objective_tree_node_metadata_contract(
    node: ObjectiveTreeNode,
    contract: ObjectiveTreeNodeMetadataContract,
) -> ObjectiveTreeNode:
    """
    Attach the V4.12.1 metadata contract to an existing ObjectiveTreeNode.

    This mutates only the node.metadata dict that already belongs to the node.
    It does not change tree shape, runtime structures, or execution state.
    """

    node.metadata[OBJECTIVE_TREE_METADATA_KEY] = contract.to_dict()
    return node


def build_and_attach_objective_tree_node_metadata_contract(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    proposal: Optional[ObjectiveDecompositionProposal] = None,
    proposed_child: Optional[ProposedChildObjective] = None,
    creation_method: str = "operator",
    created_from_edited_proposal: bool = False,
    operator_approved: bool = False,
    operator_approval_ref: str = "",
    linked_parent_orchestration_unit_ref: str = "",
    linked_child_assignment_refs: Optional[List[str]] = None,
    linked_artifact_refs: Optional[List[str]] = None,
    future_judgment_objective_field_ref: str = "",
    future_judgment_lineage_ref: str = "",
    future_judgment_context_policy_ref: str = "",
    judgment_metadata_notes: str = "",
    notes: str = "",
) -> ObjectiveTreeNodeMetadataContract:
    contract = build_objective_tree_node_metadata_contract(
        tree=tree,
        node=node,
        proposal=proposal,
        proposed_child=proposed_child,
        creation_method=creation_method,
        created_from_edited_proposal=created_from_edited_proposal,
        operator_approved=operator_approved,
        operator_approval_ref=operator_approval_ref,
        linked_parent_orchestration_unit_ref=linked_parent_orchestration_unit_ref,
        linked_child_assignment_refs=linked_child_assignment_refs,
        linked_artifact_refs=linked_artifact_refs,
        future_judgment_objective_field_ref=future_judgment_objective_field_ref,
        future_judgment_lineage_ref=future_judgment_lineage_ref,
        future_judgment_context_policy_ref=future_judgment_context_policy_ref,
        judgment_metadata_notes=judgment_metadata_notes,
        notes=notes,
    )

    attach_objective_tree_node_metadata_contract(
        node,
        contract,
    )

    return contract


def get_objective_tree_node_metadata_contract(
    node: ObjectiveTreeNode,
) -> Dict[str, Any]:
    value = node.metadata.get(OBJECTIVE_TREE_METADATA_KEY, {})

    if isinstance(value, dict):
        return value

    return {}


def validate_objective_tree_node_metadata_contract(
    node: ObjectiveTreeNode,
) -> ObjectiveTreeNodeMetadataValidationResult:
    metadata = get_objective_tree_node_metadata_contract(node)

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

    check("metadata_contract_exists", bool(metadata))
    check(
        "metadata_version_matches",
        metadata.get("metadata_version") == OBJECTIVE_TREE_METADATA_CONTRACT_VERSION,
    )
    check("creation_method_present", bool(_clean_text(metadata.get("creation_method"))))
    check("source_layer_present", bool(_clean_text(metadata.get("source_layer"))))
    check("objective_lineage_refs_is_list", isinstance(metadata.get("objective_lineage_refs"), list))
    check("objective_lineage_labels_is_list", isinstance(metadata.get("objective_lineage_labels"), list))
    check("context_policy_snapshot_is_dict", isinstance(metadata.get("context_policy_snapshot"), dict))
    check("revision_policy_snapshot_is_dict", isinstance(metadata.get("revision_policy_snapshot"), dict))
    check("dependency_plan_snapshot_is_dict", isinstance(metadata.get("dependency_plan_snapshot"), dict))
    check("linked_child_assignment_refs_is_list", isinstance(metadata.get("linked_child_assignment_refs"), list))
    check("linked_artifact_refs_is_list", isinstance(metadata.get("linked_artifact_refs"), list))

    required_future_keys = [
        "future_judgment_objective_field_ref",
        "future_judgment_lineage_ref",
        "future_judgment_context_policy_ref",
        "judgment_metadata_notes",
    ]

    for key in required_future_keys:
        check(f"{key}_key_present", key in metadata)

    is_valid = checks_failed == 0

    return ObjectiveTreeNodeMetadataValidationResult(
        is_valid=is_valid,
        warning_flags=warning_flags,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        explanation_summary=(
            "ObjectiveTree node metadata contract is structurally valid."
            if is_valid
            else "ObjectiveTree node metadata contract is missing required structure."
        ),
    )


def format_objective_tree_node_metadata_contract(
    node: ObjectiveTreeNode,
) -> str:
    metadata = get_objective_tree_node_metadata_contract(node)
    validation = validate_objective_tree_node_metadata_contract(node)

    lines = [
        "OBJECTIVETREE NODE METADATA CONTRACT",
        "====================================",
        f"Node ID: {node.objective_node_id}",
        f"Node Label: {node.label}",
        "",
        "VALIDATION",
        "----------",
        f"Valid: {validation.is_valid}",
        f"Checks Passed: {validation.checks_passed}",
        f"Checks Failed: {validation.checks_failed}",
        f"Warnings: {validation.warning_flags if validation.warning_flags else 'none'}",
    ]

    if not metadata:
        lines.extend(
            [
                "",
                "No V4.12 metadata contract attached.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            "SOURCE",
            "------",
            f"Version: {metadata.get('metadata_version', '')}",
            f"Creation Method: {metadata.get('creation_method', '')}",
            f"Source Proposal ID: {metadata.get('source_proposal_id', '') or 'none'}",
            f"Source Proposed Child ID: {metadata.get('source_proposed_child_id', '') or 'none'}",
            f"Source Objective: {metadata.get('source_objective_label', '') or 'none'}",
            f"Artifact Target: {metadata.get('source_artifact_target', '') or 'none'}",
            "",
            "CHILD SNAPSHOT",
            "--------------",
            f"Child Label: {metadata.get('child_label_snapshot', '') or 'none'}",
            f"Child Artifact Target: {metadata.get('child_artifact_target_snapshot', '') or 'none'}",
            f"Dependency Refs: {metadata.get('child_dependency_refs_snapshot', []) or 'none'}",
            "",
            "TREE LINEAGE",
            "------------",
            f"Parent Node: {metadata.get('parent_objective_node_id', '') or 'none'}",
            f"Lineage Refs: {metadata.get('objective_lineage_refs', []) or 'none'}",
            f"Lineage Labels: {metadata.get('objective_lineage_labels', []) or 'none'}",
            "",
            "FUTURE JUDGMENT REFERENCES",
            "--------------------------",
            f"Objective Field Ref: {metadata.get('future_judgment_objective_field_ref', '') or 'none'}",
            f"Lineage Ref: {metadata.get('future_judgment_lineage_ref', '') or 'none'}",
            f"Context Policy Ref: {metadata.get('future_judgment_context_policy_ref', '') or 'none'}",
            f"Notes: {metadata.get('judgment_metadata_notes', '') or 'none'}",
            "",
            "FUTURE RUNTIME LINKS",
            "--------------------",
            f"Parent Orchestration Unit Ref: {metadata.get('linked_parent_orchestration_unit_ref', '') or 'none'}",
            f"Child Assignment Refs: {metadata.get('linked_child_assignment_refs', []) or 'none'}",
            f"Artifact Refs: {metadata.get('linked_artifact_refs', []) or 'none'}",
        ]
    )

    return "\n".join(lines)