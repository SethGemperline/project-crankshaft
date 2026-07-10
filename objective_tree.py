from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional
import uuid


# ============================================================
# PROJECT CRANKSHAFT V4.0
# OBJECTIVE TREE / HIERARCHY SKELETON
# ============================================================
#
# Purpose:
# - Represent large objectives as a hierarchy of smaller objective nodes.
# - Prepare for parent/child objectives, multi-triad assignment, and later
#   AI-assisted decomposition.
#
# Boundary:
# - This does NOT decompose objectives automatically.
# - This does NOT create parent triads.
# - This does NOT spawn child triads.
# - This does NOT route agents.
# - This does NOT rewrite objectives.
# - This does NOT affect Completion.
# - This does NOT affect Judgment.
#
# V4.0 question:
#   Can Project Crankshaft represent a large objective as a tree?


# ============================================================
# STATUS CONSTANTS
# ============================================================

OBJECTIVE_NODE_STATUS_PROPOSED = "proposed"
OBJECTIVE_NODE_STATUS_ACTIVE = "active"
OBJECTIVE_NODE_STATUS_COMPLETE = "complete"
OBJECTIVE_NODE_STATUS_BLOCKED = "blocked"
OBJECTIVE_NODE_STATUS_PAUSED = "paused"

# V6.22 — Branch completion state
BRANCH_COMPLETION_STATE_SEEDED = "seeded"
BRANCH_COMPLETION_STATE_ACTIVE = "active"
BRANCH_COMPLETION_STATE_CONTRIBUTED = "contributed"

# PENDING_DEPTH is derived — not stored, computed by scanner.
BRANCH_COMPLETION_STATE_KEY = "v6_22_branch_completion_state"

_ALLOWED_OBJECTIVE_NODE_STATUSES = {
    OBJECTIVE_NODE_STATUS_PROPOSED,
    OBJECTIVE_NODE_STATUS_ACTIVE,
    OBJECTIVE_NODE_STATUS_COMPLETE,
    OBJECTIVE_NODE_STATUS_BLOCKED,
    OBJECTIVE_NODE_STATUS_PAUSED,
}

# V8.1.3.5 — universal ObjectiveTree child-width invariant.
V7_13_BRANCH_WIDTH_CAP: int = 6


class ObjectiveTreeWidthCapExceeded(RuntimeError):
    """
    Raised when any ObjectiveTree child-creation path would exceed the
    universal direct-child width cap.
    """

    def __init__(
        self,
        *,
        parent_objective_node_id: str,
        parent_label: str,
        child_count: int,
        cap: int,
    ) -> None:
        self.parent_objective_node_id = parent_objective_node_id
        self.parent_label = parent_label
        self.child_count = int(child_count)
        self.cap = int(cap)

        super().__init__(
            "ObjectiveTree width cap exceeded: "
            f"parent={parent_label or parent_objective_node_id} "
            f"child_count={child_count} cap={cap}"
        )

# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class ObjectiveTreeNode:
    """
    One structural node in the objective hierarchy.

    Important distinction:

    - ObjectiveTreeNode says where this objective sits in the hierarchy.
    - ObjectiveField says what the objective means.
    - Triad says who is working on it.

    V4.0 only creates the tree skeleton.
    """

    objective_node_id: str
    label: str

    objective_field_ref: Optional[str] = None
    description: str = ""

    parent_objective_node_id: Optional[str] = None
    child_objective_node_ids: List[str] = field(default_factory=list)

    depth: int = 0
    status: str = OBJECTIVE_NODE_STATUS_PROPOSED

    assigned_triad_ref: Optional[str] = None
    created_by: str = "operator"
    notes: str = ""

    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTreeValidationResult:
    is_valid: bool
    checks: List[ObjectiveTreeValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ObjectiveTree:
    """
    Lightweight objective hierarchy container.

    V4.0 deliberately keeps this dependency-light and runtime-isolated.
    It can be tested without Microcycle, Judgment, Completion, or UI.
    """

    tree_id: str
    label: str
    root_objective_node_id: Optional[str] = None
    nodes_by_id: Dict[str, ObjectiveTreeNode] = field(default_factory=dict)

    tree_version: str = "v4_0_objective_tree_skeleton"

    def to_dict(self) -> dict:
        return asdict(self)

    # ========================================================
    # BASIC ACCESS
    # ========================================================

    def has_node(self, objective_node_id: str) -> bool:
        return objective_node_id in self.nodes_by_id

    def get_node(self, objective_node_id: str) -> ObjectiveTreeNode:
        if objective_node_id not in self.nodes_by_id:
            raise KeyError(f"No objective tree node found: {objective_node_id}")

        return self.nodes_by_id[objective_node_id]

    def get_root_node(self) -> Optional[ObjectiveTreeNode]:
        if self.root_objective_node_id is None:
            return None

        return self.get_node(self.root_objective_node_id)

    def get_parent(self, objective_node_id: str) -> Optional[ObjectiveTreeNode]:
        node = self.get_node(objective_node_id)

        if node.parent_objective_node_id is None:
            return None

        return self.get_node(node.parent_objective_node_id)

    def get_children(self, objective_node_id: str) -> List[ObjectiveTreeNode]:
        node = self.get_node(objective_node_id)

        return [
            self.get_node(child_id)
            for child_id in node.child_objective_node_ids
            if child_id in self.nodes_by_id
        ]

    # ========================================================
    # NODE CREATION
    # ========================================================

    def add_root_node(
        self,
        *,
        label: str,
        objective_field_ref: Optional[str] = None,
        description: str = "",
        status: str = OBJECTIVE_NODE_STATUS_ACTIVE,
        assigned_triad_ref: Optional[str] = None,
        created_by: str = "operator",
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ObjectiveTreeNode:
        """
        Add the root objective node.

        V4.0 rule:
        one tree has one root.
        """

        if self.root_objective_node_id is not None:
            raise ValueError(
                "ObjectiveTree already has a root node. "
                f"Existing root: {self.root_objective_node_id}"
            )

        node = make_objective_tree_node(
            label=label,
            objective_field_ref=objective_field_ref,
            description=description,
            parent_objective_node_id=None,
            depth=0,
            status=status,
            assigned_triad_ref=assigned_triad_ref,
            created_by=created_by,
            notes=notes,
            metadata=metadata,
        )

        self.nodes_by_id[node.objective_node_id] = node
        self.root_objective_node_id = node.objective_node_id

        return node

    def add_child_node(
        self,
        *,
        parent_objective_node_id: str,
        label: str,
        objective_field_ref: Optional[str] = None,
        description: str = "",
        status: str = OBJECTIVE_NODE_STATUS_PROPOSED,
        assigned_triad_ref: Optional[str] = None,
        created_by: str = "operator",
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ObjectiveTreeNode:
        """
        Add one child objective node under an existing parent.
        """

        if parent_objective_node_id not in self.nodes_by_id:
            raise KeyError(
                f"Cannot add child. Parent objective node not found: "
                f"{parent_objective_node_id}"
            )

        parent = self.nodes_by_id[parent_objective_node_id]

        existing_child_count = len(
            list(parent.child_objective_node_ids or [])
        )

        if existing_child_count >= V7_13_BRANCH_WIDTH_CAP:
            raise ObjectiveTreeWidthCapExceeded(
                parent_objective_node_id=parent.objective_node_id,
                parent_label=parent.label,
                child_count=existing_child_count,
                cap=V7_13_BRANCH_WIDTH_CAP,
            )

        node = make_objective_tree_node(
            label=_v8_1_3_5_sanitize_node_label(label),
            objective_field_ref=objective_field_ref,
            description=description,
            parent_objective_node_id=parent.objective_node_id,
            depth=parent.depth + 1,
            status=status,
            assigned_triad_ref=assigned_triad_ref,
            created_by=created_by,
            notes=notes,
            metadata=metadata,
        )

        self.nodes_by_id[node.objective_node_id] = node
        parent.child_objective_node_ids.append(node.objective_node_id)

        return node

    # ========================================================
    # STRUCTURAL QUERIES
    # ========================================================

    def get_ancestors(self, objective_node_id: str) -> List[ObjectiveTreeNode]:
        ancestors: List[ObjectiveTreeNode] = []
        current = self.get_node(objective_node_id)

        seen_ids = set()

        while current.parent_objective_node_id is not None:
            parent_id = current.parent_objective_node_id

            if parent_id in seen_ids:
                raise ValueError(
                    f"Cycle detected while walking ancestors from {objective_node_id}"
                )

            seen_ids.add(parent_id)
            parent = self.get_node(parent_id)
            ancestors.append(parent)
            current = parent

        return ancestors

    def get_path_from_root(self, objective_node_id: str) -> List[ObjectiveTreeNode]:
        node = self.get_node(objective_node_id)

        ancestors = self.get_ancestors(objective_node_id)
        ancestors.reverse()

        return ancestors + [node]

    def get_descendants(self, objective_node_id: str) -> List[ObjectiveTreeNode]:
        descendants: List[ObjectiveTreeNode] = []
        stack = list(self.get_children(objective_node_id))
        seen_ids = set()

        while stack:
            node = stack.pop(0)

            if node.objective_node_id in seen_ids:
                raise ValueError(
                    f"Cycle detected while walking descendants from {objective_node_id}"
                )

            seen_ids.add(node.objective_node_id)
            descendants.append(node)
            stack.extend(self.get_children(node.objective_node_id))

        return descendants

    def get_leaf_nodes(self) -> List[ObjectiveTreeNode]:
        return [
            node
            for node in self.nodes_by_id.values()
            if not node.child_objective_node_ids
        ]

    def get_nodes_by_depth(self, depth: int) -> List[ObjectiveTreeNode]:
        return [
            node
            for node in self.nodes_by_id.values()
            if node.depth == depth
        ]

    # ========================================================
    # LIGHT MUTATION HELPERS
    # ========================================================

    def assign_triad_to_node(
        self,
        *,
        objective_node_id: str,
        triad_ref: str,
    ) -> None:
        node = self.get_node(objective_node_id)
        node.assigned_triad_ref = triad_ref

    def update_node_status(
        self,
        *,
        objective_node_id: str,
        status: str,
    ) -> None:
        if status not in _ALLOWED_OBJECTIVE_NODE_STATUSES:
            raise ValueError(
                f"Unsupported objective node status: {status}. "
                f"Allowed: {sorted(_ALLOWED_OBJECTIVE_NODE_STATUSES)}"
            )

        node = self.get_node(objective_node_id)
        node.status = status

    # ========================================================
    # V4.1 MANUAL PARENT / CHILD ASSIGNMENT HELPERS
    # ========================================================

    def would_create_cycle(
        self,
        *,
        objective_node_id: str,
        proposed_parent_objective_node_id: str,
    ) -> bool:
        """
        Return True if moving objective_node_id under proposed_parent_objective_node_id
        would create a circular objective hierarchy.

        V4.1 rule:
        a node cannot become a child of itself or any of its descendants.
        """

        if objective_node_id == proposed_parent_objective_node_id:
            return True

        descendants = self.get_descendants(objective_node_id)
        descendant_ids = {
            descendant.objective_node_id
            for descendant in descendants
        }

        return proposed_parent_objective_node_id in descendant_ids

    def _refresh_subtree_depths(
        self,
        *,
        objective_node_id: str,
        depth: int,
    ) -> None:
        """
        Refresh depth values for a node and all descendants.

        Used after manual reparenting.
        """

        node = self.get_node(objective_node_id)
        node.depth = max(0, int(depth))

        for child_id in node.child_objective_node_ids:
            self._refresh_subtree_depths(
                objective_node_id=child_id,
                depth=node.depth + 1,
            )

    def reassign_parent(
        self,
        *,
        objective_node_id: str,
        new_parent_objective_node_id: str,
    ) -> None:
        """
        Move an existing objective node under a new parent.

        This is the core V4.1 manual hierarchy-editing helper.

        Protected rules:
        - root cannot be reparented
        - new parent must exist
        - node cannot become child of itself
        - node cannot become child of its descendant
        - old parent child list is updated
        - new parent child list is updated
        - subtree depths are refreshed
        """

        node = self.get_node(objective_node_id)

        if objective_node_id == self.root_objective_node_id:
            raise ValueError("Cannot reassign the root objective node.")

        new_parent = self.get_node(new_parent_objective_node_id)

        if self.would_create_cycle(
            objective_node_id=objective_node_id,
            proposed_parent_objective_node_id=new_parent_objective_node_id,
        ):
            raise ValueError(
                "Cannot reassign objective parent because it would create a cycle."
            )

        old_parent_id = node.parent_objective_node_id

        if old_parent_id is not None and old_parent_id in self.nodes_by_id:
            old_parent = self.nodes_by_id[old_parent_id]
            old_parent.child_objective_node_ids = [
                child_id
                for child_id in old_parent.child_objective_node_ids
                if child_id != objective_node_id
            ]

        node.parent_objective_node_id = new_parent.objective_node_id

        if objective_node_id not in new_parent.child_objective_node_ids:
            new_parent.child_objective_node_ids.append(objective_node_id)

        self._refresh_subtree_depths(
            objective_node_id=objective_node_id,
            depth=new_parent.depth + 1,
        )

    def get_sibling_nodes(
        self,
        objective_node_id: str,
    ) -> List[ObjectiveTreeNode]:
        """
        Return sibling objective nodes that share the same parent.
        """

        node = self.get_node(objective_node_id)

        if node.parent_objective_node_id is None:
            return []

        parent = self.get_node(node.parent_objective_node_id)

        return [
            self.get_node(child_id)
            for child_id in parent.child_objective_node_ids
            if child_id != objective_node_id and child_id in self.nodes_by_id
        ]

    def get_objective_node_summary(
        self,
        objective_node_id: str,
    ) -> Dict[str, Any]:
        """
        Return a compact inspection summary for one objective node.

        This is useful for diagnostics and future UI display.
        """

        node = self.get_node(objective_node_id)
        parent = self.get_parent(objective_node_id)
        children = self.get_children(objective_node_id)
        siblings = self.get_sibling_nodes(objective_node_id)
        path = self.get_path_from_root(objective_node_id)

        return {
            "objective_node_id": node.objective_node_id,
            "label": node.label,
            "objective_field_ref": node.objective_field_ref,
            "status": node.status,
            "depth": node.depth,
            "parent_objective_node_id": (
                parent.objective_node_id if parent is not None else None
            ),
            "parent_label": parent.label if parent is not None else None,
            "child_count": len(children),
            "child_labels": [child.label for child in children],
            "sibling_count": len(siblings),
            "sibling_labels": [sibling.label for sibling in siblings],
            "assigned_triad_ref": node.assigned_triad_ref,
            "path": " > ".join(path_node.label for path_node in path),
        }


# ============================================================
# FACTORY HELPERS
# ============================================================

def make_objective_tree_id() -> str:
    return f"objective_tree_{uuid.uuid4().hex[:8]}"


def make_objective_node_id() -> str:
    return f"objective_node_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _v8_1_3_5_sanitize_node_label(value: Any) -> str:
    """
    V8.1.3.5 — universal label sanitation at the ObjectiveTree mutation
    boundary. This prevents bracket/markdown wrapper artifacts from leaking
    through non-Seed child-creation paths.
    """
    label = _clean_text(value)

    if not label:
        return ""

    for prefix in ("- ", "* ", "• "):
        while label.startswith(prefix):
            label = label[len(prefix):].strip()

    label = label.strip().strip("`*_").strip()
    label = label.strip('"').strip("'").strip("“”‘’").strip()

    wrapper_pairs = [
        ("[", "]"),
        ("(", ")"),
        ("{", "}"),
        ("<", ">"),
    ]

    changed = True

    while changed and label:
        changed = False
        label = label.strip().strip("`*_").strip()
        label = label.strip('"').strip("'").strip("“”‘’").strip()

        for left_wrapper, right_wrapper in wrapper_pairs:
            if (
                label.startswith(left_wrapper)
                and label.endswith(right_wrapper)
                and len(label) > 1
            ):
                label = label[1:-1].strip()
                changed = True
                break

    return " ".join(label.strip().strip(":").split())


def _safe_attr(obj: Any, attr_name: str, fallback: Any = None) -> Any:
    return getattr(obj, attr_name, fallback)


def _objective_field_label(field_obj: Any, fallback: str) -> str:
    label = _clean_text(_safe_attr(field_obj, "label", ""))

    if label:
        return label

    field_id = _clean_text(_safe_attr(field_obj, "field_id", ""))

    if field_id:
        return field_id

    return fallback


def _objective_field_description(field_obj: Any) -> str:
    parts: List[str] = []

    description = _clean_text(_safe_attr(field_obj, "description", ""))
    success_notes = _clean_text(_safe_attr(field_obj, "success_notes", ""))

    if description:
        parts.append(description)

    if success_notes:
        parts.append(f"Success notes: {success_notes}")

    formulations = _safe_attr(field_obj, "formulations", []) or []

    try:
        formulation_values = list(formulations)
    except TypeError:
        formulation_values = []

    cleaned_formulations = [
        _clean_text(value)
        for value in formulation_values
        if _clean_text(value)
    ]

    if cleaned_formulations:
        parts.append("Formulations: " + " | ".join(cleaned_formulations))

    return "\n".join(parts)


def make_objective_tree(
    *,
    label: str,
) -> ObjectiveTree:
    return ObjectiveTree(
        tree_id=make_objective_tree_id(),
        label=_clean_text(label) or "Objective Tree",
    )


def make_objective_tree_node(
    *,
    label: str,
    objective_field_ref: Optional[str] = None,
    description: str = "",
    parent_objective_node_id: Optional[str] = None,
    depth: int = 0,
    status: str = OBJECTIVE_NODE_STATUS_PROPOSED,
    assigned_triad_ref: Optional[str] = None,
    created_by: str = "operator",
    notes: str = "",
    metadata: Optional[Dict[str, Any]] = None,
) -> ObjectiveTreeNode:
    label = _clean_text(label)

    if not label:
        raise ValueError("ObjectiveTreeNode label cannot be empty.")

    if status not in _ALLOWED_OBJECTIVE_NODE_STATUSES:
        raise ValueError(
            f"Unsupported objective node status: {status}. "
            f"Allowed: {sorted(_ALLOWED_OBJECTIVE_NODE_STATUSES)}"
        )

    return ObjectiveTreeNode(
        objective_node_id=make_objective_node_id(),
        label=label,
        objective_field_ref=objective_field_ref,
        description=_clean_text(description),
        parent_objective_node_id=parent_objective_node_id,
        child_objective_node_ids=[],
        depth=max(0, int(depth)),
        status=status,
        assigned_triad_ref=assigned_triad_ref,
        created_by=_clean_text(created_by) or "operator",
        notes=_clean_text(notes),
        metadata=metadata or {},
    )

# ============================================================
# RUNTIME BRIDGE HELPERS
# ============================================================

def build_objective_tree_from_cycle(
    cycle: Any,
    *,
    tree_label: Optional[str] = None,
) -> ObjectiveTree:
    """
    Build a V4.0 ObjectiveTree from the current single-triad runtime state.

    V4.0 bridge shape:

        root objective field
            -> local objective field assigned to the current triad

    This does not change runtime behavior.
    This does not create child triads.
    This does not decompose objectives.
    """

    job = _safe_attr(cycle, "job", None)
    triad = _safe_attr(cycle, "triad", None)

    if job is None:
        raise ValueError("Cannot build objective tree: cycle.job is missing.")

    if triad is None:
        raise ValueError("Cannot build objective tree: cycle.triad is missing.")

    root_field = _safe_attr(job, "root_objective_field", None)
    local_field = _safe_attr(job, "local_objective_field", None)

    if root_field is None:
        raise ValueError("Cannot build objective tree: root objective field is missing.")

    if local_field is None:
        raise ValueError("Cannot build objective tree: local objective field is missing.")

    root_ref = _safe_attr(root_field, "field_id", None)
    local_ref = _safe_attr(local_field, "field_id", None)
    triad_ref = _safe_attr(triad, "triad_id", None)

    root_label = _objective_field_label(
        root_field,
        fallback="Root Objective",
    )
    local_label = _objective_field_label(
        local_field,
        fallback="Local Objective",
    )

    tree = make_objective_tree(
        label=tree_label or f"Objective Tree: {root_label}",
    )

    root_node = tree.add_root_node(
        label=root_label,
        objective_field_ref=root_ref,
        description=_objective_field_description(root_field),
        status=OBJECTIVE_NODE_STATUS_ACTIVE,
        assigned_triad_ref=None,
        created_by="runtime_bridge",
        notes="Built from current cycle root objective field.",
        metadata={
            "source": "cycle.job.root_objective_field",
        },
    )

    if local_ref and local_ref != root_ref:
        tree.add_child_node(
            parent_objective_node_id=root_node.objective_node_id,
            label=local_label,
            objective_field_ref=local_ref,
            description=_objective_field_description(local_field),
            status=OBJECTIVE_NODE_STATUS_ACTIVE,
            assigned_triad_ref=triad_ref,
            created_by="runtime_bridge",
            notes="Current triad is assigned to the active local objective field.",
            metadata={
                "source": "cycle.job.local_objective_field",
                "triad_ref": triad_ref,
            },
        )
    else:
        root_node.assigned_triad_ref = triad_ref
        root_node.notes = (
            root_node.notes
            + " Local objective matches root objective; current triad assigned to root node."
        )

    return tree

# ============================================================
# VALIDATION
# ============================================================

def validate_objective_tree(tree: ObjectiveTree) -> ObjectiveTreeValidationResult:
    checks: List[ObjectiveTreeValidationCheck] = []
    warning_flags: List[str] = []

    def add_check(check_name: str, passed: bool, notes: str = "") -> None:
        checks.append(
            ObjectiveTreeValidationCheck(
                check_name=check_name,
                passed=passed,
                notes=notes,
            )
        )

        if not passed:
            warning_flags.append(check_name)

    add_check(
        "tree_has_root",
        tree.root_objective_node_id is not None,
        "Objective tree should have one root node.",
    )

    if tree.root_objective_node_id is not None:
        add_check(
            "root_node_exists",
            tree.root_objective_node_id in tree.nodes_by_id,
            "Root objective node ID should exist in nodes_by_id.",
        )

    root_count = sum(
        1
        for node in tree.nodes_by_id.values()
        if node.parent_objective_node_id is None
    )

    add_check(
        "tree_has_exactly_one_root_like_node",
        root_count == 1,
        f"Found {root_count} nodes without a parent.",
    )

    for node in tree.nodes_by_id.values():
        add_check(
            f"node_has_label:{node.objective_node_id}",
            bool(_clean_text(node.label)),
            "Every objective node should have a label.",
        )

        add_check(
            f"node_status_supported:{node.objective_node_id}",
            node.status in _ALLOWED_OBJECTIVE_NODE_STATUSES,
            f"Node status={node.status}",
        )

        if node.parent_objective_node_id is not None:
            add_check(
                f"parent_exists:{node.objective_node_id}",
                node.parent_objective_node_id in tree.nodes_by_id,
                f"parent={node.parent_objective_node_id}",
            )

            if node.parent_objective_node_id in tree.nodes_by_id:
                parent = tree.nodes_by_id[node.parent_objective_node_id]

                add_check(
                    f"parent_lists_child:{node.objective_node_id}",
                    node.objective_node_id in parent.child_objective_node_ids,
                    "Parent should include child ID in child_objective_node_ids.",
                )

                add_check(
                    f"node_depth_matches_parent:{node.objective_node_id}",
                    node.depth == parent.depth + 1,
                    f"node_depth={node.depth}, parent_depth={parent.depth}",
                )

        for child_id in node.child_objective_node_ids:
            add_check(
                f"child_exists:{node.objective_node_id}->{child_id}",
                child_id in tree.nodes_by_id,
                "Child ID should exist in nodes_by_id.",
            )

            if child_id in tree.nodes_by_id:
                child = tree.nodes_by_id[child_id]
                add_check(
                    f"child_points_back_to_parent:{node.objective_node_id}->{child_id}",
                    child.parent_objective_node_id == node.objective_node_id,
                    "Child parent pointer should match the parent node.",
                )

    cycle_detected = _objective_tree_has_cycle(tree)

    add_check(
        "tree_has_no_cycles",
        not cycle_detected,
        "Objective tree should not contain circular parent/child references.",
    )

    is_valid = all(check.passed for check in checks)

    return ObjectiveTreeValidationResult(
        is_valid=is_valid,
        checks=checks,
        warning_flags=warning_flags,
    )


def _objective_tree_has_cycle(tree: ObjectiveTree) -> bool:
    visiting = set()
    visited = set()

    def visit(node_id: str) -> bool:
        if node_id in visiting:
            return True

        if node_id in visited:
            return False

        if node_id not in tree.nodes_by_id:
            return False

        visiting.add(node_id)

        node = tree.nodes_by_id[node_id]

        for child_id in node.child_objective_node_ids:
            if visit(child_id):
                return True

        visiting.remove(node_id)
        visited.add(node_id)

        return False

    for node_id in tree.nodes_by_id:
        if visit(node_id):
            return True

    return False


# ============================================================
# FORMATTERS
# ============================================================

def format_objective_tree_node_line(
    node: ObjectiveTreeNode,
    *,
    indent_unit: str = "  ",
) -> str:
    indent = indent_unit * node.depth

    assignment = (
        f" | triad={node.assigned_triad_ref}"
        if node.assigned_triad_ref
        else ""
    )

    field_ref = (
        f" | field={node.objective_field_ref}"
        if node.objective_field_ref
        else ""
    )

    return (
        f"{indent}- {node.label} "
        f"[id={node.objective_node_id}, status={node.status}, depth={node.depth}"
        f"{field_ref}{assignment}]"
    )


def format_objective_tree(
    tree: ObjectiveTree,
) -> str:
    lines = [
        "OBJECTIVE TREE",
        "==============",
        f"Tree ID: {tree.tree_id}",
        f"Label: {tree.label}",
        f"Root Node ID: {tree.root_objective_node_id or 'none'}",
        f"Node Count: {len(tree.nodes_by_id)}",
        "",
        "TREE",
        "----",
    ]

    root = tree.get_root_node()

    if root is None:
        lines.append("No root objective node is available.")
        return "\n".join(lines)

    def add_node_lines(node: ObjectiveTreeNode) -> None:
        lines.append(format_objective_tree_node_line(node))

        for child in tree.get_children(node.objective_node_id):
            add_node_lines(child)

    add_node_lines(root)

    return "\n".join(lines)


def format_objective_tree_validation_result(
    result: ObjectiveTreeValidationResult,
) -> str:
    warnings = (
        ", ".join(result.warning_flags)
        if result.warning_flags
        else "none"
    )

    lines = [
        "OBJECTIVE TREE VALIDATION",
        "=========================",
        f"Valid: {result.is_valid}",
        f"Warnings: {warnings}",
        "",
        "CHECKS",
        "------",
    ]

    if not result.checks:
        lines.append("No validation checks were created.")
        return "\n".join(lines)

    for check in result.checks:
        status = "PASS" if check.passed else "FAIL"
        lines.append(f"- [{status}] {check.check_name}")

        if check.notes:
            lines.append(f"  notes={check.notes}")

    return "\n".join(lines)


def format_objective_node_path(
    tree: ObjectiveTree,
    objective_node_id: str,
) -> str:
    path = tree.get_path_from_root(objective_node_id)

    if not path:
        return "No objective path is available."

    return " > ".join(node.label for node in path)

def format_objective_node_detail(
    tree: ObjectiveTree,
    objective_node_id: str,
) -> str:
    """
    V4.1 objective node detail formatter.

    Shows one objective node's local hierarchy context:
    - parent
    - children
    - siblings
    - path from root
    - triad assignment

    This is inspection-only.
    """

    summary = tree.get_objective_node_summary(objective_node_id)

    child_labels = (
        ", ".join(summary["child_labels"])
        if summary["child_labels"]
        else "none"
    )

    sibling_labels = (
        ", ".join(summary["sibling_labels"])
        if summary["sibling_labels"]
        else "none"
    )

    lines = [
        "OBJECTIVE NODE DETAIL",
        "=====================",
        f"Node ID: {summary['objective_node_id']}",
        f"Label: {summary['label']}",
        f"Objective Field Ref: {summary['objective_field_ref'] or 'none'}",
        f"Status: {summary['status']}",
        f"Depth: {summary['depth']}",
        "",
        "Hierarchy Context",
        "-----------------",
        f"Parent ID: {summary['parent_objective_node_id'] or 'none'}",
        f"Parent Label: {summary['parent_label'] or 'none'}",
        f"Children ({summary['child_count']}): {child_labels}",
        f"Siblings ({summary['sibling_count']}): {sibling_labels}",
        "",
        "Assignment",
        "----------",
        f"Assigned Triad Ref: {summary['assigned_triad_ref'] or 'none'}",
        "",
        "Path",
        "----",
        summary["path"],
    ]

    return "\n".join(lines)