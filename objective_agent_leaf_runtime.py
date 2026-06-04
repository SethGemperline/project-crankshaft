from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    ObjectiveAgentState,
    build_objective_agent_metadata_ref_payload,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
    ObjectiveAgentLeafTask,
    ObjectiveAgentLeafTaskRegistry,
    attach_leaf_task_ref_to_agent_state,
    build_objective_agent_leaf_task_for_agent,
    consume_completed_leaf_task_result_into_agent_state,
    execute_and_update_objective_agent_leaf_task,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
    register_objective_agent_leaf_task,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.8
# AGENT-OWNED LEAF DELEGATION BRIDGE
# ============================================================
#
# Purpose:
# - Bridge ObjectiveAgent state with the V5.16.6 / V5.16.7 leaf-task contract.
# - Let one ObjectiveAgent create a direct one-shot leaf task.
# - Register the leaf task.
# - Attach the leaf ref to the owning agent state.
# - Execute the leaf through deterministic leaf execution.
# - Consume the completed leaf result back into the owning agent state.
# - Refresh lightweight ObjectiveTree node metadata from the updated registry.
#
# Boundary:
# - Backend bridge only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No parent-agent synthesis.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION = (
    "v5_16_8_agent_owned_leaf_delegation_bridge"
)

OBJECTIVE_AGENT_LEAF_BRIDGE_DEFAULT_ARTIFACT_TYPE = "Leaf Task Artifact"


@dataclass(frozen=True)
class ObjectiveAgentLeafDelegationRequest:
    version: str

    objective_node_id: str
    leaf_label: str
    leaf_instruction: str
    expected_artifact_type: str = OBJECTIVE_AGENT_LEAF_BRIDGE_DEFAULT_ARTIFACT_TYPE

    requested_by: str = "operator_or_agent_cycle"
    request_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafDelegationResult:
    version: str
    delegated: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    leaf_task_id: str = ""
    leaf_label: str = ""

    leaf_registered: bool = False
    leaf_ref_attached_to_agent: bool = False
    leaf_executed: bool = False
    leaf_consumed_by_agent: bool = False
    node_metadata_refreshed: bool = False

    artifact_ref: str = ""
    direct_leaf_count: int = 0
    consumed_leaf_count: int = 0

    updated_agent_state: Optional[ObjectiveAgentState] = None
    leaf_task: Optional[ObjectiveAgentLeafTask] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_agent_state is not None:
            payload["updated_agent_state"] = self.updated_agent_state.to_dict()

        if self.leaf_task is not None:
            payload["leaf_task"] = self.leaf_task.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)
    return _clean_text(getattr(node, "label", "")) or node_id


def _blocked_result(
    *,
    tree: Any = None,
    objective_node_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentLeafDelegationResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentLeafDelegationResult(
        version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
        delegated=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=_node_label(tree, cleaned_node_id),
        message=message,
        blocking_flags=list(blocking_flags),
    )


def build_name_options_leaf_delegation_request(
    *,
    objective_node_id: str,
    requested_by: str = "operator_or_agent_cycle",
) -> ObjectiveAgentLeafDelegationRequest:
    """
    Build the first tiny V5.16 leaf proof request.

    The content is intentionally narrow: name options for a protagonist-style
    child ObjectiveAgent.
    """

    return ObjectiveAgentLeafDelegationRequest(
        version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
        objective_node_id=_clean_text(objective_node_id),
        leaf_label="Generate protagonist name options",
        leaf_instruction=(
            "Generate a short list of protagonist name options with one-line "
            "tone notes. Do not decide the final character arc."
        ),
        expected_artifact_type="Name Options",
        requested_by=_clean_text(requested_by) or "operator_or_agent_cycle",
        request_note=(
            "Tiny V5.16.8 leaf delegation proof: bounded one-shot name options."
        ),
    )


def delegate_execute_and_consume_leaf_for_agent(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    request: ObjectiveAgentLeafDelegationRequest,
    created_at: Optional[str] = None,
    executed_at: Optional[str] = None,
    consumed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentLeafDelegationResult,
]:
    """
    Full backend bridge for one direct agent-owned leaf task.

    It creates/registers/attaches/executes/consumes exactly one direct leaf task
    for the selected ObjectiveAgent.
    """

    if agent_registry is None:
        agent_registry = make_objective_agent_registry()

    if leaf_registry is None:
        leaf_registry = make_objective_agent_leaf_task_registry()

    if request is None:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                message="Cannot delegate leaf task: request is missing.",
                blocking_flags=["missing_leaf_delegation_request"],
            ),
        )

    node_id = _clean_text(request.objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    if not node_id:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: objective_node_id is missing.",
                blocking_flags=["missing_objective_node_id"],
            ),
        )

    if node_id not in tree.nodes_by_id:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: node does not exist.",
                blocking_flags=["objective_node_missing"],
            ),
        )

    if not _clean_text(request.leaf_label):
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: leaf label is missing.",
                blocking_flags=["missing_leaf_label"],
            ),
        )

    if not _clean_text(request.leaf_instruction):
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: leaf instruction is missing.",
                blocking_flags=["missing_leaf_instruction"],
            ),
        )

    agent_registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=agent_registry,
        objective_node_id=node_id,
        bind_to_node_metadata=True,
        created_at=created_at,
        bound_at=created_at,
    )

    if not binding_result.bound:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentLeafDelegationResult(
                version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
                delegated=False,
                tree_id=_tree_id(tree),
                objective_node_id=node_id,
                objective_node_label=_node_label(tree, node_id),
                message="Cannot delegate leaf task: ObjectiveAgent binding failed.",
                warning_flags=list(binding_result.warning_flags),
                blocking_flags=list(binding_result.blocking_flags),
            ),
        )

    agent_state = get_objective_agent_state_for_node(agent_registry, node_id)

    if agent_state is None:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=node_id,
                message="Cannot delegate leaf task: agent state missing after binding.",
                blocking_flags=["missing_agent_state_after_binding"],
            ),
        )

    leaf_task = build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        label=request.leaf_label,
        instruction=request.leaf_instruction,
        expected_artifact_type=request.expected_artifact_type,
        created_at=created_at,
    )

    leaf_registry = register_objective_agent_leaf_task(
        registry=leaf_registry,
        leaf_task=leaf_task,
    )

    registered_leaf = get_objective_agent_leaf_task(
        leaf_registry,
        leaf_task.leaf_task_id,
    )

    leaf_registered = registered_leaf is not None

    if not leaf_registered:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentLeafDelegationResult(
                version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
                delegated=False,
                tree_id=_tree_id(tree),
                objective_node_id=node_id,
                objective_node_label=agent_state.node_label,
                agent_id=agent_state.agent_id,
                leaf_task_id=leaf_task.leaf_task_id,
                leaf_label=leaf_task.label,
                leaf_registered=False,
                message="Cannot delegate leaf task: leaf registry did not store task.",
                blocking_flags=["leaf_registration_failed"],
            ),
        )

    agent_state_with_leaf_ref, attach_result = attach_leaf_task_ref_to_agent_state(
        agent_state=agent_state,
        leaf_task=leaf_task,
        updated_at=created_at,
    )

    if not attach_result.attached:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentLeafDelegationResult(
                version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
                delegated=False,
                tree_id=_tree_id(tree),
                objective_node_id=node_id,
                objective_node_label=agent_state.node_label,
                agent_id=agent_state.agent_id,
                leaf_task_id=leaf_task.leaf_task_id,
                leaf_label=leaf_task.label,
                leaf_registered=True,
                leaf_ref_attached_to_agent=False,
                message="Cannot delegate leaf task: leaf ref attachment failed.",
                warning_flags=list(attach_result.warning_flags),
                blocking_flags=list(attach_result.blocking_flags),
            ),
        )

    agent_registry = update_objective_agent_state_in_registry(
        registry=agent_registry,
        state=agent_state_with_leaf_ref,
    )

    leaf_registry, execution_result = execute_and_update_objective_agent_leaf_task(
        registry=leaf_registry,
        leaf_task_id=leaf_task.leaf_task_id,
        executed_at=executed_at,
    )

    completed_leaf = get_objective_agent_leaf_task(
        leaf_registry,
        leaf_task.leaf_task_id,
    )

    if not execution_result.executed or completed_leaf is None:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentLeafDelegationResult(
                version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
                delegated=False,
                tree_id=_tree_id(tree),
                objective_node_id=node_id,
                objective_node_label=agent_state.node_label,
                agent_id=agent_state.agent_id,
                leaf_task_id=leaf_task.leaf_task_id,
                leaf_label=leaf_task.label,
                leaf_registered=True,
                leaf_ref_attached_to_agent=True,
                leaf_executed=False,
                message="Leaf task delegation stopped: execution failed.",
                warning_flags=list(execution_result.warning_flags),
                blocking_flags=list(execution_result.blocking_flags),
            ),
        )

    consumed_agent_state, consume_result = consume_completed_leaf_task_result_into_agent_state(
        agent_state=agent_state_with_leaf_ref,
        leaf_task=completed_leaf,
        consumed_at=consumed_at,
    )

    if not consume_result.consumed:
        return (
            agent_registry,
            leaf_registry,
            ObjectiveAgentLeafDelegationResult(
                version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
                delegated=False,
                tree_id=_tree_id(tree),
                objective_node_id=node_id,
                objective_node_label=agent_state.node_label,
                agent_id=agent_state.agent_id,
                leaf_task_id=completed_leaf.leaf_task_id,
                leaf_label=completed_leaf.label,
                leaf_registered=True,
                leaf_ref_attached_to_agent=True,
                leaf_executed=True,
                leaf_consumed_by_agent=False,
                artifact_ref=completed_leaf.produced_artifact_ref,
                message="Leaf task delegation stopped: agent consumption failed.",
                warning_flags=list(consume_result.warning_flags),
                blocking_flags=list(consume_result.blocking_flags),
            ),
        )

    agent_registry = update_objective_agent_state_in_registry(
        registry=agent_registry,
        state=consumed_agent_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=agent_registry,
        objective_node_id=node_id,
        bound_at=consumed_at,
    )

    node = tree.get_node(node_id)
    node_metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = node_metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["leaf_runtime_version"] = OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION
        agent_metadata["leaf_task_contract_version"] = OBJECTIVE_AGENT_LEAF_TASK_VERSION
        agent_metadata["leaf_execution_version"] = OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION
        agent_metadata["latest_direct_leaf_task_ref"] = completed_leaf.leaf_task_id
        agent_metadata["latest_consumed_leaf_artifact_ref"] = (
            completed_leaf.produced_artifact_ref
        )
        node_metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        node.metadata = node_metadata

    payload = build_objective_agent_metadata_ref_payload(consumed_agent_state)

    return (
        agent_registry,
        leaf_registry,
        ObjectiveAgentLeafDelegationResult(
            version=OBJECTIVE_AGENT_LEAF_RUNTIME_VERSION,
            delegated=True,
            tree_id=_tree_id(tree),
            objective_node_id=node_id,
            objective_node_label=consumed_agent_state.node_label,
            agent_id=consumed_agent_state.agent_id,
            leaf_task_id=completed_leaf.leaf_task_id,
            leaf_label=completed_leaf.label,
            leaf_registered=True,
            leaf_ref_attached_to_agent=True,
            leaf_executed=True,
            leaf_consumed_by_agent=True,
            node_metadata_refreshed=refresh_result.bound,
            artifact_ref=completed_leaf.produced_artifact_ref,
            direct_leaf_count=int(payload.get("direct_leaf_count", 0)),
            consumed_leaf_count=int(payload.get("consumed_leaf_count", 0)),
            updated_agent_state=consumed_agent_state,
            leaf_task=completed_leaf,
            message=(
                f"{consumed_agent_state.node_label} delegated, executed, and "
                f"consumed direct leaf task {completed_leaf.label}."
            ),
            warning_flags=[],
            blocking_flags=[],
        ),
    )


def format_objective_agent_leaf_delegation_result(
    result: ObjectiveAgentLeafDelegationResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT LEAF DELEGATION RESULT",
        "======================================",
        f"Version: {result.version}",
        f"Delegated: {result.delegated}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Leaf task: {result.leaf_label} [{result.leaf_task_id}]",
        f"Leaf registered: {result.leaf_registered}",
        f"Leaf ref attached: {result.leaf_ref_attached_to_agent}",
        f"Leaf executed: {result.leaf_executed}",
        f"Leaf consumed: {result.leaf_consumed_by_agent}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Artifact ref: {result.artifact_ref}",
        f"Direct leaf count: {result.direct_leaf_count}",
        f"Consumed leaf count: {result.consumed_leaf_count}",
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