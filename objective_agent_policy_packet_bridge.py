from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import ObjectiveAgentState
from objective_agent_parent_bridge import (
    OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
    ObjectiveAgentChildOutputPacket,
    ObjectiveAgentChildPacketAttachmentResult,
    attach_child_agent_output_packet_to_node_metadata,
    build_child_agent_output_packet_from_state,
)
from objective_agent_policy_checked_cycle import (
    OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
    OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED,
    ObjectiveAgentPolicyCheckedCycleResult,
    run_objective_agent_policy_checked_behavior_cycle,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    ObjectiveAgentProviderProfile,
)
from objective_agent_provider_runtime import ObjectiveAgentProviderAdapter
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.9
# POLICY-CHECKED CHILD PACKET BRIDGE
# ============================================================
#
# Purpose:
# - Convert a trusted policy-checked ObjectiveAgent behavior result into a
#   parent-readable child-agent output packet.
# - Attach that packet to the selected child ObjectiveTree node metadata.
# - Preserve provider/self-check/policy evidence in agent state metadata.
#
# Boundary:
# - Child packet bridge only.
# - Default provider path remains deterministic/local.
# - No live provider call unless a caller explicitly passes such adapter later.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent agent execution.
# - No parent/root synthesis generation.
# - No old synthesis artifact attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION = (
    "v5_17_9_policy_checked_child_packet_bridge"
)

OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED = "trusted_child_packet_attached"
OBJECTIVE_AGENT_POLICY_PACKET_STATUS_BLOCKED = "trusted_child_packet_blocked"


@dataclass(frozen=True)
class ObjectiveAgentPolicyChildPacketBridgeResult:
    version: str
    bridged: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str
    agent_id: str = ""

    policy_cycle_ran: bool = False
    policy_checked_trusted: bool = False
    trusted_status: str = ""

    decision_type: str = ""
    approved_next_action: str = ""

    packet_built: bool = False
    packet_attached: bool = False
    packet_id: str = ""
    parent_ready_summary: str = ""
    packet_artifact_ref: str = ""

    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    policy_cycle_result: Optional[ObjectiveAgentPolicyCheckedCycleResult] = None
    child_packet: Optional[ObjectiveAgentChildOutputPacket] = None
    attach_result: Optional[ObjectiveAgentChildPacketAttachmentResult] = None
    updated_state: Optional[ObjectiveAgentState] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.policy_cycle_result is not None:
            payload["policy_cycle_result"] = self.policy_cycle_result.to_dict()

        if self.child_packet is not None:
            payload["child_packet"] = self.child_packet.to_dict()

        if self.attach_result is not None:
            payload["attach_result"] = self.attach_result.to_dict()

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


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
    objective_node_label: str = "",
    agent_id: str = "",
    policy_cycle_result: Optional[ObjectiveAgentPolicyCheckedCycleResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentPolicyChildPacketBridgeResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentPolicyChildPacketBridgeResult(
        version=OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
        bridged=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=(
            _clean_text(objective_node_label)
            or _node_label(tree, cleaned_node_id)
        ),
        agent_id=agent_id,
        policy_cycle_ran=(
            bool(policy_cycle_result.ran)
            if policy_cycle_result is not None
            else False
        ),
        policy_checked_trusted=(
            bool(policy_cycle_result.ran)
            if policy_cycle_result is not None
            else False
        ),
        trusted_status=(
            _clean_text(policy_cycle_result.trusted_status)
            if policy_cycle_result is not None
            else ""
        ),
        decision_type=(
            _clean_text(policy_cycle_result.decision_type)
            if policy_cycle_result is not None
            else ""
        ),
        approved_next_action=(
            _clean_text(policy_cycle_result.approved_next_action)
            if policy_cycle_result is not None
            else ""
        ),
        policy_cycle_result=policy_cycle_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _provider_parent_ready_summary_from_state(
    *,
    state: ObjectiveAgentState,
    fallback_label: str,
) -> str:
    metadata = dict(getattr(state, "metadata", {}) or {})

    packet_summary = _clean_text(metadata.get("provider_packet_ready_summary", ""))
    if packet_summary:
        return packet_summary

    artifact_summary = _clean_text(metadata.get("provider_artifact_summary", ""))
    if artifact_summary:
        return artifact_summary

    local_summary = _clean_text(getattr(state, "local_state_summary", ""))
    if local_summary:
        return local_summary

    return (
        f"{fallback_label} has trusted policy-checked behavior state ready "
        "for parent review."
    )


def enrich_state_for_policy_checked_child_packet(
    *,
    state: ObjectiveAgentState,
    node_label: str,
    policy_cycle_result: ObjectiveAgentPolicyCheckedCycleResult,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Add parent-packet-ready metadata to the trusted ObjectiveAgent state.

    This does not build or attach the packet by itself.
    """

    parent_ready_summary = _provider_parent_ready_summary_from_state(
        state=state,
        fallback_label=node_label,
    )

    policy_metadata = dict(getattr(state, "metadata", {}) or {})

    return replace(
        state,
        metadata={
            **policy_metadata,
            "policy_packet_bridge_version": OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
            "policy_packet_status": OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED,
            "policy_packet_ready_for_parent": True,
            "policy_packet_parent_ready_summary": parent_ready_summary,
            "policy_packet_source_cycle_version": (
                OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION
            ),
            "policy_packet_trusted_status": policy_cycle_result.trusted_status,
            "policy_packet_decision_type": policy_cycle_result.decision_type,
            "policy_packet_approved_next_action": (
                policy_cycle_result.approved_next_action
            ),
            "parent_bridge_version": OBJECTIVE_AGENT_PARENT_BRIDGE_VERSION,
            "does_not_execute_leaf_task": True,
            "does_not_run_parent_agent": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "policy_packet_updated_at": _clean_text(updated_at) or _utc_now_iso(),
        },
    )


def run_policy_checked_child_packet_bridge(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    allowed_decision_types: Optional[list[str]] = None,
    request_id: Optional[str] = None,
    request_note: str = "",
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentPolicyChildPacketBridgeResult]:
    """
    Run a policy-checked behavior cycle and attach its trusted result as a
    child-agent output packet for parent consumption.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot bridge trusted child packet: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot bridge trusted child packet: objective node missing.",
            blocking_flags=["objective_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    node_label = _node_label(tree, cleaned_node_id)

    allowed = list(
        allowed_decision_types
        or [
            OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
            OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
        ]
    )

    registry, policy_cycle_result = run_objective_agent_policy_checked_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        provider_profile=provider_profile,
        adapter=adapter,
        allowed_decision_types=allowed,
        request_id=request_id,
        request_note=request_note,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    if (
        not policy_cycle_result.ran
        or policy_cycle_result.trusted_status != OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
    ):
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=policy_cycle_result.agent_id,
            policy_cycle_result=policy_cycle_result,
            message=(
                "Cannot bridge trusted child packet: policy-checked cycle "
                "was not trusted."
            ),
            warning_flags=list(policy_cycle_result.warning_flags),
            blocking_flags=list(
                policy_cycle_result.blocking_flags
                or ["policy_checked_cycle_not_trusted"]
            ),
        )

    current_state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if current_state is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=policy_cycle_result.agent_id,
            policy_cycle_result=policy_cycle_result,
            message=(
                "Cannot bridge trusted child packet: agent state missing "
                "after policy cycle."
            ),
            blocking_flags=["missing_agent_state_after_policy_cycle"],
        )

    enriched_state = enrich_state_for_policy_checked_child_packet(
        state=current_state,
        node_label=node_label,
        policy_cycle_result=policy_cycle_result,
        updated_at=actual_completed_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=enriched_state,
    )

    packet = build_child_agent_output_packet_from_state(
        agent_state=enriched_state,
        created_at=actual_completed_at,
    )

    attach_result = attach_child_agent_output_packet_to_node_metadata(
        tree=tree,
        child_node_id=cleaned_node_id,
        packet=packet,
        attached_at=actual_completed_at,
    )

    packet_blocking_flags: list[str] = []

    if not packet.built:
        packet_blocking_flags.append("child_packet_not_built")

    if not attach_result.attached:
        packet_blocking_flags.extend(
            attach_result.blocking_flags or ["child_packet_not_attached"]
        )

    node_metadata_refreshed = False

    if not packet_blocking_flags:
        enriched_state = replace(
            enriched_state,
            metadata={
                **dict(enriched_state.metadata),
                "policy_packet_status": OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED,
                "policy_packet_id": packet.packet_id,
                "policy_packet_attached": True,
                "policy_packet_attached_at": actual_completed_at,
                "policy_packet_parent_ready_summary": packet.parent_ready_summary,
                "policy_packet_artifact_ref": packet.latest_agent_artifact_ref,
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=enriched_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_node_id,
            bound_at=actual_completed_at,
        )
        node_metadata_refreshed = refresh_result.bound

        node = tree.get_node(cleaned_node_id)
        metadata = getattr(node, "metadata", {}) or {}
        agent_metadata = metadata.get("v5_16_objective_agent", {})

        if isinstance(agent_metadata, dict):
            agent_metadata["policy_packet_bridge_version"] = (
                OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION
            )
            agent_metadata["policy_packet_status"] = (
                OBJECTIVE_AGENT_POLICY_PACKET_STATUS_ATTACHED
            )
            agent_metadata["policy_packet_id"] = packet.packet_id
            agent_metadata["policy_packet_parent_ready_summary"] = (
                packet.parent_ready_summary
            )
            agent_metadata["policy_packet_artifact_ref"] = (
                packet.latest_agent_artifact_ref
            )
            metadata["v5_16_objective_agent"] = agent_metadata
            node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    bridged = (
        not packet_blocking_flags
        and packet.built
        and attach_result.attached
        and node_metadata_refreshed
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentPolicyChildPacketBridgeResult(
        version=OBJECTIVE_AGENT_POLICY_PACKET_BRIDGE_VERSION,
        bridged=bridged,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=enriched_state.agent_id,
        policy_cycle_ran=policy_cycle_result.ran,
        policy_checked_trusted=policy_cycle_result.ran,
        trusted_status=policy_cycle_result.trusted_status,
        decision_type=policy_cycle_result.decision_type,
        approved_next_action=policy_cycle_result.approved_next_action,
        packet_built=packet.built,
        packet_attached=attach_result.attached,
        packet_id=packet.packet_id,
        parent_ready_summary=packet.parent_ready_summary,
        packet_artifact_ref=packet.latest_agent_artifact_ref,
        node_metadata_refreshed=node_metadata_refreshed,
        registry_state_count=len(registry.states_by_node_id),
        policy_cycle_result=policy_cycle_result,
        child_packet=packet,
        attach_result=attach_result,
        updated_state=enriched_state,
        message=(
            f"{node_label} trusted policy-checked behavior was attached as a child packet."
            if bridged
            else f"{node_label} trusted policy-checked behavior could not be attached as a child packet."
        ),
        warning_flags=[
            *policy_cycle_result.warning_flags,
            *attach_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *packet_blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_policy_checked_child_packet_bridge_result(
    result: ObjectiveAgentPolicyChildPacketBridgeResult,
) -> str:
    lines = [
        "POLICY-CHECKED CHILD PACKET BRIDGE RESULT",
        "=========================================",
        f"Version: {result.version}",
        f"Bridged: {result.bridged}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Policy cycle ran: {result.policy_cycle_ran}",
        f"Policy trusted: {result.policy_checked_trusted}",
        f"Trusted status: {result.trusted_status}",
        f"Decision: {result.decision_type}",
        f"Approved next action: {result.approved_next_action}",
        f"Packet built: {result.packet_built}",
        f"Packet attached: {result.packet_attached}",
        f"Packet id: {result.packet_id}",
        f"Packet artifact ref: {result.packet_artifact_ref}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.parent_ready_summary:
        lines.extend(["", "Parent-ready summary:", result.parent_ready_summary])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()