from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Any, Dict, List, Optional
import uuid


# ============================================================
# PROJECT CRANKSHAFT V4.8
# MANUAL RUNTIME TOPOLOGY SKELETON
# ============================================================
#
# Purpose:
# - Represent runtime structure separately from objective hierarchy.
# - Represent agent nodes, triad cells, and topology links.
# - Provide the backend skeleton future UI buttons can act on:
#     Add Objective Node
#     Add Triad
#     Add Agent Node
#     Link Selected
#     Assign Triad to Objective
#
# Boundary:
# - This does NOT run multiple triads.
# - This does NOT spawn live agents.
# - This does NOT route work.
# - This does NOT create parent-triad orchestration.
# - This does NOT mutate Microcycle.
# - This does NOT change Completion.
# - This does NOT change Judgment.
#
# V4.8 question:
#   Can Project Crankshaft represent a manual runtime topology
#   that is separate from, but linkable to, the ObjectiveTree?


# ============================================================
# STATUS / TYPE CONSTANTS
# ============================================================

RUNTIME_AGENT_STATUS_PROPOSED = "proposed"
RUNTIME_AGENT_STATUS_IDLE = "idle"
RUNTIME_AGENT_STATUS_ACTIVE = "active"
RUNTIME_AGENT_STATUS_COMPLETE = "complete"
RUNTIME_AGENT_STATUS_BLOCKED = "blocked"
RUNTIME_AGENT_STATUS_PAUSED = "paused"
RUNTIME_AGENT_STATUS_ARCHIVED = "archived"

_ALLOWED_RUNTIME_AGENT_STATUSES = {
    RUNTIME_AGENT_STATUS_PROPOSED,
    RUNTIME_AGENT_STATUS_IDLE,
    RUNTIME_AGENT_STATUS_ACTIVE,
    RUNTIME_AGENT_STATUS_COMPLETE,
    RUNTIME_AGENT_STATUS_BLOCKED,
    RUNTIME_AGENT_STATUS_PAUSED,
    RUNTIME_AGENT_STATUS_ARCHIVED,
}


RUNTIME_TRIAD_STATUS_PROPOSED = "proposed"
RUNTIME_TRIAD_STATUS_ACTIVE = "active"
RUNTIME_TRIAD_STATUS_COMPLETE = "complete"
RUNTIME_TRIAD_STATUS_BLOCKED = "blocked"
RUNTIME_TRIAD_STATUS_PAUSED = "paused"
RUNTIME_TRIAD_STATUS_ARCHIVED = "archived"

_ALLOWED_RUNTIME_TRIAD_STATUSES = {
    RUNTIME_TRIAD_STATUS_PROPOSED,
    RUNTIME_TRIAD_STATUS_ACTIVE,
    RUNTIME_TRIAD_STATUS_COMPLETE,
    RUNTIME_TRIAD_STATUS_BLOCKED,
    RUNTIME_TRIAD_STATUS_PAUSED,
    RUNTIME_TRIAD_STATUS_ARCHIVED,
}


TOPOLOGY_LINK_TYPE_MEMBERSHIP = "membership"
TOPOLOGY_LINK_TYPE_PARENT_CHILD = "parent_child"
TOPOLOGY_LINK_TYPE_SEQUENCE = "sequence"
TOPOLOGY_LINK_TYPE_ASSIGNMENT = "assignment"
TOPOLOGY_LINK_TYPE_REFERENCE = "reference"

_ALLOWED_TOPOLOGY_LINK_TYPES = {
    TOPOLOGY_LINK_TYPE_MEMBERSHIP,
    TOPOLOGY_LINK_TYPE_PARENT_CHILD,
    TOPOLOGY_LINK_TYPE_SEQUENCE,
    TOPOLOGY_LINK_TYPE_ASSIGNMENT,
    TOPOLOGY_LINK_TYPE_REFERENCE,
}


# ============================================================
# DATA MODELS
# ============================================================

@dataclass
class RuntimeAgentNode:
    """
    One manually represented runtime agent node.

    This is topology structure, not an active model process.
    """

    node_ref: str
    label: str

    role_name: str = ""
    agent_kind: str = "conversation_agent"

    status: str = RUNTIME_AGENT_STATUS_PROPOSED

    assigned_triad_ref: Optional[str] = None
    assigned_objective_node_id: Optional[str] = None

    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTriadCell:
    """
    One manually represented runtime triad/work cell.

    This is not a live Microcycle instance.
    It is the topology record future runtime orchestration can use.
    """

    triad_ref: str
    label: str

    agent_node_refs: List[str] = field(default_factory=list)

    assigned_objective_node_id: Optional[str] = None

    status: str = RUNTIME_TRIAD_STATUS_PROPOSED
    purpose: str = ""

    parent_triad_ref: Optional[str] = None
    child_triad_refs: List[str] = field(default_factory=list)

    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTopologyLink:
    """
    One explicit relationship inside the runtime topology graph.

    Examples:
    - triad contains agent
    - parent triad supervises child triad
    - agent A sequences to agent B
    - triad is assigned to objective node
    """

    link_id: str
    source_ref: str
    target_ref: str
    link_type: str

    label: str = ""
    notes: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTopologyValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTopologyValidationResult:
    is_valid: bool
    checks: List[RuntimeTopologyValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class RuntimeTopology:
    """
    Lightweight manual runtime topology graph.

    This is intentionally separate from ObjectiveTree and Microcycle.

    ObjectiveTree answers:
        What work exists?

    RuntimeTopology answers:
        What runtime structure exists to do the work?
    """

    topology_id: str
    label: str

    agent_nodes_by_ref: Dict[str, RuntimeAgentNode] = field(default_factory=dict)
    triads_by_ref: Dict[str, RuntimeTriadCell] = field(default_factory=dict)
    links_by_id: Dict[str, RuntimeTopologyLink] = field(default_factory=dict)

    topology_version: str = "v4_8_manual_runtime_topology_skeleton"

    def to_dict(self) -> dict:
        return asdict(self)

    # ========================================================
    # BASIC ACCESS
    # ========================================================

    def has_agent_node(self, node_ref: str) -> bool:
        return node_ref in self.agent_nodes_by_ref

    def has_triad_cell(self, triad_ref: str) -> bool:
        return triad_ref in self.triads_by_ref

    def get_agent_node(self, node_ref: str) -> RuntimeAgentNode:
        if node_ref not in self.agent_nodes_by_ref:
            raise KeyError(f"No runtime agent node found: {node_ref}")

        return self.agent_nodes_by_ref[node_ref]

    def get_triad_cell(self, triad_ref: str) -> RuntimeTriadCell:
        if triad_ref not in self.triads_by_ref:
            raise KeyError(f"No runtime triad cell found: {triad_ref}")

        return self.triads_by_ref[triad_ref]

    def has_known_ref(self, ref: str) -> bool:
        return ref in self.agent_nodes_by_ref or ref in self.triads_by_ref

    # ========================================================
    # AGENT NODE CREATION
    # ========================================================

    def add_agent_node(
        self,
        *,
        node_ref: str,
        label: str,
        role_name: str = "",
        agent_kind: str = "conversation_agent",
        status: str = RUNTIME_AGENT_STATUS_PROPOSED,
        assigned_triad_ref: Optional[str] = None,
        assigned_objective_node_id: Optional[str] = None,
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RuntimeAgentNode:
        node_ref = _clean_text(node_ref)
        label = _clean_text(label)
        status = _normalize_agent_status(status)

        if not node_ref:
            raise ValueError("node_ref cannot be empty.")

        if not label:
            raise ValueError("agent node label cannot be empty.")

        if node_ref in self.agent_nodes_by_ref:
            raise ValueError(f"Runtime agent node already exists: {node_ref}")

        if status not in _ALLOWED_RUNTIME_AGENT_STATUSES:
            raise ValueError(
                f"Unsupported runtime agent status: {status}. "
                f"Allowed: {sorted(_ALLOWED_RUNTIME_AGENT_STATUSES)}"
            )

        if assigned_triad_ref is not None and assigned_triad_ref not in self.triads_by_ref:
            raise KeyError(
                f"Cannot assign agent to missing triad: {assigned_triad_ref}"
            )

        node = RuntimeAgentNode(
            node_ref=node_ref,
            label=label,
            role_name=_clean_text(role_name),
            agent_kind=_clean_text(agent_kind) or "conversation_agent",
            status=status,
            assigned_triad_ref=assigned_triad_ref,
            assigned_objective_node_id=_clean_text(assigned_objective_node_id) or None,
            notes=_clean_text(notes),
            metadata=metadata or {},
        )

        self.agent_nodes_by_ref[node.node_ref] = node

        if assigned_triad_ref is not None:
            self.add_agent_to_triad(
                node_ref=node.node_ref,
                triad_ref=assigned_triad_ref,
            )

        return node

    # ========================================================
    # TRIAD CELL CREATION
    # ========================================================

    def register_triad_cell(
        self,
        *,
        triad_ref: str,
        label: str,
        agent_node_refs: Optional[List[str]] = None,
        assigned_objective_node_id: Optional[str] = None,
        status: str = RUNTIME_TRIAD_STATUS_PROPOSED,
        purpose: str = "",
        parent_triad_ref: Optional[str] = None,
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> RuntimeTriadCell:
        triad_ref = _clean_text(triad_ref)
        label = _clean_text(label)
        status = _normalize_triad_status(status)
        agent_node_refs = agent_node_refs or []

        if not triad_ref:
            raise ValueError("triad_ref cannot be empty.")

        if not label:
            raise ValueError("triad cell label cannot be empty.")

        if triad_ref in self.triads_by_ref:
            raise ValueError(f"Runtime triad cell already exists: {triad_ref}")

        if status not in _ALLOWED_RUNTIME_TRIAD_STATUSES:
            raise ValueError(
                f"Unsupported runtime triad status: {status}. "
                f"Allowed: {sorted(_ALLOWED_RUNTIME_TRIAD_STATUSES)}"
            )

        if parent_triad_ref is not None and parent_triad_ref not in self.triads_by_ref:
            raise KeyError(
                f"Cannot register triad under missing parent triad: {parent_triad_ref}"
            )

        for node_ref in agent_node_refs:
            if node_ref not in self.agent_nodes_by_ref:
                raise KeyError(
                    f"Cannot register triad with missing agent node: {node_ref}"
                )

        triad = RuntimeTriadCell(
            triad_ref=triad_ref,
            label=label,
            agent_node_refs=[],
            assigned_objective_node_id=_clean_text(assigned_objective_node_id) or None,
            status=status,
            purpose=_clean_text(purpose),
            parent_triad_ref=parent_triad_ref,
            child_triad_refs=[],
            notes=_clean_text(notes),
            metadata=metadata or {},
        )

        self.triads_by_ref[triad.triad_ref] = triad

        if parent_triad_ref is not None:
            self.link_parent_child_triads(
                parent_triad_ref=parent_triad_ref,
                child_triad_ref=triad.triad_ref,
            )

        for node_ref in agent_node_refs:
            self.add_agent_to_triad(
                node_ref=node_ref,
                triad_ref=triad.triad_ref,
            )

        if triad.assigned_objective_node_id:
            self.add_link(
                source_ref=triad.triad_ref,
                target_ref=triad.assigned_objective_node_id,
                link_type=TOPOLOGY_LINK_TYPE_ASSIGNMENT,
                label="triad_assigned_to_objective",
                allow_external_target=True,
            )

        return triad

    def add_agent_to_triad(
        self,
        *,
        node_ref: str,
        triad_ref: str,
    ) -> None:
        node = self.get_agent_node(node_ref)
        triad = self.get_triad_cell(triad_ref)

        if node.node_ref not in triad.agent_node_refs:
            triad.agent_node_refs.append(node.node_ref)

        node.assigned_triad_ref = triad.triad_ref

        if not self.has_link_between(
            source_ref=triad.triad_ref,
            target_ref=node.node_ref,
            link_type=TOPOLOGY_LINK_TYPE_MEMBERSHIP,
        ):
            self.add_link(
                source_ref=triad.triad_ref,
                target_ref=node.node_ref,
                link_type=TOPOLOGY_LINK_TYPE_MEMBERSHIP,
                label="triad_contains_agent",
            )

    def link_parent_child_triads(
        self,
        *,
        parent_triad_ref: str,
        child_triad_ref: str,
    ) -> None:
        if parent_triad_ref == child_triad_ref:
            raise ValueError("A triad cannot be its own parent.")

        parent = self.get_triad_cell(parent_triad_ref)
        child = self.get_triad_cell(child_triad_ref)

        if self._would_create_triad_cycle(
            parent_triad_ref=parent.triad_ref,
            child_triad_ref=child.triad_ref,
        ):
            raise ValueError(
                f"Cannot link parent={parent.triad_ref} to child={child.triad_ref}; "
                "this would create a triad cycle."
            )

        child.parent_triad_ref = parent.triad_ref

        if child.triad_ref not in parent.child_triad_refs:
            parent.child_triad_refs.append(child.triad_ref)

        if not self.has_link_between(
            source_ref=parent.triad_ref,
            target_ref=child.triad_ref,
            link_type=TOPOLOGY_LINK_TYPE_PARENT_CHILD,
        ):
            self.add_link(
                source_ref=parent.triad_ref,
                target_ref=child.triad_ref,
                link_type=TOPOLOGY_LINK_TYPE_PARENT_CHILD,
                label="parent_triad_to_child_triad",
            )

    def assign_triad_to_objective_node(
        self,
        *,
        triad_ref: str,
        objective_node_id: str,
    ) -> None:
        """
        Assign a runtime triad cell to an ObjectiveTree node.

        This updates the triad's current assigned_objective_node_id and keeps
        assignment links non-stale by removing older assignment links from this
        triad before adding the new one.

        This is topology structure only.
        It does not route work or start runtime execution.
        """

        triad = self.get_triad_cell(triad_ref)
        objective_node_id = _clean_text(objective_node_id)

        if not objective_node_id:
            raise ValueError("objective_node_id cannot be empty.")

        triad.assigned_objective_node_id = objective_node_id

        stale_assignment_link_ids = [
            link_id
            for link_id, link in self.links_by_id.items()
            if link.source_ref == triad.triad_ref
            and link.link_type == TOPOLOGY_LINK_TYPE_ASSIGNMENT
        ]

        for link_id in stale_assignment_link_ids:
            del self.links_by_id[link_id]

        self.add_link(
            source_ref=triad.triad_ref,
            target_ref=objective_node_id,
            link_type=TOPOLOGY_LINK_TYPE_ASSIGNMENT,
            label="triad_assigned_to_objective",
            allow_external_target=True,
        )
        triad = self.get_triad_cell(triad_ref)
        objective_node_id = _clean_text(objective_node_id)

        if not objective_node_id:
            raise ValueError("objective_node_id cannot be empty.")

        triad.assigned_objective_node_id = objective_node_id

        if not self.has_link_between(
            source_ref=triad.triad_ref,
            target_ref=objective_node_id,
            link_type=TOPOLOGY_LINK_TYPE_ASSIGNMENT,
        ):
            self.add_link(
                source_ref=triad.triad_ref,
                target_ref=objective_node_id,
                link_type=TOPOLOGY_LINK_TYPE_ASSIGNMENT,
                label="triad_assigned_to_objective",
                allow_external_target=True,
            )

    # ========================================================
    # LINKS
    # ========================================================

    def add_link(
        self,
        *,
        source_ref: str,
        target_ref: str,
        link_type: str,
        label: str = "",
        notes: str = "",
        metadata: Optional[Dict[str, Any]] = None,
        allow_external_target: bool = False,
    ) -> RuntimeTopologyLink:
        source_ref = _clean_text(source_ref)
        target_ref = _clean_text(target_ref)
        link_type = _clean_text(link_type)

        if not source_ref:
            raise ValueError("source_ref cannot be empty.")

        if not target_ref:
            raise ValueError("target_ref cannot be empty.")

        if link_type not in _ALLOWED_TOPOLOGY_LINK_TYPES:
            raise ValueError(
                f"Unsupported topology link type: {link_type}. "
                f"Allowed: {sorted(_ALLOWED_TOPOLOGY_LINK_TYPES)}"
            )

        if not self.has_known_ref(source_ref):
            raise KeyError(f"Link source_ref is not known in topology: {source_ref}")

        if not allow_external_target and not self.has_known_ref(target_ref):
            raise KeyError(f"Link target_ref is not known in topology: {target_ref}")

        link = RuntimeTopologyLink(
            link_id=make_runtime_topology_link_id(),
            source_ref=source_ref,
            target_ref=target_ref,
            link_type=link_type,
            label=_clean_text(label),
            notes=_clean_text(notes),
            metadata=metadata or {},
        )

        self.links_by_id[link.link_id] = link
        return link

    def has_link_between(
        self,
        *,
        source_ref: str,
        target_ref: str,
        link_type: Optional[str] = None,
    ) -> bool:
        for link in self.links_by_id.values():
            if link.source_ref != source_ref or link.target_ref != target_ref:
                continue

            if link_type is not None and link.link_type != link_type:
                continue

            return True

        return False

    # ========================================================
    # STRUCTURAL QUERIES
    # ========================================================

    def get_agents_for_triad(self, triad_ref: str) -> List[RuntimeAgentNode]:
        triad = self.get_triad_cell(triad_ref)

        return [
            self.agent_nodes_by_ref[node_ref]
            for node_ref in triad.agent_node_refs
            if node_ref in self.agent_nodes_by_ref
        ]

    def get_parent_triad(self, triad_ref: str) -> Optional[RuntimeTriadCell]:
        triad = self.get_triad_cell(triad_ref)

        if triad.parent_triad_ref is None:
            return None

        return self.get_triad_cell(triad.parent_triad_ref)

    def get_child_triads(self, triad_ref: str) -> List[RuntimeTriadCell]:
        triad = self.get_triad_cell(triad_ref)

        return [
            self.triads_by_ref[child_ref]
            for child_ref in triad.child_triad_refs
            if child_ref in self.triads_by_ref
        ]

    def _would_create_triad_cycle(
        self,
        *,
        parent_triad_ref: str,
        child_triad_ref: str,
    ) -> bool:
        """
        Return True if linking parent -> child would create a cycle.
        """

        stack = [parent_triad_ref]
        seen = set()

        while stack:
            current_ref = stack.pop()

            if current_ref == child_triad_ref:
                return True

            if current_ref in seen:
                continue

            seen.add(current_ref)

            current = self.triads_by_ref.get(current_ref)
            if current is None:
                continue

            if current.parent_triad_ref:
                stack.append(current.parent_triad_ref)

        return False


# ============================================================
# ID / SMALL HELPERS
# ============================================================

def make_runtime_topology_id() -> str:
    return f"runtime_topology_{uuid.uuid4().hex[:8]}"


def make_runtime_topology_link_id() -> str:
    return f"runtime_link_{uuid.uuid4().hex[:8]}"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _normalize_agent_status(status: Any) -> str:
    normalized = _clean_text(status).lower()

    if normalized in {"running", "work", "working"}:
        return RUNTIME_AGENT_STATUS_ACTIVE

    if normalized in {"ready_for_next_cycle"}:
        return RUNTIME_AGENT_STATUS_ACTIVE

    if not normalized:
        return RUNTIME_AGENT_STATUS_PROPOSED

    return normalized


def _normalize_triad_status(status: Any) -> str:
    normalized = _clean_text(status).lower()

    if normalized in {"running", "work", "working"}:
        return RUNTIME_TRIAD_STATUS_ACTIVE

    if normalized in {"ready_for_next_cycle"}:
        return RUNTIME_TRIAD_STATUS_ACTIVE

    if not normalized:
        return RUNTIME_TRIAD_STATUS_PROPOSED

    return normalized


def _objective_tree_has_node(objective_tree: Any, objective_node_id: Optional[str]) -> bool:
    if objective_tree is None or objective_node_id is None:
        return True

    if hasattr(objective_tree, "has_node"):
        return bool(objective_tree.has_node(objective_node_id))

    nodes_by_id = getattr(objective_tree, "nodes_by_id", {})
    return objective_node_id in nodes_by_id


def _add_check(
    checks: List[RuntimeTopologyValidationCheck],
    *,
    check_name: str,
    passed: bool,
    notes: str = "",
) -> None:
    checks.append(
        RuntimeTopologyValidationCheck(
            check_name=check_name,
            passed=passed,
            notes=notes,
        )
    )


# ============================================================
# FACTORY
# ============================================================

def make_runtime_topology(label: str) -> RuntimeTopology:
    label = _clean_text(label)

    if not label:
        raise ValueError("runtime topology label cannot be empty.")

    return RuntimeTopology(
        topology_id=make_runtime_topology_id(),
        label=label,
    )


# ============================================================
# VALIDATION
# ============================================================

def validate_runtime_topology(
    topology: RuntimeTopology,
    *,
    objective_tree: Any = None,
) -> RuntimeTopologyValidationResult:
    checks: List[RuntimeTopologyValidationCheck] = []
    warning_flags: List[str] = []

    _add_check(
        checks,
        check_name="topology_has_label",
        passed=bool(_clean_text(topology.label)),
        notes="Runtime topology should have a label.",
    )

    for node_ref, node in topology.agent_nodes_by_ref.items():
        _add_check(
            checks,
            check_name=f"agent_has_ref:{node_ref}",
            passed=bool(_clean_text(node.node_ref)),
            notes="Every runtime agent node should have a node_ref.",
        )

        _add_check(
            checks,
            check_name=f"agent_has_label:{node_ref}",
            passed=bool(_clean_text(node.label)),
            notes="Every runtime agent node should have a label.",
        )

        agent_status_ok = node.status in _ALLOWED_RUNTIME_AGENT_STATUSES
        _add_check(
            checks,
            check_name=f"agent_status_supported:{node_ref}",
            passed=agent_status_ok,
            notes=f"status={node.status}",
        )
        if not agent_status_ok:
            warning_flags.append("unsupported_agent_status")

        if node.assigned_triad_ref is not None:
            assigned_triad_exists = node.assigned_triad_ref in topology.triads_by_ref
            _add_check(
                checks,
                check_name=f"agent_assigned_triad_exists:{node_ref}",
                passed=assigned_triad_exists,
                notes=f"assigned_triad_ref={node.assigned_triad_ref}",
            )
            if not assigned_triad_exists:
                warning_flags.append("agent_assigned_to_missing_triad")

        if node.assigned_objective_node_id is not None:
            objective_exists = _objective_tree_has_node(
                objective_tree,
                node.assigned_objective_node_id,
            )
            _add_check(
                checks,
                check_name=f"agent_assigned_objective_exists:{node_ref}",
                passed=objective_exists,
                notes=f"objective_node_id={node.assigned_objective_node_id}",
            )
            if not objective_exists:
                warning_flags.append("agent_assigned_to_missing_objective_node")

    for triad_ref, triad in topology.triads_by_ref.items():
        _add_check(
            checks,
            check_name=f"triad_has_ref:{triad_ref}",
            passed=bool(_clean_text(triad.triad_ref)),
            notes="Every runtime triad cell should have a triad_ref.",
        )

        _add_check(
            checks,
            check_name=f"triad_has_label:{triad_ref}",
            passed=bool(_clean_text(triad.label)),
            notes="Every runtime triad cell should have a label.",
        )

        triad_status_ok = triad.status in _ALLOWED_RUNTIME_TRIAD_STATUSES
        _add_check(
            checks,
            check_name=f"triad_status_supported:{triad_ref}",
            passed=triad_status_ok,
            notes=f"status={triad.status}",
        )
        if not triad_status_ok:
            warning_flags.append("unsupported_triad_status")

        for node_ref in triad.agent_node_refs:
            agent_exists = node_ref in topology.agent_nodes_by_ref
            _add_check(
                checks,
                check_name=f"triad_agent_exists:{triad_ref}->{node_ref}",
                passed=agent_exists,
                notes="Triad agent node refs should exist in topology.",
            )
            if not agent_exists:
                warning_flags.append("triad_references_missing_agent")

            if agent_exists:
                node = topology.agent_nodes_by_ref[node_ref]
                agent_points_back = node.assigned_triad_ref == triad_ref
                _add_check(
                    checks,
                    check_name=f"agent_points_back_to_triad:{node_ref}->{triad_ref}",
                    passed=agent_points_back,
                    notes="Agent assigned_triad_ref should match containing triad.",
                )
                if not agent_points_back:
                    warning_flags.append("agent_triad_backref_mismatch")

        if triad.parent_triad_ref is not None:
            parent_exists = triad.parent_triad_ref in topology.triads_by_ref
            _add_check(
                checks,
                check_name=f"triad_parent_exists:{triad_ref}",
                passed=parent_exists,
                notes=f"parent_triad_ref={triad.parent_triad_ref}",
            )
            if not parent_exists:
                warning_flags.append("triad_parent_missing")

            if parent_exists:
                parent = topology.triads_by_ref[triad.parent_triad_ref]
                parent_lists_child = triad_ref in parent.child_triad_refs
                _add_check(
                    checks,
                    check_name=f"parent_lists_child_triad:{triad.parent_triad_ref}->{triad_ref}",
                    passed=parent_lists_child,
                    notes="Parent triad should list child triad.",
                )
                if not parent_lists_child:
                    warning_flags.append("triad_parent_child_backref_mismatch")

        for child_ref in triad.child_triad_refs:
            child_exists = child_ref in topology.triads_by_ref
            _add_check(
                checks,
                check_name=f"triad_child_exists:{triad_ref}->{child_ref}",
                passed=child_exists,
                notes="Child triad refs should exist in topology.",
            )
            if not child_exists:
                warning_flags.append("triad_child_missing")

            if child_exists:
                child = topology.triads_by_ref[child_ref]
                child_points_back = child.parent_triad_ref == triad_ref
                _add_check(
                    checks,
                    check_name=f"child_points_back_to_parent_triad:{child_ref}->{triad_ref}",
                    passed=child_points_back,
                    notes="Child triad parent_triad_ref should match parent.",
                )
                if not child_points_back:
                    warning_flags.append("triad_child_parent_backref_mismatch")

        if triad.assigned_objective_node_id is not None:
            objective_exists = _objective_tree_has_node(
                objective_tree,
                triad.assigned_objective_node_id,
            )
            _add_check(
                checks,
                check_name=f"triad_assigned_objective_exists:{triad_ref}",
                passed=objective_exists,
                notes=f"objective_node_id={triad.assigned_objective_node_id}",
            )
            if not objective_exists:
                warning_flags.append("triad_assigned_to_missing_objective_node")

    triad_graph_has_cycle = _runtime_topology_has_triad_cycle(topology)
    _add_check(
        checks,
        check_name="triad_topology_has_no_cycles",
        passed=not triad_graph_has_cycle,
        notes="Parent/child triad topology should not contain cycles.",
    )
    if triad_graph_has_cycle:
        warning_flags.append("triad_topology_cycle_detected")

    for link_id, link in topology.links_by_id.items():
        source_exists = topology.has_known_ref(link.source_ref)
        target_exists = topology.has_known_ref(link.target_ref)

        # Objective assignment links intentionally point to ObjectiveTree IDs,
        # which are external to RuntimeTopology.
        if link.link_type == TOPOLOGY_LINK_TYPE_ASSIGNMENT:
            target_exists = target_exists or _objective_tree_has_node(
                objective_tree,
                link.target_ref,
            )

        _add_check(
            checks,
            check_name=f"link_source_exists:{link_id}",
            passed=source_exists,
            notes=f"source_ref={link.source_ref}",
        )
        if not source_exists:
            warning_flags.append("link_source_missing")

        _add_check(
            checks,
            check_name=f"link_target_exists:{link_id}",
            passed=target_exists,
            notes=f"target_ref={link.target_ref}",
        )
        if not target_exists:
            warning_flags.append("link_target_missing")

        link_type_ok = link.link_type in _ALLOWED_TOPOLOGY_LINK_TYPES
        _add_check(
            checks,
            check_name=f"link_type_supported:{link_id}",
            passed=link_type_ok,
            notes=f"link_type={link.link_type}",
        )
        if not link_type_ok:
            warning_flags.append("unsupported_link_type")

    failed = [check for check in checks if not check.passed]

    return RuntimeTopologyValidationResult(
        is_valid=not failed,
        checks=checks,
        warning_flags=_unique_strings(warning_flags),
    )


def _runtime_topology_has_triad_cycle(topology: RuntimeTopology) -> bool:
    visiting = set()
    visited = set()

    def visit(triad_ref: str) -> bool:
        if triad_ref in visiting:
            return True

        if triad_ref in visited:
            return False

        visiting.add(triad_ref)

        triad = topology.triads_by_ref.get(triad_ref)
        if triad is not None:
            for child_ref in triad.child_triad_refs:
                if child_ref in topology.triads_by_ref and visit(child_ref):
                    return True

        visiting.remove(triad_ref)
        visited.add(triad_ref)
        return False

    for triad_ref in topology.triads_by_ref:
        if visit(triad_ref):
            return True

    return False


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        if value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result


# ============================================================
# RUNTIME BRIDGE
# ============================================================

def build_runtime_topology_from_cycle(
    cycle: Any,
    *,
    objective_tree: Any = None,
) -> RuntimeTopology:
    """
    Build a read-only RuntimeTopology snapshot from the current single-triad cycle.

    This does not mutate Microcycle.
    It only creates a topology representation of the current runtime.
    """

    triad = getattr(cycle, "triad", None)
    nodes = list(getattr(cycle, "nodes", []))

    if triad is None:
        raise ValueError("Cannot build runtime topology: cycle has no triad.")

    topology = make_runtime_topology(
        label=f"Runtime Topology: {_clean_text(getattr(triad, 'label', 'Current Triad'))}",
    )

    assigned_objective_node_id = _find_matching_objective_node_id_for_cycle(
        cycle,
        objective_tree=objective_tree,
    )

    for node in nodes:
        node_ref = _clean_text(getattr(node, "node_id", ""))
        label = _clean_text(getattr(node, "label", node_ref))
        role_name = _infer_role_name_for_cycle_node(cycle, node_ref)

        topology.add_agent_node(
            node_ref=node_ref,
            label=label,
            role_name=role_name,
            status=getattr(node, "status", RUNTIME_AGENT_STATUS_IDLE),
            assigned_objective_node_id=assigned_objective_node_id,
            notes="Imported from current Microcycle node snapshot.",
            metadata={
                "source": "build_runtime_topology_from_cycle",
                "microcycle_node_id": node_ref,
                "role_type": _clean_text(getattr(node, "role_type", "")),
            },
        )

    topology.register_triad_cell(
        triad_ref=_clean_text(getattr(triad, "triad_id", "triad_001")),
        label=_clean_text(getattr(triad, "label", "Current Triad")),
        agent_node_refs=[
            _clean_text(getattr(node, "node_id", ""))
            for node in nodes
            if _clean_text(getattr(node, "node_id", ""))
        ],
        assigned_objective_node_id=assigned_objective_node_id,
        status=getattr(triad, "status", RUNTIME_TRIAD_STATUS_ACTIVE),
        purpose="Runtime topology snapshot of the active single-triad Microcycle.",
        notes="Imported from current Microcycle triad snapshot.",
        metadata={
            "source": "build_runtime_topology_from_cycle",
            "microcycle_triad_id": _clean_text(getattr(triad, "triad_id", "")),
        },
    )

    return topology


def _find_matching_objective_node_id_for_cycle(
    cycle: Any,
    *,
    objective_tree: Any = None,
) -> Optional[str]:
    if objective_tree is None:
        return None

    triad_ref = _clean_text(getattr(getattr(cycle, "triad", None), "triad_id", ""))

    job = getattr(cycle, "job", None)
    local_field_id = ""

    if job is not None and getattr(job, "local_objective_field", None) is not None:
        local_field_id = _clean_text(getattr(job.local_objective_field, "field_id", ""))

    for node in getattr(objective_tree, "nodes_by_id", {}).values():
        if triad_ref and getattr(node, "assigned_triad_ref", None) == triad_ref:
            return getattr(node, "objective_node_id", None)

        if local_field_id and getattr(node, "objective_field_ref", None) == local_field_id:
            return getattr(node, "objective_node_id", None)

    return None


def _infer_role_name_for_cycle_node(cycle: Any, node_ref: str) -> str:
    """
    Best-effort role-name inference without requiring runtime mutation.

    This intentionally stays defensive because V4.8 should be topology-only.
    """

    job = getattr(cycle, "job", None)

    if job is not None:
        assignments = getattr(job, "role_assignments", None) or getattr(job, "assignments", None)
        if assignments:
            for assignment in assignments:
                if getattr(assignment, "node_ref", None) == node_ref:
                    return _clean_text(getattr(assignment, "role_name", ""))

    fallback_roles = {
        "node_a": "Planner / Interpreter",
        "node_b": "Producer / Builder",
        "node_c": "Reviewer / Verifier",
    }

    return fallback_roles.get(node_ref, "")


# ============================================================
# FORMATTERS
# ============================================================

def format_runtime_topology(topology: RuntimeTopology) -> str:
    lines = [
        "RUNTIME TOPOLOGY",
        "================",
        f"Topology ID: {topology.topology_id}",
        f"Label: {topology.label}",
        f"Agent Nodes: {len(topology.agent_nodes_by_ref)}",
        f"Triad Cells: {len(topology.triads_by_ref)}",
        f"Links: {len(topology.links_by_id)}",
        "",
        "TRIAD CELLS",
        "-----------",
    ]

    if not topology.triads_by_ref:
        lines.append("none")
    else:
        for triad in topology.triads_by_ref.values():
            agents = ", ".join(triad.agent_node_refs) if triad.agent_node_refs else "none"
            children = ", ".join(triad.child_triad_refs) if triad.child_triad_refs else "none"

            lines.append(
                f"- {triad.label} "
                f"[ref={triad.triad_ref}, status={triad.status}, "
                f"objective={triad.assigned_objective_node_id or 'none'}]"
            )
            lines.append(f"  agents={agents}")
            lines.append(f"  parent={triad.parent_triad_ref or 'none'}")
            lines.append(f"  children={children}")
            if triad.purpose:
                lines.append(f"  purpose={triad.purpose}")

    lines.extend(
        [
            "",
            "AGENT NODES",
            "-----------",
        ]
    )

    if not topology.agent_nodes_by_ref:
        lines.append("none")
    else:
        for node in topology.agent_nodes_by_ref.values():
            lines.append(
                f"- {node.label} "
                f"[ref={node.node_ref}, role={node.role_name or 'none'}, "
                f"status={node.status}, triad={node.assigned_triad_ref or 'none'}, "
                f"objective={node.assigned_objective_node_id or 'none'}]"
            )

    lines.extend(
        [
            "",
            "LINKS",
            "-----",
        ]
    )

    if not topology.links_by_id:
        lines.append("none")
    else:
        for link in topology.links_by_id.values():
            lines.append(
                f"- {link.link_type}: {link.source_ref} -> {link.target_ref} "
                f"[id={link.link_id}, label={link.label or 'none'}]"
            )

    return "\n".join(lines)


def format_runtime_topology_validation_result(
    result: RuntimeTopologyValidationResult,
) -> str:
    lines = [
        "RUNTIME TOPOLOGY VALIDATION",
        "===========================",
        f"Valid: {result.is_valid}",
        f"Warnings: {', '.join(result.warning_flags) if result.warning_flags else 'none'}",
        "",
        "CHECKS",
        "------",
    ]

    if not result.checks:
        lines.append("none")
    else:
        for check in result.checks:
            status = "PASS" if check.passed else "FAIL"
            lines.append(f"- [{status}] {check.check_name}")
            if check.notes:
                lines.append(f"  notes={check.notes}")

    return "\n".join(lines)