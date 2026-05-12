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

@dataclass
class ObjectiveTreeRoleInferenceResult:
    """
    Result of conservative V5.1.2 role inference for one ObjectiveTree node.

    This is advisory metadata only. It does not drive runtime behavior.
    """

    objective_node_id: str
    node_label: str

    inferred_role: str
    role_label: str
    confidence: float

    rationale: str = ""
    inferred_from: Dict[str, Any] = field(default_factory=dict)

    used_existing_explicit_override: bool = False
    existing_role: str = ""
    source: str = "v5_1_2_role_inference_assignment_helpers"

    def to_dict(self) -> dict:
        return asdict(self)


def _role_metadata_has_valid_explicit_override(
    metadata: Dict[str, Any],
) -> bool:
    return (
        isinstance(metadata, dict)
        and metadata.get("explicit_override") is True
        and metadata.get("role") in _ALLOWED_OBJECTIVE_STRUCTURAL_ROLES
    )


def _node_text_for_role_inference(node: ObjectiveTreeNode) -> str:
    parts = [
        node.label,
        node.description,
        node.notes,
    ]

    return " ".join(_clean_text(part).lower() for part in parts if _clean_text(part))


def _node_has_integration_language(node: ObjectiveTreeNode) -> bool:
    text = _node_text_for_role_inference(node)

    integration_terms = [
        "integration",
        "integrate",
        "synthesis",
        "synthesize",
        "combine",
        "combines",
        "consolidate",
        "consolidation",
        "rollup",
        "roll-up",
        "merge",
        "final assembly",
        "final output",
        "parent synthesis",
    ]

    return any(term in text for term in integration_terms)


def _node_linkage_context_signals(node: ObjectiveTreeNode) -> Dict[str, Any]:
    metadata_keys = sorted(str(key) for key in node.metadata.keys())

    linkage_like_keys = [
        key
        for key in metadata_keys
        if "link" in key.lower()
        or "orchestration" in key.lower()
        or "assignment" in key.lower()
        or "artifact" in key.lower()
    ]

    return {
        "metadata_keys": metadata_keys,
        "linkage_like_metadata_keys": linkage_like_keys,
        "has_linkage_like_metadata": bool(linkage_like_keys),
    }


def infer_objective_structural_role(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    respect_explicit_override: bool = True,
) -> ObjectiveTreeRoleInferenceResult:
    """
    Conservatively infer an initial structural role for one ObjectiveTree node.

    V5.1.2 inference rules:
    - existing explicit override wins when respected
    - depth/root node -> root
    - integration/synthesis language -> integration
    - nodes with children -> workstream
    - nodes without children -> leaf
    - fallback -> unknown

    This is display/planning metadata only.
    """

    existing_metadata = get_objective_tree_role_metadata_contract(node)

    lineage_refs, lineage_labels = _lineage_for_node(tree, node)
    child_count = len(node.child_objective_node_ids)
    is_root = (
        node.parent_objective_node_id is None
        or node.depth == 0
        or (
            tree is not None
            and tree.root_objective_node_id == node.objective_node_id
        )
    )

    linkage_signals = _node_linkage_context_signals(node)

    inferred_from: Dict[str, Any] = {
        "node_depth": node.depth,
        "child_count": child_count,
        "node_status": node.status,
        "assigned_triad_ref": node.assigned_triad_ref or "",
        "is_root": is_root,
        "has_integration_language": _node_has_integration_language(node),
        "parent_objective_node_id": node.parent_objective_node_id or "",
        "objective_lineage_refs": lineage_refs,
        "objective_lineage_labels": lineage_labels,
    }
    inferred_from.update(linkage_signals)

    if (
        respect_explicit_override
        and _role_metadata_has_valid_explicit_override(existing_metadata)
    ):
        existing_role = normalize_objective_structural_role(
            existing_metadata.get("role")
        )

        return ObjectiveTreeRoleInferenceResult(
            objective_node_id=node.objective_node_id,
            node_label=node.label,
            inferred_role=existing_role,
            role_label=objective_role_label(existing_role),
            confidence=_safe_float(existing_metadata.get("confidence"), fallback=1.0),
            rationale=(
                "Existing explicit structural role override preserved. "
                "V5.1.2 inference did not replace operator/developer role metadata."
            ),
            inferred_from=inferred_from,
            used_existing_explicit_override=True,
            existing_role=existing_role,
        )

    if is_root:
        inferred_role = OBJECTIVE_ROLE_ROOT
        confidence = 1.0
        rationale = "Node is the root/top ObjectiveTree node."
    elif _node_has_integration_language(node):
        inferred_role = OBJECTIVE_ROLE_INTEGRATION
        confidence = 0.85
        rationale = (
            "Node label/description/notes contain integration or synthesis language."
        )
    elif child_count > 0:
        inferred_role = OBJECTIVE_ROLE_WORKSTREAM
        confidence = 0.8
        rationale = "Node has child objective nodes and acts as a workstream container."
    elif child_count == 0:
        inferred_role = OBJECTIVE_ROLE_LEAF
        confidence = 0.75
        rationale = "Node has no child objective nodes and is a leaf-task candidate."
    else:
        inferred_role = OBJECTIVE_ROLE_UNKNOWN
        confidence = 0.25
        rationale = "Insufficient structure for confident role inference."

    return ObjectiveTreeRoleInferenceResult(
        objective_node_id=node.objective_node_id,
        node_label=node.label,
        inferred_role=inferred_role,
        role_label=objective_role_label(inferred_role),
        confidence=confidence,
        rationale=rationale,
        inferred_from=inferred_from,
        used_existing_explicit_override=False,
        existing_role=_clean_text(existing_metadata.get("role", "")),
    )


def build_inferred_objective_tree_role_metadata_contract(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    respect_explicit_override: bool = True,
    notes: str = "",
) -> ObjectiveTreeRoleMetadataContract:
    """
    Build a V5.1.1 role metadata contract from V5.1.2 inference.

    This does not attach by itself.
    """

    inference = infer_objective_structural_role(
        tree=tree,
        node=node,
        respect_explicit_override=respect_explicit_override,
    )

    return build_objective_tree_role_metadata_contract(
        tree=tree,
        node=node,
        role=inference.inferred_role,
        role_source=inference.source,
        explicit_override=False,
        confidence=inference.confidence,
        rationale=inference.rationale,
        inferred_from=inference.inferred_from,
        notes=(
            _clean_text(notes)
            or "V5.1.2 inferred structural role metadata. Advisory/display only."
        ),
    )


def assign_inferred_objective_tree_role_metadata(
    *,
    tree: Optional[ObjectiveTree] = None,
    node: ObjectiveTreeNode,
    respect_explicit_override: bool = True,
    notes: str = "",
) -> ObjectiveTreeRoleInferenceResult:
    """
    Attach inferred structural role metadata to one existing node.

    If the node already has a valid explicit override and overrides are respected,
    the existing metadata is preserved.
    """

    inference = infer_objective_structural_role(
        tree=tree,
        node=node,
        respect_explicit_override=respect_explicit_override,
    )

    if inference.used_existing_explicit_override:
        return inference

    contract = build_objective_tree_role_metadata_contract(
        tree=tree,
        node=node,
        role=inference.inferred_role,
        role_source=inference.source,
        explicit_override=False,
        confidence=inference.confidence,
        rationale=inference.rationale,
        inferred_from=inference.inferred_from,
        notes=(
            _clean_text(notes)
            or "V5.1.2 inferred structural role metadata. Advisory/display only."
        ),
    )

    attach_objective_tree_role_metadata_contract(
        node,
        contract,
    )

    return inference


def assign_inferred_objective_tree_roles_for_tree(
    tree: ObjectiveTree,
    *,
    respect_explicit_overrides: bool = True,
    notes: str = "",
) -> Dict[str, ObjectiveTreeRoleInferenceResult]:
    """
    Attach inferred role metadata to all nodes in an ObjectiveTree.

    This mutates only ObjectiveTreeNode.metadata role payloads.
    It does not change tree structure or runtime state.
    """

    results: Dict[str, ObjectiveTreeRoleInferenceResult] = {}

    for node_id in sorted(tree.nodes_by_id.keys()):
        node = tree.nodes_by_id[node_id]

        results[node.objective_node_id] = assign_inferred_objective_tree_role_metadata(
            tree=tree,
            node=node,
            respect_explicit_override=respect_explicit_overrides,
            notes=notes,
        )

    return results


def format_objective_tree_role_inference_result(
    result: ObjectiveTreeRoleInferenceResult,
) -> str:
    lines = [
        "OBJECTIVETREE STRUCTURAL ROLE INFERENCE",
        "=======================================",
        f"Node ID: {result.objective_node_id}",
        f"Node Label: {result.node_label}",
        f"Inferred Role: {result.inferred_role}",
        f"Role Label: {result.role_label}",
        f"Confidence: {result.confidence}",
        f"Used Existing Explicit Override: {result.used_existing_explicit_override}",
        f"Existing Role: {result.existing_role or 'none'}",
        f"Source: {result.source}",
        "",
        "RATIONALE",
        "---------",
        result.rationale or "none",
        "",
        "INFERENCE SIGNALS",
        "-----------------",
    ]

    if result.inferred_from:
        for key in sorted(result.inferred_from.keys()):
            lines.append(f"{key}: {result.inferred_from[key]}")
    else:
        lines.append("none")

    return "\n".join(lines)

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