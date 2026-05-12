from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional

from objective_tree import (
    ObjectiveTree,
    ObjectiveTreeNode,
)


# ============================================================
# PROJECT CRANKSHAFT V5.1.1
# OBJECTIVE STRUCTURAL ROLE CONTRACT
# ============================================================
#
# Purpose:
# - Define conservative structural roles for ObjectiveTree nodes.
# - Store role metadata on existing ObjectiveTreeNode.metadata.
# - Prepare V5.1 ObjectiveTree-first UI work to display node type/role.
#
# Boundary:
# - Does NOT create ObjectiveTree nodes.
# - Does NOT mutate ObjectiveTree structure.
# - Does NOT create ParentOrchestrationUnit.
# - Does NOT create ChildWorkAssignment.
# - Does NOT create RuntimeTask.
# - Does NOT mutate RuntimeTopology.
# - Does NOT execute work.
# - Does NOT approve proposals.
# - Does NOT give Judgment control authority.
# - Does NOT change leaf-task execution behavior.


OBJECTIVE_TREE_ROLE_CONTRACT_VERSION = (
    "v5_1_1_objective_structural_role_contract"
)

OBJECTIVE_TREE_ROLE_METADATA_KEY = "v5_1_objective_structural_role"


# ============================================================
# STRUCTURAL ROLES
# ============================================================

OBJECTIVE_ROLE_ROOT = "root"
OBJECTIVE_ROLE_INTEGRATION = "integration"
OBJECTIVE_ROLE_WORKSTREAM = "workstream"
OBJECTIVE_ROLE_LEAF = "leaf"
OBJECTIVE_ROLE_UNKNOWN = "unknown"

_ALLOWED_OBJECTIVE_STRUCTURAL_ROLES = {
    OBJECTIVE_ROLE_ROOT,
    OBJECTIVE_ROLE_INTEGRATION,
    OBJECTIVE_ROLE_WORKSTREAM,
    OBJECTIVE_ROLE_LEAF,
    OBJECTIVE_ROLE_UNKNOWN,
}

_ROLE_LABELS = {
    OBJECTIVE_ROLE_ROOT: "Root / Top Objective",
    OBJECTIVE_ROLE_INTEGRATION: "Integration / Synthesis Node",
    OBJECTIVE_ROLE_WORKSTREAM: "Workstream / Child Objective",
    OBJECTIVE_ROLE_LEAF: "Leaf Task",
    OBJECTIVE_ROLE_UNKNOWN: "Unknown Structural Role",
}


@dataclass
class ObjectiveTreeRoleMetadataContract:
    """
    Structured role metadata stored inside ObjectiveTreeNode.metadata.

    This is intentionally separate from ObjectiveTreeNode itself.
    V5.1.1 only attaches role information to existing nodes so later UI passes
    can display and select structure more clearly.
    """

    role_version: str = OBJECTIVE_TREE_ROLE_CONTRACT_VERSION

    role: str = OBJECTIVE_ROLE_UNKNOWN
    role_label: str = _ROLE_LABELS[OBJECTIVE_ROLE_UNKNOWN]

    role_source: str = "operator"
    explicit_override: bool = False
    confidence: float = 1.0

    rationale: str = ""
    inferred_from: Dict[str, Any] = field(default_factory=dict)

    parent_objective_node_id: str = ""
    objective_lineage_refs: List[str] = field(default_factory=list)
    objective_lineage_labels: List[str] = field(default_factory=list)

    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeRoleMetadataValidationResult:
    is_valid: bool
    warning_flags: List[str] = field(default_factory=list)
    checks_passed: int = 0
    checks_failed: int = 0
    explanation_summary: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _safe_float(value: Any, *, fallback: float = 1.0) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError):
        return fallback

    if result < 0.0:
        return 0.0

    if result > 1.0:
        return 1.0

    return result


def normalize_objective_structural_role(
    role: Any,
    *,
    fallback: str = OBJECTIVE_ROLE_UNKNOWN,
) -> str:
    """
    Normalize user/helper-provided role values into the V5.1.1 role set.

    Bad role values return unknown by default instead of raising. Validation can
    still detect invalid manually written metadata if something bypasses this
    normalizer.
    """

    cleaned = _clean_text(role).lower().replace("-", "_").replace(" ", "_")

    aliases = {
        "": OBJECTIVE_ROLE_UNKNOWN,
        "top": OBJECTIVE_ROLE_ROOT,
        "top_objective": OBJECTIVE_ROLE_ROOT,
        "root_objective": OBJECTIVE_ROLE_ROOT,
        "master": OBJECTIVE_ROLE_ROOT,
        "master_objective": OBJECTIVE_ROLE_ROOT,
        "synthesis": OBJECTIVE_ROLE_INTEGRATION,
        "integration_synthesis": OBJECTIVE_ROLE_INTEGRATION,
        "integration_node": OBJECTIVE_ROLE_INTEGRATION,
        "synthesis_node": OBJECTIVE_ROLE_INTEGRATION,
        "child": OBJECTIVE_ROLE_WORKSTREAM,
        "child_objective": OBJECTIVE_ROLE_WORKSTREAM,
        "work_stream": OBJECTIVE_ROLE_WORKSTREAM,
        "workstream_objective": OBJECTIVE_ROLE_WORKSTREAM,
        "task": OBJECTIVE_ROLE_LEAF,
        "leaf_task": OBJECTIVE_ROLE_LEAF,
        "one_shot": OBJECTIVE_ROLE_LEAF,
        "one_shot_task": OBJECTIVE_ROLE_LEAF,
    }

    normalized = aliases.get(cleaned, cleaned)

    if normalized in _ALLOWED_OBJECTIVE_STRUCTURAL_ROLES:
        return normalized

    return fallback


def objective_role_label(role: Any) -> str:
    normalized = normalize_objective_structural_role(role)

    return _ROLE_LABELS.get(
        normalized,
        _ROLE_LABELS[OBJECTIVE_ROLE_UNKNOWN],
    )


def _path_for_node(
    tree: Optional[ObjectiveTree],
    node: ObjectiveTreeNode,
) -> List[ObjectiveTreeNode]:
    if tree is None:
        return [node]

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

    return path or [node]


def _lineage_for_node(
    tree: Optional[ObjectiveTree],
    node: ObjectiveTreeNode,
) -> tuple[List[str], List[str]]:
    path = _path_for_node(tree, node)

    return (
        [path_node.objective_node_id for path_node in path],
        [path_node.label for path_node in path],
    )


def build_objective_tree_role_metadata_contract(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    role: str = OBJECTIVE_ROLE_UNKNOWN,
    role_source: str = "operator",
    explicit_override: bool = False,
    confidence: float = 1.0,
    rationale: str = "",
    inferred_from: Optional[Dict[str, Any]] = None,
    notes: str = "",
) -> ObjectiveTreeRoleMetadataContract:
    """
    Build role metadata for one existing ObjectiveTreeNode.

    This only builds metadata. It does not create nodes, assignments,
    runtime tasks, topology records, or execution effects.
    """

    normalized_role = normalize_objective_structural_role(role)
    lineage_refs, lineage_labels = _lineage_for_node(tree, node)

    inferred_payload = dict(inferred_from or {})
    inferred_payload.setdefault("node_depth", node.depth)
    inferred_payload.setdefault("child_count", len(node.child_objective_node_ids))
    inferred_payload.setdefault("node_status", node.status)
    inferred_payload.setdefault("assigned_triad_ref", node.assigned_triad_ref or "")

    return ObjectiveTreeRoleMetadataContract(
        role=normalized_role,
        role_label=objective_role_label(normalized_role),
        role_source=_clean_text(role_source) or "operator",
        explicit_override=bool(explicit_override),
        confidence=_safe_float(confidence),
        rationale=_clean_text(rationale),
        inferred_from=inferred_payload,
        parent_objective_node_id=_clean_text(node.parent_objective_node_id or ""),
        objective_lineage_refs=lineage_refs,
        objective_lineage_labels=lineage_labels,
        notes=_clean_text(notes),
    )


def attach_objective_tree_role_metadata_contract(
    node: ObjectiveTreeNode,
    contract: ObjectiveTreeRoleMetadataContract,
) -> ObjectiveTreeNode:
    """
    Attach the V5.1.1 role contract to an existing ObjectiveTreeNode.

    This mutates only node.metadata on an existing node.
    It does not change tree shape or runtime state.
    """

    node.metadata[OBJECTIVE_TREE_ROLE_METADATA_KEY] = contract.to_dict()
    return node


def build_and_attach_objective_tree_role_metadata_contract(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    role: str = OBJECTIVE_ROLE_UNKNOWN,
    role_source: str = "operator",
    explicit_override: bool = False,
    confidence: float = 1.0,
    rationale: str = "",
    inferred_from: Optional[Dict[str, Any]] = None,
    notes: str = "",
) -> ObjectiveTreeRoleMetadataContract:
    contract = build_objective_tree_role_metadata_contract(
        tree=tree,
        node=node,
        role=role,
        role_source=role_source,
        explicit_override=explicit_override,
        confidence=confidence,
        rationale=rationale,
        inferred_from=inferred_from,
        notes=notes,
    )

    attach_objective_tree_role_metadata_contract(
        node,
        contract,
    )

    return contract


def get_objective_tree_role_metadata_contract(
    node: ObjectiveTreeNode,
) -> Dict[str, Any]:
    value = node.metadata.get(OBJECTIVE_TREE_ROLE_METADATA_KEY, {})

    if isinstance(value, dict):
        return value

    return {}


def validate_objective_tree_role_metadata_contract(
    node: ObjectiveTreeNode,
) -> ObjectiveTreeRoleMetadataValidationResult:
    metadata = get_objective_tree_role_metadata_contract(node)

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

    check("role_metadata_exists", bool(metadata))
    check(
        "role_version_matches",
        metadata.get("role_version") == OBJECTIVE_TREE_ROLE_CONTRACT_VERSION,
    )
    check(
        "role_is_allowed",
        metadata.get("role") in _ALLOWED_OBJECTIVE_STRUCTURAL_ROLES,
    )
    check(
        "role_label_present",
        bool(_clean_text(metadata.get("role_label"))),
    )
    check(
        "role_source_present",
        bool(_clean_text(metadata.get("role_source"))),
    )
    check(
        "explicit_override_is_bool",
        isinstance(metadata.get("explicit_override"), bool),
    )
    check(
        "confidence_is_number",
        isinstance(metadata.get("confidence"), (float, int)),
    )
    check(
        "inferred_from_is_dict",
        isinstance(metadata.get("inferred_from"), dict),
    )
    check(
        "objective_lineage_refs_is_list",
        isinstance(metadata.get("objective_lineage_refs"), list),
    )
    check(
        "objective_lineage_labels_is_list",
        isinstance(metadata.get("objective_lineage_labels"), list),
    )
    check(
        "parent_objective_node_id_key_present",
        "parent_objective_node_id" in metadata,
    )
    check(
        "notes_key_present",
        "notes" in metadata,
    )

    is_valid = checks_failed == 0

    return ObjectiveTreeRoleMetadataValidationResult(
        is_valid=is_valid,
        warning_flags=warning_flags,
        checks_passed=checks_passed,
        checks_failed=checks_failed,
        explanation_summary=(
            "ObjectiveTree structural role metadata is valid."
            if is_valid
            else "ObjectiveTree structural role metadata is missing required structure."
        ),
    )


def format_objective_tree_role_metadata_contract(
    node: ObjectiveTreeNode,
) -> str:
    metadata = get_objective_tree_role_metadata_contract(node)
    validation = validate_objective_tree_role_metadata_contract(node)

    lines = [
        "OBJECTIVETREE STRUCTURAL ROLE METADATA",
        "======================================",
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
                "No V5.1.1 structural role metadata attached.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            "ROLE",
            "----",
            f"Version: {metadata.get('role_version', '')}",
            f"Role: {metadata.get('role', '')}",
            f"Role Label: {metadata.get('role_label', '')}",
            f"Source: {metadata.get('role_source', '')}",
            f"Explicit Override: {metadata.get('explicit_override', False)}",
            f"Confidence: {metadata.get('confidence', '')}",
            f"Rationale: {metadata.get('rationale', '') or 'none'}",
            "",
            "TREE CONTEXT",
            "------------",
            f"Parent Node: {metadata.get('parent_objective_node_id', '') or 'none'}",
            f"Lineage Refs: {metadata.get('objective_lineage_refs', []) or 'none'}",
            f"Lineage Labels: {metadata.get('objective_lineage_labels', []) or 'none'}",
            "",
            "INFERENCE CONTEXT",
            "-----------------",
        ]
    )

    inferred_from = metadata.get("inferred_from", {})

    if isinstance(inferred_from, dict) and inferred_from:
        for key in sorted(inferred_from.keys()):
            lines.append(f"{key}: {inferred_from[key]}")
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "NOTES",
            "-----",
            metadata.get("notes", "") or "none",
        ]
    )

    return "\n".join(lines)