from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4


# ============================================================
# PROJECT CRANKSHAFT V5.16.1
# OBJECTIVE AGENT STATE CONTRACT
# ============================================================
#
# Purpose:
# - Define the first persistent ObjectiveAgent state contract.
# - Represent an ObjectiveTree node as a future activatable agent identity.
# - Preserve assignment, role/depth, lifecycle status, cycle history,
#   artifact refs, guidance refs, and future leaf-task refs.
# - Prepare for later registry/node binding, activation cycles, sleep/wake,
#   leaf delegation, and parent-agent synthesis.
#
# Boundary:
# - Contract/state only.
# - No provider calls.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No execution.
# - No leaf-task execution.
# - No parent synthesis.
# - No Judgment routing/control.
# - No UI changes.


OBJECTIVE_AGENT_STATE_CONTRACT_VERSION = (
    "v5_16_1_objective_agent_state_contract"
)

OBJECTIVE_AGENT_METADATA_KEY = "v5_16_objective_agent"

OBJECTIVE_AGENT_STATUS_DORMANT = "dormant"
OBJECTIVE_AGENT_STATUS_ACTIVE = "active"
OBJECTIVE_AGENT_STATUS_READY = "ready"
OBJECTIVE_AGENT_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_STATUS_ERROR = "error"

_ALLOWED_OBJECTIVE_AGENT_STATUSES = {
    OBJECTIVE_AGENT_STATUS_DORMANT,
    OBJECTIVE_AGENT_STATUS_ACTIVE,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_ERROR,
}

OBJECTIVE_AGENT_ROLE_ROOT = "root_agent"
OBJECTIVE_AGENT_ROLE_PARENT = "parent_agent"
OBJECTIVE_AGENT_ROLE_CHILD = "child_agent"
OBJECTIVE_AGENT_ROLE_LEAF_OWNER = "leaf_owner_agent"
OBJECTIVE_AGENT_ROLE_UNKNOWN = "unknown_agent_role"

_ALLOWED_OBJECTIVE_AGENT_ROLES = {
    OBJECTIVE_AGENT_ROLE_ROOT,
    OBJECTIVE_AGENT_ROLE_PARENT,
    OBJECTIVE_AGENT_ROLE_CHILD,
    OBJECTIVE_AGENT_ROLE_LEAF_OWNER,
    OBJECTIVE_AGENT_ROLE_UNKNOWN,
}

OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED = "not_started"
OBJECTIVE_AGENT_STOP_REASON_DORMANT = "dormant"
OBJECTIVE_AGENT_STOP_REASON_READY = "ready"
OBJECTIVE_AGENT_STOP_REASON_BLOCKED = "blocked"
OBJECTIVE_AGENT_STOP_REASON_ERROR = "error"
OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED = "budget_exhausted"


@dataclass(frozen=True)
class ObjectiveAgentCycleBudget:
    """
    Future-facing cycle budget contract.

    V5.16.1 only defines the contract. Later V5.16 slices will use this
    to limit provider/action loops.
    """

    max_calls: int = 1
    max_steps: int = 1
    max_tokens: int = 0
    max_seconds: int = 0

    calls_used: int = 0
    steps_used: int = 0
    stop_reason: str = OBJECTIVE_AGENT_STOP_REASON_NOT_STARTED

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentCycleHistoryEntry:
    """
    One recorded activation/cycle event.

    This is deliberately lightweight. Later runtime slices can add provider
    refs, action results, and richer execution telemetry.
    """

    cycle_id: str
    cycle_index: int
    started_at: str
    completed_at: str

    status_before: str
    status_after: str
    stop_reason: str

    cycle_note: str = ""
    produced_artifact_refs: list[str] = field(default_factory=list)
    consumed_leaf_refs: list[str] = field(default_factory=list)
    created_leaf_refs: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentState:
    """
    Persistent ObjectiveAgent state.

    ObjectiveTreeNode remains the structural tree node.
    ObjectiveAgentState is the future runtime/working identity attached to it.
    """

    version: str
    agent_id: str
    node_id: str
    node_label: str

    assignment: str
    role: str
    depth: int
    parent_node_id: str = ""

    status: str = OBJECTIVE_AGENT_STATUS_DORMANT
    readiness: str = "not_ready"

    local_state_summary: str = ""
    latest_cycle_note: str = ""

    cycle_index: int = 0
    cycle_history: list[ObjectiveAgentCycleHistoryEntry] = field(default_factory=list)
    cycle_budget: ObjectiveAgentCycleBudget = field(
        default_factory=ObjectiveAgentCycleBudget
    )

    owned_artifact_refs: list[str] = field(default_factory=list)
    latest_agent_artifact_ref: str = ""

    accepted_guidance_refs: list[str] = field(default_factory=list)
    pending_guidance_refs: list[str] = field(default_factory=list)

    leaf_task_refs: list[str] = field(default_factory=list)
    consumed_leaf_task_refs: list[str] = field(default_factory=list)

    created_at: str = ""
    updated_at: str = ""
    last_activation_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentStateValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_objective_agent_id(node_id: str) -> str:
    cleaned_node_id = _clean_text(node_id) or "missing_node"
    return f"objective_agent_{cleaned_node_id}_{uuid4().hex[:12]}"


def make_objective_agent_cycle_id(agent_id: str, cycle_index: int) -> str:
    cleaned_agent_id = _clean_text(agent_id) or "missing_agent"
    return f"{cleaned_agent_id}_cycle_{cycle_index}"


def infer_objective_agent_role_from_depth(depth: int) -> str:
    try:
        normalized_depth = int(depth)
    except (TypeError, ValueError):
        return OBJECTIVE_AGENT_ROLE_UNKNOWN

    if normalized_depth <= 0:
        return OBJECTIVE_AGENT_ROLE_ROOT

    if normalized_depth == 1:
        return OBJECTIVE_AGENT_ROLE_PARENT

    if normalized_depth == 2:
        return OBJECTIVE_AGENT_ROLE_CHILD

    if normalized_depth >= 3:
        return OBJECTIVE_AGENT_ROLE_LEAF_OWNER

    return OBJECTIVE_AGENT_ROLE_UNKNOWN


def normalize_objective_agent_status(status: Any) -> str:
    cleaned = _clean_text(status).lower()

    if cleaned in _ALLOWED_OBJECTIVE_AGENT_STATUSES:
        return cleaned

    return OBJECTIVE_AGENT_STATUS_DORMANT


def normalize_objective_agent_role(role: Any) -> str:
    cleaned = _clean_text(role).lower()

    if cleaned in _ALLOWED_OBJECTIVE_AGENT_ROLES:
        return cleaned

    return OBJECTIVE_AGENT_ROLE_UNKNOWN


def build_objective_agent_state_for_node(
    *,
    node: Any,
    agent_id: Optional[str] = None,
    assignment: str = "",
    role: str = "",
    status: str = OBJECTIVE_AGENT_STATUS_DORMANT,
    created_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Build a new ObjectiveAgentState from an existing ObjectiveTree node.

    This does not mutate the ObjectiveTree node. V5.16.2 will own registry
    and node binding.
    """

    node_id = _clean_text(getattr(node, "objective_node_id", ""))
    node_label = _clean_text(getattr(node, "label", "")) or node_id
    node_description = _clean_text(getattr(node, "description", ""))
    depth = int(getattr(node, "depth", 0) or 0)
    parent_node_id = _clean_text(getattr(node, "parent_objective_node_id", ""))

    actual_created_at = _clean_text(created_at) or _utc_now_iso()
    actual_assignment = _clean_text(assignment) or node_description or node_label
    actual_role = normalize_objective_agent_role(role) if role else (
        infer_objective_agent_role_from_depth(depth)
    )

    return ObjectiveAgentState(
        version=OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
        agent_id=_clean_text(agent_id) or make_objective_agent_id(node_id),
        node_id=node_id,
        node_label=node_label,
        assignment=actual_assignment,
        role=actual_role,
        depth=depth,
        parent_node_id=parent_node_id,
        status=normalize_objective_agent_status(status),
        readiness="not_ready",
        created_at=actual_created_at,
        updated_at=actual_created_at,
        metadata={
            "created_by": OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
            "source_node_status": _clean_text(getattr(node, "status", "")),
            "does_not_mutate_objective_tree": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
        },
    )


def validate_objective_agent_state(
    state: ObjectiveAgentState,
) -> ObjectiveAgentStateValidationResult:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if state is None:
        return ObjectiveAgentStateValidationResult(
            is_valid=False,
            blocking_flags=["missing_objective_agent_state"],
        )

    if state.version != OBJECTIVE_AGENT_STATE_CONTRACT_VERSION:
        blocking_flags.append("unexpected_objective_agent_state_version")

    if not _clean_text(state.agent_id):
        blocking_flags.append("missing_agent_id")

    if not _clean_text(state.node_id):
        blocking_flags.append("missing_node_id")

    if not _clean_text(state.node_label):
        warning_flags.append("missing_node_label")

    if not _clean_text(state.assignment):
        blocking_flags.append("missing_assignment")

    if state.status not in _ALLOWED_OBJECTIVE_AGENT_STATUSES:
        blocking_flags.append("invalid_agent_status")

    if state.role not in _ALLOWED_OBJECTIVE_AGENT_ROLES:
        blocking_flags.append("invalid_agent_role")

    if state.depth < 0:
        blocking_flags.append("invalid_negative_depth")

    if state.cycle_index < 0:
        blocking_flags.append("invalid_negative_cycle_index")

    if len(state.cycle_history) > state.cycle_index:
        warning_flags.append("cycle_history_longer_than_cycle_index")

    if not _clean_text(state.created_at):
        warning_flags.append("missing_created_at")

    if not _clean_text(state.updated_at):
        warning_flags.append("missing_updated_at")

    return ObjectiveAgentStateValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def objective_agent_state_with_status(
    state: ObjectiveAgentState,
    *,
    status: str,
    readiness: Optional[str] = None,
    note: str = "",
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Return a copied state with updated lifecycle status.

    This preserves immutable-style state transitions for early tests and later
    registry updates.
    """

    normalized_status = normalize_objective_agent_status(status)
    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()

    return replace(
        state,
        status=normalized_status,
        readiness=_clean_text(readiness) or state.readiness,
        latest_cycle_note=_clean_text(note) or state.latest_cycle_note,
        updated_at=actual_updated_at,
        last_activation_at=(
            actual_updated_at
            if normalized_status == OBJECTIVE_AGENT_STATUS_ACTIVE
            else state.last_activation_at
        ),
    )


def objective_agent_state_with_cycle_record(
    state: ObjectiveAgentState,
    *,
    status_after: str,
    stop_reason: str,
    cycle_note: str = "",
    produced_artifact_refs: Optional[list[str]] = None,
    consumed_leaf_refs: Optional[list[str]] = None,
    created_leaf_refs: Optional[list[str]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Append one lightweight cycle-history entry and return updated state.

    This is not provider execution. It is only the durable history contract
    needed for sleep/wake proof later.
    """

    next_index = int(state.cycle_index or 0) + 1
    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    normalized_status_after = normalize_objective_agent_status(status_after)

    entry = ObjectiveAgentCycleHistoryEntry(
        cycle_id=make_objective_agent_cycle_id(state.agent_id, next_index),
        cycle_index=next_index,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
        status_before=state.status,
        status_after=normalized_status_after,
        stop_reason=_clean_text(stop_reason) or OBJECTIVE_AGENT_STOP_REASON_DORMANT,
        cycle_note=_clean_text(cycle_note),
        produced_artifact_refs=list(produced_artifact_refs or []),
        consumed_leaf_refs=list(consumed_leaf_refs or []),
        created_leaf_refs=list(created_leaf_refs or []),
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags or []),
    )

    artifact_refs = list(state.owned_artifact_refs)

    for ref_value in list(produced_artifact_refs or []):
        cleaned_ref = _clean_text(ref_value)
        if cleaned_ref and cleaned_ref not in artifact_refs:
            artifact_refs.append(cleaned_ref)

    consumed_leaf_task_refs = list(state.consumed_leaf_task_refs)

    for ref_value in list(consumed_leaf_refs or []):
        cleaned_ref = _clean_text(ref_value)
        if cleaned_ref and cleaned_ref not in consumed_leaf_task_refs:
            consumed_leaf_task_refs.append(cleaned_ref)

    leaf_task_refs = list(state.leaf_task_refs)

    for ref_value in list(created_leaf_refs or []):
        cleaned_ref = _clean_text(ref_value)
        if cleaned_ref and cleaned_ref not in leaf_task_refs:
            leaf_task_refs.append(cleaned_ref)

    latest_artifact_ref = (
        _clean_text(produced_artifact_refs[-1])
        if produced_artifact_refs
        else state.latest_agent_artifact_ref
    )

    return replace(
        state,
        status=normalized_status_after,
        readiness=(
            "ready"
            if normalized_status_after == OBJECTIVE_AGENT_STATUS_READY
            else state.readiness
        ),
        latest_cycle_note=_clean_text(cycle_note) or state.latest_cycle_note,
        cycle_index=next_index,
        cycle_history=[*state.cycle_history, entry],
        owned_artifact_refs=artifact_refs,
        latest_agent_artifact_ref=latest_artifact_ref,
        leaf_task_refs=leaf_task_refs,
        consumed_leaf_task_refs=consumed_leaf_task_refs,
        updated_at=actual_completed_at,
        last_activation_at=actual_started_at,
    )


def build_objective_agent_metadata_ref_payload(
    state: ObjectiveAgentState,
) -> dict[str, Any]:
    """
    Build lightweight metadata payload for later ObjectiveTree node binding.

    V5.16.1 only builds the payload. It does not attach it to the node.
    """

    return {
        "agent_contract_version": OBJECTIVE_AGENT_STATE_CONTRACT_VERSION,
        "agent_id": state.agent_id,
        "agent_status": state.status,
        "agent_role": state.role,
        "agent_state_ref": state.agent_id,
        "latest_agent_artifact_ref": state.latest_agent_artifact_ref,
        "direct_leaf_count": len(state.leaf_task_refs),
        "consumed_leaf_count": len(state.consumed_leaf_task_refs),
        "cycle_index": state.cycle_index,
        "updated_at": state.updated_at,
    }


def format_objective_agent_state_compact(
    state: ObjectiveAgentState,
) -> str:
    validation = validate_objective_agent_state(state)

    lines = [
        "OBJECTIVE AGENT STATE",
        "=====================",
        f"Version: {state.version}",
        f"Agent: {state.agent_id}",
        f"Node: {state.node_label} [{state.node_id}]",
        f"Role: {state.role}",
        f"Depth: {state.depth}",
        f"Status: {state.status}",
        f"Readiness: {state.readiness}",
        f"Cycle index: {state.cycle_index}",
        f"Artifacts: {len(state.owned_artifact_refs)}",
        f"Leaf tasks: {len(state.leaf_task_refs)} direct / {len(state.consumed_leaf_task_refs)} consumed",
        f"Valid: {validation.is_valid}",
    ]

    if state.assignment:
        lines.extend(["", "Assignment:", state.assignment])

    if state.latest_cycle_note:
        lines.extend(["", "Latest cycle note:", state.latest_cycle_note])

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()