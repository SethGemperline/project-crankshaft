from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Optional

from upward_synthesis import (
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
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