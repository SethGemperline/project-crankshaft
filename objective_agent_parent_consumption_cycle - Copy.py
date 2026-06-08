from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    OBJECTIVE_AGENT_METADATA_KEY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    ObjectiveAgentState,
)
from objective_agent_multi_child_runner import (
    run_trusted_packet_bridge_for_immediate_children,
)
from objective_agent_parent_consumption import (
    OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION,
    ObjectiveAgentParentConsumptionContext,
    ObjectiveAgentParentProviderRequest,
    build_parent_consumption_context,
    build_parent_provider_request_from_consumption_context,
)
from objective_agent_provider_contract import ObjectiveAgentProviderProfile
from objective_agent_provider_runtime import ObjectiveAgentProviderAdapter
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.18.4
# PARENT AGENT CONSUMPTION CYCLE
# ============================================================
#
# What this module does:
# - Given a parent ObjectiveTree node with ready immediate child packets,
#   build parent consumption context.
# - Produce a deterministic parent-level local artifact/state summary from
#   those immediate child packet inputs.
# - Save that parent consumption result on the parent ObjectiveAgent state.
# - Refresh lightweight ObjectiveTree node metadata for the parent.
#
# What this module does NOT do:
# - It does not build the parent/workstream upward packet yet.
# - It does not execute a live provider/model.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama by default.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION = (
    "v5_18_4_parent_agent_consumption_cycle"
)

OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED = "parent_consumed_child_packets"
OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_BLOCKED = "parent_consumption_blocked"


@dataclass(frozen=True)
class ObjectiveAgentParentConsumptionArtifact:
    artifact_ref: str
    title: str
    summary: str
    text: str

    source_child_packet_ids: list[str] = field(default_factory=list)
    source_child_node_ids: list[str] = field(default_factory=list)
    source_child_labels: list[str] = field(default_factory=list)

    confidence: float = 0.8
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentParentConsumptionCycleResult:
    version: str
    ran: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str

    agent_id: str = ""
    status_before: str = ""
    status_after: str = ""
    cycle_index: int = 0

    context_built: bool = False
    provider_request_built: bool = False
    deterministic_parent_result_built: bool = False
    parent_state_updated: bool = False
    node_metadata_refreshed: bool = False

    immediate_child_count: int = 0
    consumed_child_packet_count: int = 0
    consumed_child_packet_ids: list[str] = field(default_factory=list)
    consumed_child_node_ids: list[str] = field(default_factory=list)

    latest_parent_artifact_ref: str = ""
    parent_state_summary: str = ""
    parent_packet_ready_summary: str = ""

    context: Optional[ObjectiveAgentParentConsumptionContext] = None
    provider_request: Optional[ObjectiveAgentParentProviderRequest] = None
    artifact: Optional[ObjectiveAgentParentConsumptionArtifact] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.context is not None:
            payload["context"] = self.context.to_dict()

        if self.provider_request is not None:
            payload["provider_request"] = self.provider_request.to_dict()

        if self.artifact is not None:
            payload["artifact"] = self.artifact.to_dict()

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
    parent_node_id: str = "",
    parent_node_label: str = "",
    agent_id: str = "",
    status_before: str = "",
    context: Optional[ObjectiveAgentParentConsumptionContext] = None,
    provider_request: Optional[ObjectiveAgentParentProviderRequest] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentParentConsumptionCycleResult:
    cleaned_parent_id = _clean_text(parent_node_id)

    return ObjectiveAgentParentConsumptionCycleResult(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=(
            _clean_text(parent_node_label)
            or _node_label(tree, cleaned_parent_id)
        ),
        agent_id=agent_id,
        status_before=status_before,
        status_after=OBJECTIVE_AGENT_STATUS_BLOCKED if agent_id else "",
        context_built=bool(context.built) if context is not None else False,
        provider_request_built=(
            bool(provider_request.built)
            if provider_request is not None
            else False
        ),
        context=context,
        provider_request=provider_request,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_deterministic_parent_consumption_artifact(
    *,
    context: ObjectiveAgentParentConsumptionContext,
    created_at: Optional[str] = None,
) -> ObjectiveAgentParentConsumptionArtifact:
    """
    Build a deterministic parent-level artifact from immediate child packet inputs.

    This is the local deterministic substitute for a future live provider.
    """

    actual_created_at = _clean_text(created_at) or _utc_now_iso()
    packet_ids = [
        child_input.packet_id
        for child_input in context.child_packet_inputs
        if child_input.packet_id
    ]

    child_node_ids = [
        child_input.child_node_id
        for child_input in context.child_packet_inputs
        if child_input.child_node_id
    ]

    child_labels = [
        child_input.child_node_label
        for child_input in context.child_packet_inputs
        if child_input.child_node_label
    ]

    joined_labels = ", ".join(child_labels)

    artifact_ref = (
        f"parent_consumption_artifact_{context.parent_node_id}_"
        f"{uuid4().hex[:8]}"
    )

    title = f"{context.parent_node_label} deterministic parent consumption artifact"

    summary = (
        f"{context.parent_node_label} consumed {len(packet_ids)} trusted "
        f"immediate child packet(s): {joined_labels}."
    )

    child_sections = []

    for child_input in context.child_packet_inputs:
        child_sections.append(
            "\n".join(
                [
                    f"Child: {child_input.child_node_label}",
                    f"Packet: {child_input.packet_id}",
                    f"Artifact ref: {child_input.latest_agent_artifact_ref}",
                    f"Summary: {child_input.parent_ready_summary}",
                ]
            )
        )

    text = "\n\n".join(
        [
            f"Parent Objective: {context.parent_objective_summary}",
            "Immediate child packet inputs:",
            *child_sections,
            "",
            (
                "Deterministic parent result: the parent has consumed only its "
                "immediate child packet summaries and is ready to prepare an "
                "upward parent/workstream packet."
            ),
        ]
    ).strip()

    return ObjectiveAgentParentConsumptionArtifact(
        artifact_ref=artifact_ref,
        title=title,
        summary=summary,
        text=text,
        source_child_packet_ids=packet_ids,
        source_child_node_ids=child_node_ids,
        source_child_labels=child_labels,
        confidence=0.8,
        created_at=actual_created_at,
    )


def apply_parent_consumption_artifact_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    context: ObjectiveAgentParentConsumptionContext,
    artifact: ObjectiveAgentParentConsumptionArtifact,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Save parent child-packet consumption output onto ObjectiveAgentState.
    """

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()
    next_cycle_index = int(getattr(agent_state, "cycle_index", 0) or 0) + 1

    parent_packet_ready_summary = (
        f"{context.parent_node_label} has consumed "
        f"{len(artifact.source_child_packet_ids)} immediate child packet(s) "
        f"and is ready to packetize upward."
    )

    cycle_note = (
        f"{context.parent_node_label} consumed trusted immediate child packets: "
        f"{', '.join(artifact.source_child_labels)}."
    )

    cycle_record = {
        "version": OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
        "cycle_index": next_cycle_index,
        "cycle_type": "parent_child_packet_consumption",
        "note": cycle_note,
        "artifact_ref": artifact.artifact_ref,
        "source_child_packet_ids": list(artifact.source_child_packet_ids),
        "source_child_node_ids": list(artifact.source_child_node_ids),
        "created_at": actual_updated_at,
    }

    prior_history = list(getattr(agent_state, "cycle_history", []) or [])

    return replace(
        agent_state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        cycle_index=next_cycle_index,
        cycle_history=[
            *prior_history,
            cycle_record,
        ],
        local_state_summary=artifact.summary,
        latest_agent_artifact_ref=artifact.artifact_ref,
        warning_flags=list(agent_state.warning_flags),
        blocking_flags=[],
        metadata={
            **dict(agent_state.metadata),
            "parent_consumption_cycle_version": (
                OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
            ),
            "parent_consumption_status": (
                OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
            ),
            "parent_consumption_source_version": (
                OBJECTIVE_AGENT_PARENT_CONSUMPTION_VERSION
            ),
            "parent_consumed_child_packet_count": len(
                artifact.source_child_packet_ids
            ),
            "parent_consumed_child_packet_ids": list(
                artifact.source_child_packet_ids
            ),
            "parent_consumed_child_node_ids": list(
                artifact.source_child_node_ids
            ),
            "parent_consumed_child_labels": list(
                artifact.source_child_labels
            ),
            "parent_consumption_artifact_ref": artifact.artifact_ref,
            "parent_consumption_artifact_title": artifact.title,
            "parent_consumption_artifact_summary": artifact.summary,
            "parent_consumption_artifact_text": artifact.text,
            "parent_packet_ready_summary": parent_packet_ready_summary,
            "parent_consumption_context_payload": context.to_dict(),
            "parent_consumption_artifact_payload": artifact.to_dict(),
            "does_not_scrape_grandchildren": True,
            "does_not_gather_raw_leaf_internals": True,
            "does_not_build_parent_packet_yet": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "updated_at": actual_updated_at,
        },
    )


def run_parent_agent_consumption_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    parent_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    request_id: Optional[str] = None,
    request_note: str = "",
    prepare_missing_child_packets: bool = False,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentParentConsumptionCycleResult]:
    """
    Run one deterministic parent consumption cycle.

    If prepare_missing_child_packets is True, this function first runs the
    V5.18.1 child packet runner for the parent's immediate children.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_parent_id = _clean_text(parent_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent consumption cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_parent_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            message="Cannot run parent consumption cycle: parent node missing.",
            blocking_flags=["parent_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    parent_label = _node_label(tree, cleaned_parent_id)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if prepare_missing_child_packets:
        registry, child_run_report = run_trusted_packet_bridge_for_immediate_children(
            tree=tree,
            registry=registry,
            parent_node_id=cleaned_parent_id,
            request_id_prefix=f"{_clean_text(request_id) or 'v5_18_4_prepare'}_child",
            request_note=request_note,
            max_calls=max_calls,
            max_steps=max_steps,
            max_tokens=max_tokens,
            temperature=temperature,
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        warning_flags.extend(child_run_report.warning_flags)

        if not child_run_report.ran:
            blocking_flags.extend(
                child_run_report.blocking_flags
                or ["child_packet_preparation_failed"]
            )

    if blocking_flags:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            message="Cannot run parent consumption cycle: child packet preparation failed.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bind_to_node_metadata=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    parent_state = get_objective_agent_state_for_node(
        registry,
        cleaned_parent_id,
    )

    if parent_state is None:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            message="Cannot run parent consumption cycle: parent agent state missing.",
            blocking_flags=["missing_parent_agent_state"],
        )

    status_before = _clean_text(getattr(parent_state, "status", ""))

    context = build_parent_consumption_context(
        tree=tree,
        registry=registry,
        parent_node_id=cleaned_parent_id,
        request_id=request_id,
        built_at=actual_started_at,
    )

    if not context.built:
        updated_blocked_state = replace(
            parent_state,
            status=OBJECTIVE_AGENT_STATUS_BLOCKED,
            blocking_flags=list(context.blocking_flags),
            warning_flags=list(context.warning_flags),
            metadata={
                **dict(parent_state.metadata),
                "parent_consumption_cycle_version": (
                    OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
                ),
                "parent_consumption_status": (
                    OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_BLOCKED
                ),
                "parent_consumption_blocking_flags": list(context.blocking_flags),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=updated_blocked_state,
        )

        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            agent_id=parent_state.agent_id,
            status_before=status_before,
            context=context,
            message="Cannot run parent consumption cycle: parent consumption context was blocked.",
            warning_flags=[
                *warning_flags,
                *context.warning_flags,
            ],
            blocking_flags=list(
                context.blocking_flags
                or ["parent_consumption_context_not_built"]
            ),
        )

    provider_request = build_parent_provider_request_from_consumption_context(
        context=context,
        provider_profile=provider_profile,
        instruction=(
            "Consume trusted immediate child packets into parent local state. "
            "Use only immediate child packet summaries and parent objective context."
        ),
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
    )

    if not provider_request.built:
        return registry, _blocked_result(
            tree=tree,
            parent_node_id=cleaned_parent_id,
            parent_node_label=parent_label,
            agent_id=parent_state.agent_id,
            status_before=status_before,
            context=context,
            provider_request=provider_request,
            message="Cannot run parent consumption cycle: parent provider request was blocked.",
            warning_flags=[
                *warning_flags,
                *provider_request.warning_flags,
            ],
            blocking_flags=list(
                provider_request.blocking_flags
                or ["parent_provider_request_not_built"]
            ),
        )

    # V5.18.4 intentionally uses a deterministic local parent result.
    # The adapter parameter is accepted for future compatibility but not
    # executed in this slice.
    artifact = build_deterministic_parent_consumption_artifact(
        context=context,
        created_at=actual_completed_at,
    )

    updated_state = apply_parent_consumption_artifact_to_agent_state(
        agent_state=parent_state,
        context=context,
        artifact=artifact,
        updated_at=actual_completed_at,
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_parent_id,
        bound_at=actual_completed_at,
    )

    parent_node = tree.get_node(cleaned_parent_id)
    metadata = getattr(parent_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["parent_consumption_cycle_version"] = (
            OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION
        )
        agent_metadata["parent_consumption_status"] = (
            OBJECTIVE_AGENT_PARENT_CONSUMPTION_STATUS_CONSUMED
        )
        agent_metadata["parent_consumed_child_packet_count"] = len(
            artifact.source_child_packet_ids
        )
        agent_metadata["parent_consumed_child_packet_ids"] = list(
            artifact.source_child_packet_ids
        )
        agent_metadata["parent_consumption_artifact_ref"] = artifact.artifact_ref
        agent_metadata["parent_packet_ready_summary"] = (
            updated_state.metadata.get("parent_packet_ready_summary", "")
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        parent_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        context.built
        and provider_request.built
        and bool(artifact.artifact_ref)
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    )

    return registry, ObjectiveAgentParentConsumptionCycleResult(
        version=OBJECTIVE_AGENT_PARENT_CONSUMPTION_CYCLE_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        parent_node_id=cleaned_parent_id,
        parent_node_label=parent_label,
        agent_id=updated_state.agent_id,
        status_before=status_before,
        status_after=updated_state.status,
        cycle_index=updated_state.cycle_index,
        context_built=context.built,
        provider_request_built=provider_request.built,
        deterministic_parent_result_built=bool(artifact.artifact_ref),
        parent_state_updated=True,
        node_metadata_refreshed=refresh_result.bound,
        immediate_child_count=context.immediate_child_count,
        consumed_child_packet_count=len(artifact.source_child_packet_ids),
        consumed_child_packet_ids=list(artifact.source_child_packet_ids),
        consumed_child_node_ids=list(artifact.source_child_node_ids),
        latest_parent_artifact_ref=artifact.artifact_ref,
        parent_state_summary=artifact.summary,
        parent_packet_ready_summary=updated_state.metadata.get(
            "parent_packet_ready_summary",
            "",
        ),
        context=context,
        provider_request=provider_request,
        artifact=artifact,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{parent_label} consumed {len(artifact.source_child_packet_ids)} "
            "trusted immediate child packet(s)."
            if ran
            else f"{parent_label} parent consumption cycle did not complete."
        ),
        warning_flags=[
            *warning_flags,
            *context.warning_flags,
            *provider_request.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *registry_validation.blocking_flags,
        ],
    )


def format_parent_consumption_cycle_result(
    result: ObjectiveAgentParentConsumptionCycleResult,
) -> str:
    lines = [
        "PARENT AGENT CONSUMPTION CYCLE RESULT",
        "=====================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Parent: {result.parent_node_label} [{result.parent_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Context built: {result.context_built}",
        f"Provider request built: {result.provider_request_built}",
        f"Deterministic parent result built: {result.deterministic_parent_result_built}",
        f"Parent state updated: {result.parent_state_updated}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Immediate children: {result.immediate_child_count}",
        f"Consumed child packets: {result.consumed_child_packet_count}",
        f"Latest parent artifact ref: {result.latest_parent_artifact_ref}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.parent_state_summary:
        lines.extend(["", "Parent state summary:", result.parent_state_summary])

    if result.parent_packet_ready_summary:
        lines.extend(
            [
                "",
                "Parent packet-ready summary:",
                result.parent_packet_ready_summary,
            ]
        )

    if result.consumed_child_packet_ids:
        lines.extend(["", "Consumed child packet ids:"])
        lines.extend(f"- {packet_id}" for packet_id in result.consumed_child_packet_ids)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()