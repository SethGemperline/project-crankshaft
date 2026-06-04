from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    ObjectiveAgentState,
    build_objective_agent_metadata_ref_payload,
)
from objective_agent_higher_bridge import (
    latest_parent_agent_output_packet_from_node,
)
from objective_agent_parent_bridge import (
    latest_child_agent_output_packet_from_node,
)
from objective_agent_provider_contract import (
    ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES,
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
    ObjectiveAgentProviderProfile,
    ObjectiveAgentProviderRequest,
    build_deterministic_objective_agent_provider_profile,
    validate_objective_agent_provider_request,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.2
# OBJECTIVEAGENT CHAINMAIL CONTEXT BUILDER
# ============================================================
#
# Purpose:
# - Build provider-ready chainmail context for one ObjectiveAgent.
# - Convert ObjectiveTree position, local agent state, parent, siblings,
#   children, packets, leaf refs, and boundaries into a structured context.
# - Build a provider-neutral ObjectiveAgentProviderRequest.
#
# Boundary:
# - Context/request building only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION = (
    "v5_17_2_objective_agent_chainmail_context_builder"
)

OBJECTIVE_AGENT_CONTEXT_SCOPE_CHAINMAIL_LOCAL = "chainmail_local_context"

OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_NONE = "none"
OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_CHILD_OUTPUT = "child_agent_output_packet"
OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT = "parent_agent_output_packet"

DEFAULT_CONTEXT_ALLOWED_DECISIONS = [
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
]


@dataclass(frozen=True)
class ObjectiveAgentChainmailNodeRef:
    node_id: str
    label: str
    depth: int
    description: str = ""

    has_agent_state: bool = False
    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0
    latest_agent_artifact_ref: str = ""

    direct_leaf_count: int = 0
    consumed_leaf_count: int = 0

    packet_kind: str = OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_NONE
    packet_ready: bool = False
    packet_summary: str = ""
    packet_artifact_ref: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentChainmailContext:
    version: str
    context_scope: str

    tree_id: str
    objective_node_id: str
    objective_node_label: str
    objective_node_depth: int
    objective_node_description: str

    agent_id: str
    agent_role: str
    agent_status: str
    agent_readiness: str
    agent_cycle_index: int
    assignment: str

    prior_local_state_summary: str = ""
    prior_latest_cycle_note: str = ""
    latest_agent_artifact_ref: str = ""
    owned_artifact_refs: list[str] = field(default_factory=list)

    direct_leaf_task_refs: list[str] = field(default_factory=list)
    consumed_leaf_task_refs: list[str] = field(default_factory=list)

    parent_ref: Optional[ObjectiveAgentChainmailNodeRef] = None
    sibling_refs: list[ObjectiveAgentChainmailNodeRef] = field(default_factory=list)
    child_refs: list[ObjectiveAgentChainmailNodeRef] = field(default_factory=list)

    selected_node_child_packet_ready: bool = False
    selected_node_parent_packet_ready: bool = False

    immediate_child_packet_ready_count: int = 0
    immediate_child_packet_missing_count: int = 0

    immediate_parent_packet_ready_count: int = 0
    immediate_parent_packet_missing_count: int = 0

    allowed_decision_types: list[str] = field(default_factory=list)

    constraints: list[str] = field(default_factory=list)
    boundary_summary: list[str] = field(default_factory=list)

    context_note: str = (
        "Chainmail context is local: selected agent, parent, siblings, "
        "immediate children, local state, and packet readiness. It does not "
        "flood the provider with the full ObjectiveTree."
    )

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.parent_ref is not None:
            payload["parent_ref"] = self.parent_ref.to_dict()

        payload["sibling_refs"] = [ref.to_dict() for ref in self.sibling_refs]
        payload["child_refs"] = [ref.to_dict() for ref in self.child_refs]

        return payload


@dataclass(frozen=True)
class ObjectiveAgentChainmailContextBuildResult:
    version: str
    built: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    context_scope: str = OBJECTIVE_AGENT_CONTEXT_SCOPE_CHAINMAIL_LOCAL

    parent_count: int = 0
    sibling_count: int = 0
    child_count: int = 0

    direct_leaf_count: int = 0
    consumed_leaf_count: int = 0

    allowed_decision_count: int = 0

    context: Optional[ObjectiveAgentChainmailContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.context is not None:
            payload["context"] = self.context.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _safe_node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", "")) or _clean_text(
        getattr(node, "objective_node_id", "")
    )


def _node_id(node: Any) -> str:
    return _clean_text(getattr(node, "objective_node_id", ""))


def _node_depth(node: Any) -> int:
    try:
        return int(getattr(node, "depth", 0) or 0)
    except (TypeError, ValueError):
        return 0


def _node_description(node: Any) -> str:
    return _clean_text(getattr(node, "description", ""))


def _state_for_node(
    registry: Optional[ObjectiveAgentRegistry],
    node_id: str,
) -> Optional[ObjectiveAgentState]:
    if registry is None:
        return None

    return get_objective_agent_state_for_node(registry, node_id)


def _packet_info_for_node(node: Any) -> tuple[str, bool, str, str]:
    child_packet = latest_child_agent_output_packet_from_node(node)

    if child_packet is not None and getattr(child_packet, "built", False):
        return (
            OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_CHILD_OUTPUT,
            True,
            _clean_text(getattr(child_packet, "parent_ready_summary", "")),
            _clean_text(getattr(child_packet, "latest_agent_artifact_ref", "")),
        )

    parent_packet = latest_parent_agent_output_packet_from_node(node)

    if parent_packet is not None and getattr(parent_packet, "built", False):
        return (
            OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT,
            True,
            _clean_text(getattr(parent_packet, "higher_ready_summary", "")),
            _clean_text(getattr(parent_packet, "latest_parent_agent_artifact_ref", "")),
        )

    return (
        OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_NONE,
        False,
        "",
        "",
    )


def _node_ref(
    *,
    node: Any,
    registry: Optional[ObjectiveAgentRegistry],
) -> ObjectiveAgentChainmailNodeRef:
    node_id = _node_id(node)
    state = _state_for_node(registry, node_id)
    packet_kind, packet_ready, packet_summary, packet_artifact_ref = (
        _packet_info_for_node(node)
    )

    direct_leaf_count = 0
    consumed_leaf_count = 0

    if state is not None:
        payload = build_objective_agent_metadata_ref_payload(state)
        direct_leaf_count = int(payload.get("direct_leaf_count", 0) or 0)
        consumed_leaf_count = int(payload.get("consumed_leaf_count", 0) or 0)

    return ObjectiveAgentChainmailNodeRef(
        node_id=node_id,
        label=_safe_node_label(node),
        depth=_node_depth(node),
        description=_node_description(node),
        has_agent_state=state is not None,
        agent_id=_clean_text(getattr(state, "agent_id", "")) if state else "",
        agent_status=_clean_text(getattr(state, "status", "")) if state else "",
        agent_cycle_index=int(getattr(state, "cycle_index", 0) or 0) if state else 0,
        latest_agent_artifact_ref=(
            _clean_text(getattr(state, "latest_agent_artifact_ref", ""))
            if state
            else ""
        ),
        direct_leaf_count=direct_leaf_count,
        consumed_leaf_count=consumed_leaf_count,
        packet_kind=packet_kind,
        packet_ready=packet_ready,
        packet_summary=packet_summary,
        packet_artifact_ref=packet_artifact_ref,
    )


def objective_agent_chainmail_boundary_summary() -> list[str]:
    return [
        "Use only local chainmail context for provider requests.",
        "Do not include the full ObjectiveTree raw dump.",
        "Parent agents consume immediate child-agent packets, not raw leaf internals.",
        "Higher/root agents consume immediate parent/workstream packets, not raw descendants.",
        "Leaf task refs are direct ObjectiveAgent-owned records, not ObjectiveTree nodes.",
        "Provider output is advisory until policy-gated by runtime logic.",
        "No autonomous traversal is permitted by this context builder.",
    ]


def build_objective_agent_chainmail_context(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    allowed_decision_types: Optional[list[str]] = None,
    bind_agent_if_missing: bool = True,
    created_at: Optional[str] = None,
    bound_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentChainmailContextBuildResult]:
    """
    Build a local chainmail context for one ObjectiveAgent.

    If bind_agent_if_missing is true, the selected node gets an ObjectiveAgent
    state if it does not already have one. This is registry/metadata binding only;
    it does not mutate ObjectiveTree structure.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, ObjectiveAgentChainmailContextBuildResult(
            version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
            built=False,
            tree_id="",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            message="Cannot build chainmail context: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if not cleaned_node_id:
        return registry, ObjectiveAgentChainmailContextBuildResult(
            version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
            built=False,
            tree_id=_tree_id(tree),
            objective_node_id="",
            objective_node_label="",
            message="Cannot build chainmail context: objective_node_id is missing.",
            blocking_flags=["missing_objective_node_id"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, ObjectiveAgentChainmailContextBuildResult(
            version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
            built=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            message="Cannot build chainmail context: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    node = tree.get_node(cleaned_node_id)
    node_label = _safe_node_label(node)

    if bind_agent_if_missing:
        registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_node_id,
            bind_to_node_metadata=True,
            created_at=created_at,
            bound_at=bound_at,
        )

        if not binding_result.bound:
            return registry, ObjectiveAgentChainmailContextBuildResult(
                version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
                built=False,
                tree_id=_tree_id(tree),
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                message="Cannot build chainmail context: agent binding failed.",
                warning_flags=list(binding_result.warning_flags),
                blocking_flags=list(binding_result.blocking_flags),
            )

    state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state is None:
        return registry, ObjectiveAgentChainmailContextBuildResult(
            version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
            built=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            message="Cannot build chainmail context: selected agent state missing.",
            blocking_flags=["missing_selected_agent_state"],
        )

    parent_node_id = _clean_text(getattr(node, "parent_objective_node_id", ""))
    parent_ref: Optional[ObjectiveAgentChainmailNodeRef] = None

    if parent_node_id and parent_node_id in tree.nodes_by_id:
        parent_ref = _node_ref(
            node=tree.get_node(parent_node_id),
            registry=registry,
        )

    sibling_refs: list[ObjectiveAgentChainmailNodeRef] = []

    if parent_node_id and parent_node_id in tree.nodes_by_id:
        for sibling in tree.get_children(parent_node_id):
            sibling_id = _node_id(sibling)

            if sibling_id and sibling_id != cleaned_node_id:
                sibling_refs.append(_node_ref(node=sibling, registry=registry))

    child_refs = [
        _node_ref(node=child, registry=registry)
        for child in tree.get_children(cleaned_node_id)
    ]

    selected_packet_kind, selected_packet_ready, _, _ = _packet_info_for_node(node)

    selected_child_packet_ready = (
        selected_packet_kind == OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_CHILD_OUTPUT
        and selected_packet_ready
    )
    selected_parent_packet_ready = (
        selected_packet_kind == OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT
        and selected_packet_ready
    )

    child_packet_ready_count = sum(1 for ref in child_refs if ref.packet_ready)
    child_packet_missing_count = len(child_refs) - child_packet_ready_count

    parent_packet_ready_count = sum(
        1
        for ref in child_refs
        if (
            ref.packet_kind == OBJECTIVE_AGENT_CONTEXT_NODE_PACKET_PARENT_OUTPUT
            and ref.packet_ready
        )
    )
    parent_packet_missing_count = (
        len(child_refs) - parent_packet_ready_count
        if child_refs
        else 0
    )

    allowed = list(allowed_decision_types or DEFAULT_CONTEXT_ALLOWED_DECISIONS)

    unsupported_decisions = [
        decision
        for decision in allowed
        if decision not in ALLOWED_OBJECTIVE_AGENT_DECISION_TYPES
    ]

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if unsupported_decisions:
        blocking_flags.append(
            "unsupported_allowed_decision_types:" + ",".join(unsupported_decisions)
        )

    context = ObjectiveAgentChainmailContext(
        version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
        context_scope=OBJECTIVE_AGENT_CONTEXT_SCOPE_CHAINMAIL_LOCAL,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        objective_node_depth=_node_depth(node),
        objective_node_description=_node_description(node),
        agent_id=state.agent_id,
        agent_role=state.role,
        agent_status=state.status,
        agent_readiness=state.readiness,
        agent_cycle_index=state.cycle_index,
        assignment=state.assignment,
        prior_local_state_summary=state.local_state_summary,
        prior_latest_cycle_note=state.latest_cycle_note,
        latest_agent_artifact_ref=state.latest_agent_artifact_ref,
        owned_artifact_refs=list(state.owned_artifact_refs),
        direct_leaf_task_refs=list(state.leaf_task_refs),
        consumed_leaf_task_refs=list(state.consumed_leaf_task_refs),
        parent_ref=parent_ref,
        sibling_refs=sibling_refs,
        child_refs=child_refs,
        selected_node_child_packet_ready=selected_child_packet_ready,
        selected_node_parent_packet_ready=selected_parent_packet_ready,
        immediate_child_packet_ready_count=child_packet_ready_count,
        immediate_child_packet_missing_count=child_packet_missing_count,
        immediate_parent_packet_ready_count=parent_packet_ready_count,
        immediate_parent_packet_missing_count=parent_packet_missing_count,
        allowed_decision_types=allowed,
        constraints=[
            "Return only an ObjectiveAgentStructuredResult-compatible decision.",
            "Use local chainmail context only.",
            "Do not invent ObjectiveTree structure changes.",
            "Do not claim RuntimeTask or RuntimeTopology actions were performed.",
            "Ask the human when required information is missing.",
        ],
        boundary_summary=objective_agent_chainmail_boundary_summary(),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return registry, ObjectiveAgentChainmailContextBuildResult(
        version=OBJECTIVE_AGENT_CHAINMAIL_CONTEXT_VERSION,
        built=not blocking_flags,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=state.agent_id,
        parent_count=1 if parent_ref is not None else 0,
        sibling_count=len(sibling_refs),
        child_count=len(child_refs),
        direct_leaf_count=len(state.leaf_task_refs),
        consumed_leaf_count=len(state.consumed_leaf_task_refs),
        allowed_decision_count=len(allowed),
        context=context,
        message=(
            f"Chainmail context built for ObjectiveAgent {node_label}."
            if not blocking_flags
            else f"Chainmail context for {node_label} contains blocking issues."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_objective_agent_provider_system_prompt() -> str:
    return (
        "You are an ObjectiveAgent operating inside Project Crankshaft. "
        "You must use the provided local chainmail context only. "
        "Return a structured ObjectiveAgent result using the allowed decision "
        "types. Do not claim UI, RuntimeTask, RuntimeTopology, ObjectiveTree "
        "structure mutation, or old synthesis actions unless the context "
        "explicitly says they occurred."
    )


def build_objective_agent_provider_user_prompt(
    context: ObjectiveAgentChainmailContext,
) -> str:
    parent_label = context.parent_ref.label if context.parent_ref else "(none)"
    sibling_labels = (
        ", ".join(ref.label for ref in context.sibling_refs)
        if context.sibling_refs
        else "(none)"
    )
    child_labels = (
        ", ".join(ref.label for ref in context.child_refs)
        if context.child_refs
        else "(none)"
    )

    return "\n".join(
        [
            f"ObjectiveAgent: {context.objective_node_label}",
            f"Role: {context.agent_role}",
            f"Status: {context.agent_status}",
            f"Cycle index: {context.agent_cycle_index}",
            "",
            "Assignment:",
            context.assignment,
            "",
            f"Parent: {parent_label}",
            f"Siblings: {sibling_labels}",
            f"Immediate children: {child_labels}",
            "",
            "Prior local state summary:",
            context.prior_local_state_summary or "(none)",
            "",
            "Latest cycle note:",
            context.prior_latest_cycle_note or "(none)",
            "",
            "Leaf refs:",
            f"- direct: {len(context.direct_leaf_task_refs)}",
            f"- consumed: {len(context.consumed_leaf_task_refs)}",
            "",
            "Packet readiness:",
            (
                f"- immediate child packets ready: "
                f"{context.immediate_child_packet_ready_count}"
            ),
            (
                f"- immediate child packets missing: "
                f"{context.immediate_child_packet_missing_count}"
            ),
            (
                f"- immediate parent/workstream packets ready: "
                f"{context.immediate_parent_packet_ready_count}"
            ),
            "",
            "Allowed decision types:",
            ", ".join(context.allowed_decision_types),
            "",
            "Your job:",
            "Choose the best next structured ObjectiveAgent decision.",
        ]
    ).strip()


def build_objective_agent_provider_request_from_chainmail_context(
    *,
    context: ObjectiveAgentChainmailContext,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    request_id: Optional[str] = None,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
) -> ObjectiveAgentProviderRequest:
    profile = provider_profile or build_deterministic_objective_agent_provider_profile()

    request = ObjectiveAgentProviderRequest(
        version=OBJECTIVE_AGENT_PROVIDER_CONTRACT_VERSION,
        request_id=(
            _clean_text(request_id)
            or f"objective_agent_provider_request_{context.objective_node_id}_{uuid4().hex[:8]}"
        ),
        agent_id=context.agent_id,
        objective_node_id=context.objective_node_id,
        objective_node_label=context.objective_node_label,
        provider_profile=profile,
        system_prompt=build_objective_agent_provider_system_prompt(),
        user_prompt=build_objective_agent_provider_user_prompt(context),
        context_payload=context.to_dict(),
        allowed_decision_types=list(context.allowed_decision_types),
        requested_output_schema_name="ObjectiveAgentStructuredResult",
        max_calls=max(1, int(max_calls or 1)),
        max_steps=max(1, int(max_steps or 1)),
        max_tokens=max(0, int(max_tokens or 0)),
        temperature=float(temperature),
        request_note=(
            "V5.17.2 provider request built from local chainmail context."
        ),
    )

    validation = validate_objective_agent_provider_request(request)

    if not validation.is_valid:
        # Keep the request object pure/inspectable. The caller can validate again.
        return request

    return request


def format_objective_agent_chainmail_context(
    context: ObjectiveAgentChainmailContext,
) -> str:
    lines = [
        "OBJECTIVE AGENT CHAINMAIL CONTEXT",
        "=================================",
        f"Version: {context.version}",
        f"Scope: {context.context_scope}",
        f"Node: {context.objective_node_label} [{context.objective_node_id}]",
        f"Agent: {context.agent_id}",
        f"Role: {context.agent_role}",
        f"Status: {context.agent_status}",
        f"Readiness: {context.agent_readiness}",
        f"Cycle index: {context.agent_cycle_index}",
        "",
        "Assignment:",
        context.assignment,
    ]

    if context.parent_ref is not None:
        lines.extend(["", "Parent:", f"- {context.parent_ref.label}"])

    if context.sibling_refs:
        lines.extend(["", "Siblings:"])
        lines.extend(f"- {ref.label}" for ref in context.sibling_refs)

    if context.child_refs:
        lines.extend(["", "Immediate children:"])
        lines.extend(
            (
                f"- {ref.label}: agent={ref.has_agent_state}, "
                f"packet={ref.packet_kind}/{ref.packet_ready}"
            )
            for ref in context.child_refs
        )

    lines.extend(
        [
            "",
            "Leaf refs:",
            f"- Direct: {len(context.direct_leaf_task_refs)}",
            f"- Consumed: {len(context.consumed_leaf_task_refs)}",
            "",
            "Packet readiness:",
            (
                f"- Child packets: {context.immediate_child_packet_ready_count} "
                f"ready / {context.immediate_child_packet_missing_count} missing"
            ),
            (
                f"- Parent/workstream packets: "
                f"{context.immediate_parent_packet_ready_count} ready / "
                f"{context.immediate_parent_packet_missing_count} missing"
            ),
            "",
            "Allowed decisions:",
            ", ".join(context.allowed_decision_types),
        ]
    )

    if context.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in context.warning_flags)

    if context.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in context.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_chainmail_context_build_result(
    result: ObjectiveAgentChainmailContextBuildResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT CHAINMAIL CONTEXT BUILD RESULT",
        "==============================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Parent refs: {result.parent_count}",
        f"Sibling refs: {result.sibling_count}",
        f"Child refs: {result.child_count}",
        f"Direct leaves: {result.direct_leaf_count}",
        f"Consumed leaves: {result.consumed_leaf_count}",
        f"Allowed decisions: {result.allowed_decision_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.context is not None:
        lines.extend(["", format_objective_agent_chainmail_context(result.context)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()