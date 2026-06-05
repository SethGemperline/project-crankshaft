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
from objective_agent_higher_consumption import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION,
    ObjectiveAgentHigherConsumptionContext,
    ObjectiveAgentHigherProviderRequest,
    build_higher_consumption_context,
    build_higher_provider_request_from_consumption_context,
)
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
# PROJECT CRANKSHAFT V5.20.3
# HIGHER / ROOT WORKSTREAM CONSUMPTION CYCLE
# ============================================================
#
# What this module does:
# - Given a higher/root ObjectiveTree node with ready immediate workstream
#   packets, build higher/root consumption context.
# - Produce a deterministic higher/root local artifact/state summary from
#   those immediate workstream packet inputs.
# - Save that result on the higher/root ObjectiveAgent state.
# - Refresh lightweight ObjectiveTree node metadata for the higher/root node.
#
# What this module does NOT do:
# - It does not produce final/root output file artifacts yet.
# - It does not execute a live provider/model.
# - It does not create workstream packets.
# - It does not run lower child agents.
# - It does not scrape grandchildren.
# - It does not gather raw descendant leaf task internals.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION = (
    "v5_20_3_higher_root_workstream_consumption_cycle"
)

OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED = (
    "higher_root_consumed_workstream_packets"
)
OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_BLOCKED = (
    "higher_root_consumption_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentHigherConsumptionArtifact:
    artifact_ref: str
    title: str
    summary: str
    text: str

    source_workstream_packet_ids: list[str] = field(default_factory=list)
    source_workstream_node_ids: list[str] = field(default_factory=list)
    source_workstream_labels: list[str] = field(default_factory=list)

    confidence: float = 0.8
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentHigherConsumptionCycleResult:
    version: str
    ran: bool

    tree_id: str
    higher_node_id: str
    higher_node_label: str

    agent_id: str = ""
    status_before: str = ""
    status_after: str = ""
    cycle_index: int = 0

    context_built: bool = False
    provider_request_built: bool = False
    deterministic_higher_result_built: bool = False
    higher_state_updated: bool = False
    node_metadata_refreshed: bool = False

    immediate_workstream_count: int = 0
    consumed_workstream_packet_count: int = 0
    consumed_workstream_packet_ids: list[str] = field(default_factory=list)
    consumed_workstream_node_ids: list[str] = field(default_factory=list)

    latest_higher_artifact_ref: str = ""
    higher_state_summary: str = ""
    higher_output_ready_summary: str = ""

    require_all_workstreams_ready: bool = False
    partial_workstream_readiness: bool = False
    all_workstreams_ready: bool = False

    context: Optional[ObjectiveAgentHigherConsumptionContext] = None
    provider_request: Optional[ObjectiveAgentHigherProviderRequest] = None
    artifact: Optional[ObjectiveAgentHigherConsumptionArtifact] = None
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
    higher_node_id: str = "",
    higher_node_label: str = "",
    agent_id: str = "",
    status_before: str = "",
    context: Optional[ObjectiveAgentHigherConsumptionContext] = None,
    provider_request: Optional[ObjectiveAgentHigherProviderRequest] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentHigherConsumptionCycleResult:
    cleaned_higher_id = _clean_text(higher_node_id)

    return ObjectiveAgentHigherConsumptionCycleResult(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        higher_node_id=cleaned_higher_id,
        higher_node_label=(
            _clean_text(higher_node_label)
            or _node_label(tree, cleaned_higher_id)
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


def build_deterministic_higher_consumption_artifact(
    *,
    context: ObjectiveAgentHigherConsumptionContext,
    created_at: Optional[str] = None,
) -> ObjectiveAgentHigherConsumptionArtifact:
    """
    Build a deterministic higher/root artifact from immediate workstream inputs.

    This is the local deterministic substitute for a future live provider.
    """

    actual_created_at = _clean_text(created_at) or _utc_now_iso()

    packet_ids = [
        item.packet_id
        for item in context.workstream_packet_inputs
        if item.packet_id
    ]

    workstream_node_ids = [
        item.workstream_node_id
        for item in context.workstream_packet_inputs
        if item.workstream_node_id
    ]

    workstream_labels = [
        item.workstream_node_label
        for item in context.workstream_packet_inputs
        if item.workstream_node_label
    ]

    joined_labels = ", ".join(workstream_labels)

    artifact_ref = (
        f"higher_consumption_artifact_{context.higher_node_id}_"
        f"{uuid4().hex[:8]}"
    )

    title = f"{context.higher_node_label} deterministic higher/root consumption artifact"

    summary = (
        f"{context.higher_node_label} consumed {len(packet_ids)} ready "
        f"immediate workstream packet(s): {joined_labels}."
    )

    workstream_sections = []

    for item in context.workstream_packet_inputs:
        workstream_sections.append(
            "\n".join(
                [
                    f"Workstream: {item.workstream_node_label}",
                    f"Packet: {item.packet_id}",
                    f"Artifact ref: {item.latest_agent_artifact_ref}",
                    f"Summary: {item.workstream_ready_summary}",
                ]
            )
        )

    text = "\n\n".join(
        [
            f"Higher / Root Objective: {context.higher_objective_summary}",
            "Immediate workstream packet inputs:",
            *workstream_sections,
            "",
            (
                "Deterministic higher/root result: the higher/root node has "
                "consumed only its immediate workstream packet summaries and "
                "is ready for a later final/root output artifact step."
            ),
        ]
    ).strip()

    return ObjectiveAgentHigherConsumptionArtifact(
        artifact_ref=artifact_ref,
        title=title,
        summary=summary,
        text=text,
        source_workstream_packet_ids=packet_ids,
        source_workstream_node_ids=workstream_node_ids,
        source_workstream_labels=workstream_labels,
        confidence=0.8,
        created_at=actual_created_at,
    )


def apply_higher_consumption_artifact_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    context: ObjectiveAgentHigherConsumptionContext,
    artifact: ObjectiveAgentHigherConsumptionArtifact,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Save higher/root workstream consumption output onto ObjectiveAgentState.
    """

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()
    next_cycle_index = int(getattr(agent_state, "cycle_index", 0) or 0) + 1

    higher_output_ready_summary = (
        f"{context.higher_node_label} has consumed "
        f"{len(artifact.source_workstream_packet_ids)} immediate workstream packet(s) "
        f"and is ready for higher/root output generation."
    )

    cycle_note = (
        f"{context.higher_node_label} consumed ready immediate workstream packets: "
        f"{', '.join(artifact.source_workstream_labels)}."
    )

    cycle_record = {
        "version": OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
        "cycle_index": next_cycle_index,
        "cycle_type": "higher_root_workstream_consumption",
        "note": cycle_note,
        "artifact_ref": artifact.artifact_ref,
        "source_workstream_packet_ids": list(artifact.source_workstream_packet_ids),
        "source_workstream_node_ids": list(artifact.source_workstream_node_ids),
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
            "higher_consumption_cycle_version": (
                OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
            ),
            "higher_consumption_status": (
                OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
            ),
            "higher_consumption_source_version": (
                OBJECTIVE_AGENT_HIGHER_CONSUMPTION_VERSION
            ),
            "higher_consumed_workstream_packet_count": len(
                artifact.source_workstream_packet_ids
            ),
            "higher_consumed_workstream_packet_ids": list(
                artifact.source_workstream_packet_ids
            ),
            "higher_consumed_workstream_node_ids": list(
                artifact.source_workstream_node_ids
            ),
            "higher_consumed_workstream_labels": list(
                artifact.source_workstream_labels
            ),
            "higher_consumption_artifact_ref": artifact.artifact_ref,
            "higher_consumption_artifact_title": artifact.title,
            "higher_consumption_artifact_summary": artifact.summary,
            "higher_consumption_artifact_text": artifact.text,
            "higher_output_ready_summary": higher_output_ready_summary,
            "higher_consumption_context_payload": context.to_dict(),
            "higher_consumption_artifact_payload": artifact.to_dict(),
            "does_not_scrape_grandchildren": True,
            "does_not_gather_raw_leaf_internals": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "does_not_build_final_root_output_yet": True,
            "updated_at": actual_updated_at,
        },
    )


def run_higher_root_workstream_consumption_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    higher_node_id: str,
    request_id: Optional[str] = None,
    request_note: str = "",
    require_all_workstreams_ready: bool = False,
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentHigherConsumptionCycleResult]:
    """
    Run one deterministic higher/root workstream consumption cycle.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_higher_id = _clean_text(higher_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root consumption cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_higher_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            message="Cannot run higher/root consumption cycle: higher/root node missing.",
            blocking_flags=["higher_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    higher_label = _node_label(tree, cleaned_higher_id)

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_higher_id,
        bind_to_node_metadata=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    higher_state = get_objective_agent_state_for_node(
        registry,
        cleaned_higher_id,
    )

    if higher_state is None:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=higher_label,
            message="Cannot run higher/root consumption cycle: higher/root agent state missing.",
            blocking_flags=["missing_higher_agent_state"],
        )

    status_before = _clean_text(getattr(higher_state, "status", ""))

    context = build_higher_consumption_context(
        tree=tree,
        registry=registry,
        higher_node_id=cleaned_higher_id,
        request_id=request_id,
        built_at=actual_started_at,
        require_all_workstreams_ready=require_all_workstreams_ready,
    )

    if not context.built:
        updated_blocked_state = replace(
            higher_state,
            status=OBJECTIVE_AGENT_STATUS_BLOCKED,
            blocking_flags=list(context.blocking_flags),
            warning_flags=list(context.warning_flags),
            metadata={
                **dict(higher_state.metadata),
                "higher_consumption_cycle_version": (
                    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
                ),
                "higher_consumption_status": (
                    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_BLOCKED
                ),
                "higher_consumption_blocking_flags": list(context.blocking_flags),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=updated_blocked_state,
        )

        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=higher_label,
            agent_id=higher_state.agent_id,
            status_before=status_before,
            context=context,
            message="Cannot run higher/root consumption cycle: higher/root consumption context was blocked.",
            warning_flags=list(context.warning_flags),
            blocking_flags=list(
                context.blocking_flags
                or ["higher_consumption_context_not_built"]
            ),
        )

    provider_request = build_higher_provider_request_from_consumption_context(
        context=context,
        instruction=(
            "Consume ready immediate workstream packets into higher/root local state. "
            "Use only immediate workstream packet summaries and higher/root objective context."
        ),
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
    )

    if not provider_request.built:
        return registry, _blocked_result(
            tree=tree,
            higher_node_id=cleaned_higher_id,
            higher_node_label=higher_label,
            agent_id=higher_state.agent_id,
            status_before=status_before,
            context=context,
            provider_request=provider_request,
            message="Cannot run higher/root consumption cycle: higher/root provider request was blocked.",
            warning_flags=list(provider_request.warning_flags),
            blocking_flags=list(
                provider_request.blocking_flags
                or ["higher_provider_request_not_built"]
            ),
        )

    # V5.20.3 intentionally uses a deterministic local higher/root result.
    artifact = build_deterministic_higher_consumption_artifact(
        context=context,
        created_at=actual_completed_at,
    )

    updated_state = apply_higher_consumption_artifact_to_agent_state(
        agent_state=higher_state,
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
        objective_node_id=cleaned_higher_id,
        bound_at=actual_completed_at,
    )

    higher_node = tree.get_node(cleaned_higher_id)
    metadata = getattr(higher_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["higher_consumption_cycle_version"] = (
            OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
        )
        agent_metadata["higher_consumption_status"] = (
            OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
        )
        agent_metadata["higher_consumed_workstream_packet_count"] = len(
            artifact.source_workstream_packet_ids
        )
        agent_metadata["higher_consumed_workstream_packet_ids"] = list(
            artifact.source_workstream_packet_ids
        )
        agent_metadata["higher_consumption_artifact_ref"] = artifact.artifact_ref
        agent_metadata["higher_output_ready_summary"] = (
            updated_state.metadata.get("higher_output_ready_summary", "")
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        higher_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        context.built
        and provider_request.built
        and bool(artifact.artifact_ref)
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    )

    return registry, ObjectiveAgentHigherConsumptionCycleResult(
        version=OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        higher_node_id=cleaned_higher_id,
        higher_node_label=higher_label,
        agent_id=updated_state.agent_id,
        status_before=status_before,
        status_after=updated_state.status,
        cycle_index=updated_state.cycle_index,
        context_built=context.built,
        provider_request_built=provider_request.built,
        deterministic_higher_result_built=bool(artifact.artifact_ref),
        higher_state_updated=True,
        node_metadata_refreshed=refresh_result.bound,
        immediate_workstream_count=context.immediate_workstream_count,
        consumed_workstream_packet_count=len(
            artifact.source_workstream_packet_ids
        ),
        consumed_workstream_packet_ids=list(
            artifact.source_workstream_packet_ids
        ),
        consumed_workstream_node_ids=list(
            artifact.source_workstream_node_ids
        ),
        latest_higher_artifact_ref=artifact.artifact_ref,
        higher_state_summary=artifact.summary,
        higher_output_ready_summary=updated_state.metadata.get(
            "higher_output_ready_summary",
            "",
        ),
        require_all_workstreams_ready=require_all_workstreams_ready,
        partial_workstream_readiness=context.partial_workstream_readiness,
        all_workstreams_ready=context.all_workstreams_ready,
        context=context,
        provider_request=provider_request,
        artifact=artifact,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{higher_label} consumed {len(artifact.source_workstream_packet_ids)} "
            "ready immediate workstream packet(s)."
            if ran
            else f"{higher_label} higher/root workstream consumption cycle did not complete."
        ),
        warning_flags=[
            *context.warning_flags,
            *provider_request.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *registry_validation.blocking_flags,
        ],
    )


def format_higher_consumption_cycle_result(
    result: ObjectiveAgentHigherConsumptionCycleResult,
) -> str:
    lines = [
        "HIGHER / ROOT WORKSTREAM CONSUMPTION CYCLE RESULT",
        "=================================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Higher node: {result.higher_node_label} [{result.higher_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Context built: {result.context_built}",
        f"Provider request built: {result.provider_request_built}",
        f"Deterministic higher result built: {result.deterministic_higher_result_built}",
        f"Higher state updated: {result.higher_state_updated}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Immediate workstreams: {result.immediate_workstream_count}",
        f"Consumed workstream packets: {result.consumed_workstream_packet_count}",
        f"Require all workstreams ready: {result.require_all_workstreams_ready}",
        f"Partial workstream readiness: {result.partial_workstream_readiness}",
        f"All workstreams ready: {result.all_workstreams_ready}",
        f"Latest higher artifact ref: {result.latest_higher_artifact_ref}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.higher_state_summary:
        lines.extend(["", "Higher/root state summary:", result.higher_state_summary])

    if result.higher_output_ready_summary:
        lines.extend(
            [
                "",
                "Higher/root output-ready summary:",
                result.higher_output_ready_summary,
            ]
        )

    if result.consumed_workstream_packet_ids:
        lines.extend(["", "Consumed workstream packet ids:"])
        lines.extend(
            f"- {packet_id}"
            for packet_id in result.consumed_workstream_packet_ids
        )

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()