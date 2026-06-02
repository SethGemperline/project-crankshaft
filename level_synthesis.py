from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Optional

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    ParentSynthesisArtifact,
)


# ============================================================
# PROJECT CRANKSHAFT V5.14.1
# LEVEL-BY-LEVEL SYNTHESIS READINESS CONTRACT
# ============================================================
#
# Purpose:
# - Define whether one ObjectiveTree node is ready to submit upward.
# - Enforce immediate-child-only synthesis readiness.
# - Prevent higher/root synthesis from skipping intermediate parent/workstream
#   synthesis artifacts.
# - Distinguish:
#   children missing
#   children ready but parent unsynthesized
#   parent synthesis ready
#   parent synthesis stale
#
# Boundary:
# - Does not generate parent artifacts.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call AI.
# - Does not approve output.
# - Does not trigger question capture.
# - Does not traverse/flatten raw descendants into root synthesis.


LEVEL_SYNTHESIS_READINESS_VERSION = (
    "v5_14_1_level_by_level_synthesis_readiness_contract"
)

LEVEL_SYNTHESIS_STATUS_CHILDREN_MISSING = "children_missing"
LEVEL_SYNTHESIS_STATUS_CHILDREN_READY_PARENT_UNSYNTHESIZED = (
    "children_ready_parent_unsynthesized"
)
LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY = "parent_synthesis_ready"
LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_STALE = "parent_synthesis_stale"
LEVEL_SYNTHESIS_STATUS_LEAF_NODE = "leaf_node_no_parent_synthesis_required"
LEVEL_SYNTHESIS_STATUS_BLOCKED = "blocked"


@dataclass(frozen=True)
class LevelSynthesisImmediateChildState:
    child_objective_node_id: str
    child_label: str
    child_depth: int

    child_has_immediate_children: bool

    accepted_child_output_available: bool
    parent_synthesis_artifact_available: bool

    immediate_source_ready: bool
    immediate_source_kind: str
    immediate_source_ref: str

    latest_source_timestamp: str = ""
    blocking_reason: str = ""
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LevelSynthesisReadinessReport:
    version: str
    built: bool

    objective_node_id: str
    objective_label: str
    objective_depth: int

    synthesis_status: str
    upward_ready: bool

    immediate_child_count: int
    ready_immediate_child_count: int
    missing_immediate_child_count: int

    selected_parent_artifact_available: bool
    selected_parent_artifact_id: str = ""
    selected_parent_artifact_title: str = ""
    selected_parent_artifact_timestamp: str = ""

    immediate_child_states: list[LevelSynthesisImmediateChildState] = field(
        default_factory=list
    )
    ready_child_labels: list[str] = field(default_factory=list)
    missing_child_labels: list[str] = field(default_factory=list)

    immediate_child_only: bool = True
    no_skipped_levels: bool = True

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _metadata(node: Any) -> dict[str, Any]:
    raw = getattr(node, "metadata", {}) or {}

    if isinstance(raw, dict):
        return raw

    return {}


def _parse_iso(value: Any) -> Optional[datetime]:
    text = _clean_text(value)

    if not text:
        return None

    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def _later_than(left: Any, right: Any) -> bool:
    left_dt = _parse_iso(left)
    right_dt = _parse_iso(right)

    if left_dt is None or right_dt is None:
        return False

    return left_dt > right_dt


def _latest_parent_artifact_payload(node: Any) -> dict[str, Any]:
    metadata = _metadata(node)

    latest_payload = metadata.get(PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY)

    if isinstance(latest_payload, dict) and _clean_text(
        latest_payload.get("artifact_id", "")
    ):
        return latest_payload

    payloads = metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

    if not isinstance(payloads, list):
        return {}

    for payload in reversed(payloads):
        if isinstance(payload, dict) and _clean_text(payload.get("artifact_id", "")):
            return payload

    return {}


def _parent_artifact_available(node: Any) -> bool:
    return bool(_latest_parent_artifact_payload(node))


def _parent_artifact_id(node: Any) -> str:
    return _clean_text(_latest_parent_artifact_payload(node).get("artifact_id", ""))


def _parent_artifact_title(node: Any) -> str:
    return _clean_text(_latest_parent_artifact_payload(node).get("title", ""))


def _parent_artifact_timestamp(node: Any) -> str:
    payload = _latest_parent_artifact_payload(node)

    attached_at = _clean_text(payload.get("attached_at", ""))

    if attached_at:
        return attached_at

    artifact = payload.get("artifact", {})

    if isinstance(artifact, dict):
        return _clean_text(artifact.get("created_at", ""))

    return ""


def _accepted_upward_source_payload(node: Any) -> dict[str, Any]:
    source = _metadata(node).get(UPWARD_OUTPUT_SOURCE_METADATA_KEY)

    if isinstance(source, dict):
        return source

    return {}


def _accepted_child_output_available(node: Any) -> bool:
    source = _accepted_upward_source_payload(node)

    source_kind = _clean_text(source.get("source_kind", ""))
    acceptance_status = _clean_text(source.get("acceptance_status", ""))
    synthesis_ready = bool(source.get("synthesis_ready", False))

    return (
        source_kind == "accepted_child_output_source"
        and acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        and synthesis_ready
    )


def _accepted_child_output_ref(node: Any) -> str:
    source = _accepted_upward_source_payload(node)

    return _clean_text(
        source.get("child_output_source_id", "")
        or source.get("source_id", "")
    )


def _accepted_child_output_timestamp(node: Any) -> str:
    source = _accepted_upward_source_payload(node)

    return (
        _clean_text(source.get("accepted_at", ""))
        or _clean_text(source.get("created_at", ""))
        or _clean_text(source.get("bridged_at", ""))
    )


def _child_state_for_level_synthesis(
    *,
    tree: Any,
    child_node: Any,
) -> LevelSynthesisImmediateChildState:
    child_id = _clean_text(getattr(child_node, "objective_node_id", ""))
    child_label = _clean_text(getattr(child_node, "label", "")) or child_id
    child_depth = int(getattr(child_node, "depth", 0) or 0)

    child_nodes = list(tree.get_children(child_id))
    child_has_immediate_children = bool(child_nodes)

    accepted_output_available = _accepted_child_output_available(child_node)
    parent_artifact_available = _parent_artifact_available(child_node)

    # V5.14.1 rule:
    # If the immediate child itself has an accepted upward output source,
    # that source is valid input for synthesizing the selected parent.
    #
    # This matters for the demo tree because some child-objective nodes may
    # carry display-only leaf candidates beneath them. Those visual children
    # should not force every child objective to become a separate parent
    # synthesis node before its owning workstream can synthesize it.
    if accepted_output_available:
        return LevelSynthesisImmediateChildState(
            child_objective_node_id=child_id,
            child_label=child_label,
            child_depth=child_depth,
            child_has_immediate_children=child_has_immediate_children,
            accepted_child_output_available=True,
            parent_synthesis_artifact_available=parent_artifact_available,
            immediate_source_ready=True,
            immediate_source_kind="accepted_child_output_source",
            immediate_source_ref=_accepted_child_output_ref(child_node),
            latest_source_timestamp=_accepted_child_output_timestamp(child_node),
        )

    # If the immediate child has its own children but no accepted direct output,
    # then it must have synthesized those children into its own parent artifact
    # before the selected parent/root may consume it.
    if child_has_immediate_children:
        if parent_artifact_available:
            return LevelSynthesisImmediateChildState(
                child_objective_node_id=child_id,
                child_label=child_label,
                child_depth=child_depth,
                child_has_immediate_children=True,
                accepted_child_output_available=False,
                parent_synthesis_artifact_available=True,
                immediate_source_ready=True,
                immediate_source_kind="parent_synthesis_artifact",
                immediate_source_ref=_parent_artifact_id(child_node),
                latest_source_timestamp=_parent_artifact_timestamp(child_node),
            )

        return LevelSynthesisImmediateChildState(
            child_objective_node_id=child_id,
            child_label=child_label,
            child_depth=child_depth,
            child_has_immediate_children=True,
            accepted_child_output_available=False,
            parent_synthesis_artifact_available=False,
            immediate_source_ready=False,
            immediate_source_kind="missing_parent_synthesis_artifact",
            immediate_source_ref="",
            blocking_reason="unsynthesized_intermediate_child",
            warning_flags=[
                "child_has_descendants_but_no_parent_synthesis_artifact",
            ],
        )

    return LevelSynthesisImmediateChildState(
        child_objective_node_id=child_id,
        child_label=child_label,
        child_depth=child_depth,
        child_has_immediate_children=False,
        accepted_child_output_available=False,
        parent_synthesis_artifact_available=parent_artifact_available,
        immediate_source_ready=False,
        immediate_source_kind="missing_accepted_child_output",
        immediate_source_ref="",
        blocking_reason="missing_accepted_child_output",
    )

def build_level_synthesis_readiness_report(
    *,
    tree: Any,
    objective_node_id: str,
) -> LevelSynthesisReadinessReport:
    cleaned_node_id = _clean_text(objective_node_id)

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if tree is None or not getattr(tree, "nodes_by_id", None):
        blocking_flags.append("missing_objective_tree")

    if not cleaned_node_id:
        blocking_flags.append("missing_objective_node_id")

    if blocking_flags:
        return LevelSynthesisReadinessReport(
            version=LEVEL_SYNTHESIS_READINESS_VERSION,
            built=False,
            objective_node_id=cleaned_node_id,
            objective_label="",
            objective_depth=0,
            synthesis_status=LEVEL_SYNTHESIS_STATUS_BLOCKED,
            upward_ready=False,
            immediate_child_count=0,
            ready_immediate_child_count=0,
            missing_immediate_child_count=0,
            selected_parent_artifact_available=False,
            message="Level synthesis readiness could not be built.",
            blocking_flags=blocking_flags,
        )

    if cleaned_node_id not in getattr(tree, "nodes_by_id", {}):
        return LevelSynthesisReadinessReport(
            version=LEVEL_SYNTHESIS_READINESS_VERSION,
            built=False,
            objective_node_id=cleaned_node_id,
            objective_label="",
            objective_depth=0,
            synthesis_status=LEVEL_SYNTHESIS_STATUS_BLOCKED,
            upward_ready=False,
            immediate_child_count=0,
            ready_immediate_child_count=0,
            missing_immediate_child_count=0,
            selected_parent_artifact_available=False,
            message="Level synthesis readiness could not be built: node missing.",
            blocking_flags=["objective_node_missing"],
        )

    node = tree.get_node(cleaned_node_id)
    node_label = _clean_text(getattr(node, "label", "")) or cleaned_node_id
    node_depth = int(getattr(node, "depth", 0) or 0)

    immediate_children = list(tree.get_children(cleaned_node_id))

    if not immediate_children:
        return LevelSynthesisReadinessReport(
            version=LEVEL_SYNTHESIS_READINESS_VERSION,
            built=True,
            objective_node_id=cleaned_node_id,
            objective_label=node_label,
            objective_depth=node_depth,
            synthesis_status=LEVEL_SYNTHESIS_STATUS_LEAF_NODE,
            upward_ready=False,
            immediate_child_count=0,
            ready_immediate_child_count=0,
            missing_immediate_child_count=0,
            selected_parent_artifact_available=False,
            immediate_child_only=True,
            no_skipped_levels=True,
            message=(
                f"{node_label} is a leaf node for V5.14.1 purposes; "
                "parent/workstream synthesis readiness applies to non-leaf nodes."
            ),
        )

    child_states = [
        _child_state_for_level_synthesis(
            tree=tree,
            child_node=child_node,
        )
        for child_node in immediate_children
    ]

    ready_states = [
        state for state in child_states if state.immediate_source_ready
    ]
    missing_states = [
        state for state in child_states if not state.immediate_source_ready
    ]

    for state in missing_states:
        if state.blocking_reason:
            blocking_flags.append(f"{state.blocking_reason}:{state.child_label}")

        if state.child_has_immediate_children and not state.parent_synthesis_artifact_available:
            blocking_flags.append(f"skipped_level_blocked:{state.child_label}")

    selected_parent_artifact_available = _parent_artifact_available(node)
    selected_parent_artifact_id = _parent_artifact_id(node)
    selected_parent_artifact_title = _parent_artifact_title(node)
    selected_parent_artifact_timestamp = _parent_artifact_timestamp(node)

    stale_child_labels: list[str] = []

    if selected_parent_artifact_available and selected_parent_artifact_timestamp:
        for state in ready_states:
            if _later_than(state.latest_source_timestamp, selected_parent_artifact_timestamp):
                stale_child_labels.append(state.child_label)

    if stale_child_labels:
        warning_flags.append(
            "parent_synthesis_artifact_stale_after_child_source_change"
        )
        blocking_flags.append(
            "parent_synthesis_stale_after_child_change:"
            + ", ".join(stale_child_labels)
        )

    if missing_states:
        synthesis_status = LEVEL_SYNTHESIS_STATUS_CHILDREN_MISSING
        upward_ready = False
        message = (
            f"{node_label} is not upward-ready: "
            f"{len(ready_states)}/{len(child_states)} immediate child source(s) ready; "
            f"missing={', '.join(state.child_label for state in missing_states)}."
        )
    elif not selected_parent_artifact_available:
        synthesis_status = LEVEL_SYNTHESIS_STATUS_CHILDREN_READY_PARENT_UNSYNTHESIZED
        upward_ready = False
        message = (
            f"{node_label} has ready immediate child source(s), but its own "
            "parent/workstream synthesis artifact is missing."
        )
        blocking_flags.append("selected_parent_synthesis_artifact_missing")
    elif stale_child_labels:
        synthesis_status = LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_STALE
        upward_ready = False
        message = (
            f"{node_label} has a parent/workstream synthesis artifact, but it "
            "is stale after newer immediate child source changes."
        )
    else:
        synthesis_status = LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY
        upward_ready = True
        message = (
            f"{node_label} is upward-ready: all immediate child source(s) are "
            "ready and a current parent/workstream synthesis artifact is attached."
        )

    no_skipped_levels = not any(
        state.blocking_reason == "unsynthesized_intermediate_child"
        for state in child_states
    )

    return LevelSynthesisReadinessReport(
        version=LEVEL_SYNTHESIS_READINESS_VERSION,
        built=True,
        objective_node_id=cleaned_node_id,
        objective_label=node_label,
        objective_depth=node_depth,
        synthesis_status=synthesis_status,
        upward_ready=upward_ready,
        immediate_child_count=len(child_states),
        ready_immediate_child_count=len(ready_states),
        missing_immediate_child_count=len(missing_states),
        selected_parent_artifact_available=selected_parent_artifact_available,
        selected_parent_artifact_id=selected_parent_artifact_id,
        selected_parent_artifact_title=selected_parent_artifact_title,
        selected_parent_artifact_timestamp=selected_parent_artifact_timestamp,
        immediate_child_states=child_states,
        ready_child_labels=[state.child_label for state in ready_states],
        missing_child_labels=[state.child_label for state in missing_states],
        immediate_child_only=True,
        no_skipped_levels=no_skipped_levels,
        message=message,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_no_skipped_synthesis_levels(
    report: LevelSynthesisReadinessReport,
) -> bool:
    """
    Validate only the V5.14 no-skipped-level rule.

    This is intentionally narrower than "upward_ready".

    A node can pass no-skipped-level validation while still being blocked
    because its own parent/workstream synthesis artifact has not been created
    yet. That is the expected
    children_ready_parent_unsynthesized state.
    """

    if not report.built:
        return False

    if not report.immediate_child_only:
        return False

    if not report.no_skipped_levels:
        return False

    return not any(
        flag.startswith("skipped_level_blocked:")
        for flag in report.blocking_flags
    )

# ============================================================
# PROJECT CRANKSHAFT V5.14.2
# IMMEDIATE CHILD SOURCE GATHERER
# ============================================================
#
# Purpose:
# - Gather only immediate child sources for a selected ObjectiveTree node.
# - Accept either:
#   1. accepted child output source from an immediate child, or
#   2. parent/workstream synthesis artifact from an immediate child.
# - Reject raw descendant flattening by construction.
# - Preserve source refs, source kind, child identity, and no-skipped-level
#   readiness context.
#
# Boundary:
# - Does not generate artifacts.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not call AI.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not capture review questions.
# - Does not traverse descendants as synthesis inputs.


LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION = (
    "v5_14_2_immediate_child_source_gatherer"
)

LEVEL_SYNTHESIS_GATHER_STATUS_READY = "ready_immediate_child_sources"
LEVEL_SYNTHESIS_GATHER_STATUS_PARTIAL = "partial_immediate_child_sources"
LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED = "blocked_immediate_child_sources"


@dataclass(frozen=True)
class LevelSynthesisGatheredImmediateChildSource:
    source_ref: str
    source_kind: str

    child_objective_node_id: str
    child_label: str
    child_depth: int

    source_title: str = ""
    source_summary: str = ""
    source_timestamp: str = ""

    accepted_facts: list[str] = field(default_factory=list)
    source_child_packet_refs: list[str] = field(default_factory=list)

    source_is_immediate_child: bool = True
    raw_descendant_source: bool = False

    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class LevelSynthesisImmediateChildSourceGatherResult:
    version: str
    built: bool
    status: str

    objective_node_id: str
    objective_label: str
    objective_depth: int

    source_count: int
    expected_immediate_child_count: int
    missing_immediate_child_count: int

    gathered_sources: list[LevelSynthesisGatheredImmediateChildSource] = field(
        default_factory=list
    )
    missing_child_labels: list[str] = field(default_factory=list)

    readiness_report: Optional[LevelSynthesisReadinessReport] = None

    immediate_child_only: bool = True
    raw_descendant_flattening_rejected: bool = True
    no_skipped_levels: bool = True

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)

        if self.readiness_report is not None:
            data["readiness_report"] = self.readiness_report.to_dict()

        return data


def _source_payload_text(payload: dict[str, Any], key: str) -> str:
    direct = _clean_text(payload.get(key, ""))

    if direct:
        return direct

    artifact = payload.get("artifact", {})

    if isinstance(artifact, dict):
        return _clean_text(artifact.get(key, ""))

    return ""


def _source_payload_string_list(payload: dict[str, Any], key: str) -> list[str]:
    values = payload.get(key, None)

    if values is None:
        artifact = payload.get("artifact", {})

        if isinstance(artifact, dict):
            values = artifact.get(key, None)

    if not isinstance(values, list):
        return []

    cleaned: list[str] = []

    for value in values:
        text = _clean_text(value)

        if text:
            cleaned.append(text)

    return cleaned


def _gathered_source_from_child_state(
    *,
    tree: Any,
    state: LevelSynthesisImmediateChildState,
) -> Optional[LevelSynthesisGatheredImmediateChildSource]:
    if not state.immediate_source_ready:
        return None

    if state.child_objective_node_id not in getattr(tree, "nodes_by_id", {}):
        return None

    child_node = tree.get_node(state.child_objective_node_id)

    if state.immediate_source_kind == "accepted_child_output_source":
        payload = _accepted_upward_source_payload(child_node)

        return LevelSynthesisGatheredImmediateChildSource(
            source_ref=state.immediate_source_ref,
            source_kind=state.immediate_source_kind,
            child_objective_node_id=state.child_objective_node_id,
            child_label=state.child_label,
            child_depth=state.child_depth,
            source_title=(
                _source_payload_text(payload, "title")
                or f"{state.child_label} Accepted Child Output"
            ),
            source_summary=(
                _source_payload_text(payload, "parent_ready_summary")
                or _source_payload_text(payload, "accepted_output_summary")
                or _source_payload_text(payload, "summary")
            ),
            source_timestamp=state.latest_source_timestamp,
            accepted_facts=_source_payload_string_list(payload, "accepted_facts"),
            source_child_packet_refs=[
                state.immediate_source_ref,
            ],
            metadata={
                "source": LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION,
                "accepted_output_payload_keys": sorted(payload.keys()),
            },
        )

    if state.immediate_source_kind == "parent_synthesis_artifact":
        payload = _latest_parent_artifact_payload(child_node)

        return LevelSynthesisGatheredImmediateChildSource(
            source_ref=state.immediate_source_ref,
            source_kind=state.immediate_source_kind,
            child_objective_node_id=state.child_objective_node_id,
            child_label=state.child_label,
            child_depth=state.child_depth,
            source_title=(
                _source_payload_text(payload, "title")
                or f"{state.child_label} Parent Synthesis Artifact"
            ),
            source_summary=(
                _source_payload_text(payload, "integrated_summary")
                or _source_payload_text(payload, "summary")
            ),
            source_timestamp=state.latest_source_timestamp,
            accepted_facts=_source_payload_string_list(payload, "accepted_facts"),
            source_child_packet_refs=_source_payload_string_list(
                payload,
                "source_child_packet_refs",
            ),
            metadata={
                "source": LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION,
                "parent_artifact_payload_keys": sorted(payload.keys()),
            },
        )

    return None


def build_immediate_child_source_gather_result(
    *,
    tree: Any,
    objective_node_id: str,
) -> LevelSynthesisImmediateChildSourceGatherResult:
    readiness = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=objective_node_id,
    )

    if not readiness.built:
        return LevelSynthesisImmediateChildSourceGatherResult(
            version=LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION,
            built=False,
            status=LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED,
            objective_node_id=_clean_text(objective_node_id),
            objective_label="",
            objective_depth=0,
            source_count=0,
            expected_immediate_child_count=0,
            missing_immediate_child_count=0,
            readiness_report=readiness,
            immediate_child_only=True,
            raw_descendant_flattening_rejected=True,
            no_skipped_levels=False,
            message="Immediate child source gather could not be built.",
            blocking_flags=list(readiness.blocking_flags),
        )

    gathered_sources = [
        source
        for source in (
            _gathered_source_from_child_state(
                tree=tree,
                state=state,
            )
            for state in readiness.immediate_child_states
        )
        if source is not None
    ]

    # V5.14.2 gatherer only cares whether immediate child sources can be
    # gathered. The selected node missing its own parent/workstream artifact is
    # expected when this gatherer is being used to build that artifact.
    blocking_flags = [
        flag
        for flag in readiness.blocking_flags
        if flag != "selected_parent_synthesis_artifact_missing"
        and not flag.startswith("parent_synthesis_stale_after_child_change:")
    ]
    warning_flags = list(readiness.warning_flags)
    if not readiness.no_skipped_levels:
        if "raw_descendant_flattening_rejected" not in blocking_flags:
            blocking_flags.append("raw_descendant_flattening_rejected")

    if readiness.missing_immediate_child_count > 0:
        status = LEVEL_SYNTHESIS_GATHER_STATUS_BLOCKED
    elif len(gathered_sources) < readiness.immediate_child_count:
        status = LEVEL_SYNTHESIS_GATHER_STATUS_PARTIAL
    else:
        status = LEVEL_SYNTHESIS_GATHER_STATUS_READY

    if status == LEVEL_SYNTHESIS_GATHER_STATUS_READY:
        message = (
            f"Gathered {len(gathered_sources)} immediate child source(s) for "
            f"{readiness.objective_label}. Raw descendant flattening was not used."
        )
    else:
        message = (
            f"Immediate child source gather for {readiness.objective_label} is "
            f"not ready: {len(gathered_sources)}/"
            f"{readiness.immediate_child_count} immediate source(s) gathered."
        )

    return LevelSynthesisImmediateChildSourceGatherResult(
        version=LEVEL_SYNTHESIS_IMMEDIATE_CHILD_SOURCE_GATHER_VERSION,
        built=True,
        status=status,
        objective_node_id=readiness.objective_node_id,
        objective_label=readiness.objective_label,
        objective_depth=readiness.objective_depth,
        source_count=len(gathered_sources),
        expected_immediate_child_count=readiness.immediate_child_count,
        missing_immediate_child_count=readiness.missing_immediate_child_count,
        gathered_sources=gathered_sources,
        missing_child_labels=list(readiness.missing_child_labels),
        readiness_report=readiness,
        immediate_child_only=True,
        raw_descendant_flattening_rejected=True,
        no_skipped_levels=readiness.no_skipped_levels,
        message=message,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_immediate_child_source_gather_result(
    result: LevelSynthesisImmediateChildSourceGatherResult | None,
) -> str:
    lines = [
        "V5.14.2 IMMEDIATE CHILD SOURCE GATHER",
        "======================================",
    ]

    if result is None:
        lines.append("No immediate child source gather result has been built yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {result.version}",
            f"Built: {result.built}",
            f"Node: {result.objective_label}",
            f"Node ID: {result.objective_node_id}",
            f"Depth: {result.objective_depth}",
            f"Status: {result.status}",
            f"Immediate Child Only: {result.immediate_child_only}",
            (
                "Raw Descendant Flattening Rejected: "
                f"{result.raw_descendant_flattening_rejected}"
            ),
            f"No Skipped Levels: {result.no_skipped_levels}",
            "",
            f"Message: {result.message}",
            "",
            (
                "Sources Gathered: "
                f"{result.source_count}/"
                f"{result.expected_immediate_child_count}"
            ),
            "",
            "GATHERED SOURCES",
            "----------------",
        ]
    )

    if not result.gathered_sources:
        lines.append("- none")
    else:
        for source in result.gathered_sources:
            lines.append(
                f"- {source.child_label}: "
                f"source_kind={source.source_kind}; "
                f"source_ref={source.source_ref}"
            )

            if source.source_title:
                lines.append(f"  Title: {source.source_title}")

            if source.source_summary:
                lines.append(f"  Summary: {source.source_summary}")

    lines.extend(
        [
            "",
            (
                "Missing Immediate Children: "
                + (
                    ", ".join(result.missing_child_labels)
                    if result.missing_child_labels
                    else "none"
                )
            ),
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)

def format_level_synthesis_readiness_report(
    report: LevelSynthesisReadinessReport | None,
) -> str:
    lines = [
        "V5.14.1 LEVEL-BY-LEVEL SYNTHESIS READINESS",
        "================================================",
    ]

    if report is None:
        lines.append("No level-synthesis readiness report has been built yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {report.version}",
            f"Built: {report.built}",
            f"Node: {report.objective_label}",
            f"Node ID: {report.objective_node_id}",
            f"Depth: {report.objective_depth}",
            f"Status: {report.synthesis_status}",
            f"Upward Ready: {report.upward_ready}",
            f"Immediate Child Only: {report.immediate_child_only}",
            f"No Skipped Levels: {report.no_skipped_levels}",
            "",
            f"Message: {report.message}",
            "",
            (
                "Immediate Child Sources Ready: "
                f"{report.ready_immediate_child_count}/"
                f"{report.immediate_child_count}"
            ),
            (
                "Selected Parent Artifact: "
                + (
                    f"{report.selected_parent_artifact_title} "
                    f"({report.selected_parent_artifact_id})"
                    if report.selected_parent_artifact_available
                    else "missing"
                )
            ),
            "",
            "IMMEDIATE CHILD STATES",
            "----------------------",
        ]
    )

    if not report.immediate_child_states:
        lines.append("- none")
    else:
        for state in report.immediate_child_states:
            marker = "READY" if state.immediate_source_ready else "MISSING"
            lines.append(
                f"- [{marker}] {state.child_label}: "
                f"source_kind={state.immediate_source_kind}; "
                f"source_ref={state.immediate_source_ref or '(none)'}"
            )

            if state.blocking_reason:
                lines.append(f"  Blocking: {state.blocking_reason}")

            if state.warning_flags:
                lines.append(f"  Warnings: {', '.join(state.warning_flags)}")

    lines.extend(
        [
            "",
            f"Warnings: {report.warning_flags or 'none'}",
            f"Blocking: {report.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)

# ============================================================
# PROJECT CRANKSHAFT V5.14.3
# PARENT / WORKSTREAM SYNTHESIS ARTIFACT BUILDER
# ============================================================
#
# Purpose:
# - Deterministically build a real parent/workstream synthesis artifact from
#   V5.14.2 immediate child sources.
# - Preserve relationship structure among immediate children.
# - Preserve parent-level decisions and no-skipped-level provenance.
# - Produce a normal ParentSynthesisArtifact without attaching it.
#
# Boundary:
# - Does not call AI.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not capture review questions.
# - Does not auto-approve output.
# - Does not traverse raw descendants.


LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION = (
    "v5_14_3_parent_workstream_synthesis_artifact_builder"
)

LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT = (
    "parent_workstream_synthesis_artifact_built"
)
LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BLOCKED = (
    "parent_workstream_synthesis_artifact_blocked"
)


@dataclass(frozen=True)
class LevelSynthesisParentArtifactBuildResult:
    version: str
    built: bool
    status: str

    objective_node_id: str
    objective_label: str
    objective_depth: int

    source_count: int
    source_labels: list[str] = field(default_factory=list)
    source_refs: list[str] = field(default_factory=list)

    artifact: Optional[ParentSynthesisArtifact] = None
    gather_result: Optional[LevelSynthesisImmediateChildSourceGatherResult] = None

    immediate_child_only: bool = True
    raw_descendant_flattening_rejected: bool = True
    no_skipped_levels: bool = True
    attached_to_objective_tree: bool = False
    requires_operator_approval: bool = True

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)

        if self.artifact is not None:
            data["artifact"] = self.artifact.to_dict()

        if self.gather_result is not None:
            data["gather_result"] = self.gather_result.to_dict()

        return data


def _utc_now_iso() -> str:
    return datetime.utcnow().isoformat() + "+00:00"


def _make_level_synthesis_artifact_id(objective_node_id: str) -> str:
    cleaned = _clean_text(objective_node_id).replace(" ", "_")

    if not cleaned:
        cleaned = "unknown_node"

    timestamp = (
        _utc_now_iso()
        .replace("+00:00", "")
        .replace("-", "")
        .replace(":", "")
        .replace(".", "_")
    )

    return f"level_synthesis_artifact_{cleaned}_{timestamp}"


def _dedupe_clean_strings(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()

    for value in values:
        text = _clean_text(value)

        if not text:
            continue

        if text in seen:
            continue

        seen.add(text)
        result.append(text)

    return result


def _relationship_structure_lines(
    *,
    parent_label: str,
    sources: list[LevelSynthesisGatheredImmediateChildSource],
) -> list[str]:
    labels = [source.child_label for source in sources]

    lines = [
        "Relationship / interaction structure among immediate children:",
        (
            f"- {parent_label} integrates only its immediate children: "
            f"{', '.join(labels)}."
        ),
        (
            "- These sources are treated as sibling inputs to one parent "
            "objective, not as raw descendants flattened upward."
        ),
    ]

    normalized_labels = {
        " ".join(label.lower().split())
        for label in labels
    }

    if {
        "protagonist",
        "antagonist / opposition",
        "supporting cast",
    }.issubset(normalized_labels):
        lines.extend(
            [
                (
                    "- Character-system relationship: the protagonist supplies "
                    "the central desire/pressure point; the antagonist/opposition "
                    "defines the resisting force; the supporting cast shapes, "
                    "mirrors, complicates, or relieves that pressure."
                ),
                (
                    "- Parent-level synthesis decision: character logic should "
                    "be evaluated as an interaction system, not as three isolated "
                    "profiles."
                ),
            ]
        )
    else:
        lines.extend(
            [
                (
                    "- Parent-level relationship rule: each immediate child is "
                    "interpreted by how it constrains, supports, sequences, or "
                    "clarifies the other immediate children."
                ),
                (
                    "- Parent-level synthesis decision: the selected parent now "
                    "owns an integrated artifact that can be submitted upward as "
                    "one synthesized unit."
                ),
            ]
        )

    return lines


def _integrated_artifact_text(
    *,
    parent_label: str,
    parent_description: str,
    sources: list[LevelSynthesisGatheredImmediateChildSource],
    synthesis_notes: str = "",
) -> str:
    lines = [
        f"{parent_label} synthesized artifact",
        "",
        "Parent objective answered:",
        (
            parent_description
            if parent_description
            else (
                f"Integrate the immediate child outputs/artifacts of "
                f"{parent_label} into one parent-level synthesis artifact."
            )
        ),
        "",
        "Immediate child sources consumed:",
    ]

    for source in sources:
        lines.append(
            f"- {source.child_label} [{source.source_kind}] "
            f"{source.source_ref}"
        )

        if source.source_summary:
            lines.append(f"  Summary used: {source.source_summary}")

    lines.extend(
        [
            "",
            *_relationship_structure_lines(
                parent_label=parent_label,
                sources=sources,
            ),
            "",
            "New parent-level decisions created by synthesis:",
            (
                "- The selected parent/workstream is now represented by a "
                "single synthesized artifact for upward submission."
            ),
            (
                "- Higher/root synthesis should consume this parent artifact "
                "instead of reaching through to raw descendants."
            ),
            "",
            "No-skipped-level provenance:",
            "- Inputs were gathered through the V5.14.2 immediate-child source gatherer.",
            "- Raw descendant flattening was rejected.",
            "- Source list contains immediate child sources only.",
        ]
    )

    if synthesis_notes:
        lines.extend(
            [
                "",
                "Operator / synthesis notes:",
                synthesis_notes,
            ]
        )

    return "\n".join(lines).strip()


def _accepted_facts_from_sources(
    sources: list[LevelSynthesisGatheredImmediateChildSource],
) -> list[str]:
    facts: list[str] = []

    for source in sources:
        facts.append(
            f"{source.child_label} contributed {source.source_kind}: "
            f"{source.source_ref}"
        )
        facts.extend(source.accepted_facts)

    return _dedupe_clean_strings(facts)


def _source_refs_from_sources(
    sources: list[LevelSynthesisGatheredImmediateChildSource],
) -> list[str]:
    refs: list[str] = []

    for source in sources:
        refs.append(source.source_ref)
        refs.extend(source.source_child_packet_refs)

    return _dedupe_clean_strings(refs)


def build_parent_workstream_synthesis_artifact_from_immediate_sources(
    *,
    tree: Any,
    objective_node_id: str,
    artifact_id: Optional[str] = None,
    operator_approval_ref: Optional[str] = None,
    provider_run_ref: Optional[str] = None,
    created_at: Optional[str] = None,
    synthesis_notes: str = "",
) -> LevelSynthesisParentArtifactBuildResult:
    gather = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=objective_node_id,
    )

    if (
        not gather.built
        or gather.status != LEVEL_SYNTHESIS_GATHER_STATUS_READY
        or not gather.no_skipped_levels
    ):
        blocking_flags = list(gather.blocking_flags)

        if gather.status != LEVEL_SYNTHESIS_GATHER_STATUS_READY:
            blocking_flags.append("immediate_child_sources_not_ready")

        if not gather.no_skipped_levels:
            blocking_flags.append("skipped_level_sources_blocked")

        return LevelSynthesisParentArtifactBuildResult(
            version=LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
            built=False,
            status=LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BLOCKED,
            objective_node_id=gather.objective_node_id,
            objective_label=gather.objective_label,
            objective_depth=gather.objective_depth,
            source_count=gather.source_count,
            source_labels=[
                source.child_label for source in gather.gathered_sources
            ],
            source_refs=[
                source.source_ref for source in gather.gathered_sources
            ],
            artifact=None,
            gather_result=gather,
            immediate_child_only=True,
            raw_descendant_flattening_rejected=True,
            no_skipped_levels=gather.no_skipped_levels,
            attached_to_objective_tree=False,
            requires_operator_approval=True,
            message=(
                "Cannot build parent/workstream synthesis artifact because "
                "immediate child sources are not fully ready."
            ),
            warning_flags=list(gather.warning_flags),
            blocking_flags=_dedupe_clean_strings(blocking_flags),
        )

    if objective_node_id not in getattr(tree, "nodes_by_id", {}):
        return LevelSynthesisParentArtifactBuildResult(
            version=LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
            built=False,
            status=LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BLOCKED,
            objective_node_id=_clean_text(objective_node_id),
            objective_label="",
            objective_depth=0,
            source_count=0,
            artifact=None,
            gather_result=gather,
            immediate_child_only=True,
            raw_descendant_flattening_rejected=True,
            no_skipped_levels=False,
            attached_to_objective_tree=False,
            requires_operator_approval=True,
            message="Cannot build parent/workstream synthesis artifact: node missing.",
            blocking_flags=["objective_node_missing"],
        )

    node = tree.get_node(objective_node_id)
    node_label = _clean_text(getattr(node, "label", "")) or _clean_text(objective_node_id)
    node_description = _clean_text(getattr(node, "description", ""))

    built_at = _clean_text(created_at) or _utc_now_iso()
    cleaned_artifact_id = (
        _clean_text(artifact_id)
        or _make_level_synthesis_artifact_id(objective_node_id)
    )

    source_labels = [
        source.child_label
        for source in gather.gathered_sources
    ]
    source_refs = [
        source.source_ref
        for source in gather.gathered_sources
    ]

    integrated_text = _integrated_artifact_text(
        parent_label=node_label,
        parent_description=node_description,
        sources=gather.gathered_sources,
        synthesis_notes=synthesis_notes,
    )

    artifact = ParentSynthesisArtifact(
        artifact_id=cleaned_artifact_id,
        owner_objective_node_id=objective_node_id,
        artifact_type="V5.14 Parent/Workstream Synthesis Artifact",
        title=f"{node_label} — Parent/Workstream Synthesis Artifact",
        integrated_summary=integrated_text,
        accepted_facts=_accepted_facts_from_sources(gather.gathered_sources),
        resolved_conflicts=[],
        unresolved_questions=[],
        revision_requests=[],
        recommended_next_actions=[
            "Review this parent/workstream synthesis artifact.",
            "Approve and attach it to the selected ObjectiveTree node.",
            "Submit the attached parent artifact upward as the next level's immediate source.",
        ],
        source_child_packet_refs=_source_refs_from_sources(gather.gathered_sources),
        operator_approval_ref=_clean_text(operator_approval_ref),
        created_at=built_at,
        provider_run_ref=(
            _clean_text(provider_run_ref)
            or LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION
        ),
        metadata={
            "level_synthesis_version": LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
            "source_gather_version": gather.version,
            "source_readiness_version": (
                gather.readiness_report.version
                if gather.readiness_report is not None
                else ""
            ),
            "source_gather_status": gather.status,
            "immediate_child_only": True,
            "raw_descendant_flattening_rejected": True,
            "no_skipped_levels": gather.no_skipped_levels,
            "source_count": gather.source_count,
            "source_labels": list(source_labels),
            "source_refs": list(source_refs),
            "source_kinds": [
                source.source_kind for source in gather.gathered_sources
            ],
            "relationship_structure_present": True,
            "parent_level_decisions_present": True,
            "ready_for_upward_submission_after_operator_attachment": True,
            "draft_only": True,
            "attached_to_objective_tree": False,
            "requires_operator_approval": True,
        },
    )

    return LevelSynthesisParentArtifactBuildResult(
        version=LEVEL_SYNTHESIS_PARENT_ARTIFACT_BUILDER_VERSION,
        built=True,
        status=LEVEL_SYNTHESIS_PARENT_ARTIFACT_STATUS_BUILT,
        objective_node_id=objective_node_id,
        objective_label=node_label,
        objective_depth=gather.objective_depth,
        source_count=gather.source_count,
        source_labels=source_labels,
        source_refs=source_refs,
        artifact=artifact,
        gather_result=gather,
        immediate_child_only=True,
        raw_descendant_flattening_rejected=True,
        no_skipped_levels=True,
        attached_to_objective_tree=False,
        requires_operator_approval=True,
        message=(
            f"Built parent/workstream synthesis artifact for {node_label} "
            f"from {gather.source_count} immediate child source(s)."
        ),
        warning_flags=list(gather.warning_flags),
        blocking_flags=[],
    )


def format_parent_workstream_synthesis_artifact_build_result(
    result: LevelSynthesisParentArtifactBuildResult | None,
) -> str:
    lines = [
        "V5.14.3 PARENT / WORKSTREAM SYNTHESIS ARTIFACT BUILDER",
        "=======================================================",
    ]

    if result is None:
        lines.append("No parent/workstream synthesis artifact build result exists yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {result.version}",
            f"Built: {result.built}",
            f"Status: {result.status}",
            f"Node: {result.objective_label}",
            f"Node ID: {result.objective_node_id}",
            f"Depth: {result.objective_depth}",
            f"Sources: {result.source_count}",
            f"Immediate Child Only: {result.immediate_child_only}",
            (
                "Raw Descendant Flattening Rejected: "
                f"{result.raw_descendant_flattening_rejected}"
            ),
            f"No Skipped Levels: {result.no_skipped_levels}",
            f"Attached To ObjectiveTree: {result.attached_to_objective_tree}",
            f"Requires Operator Approval: {result.requires_operator_approval}",
            "",
            f"Message: {result.message}",
            "",
            "SOURCE LABELS",
            "-------------",
        ]
    )

    if result.source_labels:
        for label in result.source_labels:
            lines.append(f"- {label}")
    else:
        lines.append("- none")

    lines.append("")

    if result.artifact is None:
        lines.append("Artifact: none")
    else:
        lines.extend(
            [
                f"Artifact ID: {result.artifact.artifact_id}",
                f"Artifact Type: {result.artifact.artifact_type}",
                f"Title: {result.artifact.title}",
                "",
                "Integrated Artifact Text:",
                result.artifact.integrated_summary or "(none)",
                "",
                "Source Refs:",
            ]
        )

        if result.artifact.source_child_packet_refs:
            for ref in result.artifact.source_child_packet_refs:
                lines.append(f"- {ref}")
        else:
            lines.append("- none")

    lines.extend(
        [
            "",
            f"Warnings: {result.warning_flags or 'none'}",
            f"Blocking: {result.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)

# ============================================================
# PROJECT CRANKSHAFT V5.14.5
# PARENT SYNTHESIS READINESS / STALENESS DISPLAY
# ============================================================
#
# Purpose:
# - Convert V5.14.1 readiness into compact operator-facing display state.
# - Show children-ready / parent-unsynthesized, parent-ready, stale-after-child-
#   change, missing synthesis levels, and submitted-upward states.
# - Support center-map/card surfaces without adding another button pile.
#
# Boundary:
# - Display only.
# - Does not generate artifacts.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not call AI.
# - Does not capture questions.
# - Does not trigger higher/root synthesis.


LEVEL_SYNTHESIS_DISPLAY_VERSION = (
    "v5_14_5_parent_synthesis_readiness_staleness_display"
)

LEVEL_SYNTHESIS_DISPLAY_STATE_LEAF = "leaf_no_parent_synthesis_display"
LEVEL_SYNTHESIS_DISPLAY_STATE_MISSING_LEVEL = "missing_synthesis_level"
LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING = (
    "children_ready_parent_synthesis_missing"
)
LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_READY = "parent_synthesis_ready"
LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_STALE = "parent_synthesis_stale"
LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD = "submitted_upward_ready"
LEVEL_SYNTHESIS_DISPLAY_STATE_BLOCKED = "blocked"


@dataclass(frozen=True)
class LevelSynthesisDisplayState:
    version: str
    built: bool

    objective_node_id: str
    objective_label: str
    objective_depth: int

    display_state: str
    badge_text: str
    card_line: str
    detail_line: str

    children_ready: bool
    parent_artifact_available: bool
    parent_artifact_stale: bool
    submitted_upward_ready: bool

    immediate_child_count: int = 0
    ready_immediate_child_count: int = 0
    missing_immediate_child_count: int = 0

    readiness_status: str = ""
    source_artifact_id: str = ""
    source_artifact_title: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_level_synthesis_display_state(
    *,
    tree: Any,
    objective_node_id: str,
) -> LevelSynthesisDisplayState:
    readiness = build_level_synthesis_readiness_report(
        tree=tree,
        objective_node_id=objective_node_id,
    )

    if not readiness.built:
        return LevelSynthesisDisplayState(
            version=LEVEL_SYNTHESIS_DISPLAY_VERSION,
            built=False,
            objective_node_id=_clean_text(objective_node_id),
            objective_label="",
            objective_depth=0,
            display_state=LEVEL_SYNTHESIS_DISPLAY_STATE_BLOCKED,
            badge_text="[SYNTHESIS BLOCKED]",
            card_line="Synthesis: blocked",
            detail_line="Level synthesis display could not be built.",
            children_ready=False,
            parent_artifact_available=False,
            parent_artifact_stale=False,
            submitted_upward_ready=False,
            readiness_status=readiness.synthesis_status,
            warning_flags=list(readiness.warning_flags),
            blocking_flags=list(readiness.blocking_flags),
        )

    children_ready = (
        readiness.immediate_child_count > 0
        and readiness.ready_immediate_child_count == readiness.immediate_child_count
        and readiness.missing_immediate_child_count == 0
    )
    parent_artifact_available = readiness.selected_parent_artifact_available
    parent_artifact_stale = (
        readiness.synthesis_status == LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_STALE
    )
    submitted_upward_ready = (
        readiness.synthesis_status == LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY
        and readiness.upward_ready
    )

    if readiness.synthesis_status == LEVEL_SYNTHESIS_STATUS_LEAF_NODE:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_LEAF
        badge_text = "[LEAF]"
        card_line = "Synthesis: leaf / no parent artifact"
        detail_line = (
            f"{readiness.objective_label} is a leaf node for V5.14 display; "
            "parent synthesis display applies to non-leaf nodes."
        )

    elif parent_artifact_stale:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_STALE
        badge_text = "[PARENT STALE]"
        card_line = "Synthesis: stale after child change"
        detail_line = (
            f"{readiness.objective_label} has a parent/workstream artifact, "
            "but a newer immediate child source means it should be rebuilt."
        )

    elif submitted_upward_ready:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_SUBMITTED_UPWARD
        badge_text = "[SUBMITTED UPWARD]"
        card_line = "Synthesis: parent artifact ready upward"
        detail_line = (
            f"{readiness.objective_label} has a current parent/workstream "
            "artifact ready for its parent/root to consume."
        )

    elif readiness.synthesis_status == LEVEL_SYNTHESIS_STATUS_PARENT_SYNTHESIS_READY:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_PARENT_READY
        badge_text = "[PARENT READY]"
        card_line = "Synthesis: parent artifact ready"
        detail_line = (
            f"{readiness.objective_label} has a current parent/workstream "
            "synthesis artifact."
        )

    elif (
        readiness.synthesis_status
        == LEVEL_SYNTHESIS_STATUS_CHILDREN_READY_PARENT_UNSYNTHESIZED
    ):
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_CHILDREN_READY_PARENT_MISSING
        badge_text = "[CHILDREN READY]"
        card_line = "Synthesis: children ready · parent missing"
        detail_line = (
            f"{readiness.objective_label} has ready immediate child sources, "
            "but still needs its own parent/workstream synthesis artifact."
        )

    elif readiness.synthesis_status == LEVEL_SYNTHESIS_STATUS_CHILDREN_MISSING:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_MISSING_LEVEL
        badge_text = "[SYNTHESIS MISSING]"
        card_line = (
            "Synthesis: "
            f"{readiness.ready_immediate_child_count}/"
            f"{readiness.immediate_child_count} immediate sources ready"
        )
        detail_line = (
            f"{readiness.objective_label} is missing immediate child source(s): "
            f"{', '.join(readiness.missing_child_labels) or 'none'}."
        )

    else:
        display_state = LEVEL_SYNTHESIS_DISPLAY_STATE_BLOCKED
        badge_text = "[SYNTHESIS BLOCKED]"
        card_line = f"Synthesis: {readiness.synthesis_status}"
        detail_line = readiness.message

    return LevelSynthesisDisplayState(
        version=LEVEL_SYNTHESIS_DISPLAY_VERSION,
        built=True,
        objective_node_id=readiness.objective_node_id,
        objective_label=readiness.objective_label,
        objective_depth=readiness.objective_depth,
        display_state=display_state,
        badge_text=badge_text,
        card_line=card_line,
        detail_line=detail_line,
        children_ready=children_ready,
        parent_artifact_available=parent_artifact_available,
        parent_artifact_stale=parent_artifact_stale,
        submitted_upward_ready=submitted_upward_ready,
        immediate_child_count=readiness.immediate_child_count,
        ready_immediate_child_count=readiness.ready_immediate_child_count,
        missing_immediate_child_count=readiness.missing_immediate_child_count,
        readiness_status=readiness.synthesis_status,
        source_artifact_id=readiness.selected_parent_artifact_id,
        source_artifact_title=readiness.selected_parent_artifact_title,
        warning_flags=list(readiness.warning_flags),
        blocking_flags=list(readiness.blocking_flags),
    )


def format_level_synthesis_display_state(
    display: LevelSynthesisDisplayState | None,
) -> str:
    lines = [
        "V5.14.5 LEVEL SYNTHESIS DISPLAY STATE",
        "=====================================",
    ]

    if display is None:
        lines.append("No level synthesis display state has been built yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {display.version}",
            f"Built: {display.built}",
            f"Node: {display.objective_label}",
            f"Node ID: {display.objective_node_id}",
            f"Depth: {display.objective_depth}",
            f"Display State: {display.display_state}",
            f"Badge: {display.badge_text}",
            f"Card Line: {display.card_line}",
            f"Detail: {display.detail_line}",
            "",
            f"Children Ready: {display.children_ready}",
            f"Parent Artifact Available: {display.parent_artifact_available}",
            f"Parent Artifact Stale: {display.parent_artifact_stale}",
            f"Submitted Upward Ready: {display.submitted_upward_ready}",
            (
                "Immediate Sources Ready: "
                f"{display.ready_immediate_child_count}/"
                f"{display.immediate_child_count}"
            ),
            f"Readiness Status: {display.readiness_status}",
            f"Source Artifact ID: {display.source_artifact_id or 'none'}",
            f"Warnings: {display.warning_flags or 'none'}",
            f"Blocking: {display.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)
# ============================================================
# PROJECT CRANKSHAFT V5.14.6
# ROOT / HIGHER SYNTHESIS GATE
# ============================================================
#
# Purpose:
# - Gate root/higher synthesis before V5.13 higher packet/root draft plumbing
#   is allowed to run.
# - Require the selected root/higher node to consume immediate child
#   parent/workstream synthesis artifacts only.
# - Block root/higher synthesis when intermediate parent/workstream synthesis
#   is missing.
# - Block root/higher synthesis when raw descendant or accepted child-output
#   sources appear where synthesized parent/workstream artifacts are required.
#
# Boundary:
# - Gate/report only.
# - Does not build the V5.13 higher synthesis packet.
# - Does not generate root artifacts.
# - Does not call AI.
# - Does not attach artifacts.
# - Does not mutate ObjectiveTree.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not capture review questions.
# - Does not perform autonomous traversal.


LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION = (
    "v5_14_6_root_higher_synthesis_gate"
)

LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY = (
    "root_higher_synthesis_ready"
)
LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED = (
    "root_higher_synthesis_blocked"
)


@dataclass(frozen=True)
class LevelSynthesisRootHigherGateReport:
    version: str
    built: bool
    status: str

    root_node_id: str
    root_label: str
    root_depth: int

    ready_for_higher_synthesis: bool
    immediate_child_only: bool
    requires_parent_workstream_artifacts: bool
    raw_descendant_flattening_rejected: bool
    no_skipped_levels: bool

    expected_immediate_child_count: int = 0
    gathered_source_count: int = 0
    missing_immediate_child_count: int = 0

    gathered_source_labels: list[str] = field(default_factory=list)
    gathered_source_refs: list[str] = field(default_factory=list)
    gathered_source_kinds: list[str] = field(default_factory=list)
    missing_child_labels: list[str] = field(default_factory=list)
    rejected_non_parent_artifact_labels: list[str] = field(default_factory=list)
    rejected_non_parent_artifact_kinds: list[str] = field(default_factory=list)

    gather_result: Optional[
        LevelSynthesisImmediateChildSourceGatherResult
    ] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)

        if self.gather_result is not None:
            data["gather_result"] = self.gather_result.to_dict()

        return data


def build_root_higher_synthesis_gate_report(
    *,
    tree: Any,
    root_node_id: Optional[str] = None,
) -> LevelSynthesisRootHigherGateReport:
    """
    Build a V5.14.6 root/higher synthesis gate report.

    This is intentionally stricter than the V5.14.2 immediate child source
    gatherer. A parent/workstream can synthesize accepted child output sources,
    but root/higher synthesis must consume parent/workstream synthesis
    artifacts as its immediate inputs.
    """

    if tree is None or not getattr(tree, "nodes_by_id", None):
        return LevelSynthesisRootHigherGateReport(
            version=LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION,
            built=False,
            status=LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED,
            root_node_id=_clean_text(root_node_id),
            root_label="",
            root_depth=0,
            ready_for_higher_synthesis=False,
            immediate_child_only=True,
            requires_parent_workstream_artifacts=True,
            raw_descendant_flattening_rejected=True,
            no_skipped_levels=False,
            message="Cannot build root/higher synthesis gate: no ObjectiveTree is available.",
            blocking_flags=["missing_objective_tree"],
        )

    selected_root_id = _clean_text(root_node_id)

    if not selected_root_id:
        selected_root_id = _clean_text(getattr(tree, "root_objective_node_id", ""))

    if not selected_root_id or selected_root_id not in tree.nodes_by_id:
        return LevelSynthesisRootHigherGateReport(
            version=LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION,
            built=False,
            status=LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED,
            root_node_id=selected_root_id,
            root_label="",
            root_depth=0,
            ready_for_higher_synthesis=False,
            immediate_child_only=True,
            requires_parent_workstream_artifacts=True,
            raw_descendant_flattening_rejected=True,
            no_skipped_levels=False,
            message="Cannot build root/higher synthesis gate: root node is missing.",
            blocking_flags=["root_objective_node_missing"],
        )

    root_node = tree.get_node(selected_root_id)
    root_label = _clean_text(getattr(root_node, "label", "")) or selected_root_id
    root_depth = int(getattr(root_node, "depth", 0) or 0)

    gather = build_immediate_child_source_gather_result(
        tree=tree,
        objective_node_id=selected_root_id,
    )

    gathered_sources = list(getattr(gather, "gathered_sources", []) or [])
    missing_labels = list(getattr(gather, "missing_child_labels", []) or [])

    rejected_non_parent_sources = [
        source
        for source in gathered_sources
        if source.source_kind != "parent_synthesis_artifact"
    ]

    gathered_labels = [
        source.child_label
        for source in gathered_sources
    ]
    gathered_refs = [
        source.source_ref
        for source in gathered_sources
    ]
    gathered_kinds = [
        source.source_kind
        for source in gathered_sources
    ]

    blocking_flags = list(getattr(gather, "blocking_flags", []) or [])
    warning_flags = list(getattr(gather, "warning_flags", []) or [])

    if not gather.built:
        blocking_flags.append("root_higher_source_gather_not_built")

    if gather.status != LEVEL_SYNTHESIS_GATHER_STATUS_READY:
        blocking_flags.append("root_higher_immediate_child_sources_not_ready")

    if not gather.no_skipped_levels:
        blocking_flags.append("root_higher_skipped_synthesis_level_blocked")

    if rejected_non_parent_sources:
        blocking_flags.append(
            "root_higher_requires_parent_workstream_artifacts"
        )
        blocking_flags.append(
            "root_higher_rejected_accepted_child_output_or_raw_descendant_source"
        )

    if gather.raw_descendant_flattening_rejected is not True:
        blocking_flags.append("raw_descendant_flattening_not_rejected")

    ready = (
        gather.built
        and gather.status == LEVEL_SYNTHESIS_GATHER_STATUS_READY
        and gather.no_skipped_levels
        and not rejected_non_parent_sources
        and not blocking_flags
    )

    status = (
        LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY
        if ready
        else LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_BLOCKED
    )

    if ready:
        message = (
            f"{root_label} is ready for root/higher synthesis: "
            f"{len(gathered_sources)} immediate parent/workstream artifact(s) "
            "are available, and no skipped synthesis levels were detected."
        )
    else:
        message = (
            f"{root_label} is blocked for root/higher synthesis: root/higher "
            "must consume immediate parent/workstream artifacts only."
        )

        if missing_labels:
            message += " Missing synthesized workstream(s): " + ", ".join(
                missing_labels
            ) + "."

        if rejected_non_parent_sources:
            message += " Rejected non-parent-artifact source(s): " + ", ".join(
                source.child_label for source in rejected_non_parent_sources
            ) + "."

    return LevelSynthesisRootHigherGateReport(
        version=LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_VERSION,
        built=True,
        status=status,
        root_node_id=selected_root_id,
        root_label=root_label,
        root_depth=root_depth,
        ready_for_higher_synthesis=ready,
        immediate_child_only=True,
        requires_parent_workstream_artifacts=True,
        raw_descendant_flattening_rejected=True,
        no_skipped_levels=bool(getattr(gather, "no_skipped_levels", False)),
        expected_immediate_child_count=getattr(
            gather,
            "expected_immediate_child_count",
            0,
        ),
        gathered_source_count=len(gathered_sources),
        missing_immediate_child_count=getattr(
            gather,
            "missing_immediate_child_count",
            0,
        ),
        gathered_source_labels=gathered_labels,
        gathered_source_refs=gathered_refs,
        gathered_source_kinds=gathered_kinds,
        missing_child_labels=missing_labels,
        rejected_non_parent_artifact_labels=[
            source.child_label
            for source in rejected_non_parent_sources
        ],
        rejected_non_parent_artifact_kinds=[
            source.source_kind
            for source in rejected_non_parent_sources
        ],
        gather_result=gather,
        message=message,
        warning_flags=_dedupe_clean_strings(warning_flags),
        blocking_flags=_dedupe_clean_strings(blocking_flags),
    )


def validate_root_higher_synthesis_gate(
    report: LevelSynthesisRootHigherGateReport,
) -> bool:
    if report is None:
        return False

    return (
        report.built
        and report.ready_for_higher_synthesis
        and report.status == LEVEL_SYNTHESIS_ROOT_HIGHER_GATE_STATUS_READY
        and report.immediate_child_only
        and report.requires_parent_workstream_artifacts
        and report.raw_descendant_flattening_rejected
        and report.no_skipped_levels
        and not report.rejected_non_parent_artifact_labels
        and not report.blocking_flags
    )


def format_root_higher_synthesis_gate_report(
    report: LevelSynthesisRootHigherGateReport | None,
) -> str:
    lines = [
        "V5.14.6 ROOT / HIGHER SYNTHESIS GATE",
        "====================================",
    ]

    if report is None:
        lines.append("No root/higher synthesis gate report has been built yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {report.version}",
            f"Built: {report.built}",
            f"Status: {report.status}",
            f"Root: {report.root_label}",
            f"Root Node ID: {report.root_node_id}",
            f"Root Depth: {report.root_depth}",
            f"Ready For Higher Synthesis: {report.ready_for_higher_synthesis}",
            f"Immediate Child Only: {report.immediate_child_only}",
            (
                "Requires Parent/Workstream Artifacts: "
                f"{report.requires_parent_workstream_artifacts}"
            ),
            (
                "Raw Descendant Flattening Rejected: "
                f"{report.raw_descendant_flattening_rejected}"
            ),
            f"No Skipped Levels: {report.no_skipped_levels}",
            "",
            f"Message: {report.message}",
            "",
            (
                "Immediate Sources Gathered: "
                f"{report.gathered_source_count}/"
                f"{report.expected_immediate_child_count}"
            ),
            "",
            "GATHERED ROOT/HIGHER SOURCES",
            "----------------------------",
        ]
    )

    if not report.gathered_source_labels:
        lines.append("- none")
    else:
        for label, kind, ref in zip(
            report.gathered_source_labels,
            report.gathered_source_kinds,
            report.gathered_source_refs,
        ):
            lines.append(f"- {label}: {kind} ({ref})")

    lines.extend(
        [
            "",
            (
                "Missing Immediate Children: "
                + (
                    ", ".join(report.missing_child_labels)
                    if report.missing_child_labels
                    else "none"
                )
            ),
            (
                "Rejected Non-Parent Artifact Sources: "
                + (
                    ", ".join(report.rejected_non_parent_artifact_labels)
                    if report.rejected_non_parent_artifact_labels
                    else "none"
                )
            ),
            f"Warnings: {report.warning_flags or 'none'}",
            f"Blocking: {report.blocking_flags or 'none'}",
        ]
    )

    return "\n".join(lines)