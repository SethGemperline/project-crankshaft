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
from objective_agent_higher_consumption_cycle import (
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION,
    OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED,
    ObjectiveAgentHigherConsumptionCycleResult,
    run_higher_root_workstream_consumption_cycle,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.20.4
# HIGHER / ROOT OUTPUT ARTIFACT
# ============================================================
#
# What this module does:
# - Given a higher/root ObjectiveAgent state that has consumed ready immediate
#   workstream packets, produce a deterministic root output artifact.
# - Save the output artifact payload onto the higher/root agent state.
# - Attach lightweight output metadata to the higher/root ObjectiveTree node.
#
# What this module does NOT do:
# - It does not export a file.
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


OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION = (
    "v5_20_4_higher_root_output_artifact"
)

OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT = "higher_root_output_artifact_built"
OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BLOCKED = "higher_root_output_artifact_blocked"


@dataclass(frozen=True)
class ObjectiveAgentRootOutputArtifact:
    artifact_ref: str
    title: str
    summary: str
    text: str

    source_higher_artifact_ref: str = ""
    source_workstream_packet_ids: list[str] = field(default_factory=list)
    source_workstream_node_ids: list[str] = field(default_factory=list)
    source_workstream_labels: list[str] = field(default_factory=list)

    output_kind: str = "deterministic_root_output"
    confidence: float = 0.8
    created_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentRootOutputBuildResult:
    version: str
    built: bool

    tree_id: str
    root_node_id: str
    root_node_label: str

    agent_id: str = ""
    agent_status: str = ""
    agent_cycle_index: int = 0

    higher_consumption_present: bool = False
    higher_consumption_status: str = ""
    higher_output_ready_summary: str = ""

    output_artifact_ref: str = ""
    output_title: str = ""
    output_summary: str = ""

    source_higher_artifact_ref: str = ""
    source_workstream_packet_count: int = 0
    source_workstream_packet_ids: list[str] = field(default_factory=list)
    source_workstream_node_ids: list[str] = field(default_factory=list)
    source_workstream_labels: list[str] = field(default_factory=list)

    state_updated: bool = False
    node_metadata_refreshed: bool = False

    consumption_cycle_result: Optional[ObjectiveAgentHigherConsumptionCycleResult] = None
    output_artifact: Optional[ObjectiveAgentRootOutputArtifact] = None
    updated_state: Optional[ObjectiveAgentState] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.consumption_cycle_result is not None:
            payload["consumption_cycle_result"] = (
                self.consumption_cycle_result.to_dict()
            )

        if self.output_artifact is not None:
            payload["output_artifact"] = self.output_artifact.to_dict()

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
    root_node_id: str = "",
    root_node_label: str = "",
    agent_id: str = "",
    agent_status: str = "",
    agent_cycle_index: int = 0,
    consumption_cycle_result: Optional[ObjectiveAgentHigherConsumptionCycleResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentRootOutputBuildResult:
    cleaned_root_id = _clean_text(root_node_id)

    return ObjectiveAgentRootOutputBuildResult(
        version=OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        root_node_id=cleaned_root_id,
        root_node_label=(
            _clean_text(root_node_label)
            or _node_label(tree, cleaned_root_id)
        ),
        agent_id=agent_id,
        agent_status=agent_status,
        agent_cycle_index=agent_cycle_index,
        consumption_cycle_result=consumption_cycle_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def state_has_higher_consumption_ready_for_root_output(
    state: Optional[ObjectiveAgentState],
) -> bool:
    if state is None:
        return False

    metadata = dict(getattr(state, "metadata", {}) or {})

    return bool(
        metadata.get("higher_consumption_cycle_version")
        == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_CYCLE_VERSION
        and metadata.get("higher_consumption_status")
        == OBJECTIVE_AGENT_HIGHER_CONSUMPTION_STATUS_CONSUMED
        and _clean_text(metadata.get("higher_consumption_artifact_ref", ""))
        and _clean_text(metadata.get("higher_output_ready_summary", ""))
    )


def build_deterministic_root_output_artifact_from_state(
    *,
    tree: Any,
    root_node_id: str,
    state: ObjectiveAgentState,
    created_at: Optional[str] = None,
) -> ObjectiveAgentRootOutputArtifact:
    actual_created_at = _clean_text(created_at) or _utc_now_iso()
    metadata = dict(getattr(state, "metadata", {}) or {})

    root_label = _node_label(tree, root_node_id)
    higher_summary = _clean_text(metadata.get("higher_consumption_artifact_summary", ""))
    higher_text = _clean_text(metadata.get("higher_consumption_artifact_text", ""))
    higher_output_ready_summary = _clean_text(
        metadata.get("higher_output_ready_summary", "")
    )
    source_higher_artifact_ref = _clean_text(
        metadata.get("higher_consumption_artifact_ref", "")
    )

    packet_ids = list(metadata.get("higher_consumed_workstream_packet_ids", []) or [])
    node_ids = list(metadata.get("higher_consumed_workstream_node_ids", []) or [])
    labels = list(metadata.get("higher_consumed_workstream_labels", []) or [])

    joined_labels = ", ".join(labels)

    artifact_ref = (
        f"root_output_artifact_{root_node_id}_{uuid4().hex[:8]}"
    )

    title = f"{root_label} deterministic root output artifact"

    summary = (
        f"{root_label} produced a deterministic root output from "
        f"{len(packet_ids)} consumed immediate workstream packet(s): {joined_labels}."
    )

    text = "\n\n".join(
        [
            f"Root Node: {root_label}",
            f"Output readiness: {higher_output_ready_summary}",
            f"Source higher artifact: {source_higher_artifact_ref}",
            f"Consumed workstreams: {joined_labels}",
            "",
            "Higher/root consumed state summary:",
            higher_summary,
            "",
            "Higher/root consumed state detail:",
            higher_text,
            "",
            (
                "Deterministic root output: this output is assembled from the "
                "higher/root agent state that already consumed immediate "
                "workstream packets. It does not directly gather raw descendant "
                "leaf internals or scrape grandchildren."
            ),
        ]
    ).strip()

    return ObjectiveAgentRootOutputArtifact(
        artifact_ref=artifact_ref,
        title=title,
        summary=summary,
        text=text,
        source_higher_artifact_ref=source_higher_artifact_ref,
        source_workstream_packet_ids=packet_ids,
        source_workstream_node_ids=node_ids,
        source_workstream_labels=labels,
        output_kind="deterministic_root_output",
        confidence=0.8,
        created_at=actual_created_at,
    )


def apply_root_output_artifact_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    artifact: ObjectiveAgentRootOutputArtifact,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()

    cycle_record = {
        "version": OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
        "cycle_index": int(getattr(agent_state, "cycle_index", 0) or 0),
        "cycle_type": "higher_root_output_artifact",
        "note": artifact.summary,
        "artifact_ref": artifact.artifact_ref,
        "source_higher_artifact_ref": artifact.source_higher_artifact_ref,
        "source_workstream_packet_ids": list(artifact.source_workstream_packet_ids),
        "created_at": actual_updated_at,
    }

    prior_history = list(getattr(agent_state, "cycle_history", []) or [])

    return replace(
        agent_state,
        status=OBJECTIVE_AGENT_STATUS_READY,
        readiness="ready",
        cycle_history=[
            *prior_history,
            cycle_record,
        ],
        warning_flags=list(agent_state.warning_flags),
        blocking_flags=[],
        metadata={
            **dict(agent_state.metadata),
            "root_output_version": OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
            "root_output_status": OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT,
            "root_output_artifact_ref": artifact.artifact_ref,
            "root_output_artifact_title": artifact.title,
            "root_output_artifact_summary": artifact.summary,
            "root_output_artifact_text": artifact.text,
            "root_output_artifact_payload": artifact.to_dict(),
            "root_output_source_higher_artifact_ref": (
                artifact.source_higher_artifact_ref
            ),
            "root_output_source_workstream_packet_count": len(
                artifact.source_workstream_packet_ids
            ),
            "root_output_source_workstream_packet_ids": list(
                artifact.source_workstream_packet_ids
            ),
            "root_output_source_workstream_node_ids": list(
                artifact.source_workstream_node_ids
            ),
            "root_output_source_workstream_labels": list(
                artifact.source_workstream_labels
            ),
            "does_not_export_file_yet": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "does_not_scrape_grandchildren": True,
            "does_not_gather_raw_leaf_internals": True,
            "updated_at": actual_updated_at,
        },
    )


def build_root_output_artifact_for_higher_node(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    root_node_id: str,
    run_consumption_if_missing: bool = False,
    request_id: Optional[str] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentRootOutputBuildResult]:
    """
    Build a deterministic root output artifact from an already-consumed higher/root state.

    If run_consumption_if_missing is True, this can first run V5.20.3 higher/root
    consumption for the selected node.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_root_id = _clean_text(root_node_id)
    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            root_node_id=cleaned_root_id,
            message="Cannot build root output artifact: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_root_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            root_node_id=cleaned_root_id,
            message="Cannot build root output artifact: root node missing.",
            blocking_flags=["root_node_missing"],
        )

    root_label = _node_label(tree, cleaned_root_id)
    consumption_result: Optional[ObjectiveAgentHigherConsumptionCycleResult] = None

    state = get_objective_agent_state_for_node(
        registry,
        cleaned_root_id,
    )

    if run_consumption_if_missing and not state_has_higher_consumption_ready_for_root_output(
        state
    ):
        registry, consumption_result = run_higher_root_workstream_consumption_cycle(
            tree=tree,
            registry=registry,
            higher_node_id=cleaned_root_id,
            request_id=request_id,
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        if not consumption_result.ran:
            return registry, _blocked_result(
                tree=tree,
                root_node_id=cleaned_root_id,
                root_node_label=root_label,
                agent_id=consumption_result.agent_id,
                agent_status=consumption_result.status_after,
                agent_cycle_index=consumption_result.cycle_index,
                consumption_cycle_result=consumption_result,
                message="Cannot build root output artifact: higher/root consumption did not run.",
                warning_flags=list(consumption_result.warning_flags),
                blocking_flags=list(
                    consumption_result.blocking_flags
                    or ["higher_root_consumption_not_ready"]
                ),
            )

        state = get_objective_agent_state_for_node(
            registry,
            cleaned_root_id,
        )

    if state is None:
        return registry, _blocked_result(
            tree=tree,
            root_node_id=cleaned_root_id,
            root_node_label=root_label,
            message="Cannot build root output artifact: root agent state missing.",
            blocking_flags=["missing_root_agent_state"],
        )

    if not state_has_higher_consumption_ready_for_root_output(state):
        blocked_state = replace(
            state,
            status=OBJECTIVE_AGENT_STATUS_BLOCKED,
            blocking_flags=[
                *list(getattr(state, "blocking_flags", []) or []),
                "higher_consumption_not_ready_for_root_output",
            ],
            metadata={
                **dict(state.metadata),
                "root_output_version": OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
                "root_output_status": OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BLOCKED,
                "root_output_blocking_flags": [
                    "higher_consumption_not_ready_for_root_output"
                ],
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        return registry, _blocked_result(
            tree=tree,
            root_node_id=cleaned_root_id,
            root_node_label=root_label,
            agent_id=state.agent_id,
            agent_status=state.status,
            agent_cycle_index=state.cycle_index,
            consumption_cycle_result=consumption_result,
            message="Cannot build root output artifact: higher/root consumption state is not ready.",
            blocking_flags=["higher_consumption_not_ready_for_root_output"],
        )

    artifact = build_deterministic_root_output_artifact_from_state(
        tree=tree,
        root_node_id=cleaned_root_id,
        state=state,
        created_at=actual_completed_at,
    )

    updated_state = apply_root_output_artifact_to_agent_state(
        agent_state=state,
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
        objective_node_id=cleaned_root_id,
        bound_at=actual_completed_at,
    )

    root_node = tree.get_node(cleaned_root_id)
    metadata = getattr(root_node, "metadata", {}) or {}
    agent_metadata = metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(agent_metadata, dict):
        agent_metadata["root_output_version"] = OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION
        agent_metadata["root_output_status"] = OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT
        agent_metadata["root_output_artifact_ref"] = artifact.artifact_ref
        agent_metadata["root_output_artifact_title"] = artifact.title
        agent_metadata["root_output_artifact_summary"] = artifact.summary
        agent_metadata["root_output_source_workstream_packet_count"] = len(
            artifact.source_workstream_packet_ids
        )
        metadata[OBJECTIVE_AGENT_METADATA_KEY] = agent_metadata
        root_node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    built = bool(
        artifact.artifact_ref
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.metadata.get("root_output_status")
        == OBJECTIVE_AGENT_ROOT_OUTPUT_STATUS_BUILT
    )

    return registry, ObjectiveAgentRootOutputBuildResult(
        version=OBJECTIVE_AGENT_ROOT_OUTPUT_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        root_node_id=cleaned_root_id,
        root_node_label=root_label,
        agent_id=updated_state.agent_id,
        agent_status=updated_state.status,
        agent_cycle_index=updated_state.cycle_index,
        higher_consumption_present=True,
        higher_consumption_status=updated_state.metadata.get(
            "higher_consumption_status",
            "",
        ),
        higher_output_ready_summary=updated_state.metadata.get(
            "higher_output_ready_summary",
            "",
        ),
        output_artifact_ref=artifact.artifact_ref,
        output_title=artifact.title,
        output_summary=artifact.summary,
        source_higher_artifact_ref=artifact.source_higher_artifact_ref,
        source_workstream_packet_count=len(artifact.source_workstream_packet_ids),
        source_workstream_packet_ids=list(artifact.source_workstream_packet_ids),
        source_workstream_node_ids=list(artifact.source_workstream_node_ids),
        source_workstream_labels=list(artifact.source_workstream_labels),
        state_updated=True,
        node_metadata_refreshed=refresh_result.bound,
        consumption_cycle_result=consumption_result,
        output_artifact=artifact,
        updated_state=updated_state,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{root_label} root output artifact was built."
            if built
            else f"{root_label} root output artifact did not complete."
        ),
        warning_flags=list(registry_validation.warning_flags),
        blocking_flags=list(registry_validation.blocking_flags),
    )


def format_root_output_build_result(
    result: ObjectiveAgentRootOutputBuildResult,
) -> str:
    lines = [
        "HIGHER / ROOT OUTPUT ARTIFACT BUILD RESULT",
        "==========================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Root node: {result.root_node_label} [{result.root_node_id}]",
        f"Agent: {result.agent_id}",
        f"Agent status: {result.agent_status}",
        f"Agent cycle index: {result.agent_cycle_index}",
        f"Higher consumption present: {result.higher_consumption_present}",
        f"Higher consumption status: {result.higher_consumption_status}",
        f"Output artifact ref: {result.output_artifact_ref}",
        f"Output title: {result.output_title}",
        f"Source higher artifact ref: {result.source_higher_artifact_ref}",
        f"Source workstream packets: {result.source_workstream_packet_count}",
        f"State updated: {result.state_updated}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.higher_output_ready_summary:
        lines.extend(
            [
                "",
                "Higher/root output-ready summary:",
                result.higher_output_ready_summary,
            ]
        )

    if result.output_summary:
        lines.extend(["", "Output summary:", result.output_summary])

    if result.source_workstream_labels:
        lines.extend(["", "Source workstreams:"])
        lines.extend(f"- {label}" for label in result.source_workstream_labels)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()