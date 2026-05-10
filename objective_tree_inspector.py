from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional

from objective_tree import (
    ObjectiveTree,
    ObjectiveTreeNode,
    validate_objective_tree,
)

from objective_tree_metadata import (
    OBJECTIVE_TREE_METADATA_KEY,
    format_objective_tree_node_metadata_contract,
    get_objective_tree_node_metadata_contract,
    validate_objective_tree_node_metadata_contract,
)

from objective_tree_orchestration_linkage import (
    OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
)

from parent_orchestration import (
    ParentOrchestrationUnit,
)


# ============================================================
# PROJECT CRANKSHAFT V4.12.6
# OBJECTIVETREE INSPECTOR + JUDGMENT-READY METADATA VIEW
# ============================================================
#
# Purpose:
# - Provide a read-only inspector report for one ObjectiveTree node.
# - Show objective node identity, lineage, parent/child relationships,
#   V4.12 metadata/provenance, linked parent orchestration, linked child
#   assignments, artifact refs, and future Judgment-facing metadata.
#
# Boundary:
# - Read-only inspection.
# - No tree mutation.
# - No parent orchestration mutation.
# - No child assignment creation.
# - No runtime task creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No map redraw.
# - No Judgment control authority.


OBJECTIVE_TREE_INSPECTOR_VERSION = (
    "v4_12_6_objective_tree_inspector_judgment_metadata_view"
)


@dataclass
class ObjectiveTreeLinkedAssignmentInspection:
    assignment_ref: str
    label: str
    status: str

    parent_unit_ref: str = ""
    objective_ref: str = ""
    runtime_target_ref: str = ""

    runtime_task_ref: str = ""
    result_summary_ref: str = ""
    accepted_output_artifact_path: str = ""

    linked_objective_node_id: str = ""
    dependency_objective_node_refs: List[str] = field(default_factory=list)

    instructions_preview: str = ""
    scope_notes_preview: str = ""

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeNodeInspectionReport:
    tree_id: str
    tree_label: str

    selected_node_id: str
    selected_node_label: str
    selected_node_depth: int
    selected_node_status: str

    parent_node_id: str = ""
    parent_node_label: str = ""

    child_node_refs: List[str] = field(default_factory=list)
    child_node_labels: List[str] = field(default_factory=list)

    lineage_refs: List[str] = field(default_factory=list)
    lineage_labels: List[str] = field(default_factory=list)

    metadata_contract: Dict[str, Any] = field(default_factory=dict)
    metadata_contract_valid: bool = False
    metadata_contract_warnings: List[str] = field(default_factory=list)

    orchestration_linkage_metadata: Dict[str, Any] = field(default_factory=dict)

    linked_parent_orchestration_unit_refs: List[str] = field(default_factory=list)
    linked_child_assignment_refs: List[str] = field(default_factory=list)
    linked_artifact_refs: List[str] = field(default_factory=list)

    linked_assignments: List[ObjectiveTreeLinkedAssignmentInspection] = field(
        default_factory=list
    )

    future_judgment_objective_field_ref: str = ""
    future_judgment_lineage_ref: str = ""
    future_judgment_context_policy_ref: str = ""
    judgment_metadata_notes: str = ""

    tree_validation_valid: bool = True
    tree_validation_warnings: List[str] = field(default_factory=list)

    inspector_version: str = OBJECTIVE_TREE_INSPECTOR_VERSION

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeNodeInspectionValidationResult:
    is_valid: bool
    warning_flags: List[str] = field(default_factory=list)
    checks_passed: int = 0
    checks_failed: int = 0
    explanation_summary: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _single_line(value: Any) -> str:
    return " ".join(_clean_text(value).split())


def _preview(value: Any, limit: int = 220) -> str:
    text = _single_line(value)

    if len(text) <= limit:
        return text

    return text[: max(0, limit - 3)].rstrip() + "..."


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


def _node_linkage_metadata(node: ObjectiveTreeNode) -> Dict[str, Any]:
    value = node.metadata.get(OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY, {})

    if isinstance(value, dict):
        return dict(value)

    return {}


def _linked_parent_refs_from_metadata(
    *,
    metadata_contract: Dict[str, Any],
    linkage_metadata: Dict[str, Any],
) -> List[str]:
    refs: List[str] = []

    singular_contract_ref = _clean_text(
        metadata_contract.get("linked_parent_orchestration_unit_ref", "")
    )

    if singular_contract_ref:
        refs.append(singular_contract_ref)

    singular_link_ref = _clean_text(
        linkage_metadata.get("linked_parent_orchestration_unit_ref", "")
    )

    if singular_link_ref:
        refs.append(singular_link_ref)

    refs.extend(
        _clean_text(value)
        for value in list(
            linkage_metadata.get("linked_parent_orchestration_unit_refs", []) or []
        )
    )

    return _unique(refs)


def _linked_assignment_refs_from_metadata(
    *,
    metadata_contract: Dict[str, Any],
    linkage_metadata: Dict[str, Any],
) -> List[str]:
    refs: List[str] = []

    refs.extend(
        _clean_text(value)
        for value in list(metadata_contract.get("linked_child_assignment_refs", []) or [])
    )

    refs.extend(
        _clean_text(value)
        for value in list(linkage_metadata.get("linked_child_assignment_refs", []) or [])
    )

    return _unique(refs)


def _linked_artifact_refs_from_metadata(
    *,
    metadata_contract: Dict[str, Any],
) -> List[str]:
    return _unique(
        [
            _clean_text(value)
            for value in list(metadata_contract.get("linked_artifact_refs", []) or [])
        ]
    )


def _assignment_linked_objective_node_id(assignment: Any) -> str:
    direct = _clean_text(
        getattr(assignment, "metadata", {}).get("linked_objective_node_id", "")
    )

    if direct:
        return direct

    linkage = getattr(assignment, "metadata", {}).get(
        OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
        {},
    )

    if isinstance(linkage, dict):
        return _clean_text(linkage.get("linked_objective_node_id", ""))

    return ""


def _assignment_dependency_objective_node_refs(assignment: Any) -> List[str]:
    linkage = getattr(assignment, "metadata", {}).get(
        OBJECTIVE_TREE_ORCHESTRATION_LINKAGE_KEY,
        {},
    )

    if isinstance(linkage, dict):
        return _unique(
            [
                _clean_text(value)
                for value in list(linkage.get("dependency_objective_node_refs", []) or [])
            ]
        )

    return []


def _inspect_linked_assignments(
    *,
    node: ObjectiveTreeNode,
    parent_unit: Optional[ParentOrchestrationUnit],
    linked_assignment_refs: List[str],
) -> List[ObjectiveTreeLinkedAssignmentInspection]:
    if parent_unit is None:
        return []

    inspections: List[ObjectiveTreeLinkedAssignmentInspection] = []

    for assignment in getattr(parent_unit, "child_assignments", []) or []:
        linked_node_ref = _assignment_linked_objective_node_id(assignment)

        should_include = (
            linked_node_ref == node.objective_node_id
            or assignment.assignment_id in linked_assignment_refs
        )

        if not should_include:
            continue

        inspections.append(
            ObjectiveTreeLinkedAssignmentInspection(
                assignment_ref=assignment.assignment_id,
                label=assignment.label,
                status=assignment.status,
                parent_unit_ref=assignment.parent_unit_ref,
                objective_ref=assignment.objective_ref,
                runtime_target_ref=assignment.runtime_target_ref,
                runtime_task_ref=_clean_text(assignment.runtime_task_ref or ""),
                result_summary_ref=_clean_text(assignment.result_summary_ref or ""),
                accepted_output_artifact_path=_clean_text(
                    assignment.accepted_output_artifact_path or ""
                ),
                linked_objective_node_id=linked_node_ref,
                dependency_objective_node_refs=_assignment_dependency_objective_node_refs(
                    assignment
                ),
                instructions_preview=_preview(assignment.instructions),
                scope_notes_preview=_preview(assignment.scope_notes),
                metadata=dict(assignment.metadata or {}),
            )
        )

    return inspections


def _artifact_refs_from_assignments(
    assignments: List[ObjectiveTreeLinkedAssignmentInspection],
) -> List[str]:
    return _unique(
        [
            assignment.accepted_output_artifact_path
            for assignment in assignments
            if _clean_text(assignment.accepted_output_artifact_path)
        ]
    )


def inspect_objective_tree_node(
    *,
    tree: ObjectiveTree,
    objective_node_id: str,
    parent_unit: Optional[ParentOrchestrationUnit] = None,
) -> ObjectiveTreeNodeInspectionReport:
    """
    Build a read-only inspection report for one ObjectiveTree node.

    This function only reads ObjectiveTree and optional ParentOrchestrationUnit
    state. It does not mutate either object.
    """

    if tree is None:
        raise ValueError("tree is required.")

    objective_node_id = _clean_text(objective_node_id)

    if not objective_node_id:
        raise ValueError("objective_node_id is required.")

    if objective_node_id not in tree.nodes_by_id:
        raise KeyError(f"ObjectiveTree node not found: {objective_node_id}")

    node = tree.get_node(objective_node_id)

    parent_node = None

    if node.parent_objective_node_id:
        try:
            parent_node = tree.get_node(node.parent_objective_node_id)
        except Exception:
            parent_node = None

    children = tree.get_children(node.objective_node_id)

    lineage = _path_for_node(tree, node)
    lineage_refs = [path_node.objective_node_id for path_node in lineage]
    lineage_labels = [path_node.label for path_node in lineage]

    metadata_contract = get_objective_tree_node_metadata_contract(node)
    metadata_validation = validate_objective_tree_node_metadata_contract(node)
    linkage_metadata = _node_linkage_metadata(node)

    linked_parent_refs = _linked_parent_refs_from_metadata(
        metadata_contract=metadata_contract,
        linkage_metadata=linkage_metadata,
    )
    linked_assignment_refs = _linked_assignment_refs_from_metadata(
        metadata_contract=metadata_contract,
        linkage_metadata=linkage_metadata,
    )
    linked_artifact_refs = _linked_artifact_refs_from_metadata(
        metadata_contract=metadata_contract,
    )

    linked_assignments = _inspect_linked_assignments(
        node=node,
        parent_unit=parent_unit,
        linked_assignment_refs=linked_assignment_refs,
    )

    linked_artifact_refs = _unique(
        linked_artifact_refs + _artifact_refs_from_assignments(linked_assignments)
    )

    tree_validation = validate_objective_tree(tree)

    return ObjectiveTreeNodeInspectionReport(
        tree_id=tree.tree_id,
        tree_label=tree.label,
        selected_node_id=node.objective_node_id,
        selected_node_label=node.label,
        selected_node_depth=node.depth,
        selected_node_status=node.status,
        parent_node_id=parent_node.objective_node_id if parent_node is not None else "",
        parent_node_label=parent_node.label if parent_node is not None else "",
        child_node_refs=[child.objective_node_id for child in children],
        child_node_labels=[child.label for child in children],
        lineage_refs=lineage_refs,
        lineage_labels=lineage_labels,
        metadata_contract=metadata_contract,
        metadata_contract_valid=metadata_validation.is_valid,
        metadata_contract_warnings=metadata_validation.warning_flags,
        orchestration_linkage_metadata=linkage_metadata,
        linked_parent_orchestration_unit_refs=linked_parent_refs,
        linked_child_assignment_refs=linked_assignment_refs,
        linked_artifact_refs=linked_artifact_refs,
        linked_assignments=linked_assignments,
        future_judgment_objective_field_ref=_clean_text(
            metadata_contract.get("future_judgment_objective_field_ref", "")
        ),
        future_judgment_lineage_ref=_clean_text(
            metadata_contract.get("future_judgment_lineage_ref", "")
        ),
        future_judgment_context_policy_ref=_clean_text(
            metadata_contract.get("future_judgment_context_policy_ref", "")
        ),
        judgment_metadata_notes=_clean_text(
            metadata_contract.get("judgment_metadata_notes", "")
        ),
        tree_validation_valid=tree_validation.is_valid,
        tree_validation_warnings=tree_validation.warning_flags,
    )


def validate_objective_tree_node_inspection_report(
    report: ObjectiveTreeNodeInspectionReport,
) -> ObjectiveTreeNodeInspectionValidationResult:
    checks_passed = 0
    checks_failed = 0
    warning_flags: List[str] = []

    def check(name: str, passed: bool, *, hard: bool = True) -> None:
        nonlocal checks_passed
        nonlocal checks_failed

        if passed:
            checks_passed += 1
            return

        warning_flags.append(name)

        if hard:
            checks_failed += 1
        else:
            checks_passed += 1

    check("report_has_tree_id", bool(_clean_text(report.tree_id)))
    check("report_has_selected_node_id", bool(_clean_text(report.selected_node_id)))
    check("report_has_selected_node_label", bool(_clean_text(report.selected_node_label)))
    check("lineage_refs_present", bool(report.lineage_refs))
    check("lineage_labels_present", bool(report.lineage_labels))
    check("lineage_ends_with_selected_node", report.lineage_refs[-1:] == [report.selected_node_id])
    check("tree_validation_valid", report.tree_validation_valid)

    # Metadata may be absent on old V4.0 nodes, so this is warning-only.
    check("metadata_contract_present", bool(report.metadata_contract), hard=False)
    check("metadata_contract_valid", report.metadata_contract_valid, hard=False)

    is_valid = checks_failed == 0

    return ObjectiveTreeNodeInspectionValidationResult(
        is_valid=is_valid,
        warning_flags=warning_flags,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        explanation_summary=(
            "ObjectiveTree node inspection report is structurally valid."
            if is_valid
            else "ObjectiveTree node inspection report is missing required structure."
        ),
    )


def format_objective_tree_node_inspection_report(
    report: ObjectiveTreeNodeInspectionReport,
) -> str:
    validation = validate_objective_tree_node_inspection_report(report)

    lines = [
        "OBJECTIVETREE NODE INSPECTOR",
        "============================",
        f"Inspector Version: {report.inspector_version}",
        "",
        "BOUNDARY",
        "--------",
        "Read-only inspector. No ObjectiveTree mutation, ParentOrchestration mutation, RuntimeTasks, RuntimeTopology changes, execution, Judgment control, or map redraw.",
        "",
        "SELECTED NODE",
        "-------------",
        f"Tree: {report.tree_label} ({report.tree_id})",
        f"Node: {report.selected_node_label} ({report.selected_node_id})",
        f"Depth: {report.selected_node_depth}",
        f"Status: {report.selected_node_status}",
        f"Parent: {report.parent_node_label or 'none'} ({report.parent_node_id or 'none'})",
        "",
        "LINEAGE",
        "-------",
        " -> ".join(report.lineage_labels) if report.lineage_labels else "none",
        "",
        "CHILDREN",
        "--------",
    ]

    if not report.child_node_refs:
        lines.append("none")
    else:
        for label, ref in zip(report.child_node_labels, report.child_node_refs):
            lines.append(f"- {label} ({ref})")

    lines.extend(
        [
            "",
            "LINKED PARENT ORCHESTRATION",
            "---------------------------",
            f"Parent Unit Refs: {report.linked_parent_orchestration_unit_refs or 'none'}",
            f"Child Assignment Refs: {report.linked_child_assignment_refs or 'none'}",
            f"Artifact Refs: {report.linked_artifact_refs or 'none'}",
            "",
            "LINKED ASSIGNMENTS",
            "------------------",
        ]
    )

    if not report.linked_assignments:
        lines.append("none")
    else:
        for assignment in report.linked_assignments:
            lines.extend(
                [
                    f"- {assignment.label} ({assignment.assignment_ref})",
                    f"  Status: {assignment.status}",
                    f"  Runtime Target: {assignment.runtime_target_ref or 'none'}",
                    f"  Runtime Task: {assignment.runtime_task_ref or 'none'}",
                    f"  Result Summary: {assignment.result_summary_ref or 'none'}",
                    f"  Artifact Path: {assignment.accepted_output_artifact_path or 'none'}",
                    f"  Dependency Objective Node Refs: {assignment.dependency_objective_node_refs or 'none'}",
                ]
            )

    lines.extend(
        [
            "",
            "FUTURE JUDGMENT METADATA",
            "------------------------",
            f"Objective Field Ref: {report.future_judgment_objective_field_ref or 'none'}",
            f"Lineage Ref: {report.future_judgment_lineage_ref or 'none'}",
            f"Context Policy Ref: {report.future_judgment_context_policy_ref or 'none'}",
            f"Notes: {report.judgment_metadata_notes or 'none'}",
            "",
            "METADATA CONTRACT",
            "-----------------",
            f"Present: {bool(report.metadata_contract)}",
            f"Valid: {report.metadata_contract_valid}",
            f"Warnings: {report.metadata_contract_warnings if report.metadata_contract_warnings else 'none'}",
            "",
            "INSPECTION VALIDATION",
            "---------------------",
            f"Valid: {validation.is_valid}",
            f"Checks Passed: {validation.checks_passed}",
            f"Checks Failed: {validation.checks_failed}",
            f"Warnings: {validation.warning_flags if validation.warning_flags else 'none'}",
        ]
    )

    return "\n".join(lines)


def format_objective_tree_node_inspection_with_metadata_detail(
    *,
    tree: ObjectiveTree,
    objective_node_id: str,
    parent_unit: Optional[ParentOrchestrationUnit] = None,
) -> str:
    report = inspect_objective_tree_node(
        tree=tree,
        objective_node_id=objective_node_id,
        parent_unit=parent_unit,
    )

    node = tree.get_node(objective_node_id)

    return "\n\n".join(
        [
            format_objective_tree_node_inspection_report(report),
            format_objective_tree_node_metadata_contract(node),
        ]
    )