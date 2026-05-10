from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from objective_tree import (
    ObjectiveTree,
    ObjectiveTreeNode,
    validate_objective_tree,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
)

from objective_tree_application import (
    ObjectiveTreePreviewApplicationResult,
)

from decomposition_parent_bridge import (
    DecompositionParentApprovalResult,
)

from parent_orchestration import (
    ChildWorkAssignment,
    ParentOrchestrationUnit,
    get_child_assignment,
    validate_parent_orchestration_unit,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.4
# OBJECTIVETREE <-> PARENT ORCHESTRATION LINKAGE
# ============================================================
#
# Purpose:
# - Link an operator-approved ObjectiveTree preview application to the
#   ParentOrchestrationUnit and ChildWorkAssignments created from the same
#   decomposition proposal.
# - Keep ObjectiveTree as durable structure.
# - Keep ParentOrchestration as runtime/workflow coordination.
#
# Boundary:
# - Does not generate proposals.
# - Does not apply tree previews.
# - Does not create parent units.
# - Does not create child assignments.
# - Does not create runtime tasks.
# - Does not mutate RuntimeTopology.
# - Does not execute work.
# - Does not redraw the center map.
# - Does not give Judgment control authority.


OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION = (
    "v4_12_4_objective_tree_parent_orchestration_linkage"
)

OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY = "v4_12_4_objective_tree_orchestration_link"


@dataclass
class ObjectiveTreeOrchestrationLinkageResult:
    linked: bool

    tree_id: str
    parent_unit_ref: str
    parent_objective_node_ref: str

    linked_child_count: int = 0

    proposed_child_to_objective_node_ref_map: Dict[str, str] = field(default_factory=dict)
    proposed_child_to_assignment_ref_map: Dict[str, str] = field(default_factory=dict)
    assignment_to_objective_node_ref_map: Dict[str, str] = field(default_factory=dict)
    objective_node_to_assignment_refs_map: Dict[str, List[str]] = field(default_factory=dict)

    unlinked_proposed_child_refs: List[str] = field(default_factory=list)

    tree_validation_valid: bool = True
    tree_validation_warnings: List[str] = field(default_factory=list)

    parent_validation_valid: bool = True
    parent_validation_warnings: List[str] = field(default_factory=list)

    created_by: str = OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _unique(values: List[str]) -> List[str]:
    result: List[str] = []
    seen: set[str] = set()

    for value in values:
        cleaned = _clean_text(value)

        if not cleaned or cleaned in seen:
            continue

        seen.add(cleaned)
        result.append(cleaned)

    return result


def _get_node_metadata_contract(node: ObjectiveTreeNode) -> Dict[str, Any]:
    value = node.metadata.get(OBJECTIVE_TREE_METADATA_KEY, {})

    if isinstance(value, dict):
        return value

    return {}


def _set_node_metadata_contract(
    node: ObjectiveTreeNode,
    metadata: Dict[str, Any],
) -> None:
    node.metadata[OBJECTIVE_TREE_METADATA_KEY] = metadata


def _link_parent_node_metadata(
    *,
    node: ObjectiveTreeNode,
    parent_unit: ParentOrchestrationUnit,
    linked_assignment_refs: List[str],
    notes: str,
) -> None:
    link_payload = dict(
        node.metadata.get(OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY, {})
        if isinstance(node.metadata.get(OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY), dict)
        else {}
    )

    existing_parent_refs = list(
        link_payload.get("linked_parent_orchestration_unit_refs", []) or []
    )
    existing_assignment_refs = list(
        link_payload.get("linked_child_assignment_refs", []) or []
    )

    link_payload.update(
        {
            "linkage_version": OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
            "role": "parent_objective_node",
            "linked_parent_orchestration_unit_refs": _unique(
                existing_parent_refs + [parent_unit.parent_unit_id]
            ),
            "linked_child_assignment_refs": _unique(
                existing_assignment_refs + linked_assignment_refs
            ),
            "notes": _clean_text(notes),
            "linked_at": datetime.utcnow().isoformat(),
        }
    )

    node.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY] = link_payload

    metadata_contract = _get_node_metadata_contract(node)

    if metadata_contract:
        existing_contract_assignment_refs = list(
            metadata_contract.get("linked_child_assignment_refs", []) or []
        )

        metadata_contract["linked_parent_orchestration_unit_ref"] = (
            parent_unit.parent_unit_id
        )
        metadata_contract["linked_child_assignment_refs"] = _unique(
            existing_contract_assignment_refs + linked_assignment_refs
        )

        _set_node_metadata_contract(node, metadata_contract)


def _link_child_node_metadata(
    *,
    node: ObjectiveTreeNode,
    parent_unit: ParentOrchestrationUnit,
    assignment: ChildWorkAssignment,
    notes: str,
) -> None:
    link_payload = dict(
        node.metadata.get(OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY, {})
        if isinstance(node.metadata.get(OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY), dict)
        else {}
    )

    existing_assignment_refs = list(
        link_payload.get("linked_child_assignment_refs", []) or []
    )

    link_payload.update(
        {
            "linkage_version": OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
            "role": "child_objective_node",
            "linked_parent_orchestration_unit_ref": parent_unit.parent_unit_id,
            "linked_child_assignment_refs": _unique(
                existing_assignment_refs + [assignment.assignment_id]
            ),
            "linked_child_assignment_label": assignment.label,
            "notes": _clean_text(notes),
            "linked_at": datetime.utcnow().isoformat(),
        }
    )

    node.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY] = link_payload

    metadata_contract = _get_node_metadata_contract(node)

    if metadata_contract:
        existing_contract_assignment_refs = list(
            metadata_contract.get("linked_child_assignment_refs", []) or []
        )

        metadata_contract["linked_parent_orchestration_unit_ref"] = (
            parent_unit.parent_unit_id
        )
        metadata_contract["linked_child_assignment_refs"] = _unique(
            existing_contract_assignment_refs + [assignment.assignment_id]
        )

        _set_node_metadata_contract(node, metadata_contract)


def _link_assignment_metadata(
    *,
    assignment: ChildWorkAssignment,
    tree: ObjectiveTree,
    node: ObjectiveTreeNode,
    parent_node: ObjectiveTreeNode,
    notes: str,
) -> None:
    node_metadata_contract = _get_node_metadata_contract(node)

    dependency_objective_node_refs = list(
        node_metadata_contract.get("dependency_objective_node_refs_snapshot", []) or []
    )

    assignment.metadata["linked_objective_node_id"] = node.objective_node_id
    assignment.metadata["linked_objective_tree_id"] = tree.tree_id

    assignment.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY] = {
        "linkage_version": OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
        "linked_objective_tree_id": tree.tree_id,
        "linked_objective_node_id": node.objective_node_id,
        "linked_objective_node_label": node.label,
        "linked_parent_objective_node_id": parent_node.objective_node_id,
        "linked_parent_objective_node_label": parent_node.label,
        "dependency_objective_node_refs": dependency_objective_node_refs,
        "notes": _clean_text(notes),
        "linked_at": datetime.utcnow().isoformat(),
    }


def _link_parent_unit_metadata(
    *,
    parent_unit: ParentOrchestrationUnit,
    tree: ObjectiveTree,
    parent_node: ObjectiveTreeNode,
    assignment_to_objective_node_ref_map: Dict[str, str],
    notes: str,
) -> None:
    parent_unit.metadata["linked_objective_tree_id"] = tree.tree_id
    parent_unit.metadata["linked_objective_node_id"] = parent_node.objective_node_id

    parent_unit.metadata[OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY] = {
        "linkage_version": OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
        "linked_objective_tree_id": tree.tree_id,
        "linked_parent_objective_node_id": parent_node.objective_node_id,
        "linked_parent_objective_node_label": parent_node.label,
        "assignment_to_objective_node_ref_map": dict(
            assignment_to_objective_node_ref_map
        ),
        "notes": _clean_text(notes),
        "linked_at": datetime.utcnow().isoformat(),
    }


def _preflight_linkage(
    *,
    tree: ObjectiveTree,
    parent_unit: ParentOrchestrationUnit,
    tree_application_result: ObjectiveTreePreviewApplicationResult,
    parent_approval_result: DecompositionParentApprovalResult,
) -> None:
    if tree is None:
        raise ValueError("tree is required.")

    if parent_unit is None:
        raise ValueError("parent_unit is required.")

    if tree_application_result is None:
        raise ValueError("tree_application_result is required.")

    if parent_approval_result is None:
        raise ValueError("parent_approval_result is required.")

    parent_node_ref = _clean_text(tree_application_result.parent_objective_node_id)

    if not parent_node_ref:
        raise ValueError("tree_application_result parent_objective_node_id is required.")

    if parent_node_ref not in tree.nodes_by_id:
        raise KeyError(
            f"Cannot link parent orchestration to missing objective node: {parent_node_ref}"
        )

    if parent_approval_result.parent_unit_ref != parent_unit.parent_unit_id:
        raise ValueError(
            "Parent approval result does not match the supplied parent unit. "
            f"result={parent_approval_result.parent_unit_ref}, "
            f"parent={parent_unit.parent_unit_id}"
        )

    if not tree_application_result.proposed_child_to_objective_node_ref_map:
        raise ValueError(
            "tree_application_result has no proposed_child_to_objective_node_ref_map."
        )

    if not parent_approval_result.child_ref_map:
        raise ValueError("parent_approval_result has no child_ref_map.")

    common_proposed_child_refs = set(
        tree_application_result.proposed_child_to_objective_node_ref_map
    ).intersection(parent_approval_result.child_ref_map)

    if not common_proposed_child_refs:
        raise ValueError(
            "No common proposed child refs between tree application and parent approval."
        )

    for proposed_child_ref in common_proposed_child_refs:
        objective_node_ref = (
            tree_application_result.proposed_child_to_objective_node_ref_map[
                proposed_child_ref
            ]
        )
        assignment_ref = parent_approval_result.child_ref_map[proposed_child_ref]

        if objective_node_ref not in tree.nodes_by_id:
            raise KeyError(
                "Cannot link child assignment to missing objective node: "
                f"{objective_node_ref}"
            )

        if get_child_assignment(parent_unit, assignment_ref) is None:
            raise KeyError(
                "Cannot link objective node to missing child assignment: "
                f"{assignment_ref}"
            )


def link_parent_orchestration_to_objective_tree(
    *,
    tree: ObjectiveTree,
    parent_unit: ParentOrchestrationUnit,
    tree_application_result: ObjectiveTreePreviewApplicationResult,
    parent_approval_result: DecompositionParentApprovalResult,
    notes: str = "",
) -> ObjectiveTreeOrchestrationLinkageResult:
    """
    Link existing ObjectiveTree nodes to existing parent orchestration structures.

    This does not create tree nodes and does not create parent assignments.
    It only writes references into metadata on:
    - ParentOrchestrationUnit
    - ChildWorkAssignment
    - parent ObjectiveTreeNode
    - child ObjectiveTreeNodes
    """

    _preflight_linkage(
        tree=tree,
        parent_unit=parent_unit,
        tree_application_result=tree_application_result,
        parent_approval_result=parent_approval_result,
    )

    parent_node = tree.get_node(tree_application_result.parent_objective_node_id)

    assignment_to_objective_node_ref_map: Dict[str, str] = {}
    objective_node_to_assignment_refs_map: Dict[str, List[str]] = {}
    unlinked_proposed_child_refs: List[str] = []

    for proposed_child_ref, objective_node_ref in (
        tree_application_result.proposed_child_to_objective_node_ref_map.items()
    ):
        assignment_ref = parent_approval_result.child_ref_map.get(proposed_child_ref)

        if not assignment_ref:
            unlinked_proposed_child_refs.append(proposed_child_ref)
            continue

        assignment = get_child_assignment(parent_unit, assignment_ref)

        if assignment is None:
            unlinked_proposed_child_refs.append(proposed_child_ref)
            continue

        node = tree.get_node(objective_node_ref)

        _link_assignment_metadata(
            assignment=assignment,
            tree=tree,
            node=node,
            parent_node=parent_node,
            notes=notes,
        )

        _link_child_node_metadata(
            node=node,
            parent_unit=parent_unit,
            assignment=assignment,
            notes=notes,
        )

        assignment_to_objective_node_ref_map[assignment.assignment_id] = (
            node.objective_node_id
        )
        objective_node_to_assignment_refs_map.setdefault(
            node.objective_node_id,
            [],
        ).append(assignment.assignment_id)

    linked_assignment_refs = list(assignment_to_objective_node_ref_map)

    _link_parent_unit_metadata(
        parent_unit=parent_unit,
        tree=tree,
        parent_node=parent_node,
        assignment_to_objective_node_ref_map=assignment_to_objective_node_ref_map,
        notes=notes,
    )

    _link_parent_node_metadata(
        node=parent_node,
        parent_unit=parent_unit,
        linked_assignment_refs=linked_assignment_refs,
        notes=notes,
    )

    tree_validation = validate_objective_tree(tree)
    parent_validation = validate_parent_orchestration_unit(parent_unit)

    return ObjectiveTreeOrchestrationLinkageResult(
        linked=True,
        tree_id=tree.tree_id,
        parent_unit_ref=parent_unit.parent_unit_id,
        parent_objective_node_ref=parent_node.objective_node_id,
        linked_child_count=len(assignment_to_objective_node_ref_map),
        proposed_child_to_objective_node_ref_map=dict(
            tree_application_result.proposed_child_to_objective_node_ref_map
        ),
        proposed_child_to_assignment_ref_map=dict(parent_approval_result.child_ref_map),
        assignment_to_objective_node_ref_map=assignment_to_objective_node_ref_map,
        objective_node_to_assignment_refs_map=objective_node_to_assignment_refs_map,
        unlinked_proposed_child_refs=unlinked_proposed_child_refs,
        tree_validation_valid=tree_validation.is_valid,
        tree_validation_warnings=tree_validation.warning_flags,
        parent_validation_valid=parent_validation.is_valid,
        parent_validation_warnings=parent_validation.warning_flags,
        notes=_clean_text(notes),
        metadata={
            "source": OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_VERSION,
            "tree_application_preview_id": tree_application_result.preview_id,
            "parent_approval_proposal_ref": parent_approval_result.proposal_ref,
        },
    )


def format_objective_tree_orchestration_linkage_result(
    result: ObjectiveTreeOrchestrationLinkageResult,
) -> str:
    lines = [
        "OBJECTIVETREE <-> PARENT ORCHESTRATION LINKAGE RESULT",
        "=====================================================",
        f"Linked: {result.linked}",
        f"Tree ID: {result.tree_id}",
        f"Parent Unit Ref: {result.parent_unit_ref}",
        f"Parent Objective Node Ref: {result.parent_objective_node_ref}",
        f"Linked Child Count: {result.linked_child_count}",
        f"Created By: {result.created_by}",
        f"Created At: {result.created_at}",
        "",
        "BOUNDARY",
        "--------",
        "Linked existing ObjectiveTree nodes to existing parent orchestration structures.",
        "No new parent units, child assignments, runtime tasks, RuntimeTopology changes, execution, or map redraw were created here.",
        "",
        "VALIDATION",
        "----------",
        f"Tree Valid: {result.tree_validation_valid}",
        f"Tree Warnings: {result.tree_validation_warnings if result.tree_validation_warnings else 'none'}",
        f"Parent Valid: {result.parent_validation_valid}",
        f"Parent Warnings: {result.parent_validation_warnings if result.parent_validation_warnings else 'none'}",
        "",
        "ASSIGNMENT -> OBJECTIVE NODE MAP",
        "--------------------------------",
    ]

    if not result.assignment_to_objective_node_ref_map:
        lines.append("none")
    else:
        for assignment_ref, objective_node_ref in (
            result.assignment_to_objective_node_ref_map.items()
        ):
            lines.append(f"- {assignment_ref} -> {objective_node_ref}")

    lines.extend(
        [
            "",
            "UNLINKED PROPOSED CHILD REFS",
            "----------------------------",
            str(result.unlinked_proposed_child_refs or "none"),
        ]
    )

    return "\n".join(lines)