from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional


# ============================================================
# PROJECT CRANKSHAFT V4.2
# MULTI-TRIAD REGISTRY SKELETON
# ============================================================
#
# Purpose:
# - Represent more than one triad in a system-level registry.
# - Track which objective tree node each triad is assigned to.
# - Prepare for parent/child triad relationships later.
#
# Boundary:
# - This does NOT run multiple triads.
# - This does NOT spawn triads.
# - This does NOT route agents.
# - This does NOT perform parent-triad orchestration.
# - This does NOT change Completion.
# - This does NOT change Judgment.
#
# V4.2 question:
#   Can Project Crankshaft register multiple triads and associate them
#   with objective tree nodes?


# ============================================================
# STATUS CONSTANTS
# ============================================================

TRIAD_REGISTRY_STATUS_PROPOSED = "proposed"
TRIAD_REGISTRY_STATUS_ACTIVE = "active"
TRIAD_REGISTRY_STATUS_COMPLETE = "complete"
TRIAD_REGISTRY_STATUS_BLOCKED = "blocked"
TRIAD_REGISTRY_STATUS_PAUSED = "paused"
TRIAD_REGISTRY_STATUS_ARCHIVED = "archived"

_ALLOWED_TRIAD_REGISTRY_STATUSES = {
    TRIAD_REGISTRY_STATUS_PROPOSED,
    TRIAD_REGISTRY_STATUS_ACTIVE,
    TRIAD_REGISTRY_STATUS_COMPLETE,
    TRIAD_REGISTRY_STATUS_BLOCKED,
    TRIAD_REGISTRY_STATUS_PAUSED,
    TRIAD_REGISTRY_STATUS_ARCHIVED,
}


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class TriadRegistration:
    """
    One registered triad in the larger V4 hierarchy.

    Important distinction:

    - ObjectiveTreeNode says where the work sits in the objective hierarchy.
    - TriadRegistration says which triad is assigned to that work.
    - Microcycle/Triad runtime still owns actual execution.

    V4.2 is registry-only.
    """

    triad_ref: str
    label: str

    assigned_objective_node_id: Optional[str] = None

    status: str = TRIAD_REGISTRY_STATUS_PROPOSED
    purpose: str = ""

    parent_triad_ref: Optional[str] = None
    child_triad_refs: List[str] = field(default_factory=list)

    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TriadRegistryValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TriadRegistryValidationResult:
    is_valid: bool
    checks: List[TriadRegistryValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TriadRegistry:
    """
    Lightweight multi-triad registry.

    This is intentionally isolated from Microcycle execution.

    V4.2 creates the registry container before introducing live multi-triad
    orchestration.
    """

    registry_id: str
    label: str
    triads_by_ref: Dict[str, TriadRegistration] = field(default_factory=dict)

    registry_version: str = "v4_2_multi_triad_registry_skeleton"

    def to_dict(self) -> dict:
        return asdict(self)

    # ========================================================
    # BASIC ACCESS
    # ========================================================

    def has_triad(self, triad_ref: str) -> bool:
        return triad_ref in self.triads_by_ref

    def get_triad(self, triad_ref: str) -> TriadRegistration:
        if triad_ref not in self.triads_by_ref:
            raise KeyError(f"No triad registration found: {triad_ref}")

        return self.triads_by_ref[triad_ref]

    def get_all_triads(self) -> List[TriadRegistration]:
        return list(self.triads_by_ref.values())

    def get_active_triads(self) -> List[TriadRegistration]:
        return [
            triad
            for triad in self.triads_by_ref.values()
            if triad.status == TRIAD_REGISTRY_STATUS_ACTIVE
        ]

    def get_triads_for_objective_node(
        self,
        objective_node_id: str,
    ) -> List[TriadRegistration]:
        return [
            triad
            for triad in self.triads_by_ref.values()
            if triad.assigned_objective_node_id == objective_node_id
        ]

    # ========================================================
    # REGISTRATION
    # ========================================================

    def register_triad(
        self,
        *,
        triad_ref: str,
        label: str,
        assigned_objective_node_id: Optional[str] = None,
        status: str = TRIAD_REGISTRY_STATUS_PROPOSED,
        purpose: str = "",
        parent_triad_ref: Optional[str] = None,
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> TriadRegistration:
        triad_ref = _clean_text(triad_ref)
        label = _clean_text(label)

        if not triad_ref:
            raise ValueError("triad_ref cannot be empty.")

        if not label:
            raise ValueError("triad label cannot be empty.")

        if triad_ref in self.triads_by_ref:
            raise ValueError(f"Triad is already registered: {triad_ref}")

        if status not in _ALLOWED_TRIAD_REGISTRY_STATUSES:
            raise ValueError(
                f"Unsupported triad registry status: {status}. "
                f"Allowed: {sorted(_ALLOWED_TRIAD_REGISTRY_STATUSES)}"
            )

        if parent_triad_ref is not None and parent_triad_ref not in self.triads_by_ref:
            raise KeyError(
                f"Cannot register triad under missing parent triad: {parent_triad_ref}"
            )

        registration = TriadRegistration(
            triad_ref=triad_ref,
            label=label,
            assigned_objective_node_id=assigned_objective_node_id,
            status=status,
            purpose=_clean_text(purpose),
            parent_triad_ref=parent_triad_ref,
            child_triad_refs=[],
            notes=_clean_text(notes),
            metadata=metadata or {},
        )

        self.triads_by_ref[triad_ref] = registration

        if parent_triad_ref is not None:
            parent = self.get_triad(parent_triad_ref)
            if triad_ref not in parent.child_triad_refs:
                parent.child_triad_refs.append(triad_ref)

        return registration

    def assign_triad_to_objective_node(
        self,
        *,
        triad_ref: str,
        objective_node_id: str,
    ) -> None:
        triad = self.get_triad(triad_ref)
        triad.assigned_objective_node_id = _clean_text(objective_node_id)

    def update_triad_status(
        self,
        *,
        triad_ref: str,
        status: str,
    ) -> None:
        if status not in _ALLOWED_TRIAD_REGISTRY_STATUSES:
            raise ValueError(
                f"Unsupported triad registry status: {status}. "
                f"Allowed: {sorted(_ALLOWED_TRIAD_REGISTRY_STATUSES)}"
            )

        triad = self.get_triad(triad_ref)
        triad.status = status

    # ========================================================
    # PARENT / CHILD TRIAD RELATIONSHIP HELPERS
    # ========================================================

    def get_parent_triad(
        self,
        triad_ref: str,
    ) -> Optional[TriadRegistration]:
        triad = self.get_triad(triad_ref)

        if triad.parent_triad_ref is None:
            return None

        return self.get_triad(triad.parent_triad_ref)

    def get_child_triads(
        self,
        triad_ref: str,
    ) -> List[TriadRegistration]:
        triad = self.get_triad(triad_ref)

        return [
            self.get_triad(child_ref)
            for child_ref in triad.child_triad_refs
            if child_ref in self.triads_by_ref
        ]

    def get_descendant_triads(
        self,
        triad_ref: str,
    ) -> List[TriadRegistration]:
        descendants: List[TriadRegistration] = []
        stack = list(self.get_child_triads(triad_ref))
        seen_refs = set()

        while stack:
            triad = stack.pop(0)

            if triad.triad_ref in seen_refs:
                raise ValueError(
                    f"Cycle detected while walking descendant triads from {triad_ref}"
                )

            seen_refs.add(triad.triad_ref)
            descendants.append(triad)
            stack.extend(self.get_child_triads(triad.triad_ref))

        return descendants

    def would_create_triad_cycle(
        self,
        *,
        triad_ref: str,
        proposed_parent_triad_ref: str,
    ) -> bool:
        if triad_ref == proposed_parent_triad_ref:
            return True

        descendants = self.get_descendant_triads(triad_ref)
        descendant_refs = {
            descendant.triad_ref
            for descendant in descendants
        }

        return proposed_parent_triad_ref in descendant_refs

    def reassign_parent_triad(
        self,
        *,
        triad_ref: str,
        new_parent_triad_ref: Optional[str],
    ) -> None:
        """
        Reassign a triad under a new parent triad.

        V4.2 only stores registry metadata.
        It does not create parent-triad runtime behavior.
        """

        triad = self.get_triad(triad_ref)

        if new_parent_triad_ref is not None:
            self.get_triad(new_parent_triad_ref)

            if self.would_create_triad_cycle(
                triad_ref=triad_ref,
                proposed_parent_triad_ref=new_parent_triad_ref,
            ):
                raise ValueError(
                    "Cannot reassign triad parent because it would create a cycle."
                )

        old_parent_ref = triad.parent_triad_ref

        if old_parent_ref is not None and old_parent_ref in self.triads_by_ref:
            old_parent = self.triads_by_ref[old_parent_ref]
            old_parent.child_triad_refs = [
                child_ref
                for child_ref in old_parent.child_triad_refs
                if child_ref != triad_ref
            ]

        triad.parent_triad_ref = new_parent_triad_ref

        if new_parent_triad_ref is not None:
            new_parent = self.triads_by_ref[new_parent_triad_ref]

            if triad_ref not in new_parent.child_triad_refs:
                new_parent.child_triad_refs.append(triad_ref)

    # ========================================================
    # INSPECTION
    # ========================================================

    def get_triad_summary(
        self,
        triad_ref: str,
    ) -> Dict[str, Any]:
        triad = self.get_triad(triad_ref)
        parent = self.get_parent_triad(triad_ref)
        children = self.get_child_triads(triad_ref)

        return {
            "triad_ref": triad.triad_ref,
            "label": triad.label,
            "assigned_objective_node_id": triad.assigned_objective_node_id,
            "status": triad.status,
            "purpose": triad.purpose,
            "parent_triad_ref": parent.triad_ref if parent is not None else None,
            "parent_label": parent.label if parent is not None else None,
            "child_count": len(children),
            "child_triad_refs": [child.triad_ref for child in children],
            "child_labels": [child.label for child in children],
            "notes": triad.notes,
        }


# ============================================================
# FACTORY HELPERS
# ============================================================

def make_triad_registry_id() -> str:
    import uuid

    return f"triad_registry_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def make_triad_registry(
    *,
    label: str,
) -> TriadRegistry:
    return TriadRegistry(
        registry_id=make_triad_registry_id(),
        label=_clean_text(label) or "Triad Registry",
    )


# ============================================================
# RUNTIME BRIDGE HELPERS
# ============================================================

def _runtime_status_to_triad_registry_status(cycle: Any) -> str:
    """
    Map current runtime state into a registry status.

    This is intentionally conservative:
    - registry status is descriptive only
    - it does not control runtime
    """

    cycle_state = getattr(cycle, "cycle_state", None)
    triad = getattr(cycle, "triad", None)

    cycle_status = _clean_text(getattr(cycle_state, "status", "")).lower()
    stage_value = _clean_text(getattr(getattr(cycle_state, "stage", None), "value", "")).lower()
    triad_status = _clean_text(getattr(triad, "status", "")).lower()

    combined = f"{cycle_status} {stage_value} {triad_status}"

    if "blocked" in combined:
        return TRIAD_REGISTRY_STATUS_BLOCKED

    if "paused" in combined:
        return TRIAD_REGISTRY_STATUS_PAUSED

    if "complete" in combined:
        return TRIAD_REGISTRY_STATUS_COMPLETE

    if "handoff_ready" in combined or "ready" in combined:
        return TRIAD_REGISTRY_STATUS_COMPLETE

    if "running" in combined or "work" in combined or "packet" in combined:
        return TRIAD_REGISTRY_STATUS_ACTIVE

    return TRIAD_REGISTRY_STATUS_PROPOSED


def _find_objective_tree_node_for_field_ref(
    objective_tree: Any,
    objective_field_ref: Optional[str],
) -> Optional[Any]:
    if objective_tree is None or not objective_field_ref:
        return None

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {}) or {}

    for node in nodes_by_id.values():
        if getattr(node, "objective_field_ref", None) == objective_field_ref:
            return node

    return None


def build_triad_registry_from_cycle(
    cycle: Any,
    *,
    objective_tree: Any,
    registry_label: Optional[str] = None,
) -> TriadRegistry:
    """
    Build a V4.2 TriadRegistry from the current single-triad runtime state.

    V4.2 bridge shape:

        ObjectiveTree:
            root objective
                -> local objective assigned to triad_001

        TriadRegistry:
            triad_001 -> local objective node

    This does not:
    - run multiple triads
    - spawn triads
    - route agents
    - create parent-triad orchestration
    """

    triad = getattr(cycle, "triad", None)
    job = getattr(cycle, "job", None)
    cycle_state = getattr(cycle, "cycle_state", None)

    if triad is None:
        raise ValueError("Cannot build triad registry: cycle.triad is missing.")

    if job is None:
        raise ValueError("Cannot build triad registry: cycle.job is missing.")

    if objective_tree is None:
        raise ValueError("Cannot build triad registry: objective_tree is missing.")

    local_field = getattr(job, "local_objective_field", None)

    if local_field is None:
        raise ValueError("Cannot build triad registry: local objective field is missing.")

    local_field_ref = getattr(local_field, "field_id", None)

    local_objective_node = _find_objective_tree_node_for_field_ref(
        objective_tree,
        local_field_ref,
    )

    if local_objective_node is None:
        raise ValueError(
            "Cannot build triad registry: no objective tree node matches "
            f"local objective field ref {local_field_ref!r}."
        )

    triad_ref = getattr(triad, "triad_id", None)
    triad_label = _clean_text(getattr(triad, "label", "")) or _clean_text(triad_ref)

    if not triad_ref:
        raise ValueError("Cannot build triad registry: triad_id is missing.")

    registry = make_triad_registry(
        label=registry_label or f"Triad Registry: {triad_label}",
    )

    registry.register_triad(
        triad_ref=triad_ref,
        label=triad_label,
        assigned_objective_node_id=local_objective_node.objective_node_id,
        status=_runtime_status_to_triad_registry_status(cycle),
        purpose="Current runtime triad assigned to the active local objective node.",
        notes="Built from current single-triad runtime state.",
        metadata={
            "source": "cycle.triad",
            "cycle_id": getattr(cycle_state, "cycle_id", None),
            "local_objective_field_ref": local_field_ref,
            "objective_tree_id": getattr(objective_tree, "tree_id", None),
        },
    )

    return registry

# ============================================================
# VALIDATION
# ============================================================

def validate_triad_registry(
    registry: TriadRegistry,
    *,
    objective_tree: Any = None,
) -> TriadRegistryValidationResult:
    checks: List[TriadRegistryValidationCheck] = []
    warning_flags: List[str] = []

    def add_check(check_name: str, passed: bool, notes: str = "") -> None:
        checks.append(
            TriadRegistryValidationCheck(
                check_name=check_name,
                passed=passed,
                notes=notes,
            )
        )

        if not passed:
            warning_flags.append(check_name)

    add_check(
        "registry_has_label",
        bool(_clean_text(registry.label)),
        "Triad registry should have a label.",
    )

    for triad in registry.triads_by_ref.values():
        add_check(
            f"triad_has_ref:{triad.triad_ref}",
            bool(_clean_text(triad.triad_ref)),
            "Every triad registration should have a triad_ref.",
        )

        add_check(
            f"triad_has_label:{triad.triad_ref}",
            bool(_clean_text(triad.label)),
            "Every triad registration should have a label.",
        )

        add_check(
            f"triad_status_supported:{triad.triad_ref}",
            triad.status in _ALLOWED_TRIAD_REGISTRY_STATUSES,
            f"status={triad.status}",
        )

        if triad.parent_triad_ref is not None:
            add_check(
                f"parent_triad_exists:{triad.triad_ref}",
                triad.parent_triad_ref in registry.triads_by_ref,
                f"parent={triad.parent_triad_ref}",
            )

            if triad.parent_triad_ref in registry.triads_by_ref:
                parent = registry.triads_by_ref[triad.parent_triad_ref]
                add_check(
                    f"parent_lists_child_triad:{triad.triad_ref}",
                    triad.triad_ref in parent.child_triad_refs,
                    "Parent triad should list child triad.",
                )

        for child_ref in triad.child_triad_refs:
            add_check(
                f"child_triad_exists:{triad.triad_ref}->{child_ref}",
                child_ref in registry.triads_by_ref,
                "Child triad ref should exist in registry.",
            )

            if child_ref in registry.triads_by_ref:
                child = registry.triads_by_ref[child_ref]
                add_check(
                    f"child_triad_points_back:{triad.triad_ref}->{child_ref}",
                    child.parent_triad_ref == triad.triad_ref,
                    "Child triad parent pointer should match.",
                )

        if objective_tree is not None and triad.assigned_objective_node_id is not None:
            add_check(
                f"assigned_objective_node_exists:{triad.triad_ref}",
                objective_tree.has_node(triad.assigned_objective_node_id),
                f"objective_node_id={triad.assigned_objective_node_id}",
            )

    cycle_detected = _triad_registry_has_cycle(registry)

    add_check(
        "triad_registry_has_no_cycles",
        not cycle_detected,
        "Triad parent/child registry should not contain cycles.",
    )

    is_valid = all(check.passed for check in checks)

    return TriadRegistryValidationResult(
        is_valid=is_valid,
        checks=checks,
        warning_flags=warning_flags,
    )


def _triad_registry_has_cycle(registry: TriadRegistry) -> bool:
    visiting = set()
    visited = set()

    def visit(triad_ref: str) -> bool:
        if triad_ref in visiting:
            return True

        if triad_ref in visited:
            return False

        if triad_ref not in registry.triads_by_ref:
            return False

        visiting.add(triad_ref)

        triad = registry.triads_by_ref[triad_ref]

        for child_ref in triad.child_triad_refs:
            if visit(child_ref):
                return True

        visiting.remove(triad_ref)
        visited.add(triad_ref)

        return False

    for triad_ref in registry.triads_by_ref:
        if visit(triad_ref):
            return True

    return False


# ============================================================
# FORMATTERS
# ============================================================

def format_triad_registry(
    registry: TriadRegistry,
) -> str:
    lines = [
        "TRIAD REGISTRY",
        "==============",
        f"Registry ID: {registry.registry_id}",
        f"Label: {registry.label}",
        f"Triad Count: {len(registry.triads_by_ref)}",
        "",
        "TRIADS",
        "------",
    ]

    if not registry.triads_by_ref:
        lines.append("No triads are registered.")
        return "\n".join(lines)

    root_like_triads = [
        triad
        for triad in registry.triads_by_ref.values()
        if triad.parent_triad_ref is None
    ]

    def add_triad_lines(triad: TriadRegistration, depth: int = 0) -> None:
        indent = "  " * depth

        objective = (
            f" | objective_node={triad.assigned_objective_node_id}"
            if triad.assigned_objective_node_id
            else ""
        )

        lines.append(
            f"{indent}- {triad.label} "
            f"[triad={triad.triad_ref}, status={triad.status}{objective}]"
        )

        for child in registry.get_child_triads(triad.triad_ref):
            add_triad_lines(child, depth + 1)

    for triad in root_like_triads:
        add_triad_lines(triad)

    return "\n".join(lines)


def format_triad_registry_validation_result(
    result: TriadRegistryValidationResult,
) -> str:
    warnings = (
        ", ".join(result.warning_flags)
        if result.warning_flags
        else "none"
    )

    lines = [
        "TRIAD REGISTRY VALIDATION",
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


def format_triad_registration_detail(
    registry: TriadRegistry,
    triad_ref: str,
) -> str:
    summary = registry.get_triad_summary(triad_ref)

    child_labels = (
        ", ".join(summary["child_labels"])
        if summary["child_labels"]
        else "none"
    )

    lines = [
        "TRIAD REGISTRATION DETAIL",
        "=========================",
        f"Triad Ref: {summary['triad_ref']}",
        f"Label: {summary['label']}",
        f"Status: {summary['status']}",
        f"Purpose: {summary['purpose'] or 'none'}",
        f"Assigned Objective Node: {summary['assigned_objective_node_id'] or 'none'}",
        "",
        "Hierarchy Context",
        "-----------------",
        f"Parent Triad Ref: {summary['parent_triad_ref'] or 'none'}",
        f"Parent Label: {summary['parent_label'] or 'none'}",
        f"Children ({summary['child_count']}): {child_labels}",
        "",
        "Notes",
        "-----",
        summary["notes"] or "none",
    ]

    return "\n".join(lines)