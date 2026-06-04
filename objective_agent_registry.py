from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
    OBJECTIVE_AGENT_STATUS_DORMANT,
    ObjectiveAgentState,
    build_objective_agent_metadata_ref_payload,
    build_objective_agent_state_for_node,
    validate_objective_agent_state,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.2
# OBJECTIVE AGENT REGISTRY / NODE BINDING
# ============================================================
#
# Purpose:
# - Store ObjectiveAgentState records in a separate registry keyed by node_id.
# - Let existing ObjectiveTree nodes acquire or initialize agent state.
# - Attach lightweight agent refs/status to ObjectiveTreeNode.metadata.
# - Preserve the separation:
#     ObjectiveTreeNode = structural node
#     ObjectiveAgentState = runtime/working identity
#
# Boundary:
# - Registry and metadata binding only.
# - No provider calls.
# - No activation cycle execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent synthesis.
# - No Judgment routing/control.
# - No UI changes.


OBJECTIVE_AGENT_REGISTRY_VERSION = (
    "v5_16_2_objective_agent_registry_node_binding"
)


@dataclass(frozen=True)
class ObjectiveAgentRegistry:
    version: str = OBJECTIVE_AGENT_REGISTRY_VERSION
    states_by_node_id: dict[str, ObjectiveAgentState] = field(default_factory=dict)
    node_id_by_agent_id: dict[str, str] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "states_by_node_id": {
                node_id: state.to_dict()
                for node_id, state in self.states_by_node_id.items()
            },
            "node_id_by_agent_id": dict(self.node_id_by_agent_id),
        }


@dataclass(frozen=True)
class ObjectiveAgentNodeBindingResult:
    version: str
    bound: bool
    created_new_state: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    agent_status: str = ""
    agent_role: str = ""
    agent_state_ref: str = ""

    metadata_key: str = OBJECTIVE_AGENT_METADATA_KEY
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRegistryValidationResult:
    is_valid: bool
    state_count: int = 0
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_objective_agent_registry() -> ObjectiveAgentRegistry:
    return ObjectiveAgentRegistry()


def _node_metadata(node: Any) -> dict[str, Any]:
    metadata = getattr(node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        metadata = {}

    try:
        node.metadata = metadata
    except Exception:
        return {}

    return metadata


def _blocked_result(
    *,
    tree_id: str = "",
    objective_node_id: str = "",
    objective_node_label: str = "",
    message: str,
    blocking_flags: list[str],
    registry: Optional[ObjectiveAgentRegistry] = None,
) -> ObjectiveAgentNodeBindingResult:
    return ObjectiveAgentNodeBindingResult(
        version=OBJECTIVE_AGENT_REGISTRY_VERSION,
        bound=False,
        created_new_state=False,
        tree_id=tree_id,
        objective_node_id=objective_node_id,
        objective_node_label=objective_node_label,
        registry_state_count=len(registry.states_by_node_id) if registry else 0,
        message=message,
        blocking_flags=list(blocking_flags),
    )


def get_objective_agent_state_for_node(
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
) -> Optional[ObjectiveAgentState]:
    if registry is None:
        return None

    return registry.states_by_node_id.get(_clean_text(objective_node_id))


def get_objective_agent_state_by_agent_id(
    registry: ObjectiveAgentRegistry,
    agent_id: str,
) -> Optional[ObjectiveAgentState]:
    if registry is None:
        return None

    cleaned_agent_id = _clean_text(agent_id)
    node_id = registry.node_id_by_agent_id.get(cleaned_agent_id, "")

    if not node_id:
        return None

    return get_objective_agent_state_for_node(registry, node_id)


def objective_tree_node_has_agent_binding(node: Any) -> bool:
    payload = _node_metadata(node).get(OBJECTIVE_AGENT_METADATA_KEY)

    return (
        isinstance(payload, dict)
        and _clean_text(payload.get("agent_id", ""))
        and _clean_text(payload.get("agent_state_ref", ""))
        and _clean_text(payload.get("agent_contract_version", ""))
        == OBJECTIVE_AGENT_STATE_CONTRACT_VERSION
    )


def bind_objective_agent_state_to_node_metadata(
    *,
    node: Any,
    state: ObjectiveAgentState,
    bound_at: Optional[str] = None,
) -> dict[str, Any]:
    """
    Attach lightweight agent refs to an ObjectiveTreeNode metadata dict.

    This mutates node.metadata only. It does not change tree shape, parent/child
    links, RuntimeTasks, RuntimeTopology, or execution state.
    """

    metadata = _node_metadata(node)
    payload = build_objective_agent_metadata_ref_payload(state)
    payload["binding_version"] = OBJECTIVE_AGENT_REGISTRY_VERSION
    payload["bound_at"] = _clean_text(bound_at) or _utc_now_iso()

    metadata[OBJECTIVE_AGENT_METADATA_KEY] = payload

    return payload


def _registry_with_state(
    registry: ObjectiveAgentRegistry,
    state: ObjectiveAgentState,
) -> ObjectiveAgentRegistry:
    states_by_node_id = dict(registry.states_by_node_id)
    node_id_by_agent_id = dict(registry.node_id_by_agent_id)

    states_by_node_id[state.node_id] = state
    node_id_by_agent_id[state.agent_id] = state.node_id

    return replace(
        registry,
        states_by_node_id=states_by_node_id,
        node_id_by_agent_id=node_id_by_agent_id,
    )


def acquire_or_initialize_objective_agent_state_for_node(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
    assignment: str = "",
    agent_id: Optional[str] = None,
    bind_to_node_metadata: bool = True,
    created_at: Optional[str] = None,
    bound_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentNodeBindingResult]:
    """
    Return existing ObjectiveAgentState for a node, or create and register one.

    If bind_to_node_metadata is true, the existing ObjectiveTreeNode receives
    lightweight metadata refs only.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            registry=registry,
            objective_node_id=cleaned_node_id,
            message="Cannot bind ObjectiveAgent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    tree_id = _clean_text(getattr(tree, "tree_id", ""))

    if not cleaned_node_id:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            message="Cannot bind ObjectiveAgent: objective_node_id is missing.",
            blocking_flags=["missing_objective_node_id"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            message="Cannot bind ObjectiveAgent: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    node = tree.get_node(cleaned_node_id)
    node_label = _clean_text(getattr(node, "label", "")) or cleaned_node_id

    existing_state = get_objective_agent_state_for_node(
        registry,
        cleaned_node_id,
    )

    created_new_state = existing_state is None

    if existing_state is None:
        state = build_objective_agent_state_for_node(
            node=node,
            agent_id=agent_id,
            assignment=assignment,
            status=OBJECTIVE_AGENT_STATUS_DORMANT,
            created_at=created_at,
        )
        registry = _registry_with_state(registry, state)
    else:
        state = existing_state

    validation = validate_objective_agent_state(state)

    if not validation.is_valid:
        return registry, ObjectiveAgentNodeBindingResult(
            version=OBJECTIVE_AGENT_REGISTRY_VERSION,
            bound=False,
            created_new_state=created_new_state,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=state.agent_id,
            agent_status=state.status,
            agent_role=state.role,
            agent_state_ref=state.agent_id,
            registry_state_count=len(registry.states_by_node_id),
            message="ObjectiveAgent state exists but failed validation.",
            warning_flags=list(validation.warning_flags),
            blocking_flags=list(validation.blocking_flags),
        )

    metadata_payload = {}

    if bind_to_node_metadata:
        metadata_payload = bind_objective_agent_state_to_node_metadata(
            node=node,
            state=state,
            bound_at=bound_at,
        )

    return registry, ObjectiveAgentNodeBindingResult(
        version=OBJECTIVE_AGENT_REGISTRY_VERSION,
        bound=True,
        created_new_state=created_new_state,
        tree_id=tree_id,
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=state.agent_id,
        agent_status=state.status,
        agent_role=state.role,
        agent_state_ref=state.agent_id,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"ObjectiveAgent {'created and bound' if created_new_state else 'reused and bound'} "
            f"for {node_label}."
            if bind_to_node_metadata
            else f"ObjectiveAgent {'created' if created_new_state else 'reused'} for {node_label}."
        ),
        warning_flags=list(validation.warning_flags),
        blocking_flags=[],
    )


def update_objective_agent_state_in_registry(
    *,
    registry: ObjectiveAgentRegistry,
    state: ObjectiveAgentState,
) -> ObjectiveAgentRegistry:
    """
    Replace one registered ObjectiveAgentState.

    Later activation/sleep-wake slices can use this after producing an updated
    state. This function does not bind metadata by itself.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    validation = validate_objective_agent_state(state)

    if not validation.is_valid:
        return registry

    return _registry_with_state(registry, state)


def refresh_objective_agent_node_metadata_from_registry(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
    bound_at: Optional[str] = None,
) -> ObjectiveAgentNodeBindingResult:
    """
    Rebuild one node's lightweight metadata binding from registry state.

    This is useful after a later activation updates agent status/artifacts.
    """

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            registry=registry,
            objective_node_id=cleaned_node_id,
            message="Cannot refresh ObjectiveAgent metadata: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    tree_id = _clean_text(getattr(tree, "tree_id", ""))

    if cleaned_node_id not in tree.nodes_by_id:
        return _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            message="Cannot refresh ObjectiveAgent metadata: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state is None:
        return _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=_clean_text(tree.get_node(cleaned_node_id).label),
            message="Cannot refresh ObjectiveAgent metadata: no state exists for node.",
            blocking_flags=["missing_agent_state_for_node"],
        )

    node = tree.get_node(cleaned_node_id)
    payload = bind_objective_agent_state_to_node_metadata(
        node=node,
        state=state,
        bound_at=bound_at,
    )

    return ObjectiveAgentNodeBindingResult(
        version=OBJECTIVE_AGENT_REGISTRY_VERSION,
        bound=True,
        created_new_state=False,
        tree_id=tree_id,
        objective_node_id=cleaned_node_id,
        objective_node_label=_clean_text(getattr(node, "label", "")) or cleaned_node_id,
        agent_id=state.agent_id,
        agent_status=state.status,
        agent_role=state.role,
        agent_state_ref=state.agent_id,
        registry_state_count=len(registry.states_by_node_id),
        message="ObjectiveAgent node metadata refreshed from registry.",
        warning_flags=[],
        blocking_flags=[],
    )


def validate_objective_agent_registry(
    registry: ObjectiveAgentRegistry,
) -> ObjectiveAgentRegistryValidationResult:
    if registry is None:
        return ObjectiveAgentRegistryValidationResult(
            is_valid=False,
            blocking_flags=["missing_objective_agent_registry"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if registry.version != OBJECTIVE_AGENT_REGISTRY_VERSION:
        blocking_flags.append("unexpected_objective_agent_registry_version")

    seen_agent_ids: set[str] = set()

    for node_id, state in registry.states_by_node_id.items():
        cleaned_node_id = _clean_text(node_id)

        if not cleaned_node_id:
            blocking_flags.append("blank_node_id_in_registry")
            continue

        state_validation = validate_objective_agent_state(state)

        if not state_validation.is_valid:
            blocking_flags.extend(
                f"{cleaned_node_id}:{flag}"
                for flag in state_validation.blocking_flags
            )

        warning_flags.extend(
            f"{cleaned_node_id}:{flag}"
            for flag in state_validation.warning_flags
        )

        if state.node_id != cleaned_node_id:
            blocking_flags.append(f"{cleaned_node_id}:state_node_id_mismatch")

        if state.agent_id in seen_agent_ids:
            blocking_flags.append(f"{cleaned_node_id}:duplicate_agent_id")

        seen_agent_ids.add(state.agent_id)

        reverse_node_id = registry.node_id_by_agent_id.get(state.agent_id, "")

        if reverse_node_id != cleaned_node_id:
            blocking_flags.append(f"{cleaned_node_id}:reverse_agent_index_mismatch")

    return ObjectiveAgentRegistryValidationResult(
        is_valid=not blocking_flags,
        state_count=len(registry.states_by_node_id),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_registry_summary(
    registry: ObjectiveAgentRegistry,
) -> str:
    validation = validate_objective_agent_registry(registry)

    lines = [
        "OBJECTIVE AGENT REGISTRY",
        "========================",
        f"Version: {registry.version if registry else ''}",
        f"State count: {validation.state_count}",
        f"Valid: {validation.is_valid}",
    ]

    if registry is not None and registry.states_by_node_id:
        lines.extend(["", "Registered agents:"])

        for node_id, state in registry.states_by_node_id.items():
            lines.append(
                f"- {state.node_label} [{node_id}] -> "
                f"{state.agent_id} ({state.status}, {state.role})"
            )

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_node_binding_result(
    result: ObjectiveAgentNodeBindingResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT NODE BINDING",
        "============================",
        f"Version: {result.version}",
        f"Bound: {result.bound}",
        f"Created new state: {result.created_new_state}",
        f"Tree: {result.tree_id}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.agent_status}",
        f"Role: {result.agent_role}",
        f"Registry states: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()