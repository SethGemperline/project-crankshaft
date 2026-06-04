from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    ObjectiveAgentState,
    validate_objective_agent_state,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.6
# OBJECTIVE AGENT LEAF TASK CONTRACT
# ============================================================
#
# Purpose:
# - Define the first one-shot leaf task contract owned by an ObjectiveAgent.
# - Keep leaf tasks separate from ObjectiveTree nodes.
# - Let an ObjectiveAgent hold direct leaf_task_refs.
# - Preserve the V5.16 rule that a parent/agent shows only its own directly
#   spawned leaves, not the sum of descendant leaves.
# - Prepare for later deterministic/live leaf execution.
#
# Boundary:
# - Leaf task contract/registry only.
# - No live AI/provider calls.
# - No leaf execution.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No parent-agent synthesis.
# - No autonomous traversal.
# - No Judgment routing/control.
# - No UI changes.


OBJECTIVE_AGENT_LEAF_TASK_VERSION = (
    "v5_16_6_objective_agent_leaf_task_contract"
)

OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION = (
    "v5_16_6_objective_agent_leaf_task_registry"
)

OBJECTIVE_AGENT_LEAF_KIND_ONE_SHOT = "one_shot_leaf_task"

OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED = "proposed"
OBJECTIVE_AGENT_LEAF_STATUS_READY = "ready"
OBJECTIVE_AGENT_LEAF_STATUS_ACTIVE = "active"
OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE = "complete"
OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED = "consumed"
OBJECTIVE_AGENT_LEAF_STATUS_BLOCKED = "blocked"

_ALLOWED_LEAF_STATUSES = {
    OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    OBJECTIVE_AGENT_LEAF_STATUS_READY,
    OBJECTIVE_AGENT_LEAF_STATUS_ACTIVE,
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED,
    OBJECTIVE_AGENT_LEAF_STATUS_BLOCKED,
}


@dataclass(frozen=True)
class ObjectiveAgentLeafTask:
    version: str
    leaf_task_id: str

    owner_agent_id: str
    owner_node_id: str
    owner_node_label: str

    label: str
    instruction: str
    expected_artifact_type: str

    leaf_kind: str = OBJECTIVE_AGENT_LEAF_KIND_ONE_SHOT
    status: str = OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED

    source_cycle_index: int = 0
    task_scope: str = "direct_agent_owned_leaf"

    created_at: str = ""
    updated_at: str = ""

    produced_artifact_ref: str = ""
    produced_summary: str = ""

    consumed_by_agent_cycle_index: int = 0
    consumed_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafTaskRegistry:
    version: str = OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION
    leaf_tasks_by_id: dict[str, ObjectiveAgentLeafTask] = field(default_factory=dict)
    leaf_task_ids_by_owner_agent_id: dict[str, list[str]] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "leaf_tasks_by_id": {
                leaf_task_id: task.to_dict()
                for leaf_task_id, task in self.leaf_tasks_by_id.items()
            },
            "leaf_task_ids_by_owner_agent_id": {
                owner_agent_id: list(leaf_ids)
                for owner_agent_id, leaf_ids
                in self.leaf_task_ids_by_owner_agent_id.items()
            },
        }


@dataclass(frozen=True)
class ObjectiveAgentLeafTaskValidationResult:
    is_valid: bool
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafTaskRegistryValidationResult:
    is_valid: bool
    leaf_task_count: int = 0
    owner_count: int = 0
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafAttachmentResult:
    version: str
    attached: bool

    agent_id: str
    node_id: str
    node_label: str

    leaf_task_id: str
    leaf_label: str

    direct_leaf_count: int = 0
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_objective_agent_leaf_task_id(
    *,
    owner_agent_id: str,
    label: str = "",
) -> str:
    cleaned_owner = _clean_text(owner_agent_id) or "missing_agent"
    cleaned_label = (
        _clean_text(label)
        .lower()
        .replace(" ", "_")
        .replace("/", "_")
        .replace("-", "_")
    )
    cleaned_label = cleaned_label or "leaf_task"

    return f"leaf_task_{cleaned_owner}_{cleaned_label}_{uuid4().hex[:10]}"


def make_objective_agent_leaf_task_registry() -> ObjectiveAgentLeafTaskRegistry:
    return ObjectiveAgentLeafTaskRegistry()


def normalize_objective_agent_leaf_status(status: Any) -> str:
    cleaned = _clean_text(status).lower()

    if cleaned in _ALLOWED_LEAF_STATUSES:
        return cleaned

    return OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED


def build_objective_agent_leaf_task_for_agent(
    *,
    agent_state: ObjectiveAgentState,
    label: str,
    instruction: str,
    expected_artifact_type: str = "Leaf Task Artifact",
    leaf_task_id: Optional[str] = None,
    status: str = OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    created_at: Optional[str] = None,
) -> ObjectiveAgentLeafTask:
    """
    Build a one-shot leaf task owned directly by one ObjectiveAgent.

    This does not execute the task and does not mutate ObjectiveTree.
    """

    created = _clean_text(created_at) or _utc_now_iso()
    cleaned_label = _clean_text(label)

    return ObjectiveAgentLeafTask(
        version=OBJECTIVE_AGENT_LEAF_TASK_VERSION,
        leaf_task_id=(
            _clean_text(leaf_task_id)
            or make_objective_agent_leaf_task_id(
                owner_agent_id=agent_state.agent_id,
                label=cleaned_label,
            )
        ),
        owner_agent_id=agent_state.agent_id,
        owner_node_id=agent_state.node_id,
        owner_node_label=agent_state.node_label,
        label=cleaned_label,
        instruction=_clean_text(instruction),
        expected_artifact_type=(
            _clean_text(expected_artifact_type) or "Leaf Task Artifact"
        ),
        status=normalize_objective_agent_leaf_status(status),
        source_cycle_index=agent_state.cycle_index,
        created_at=created,
        updated_at=created,
        metadata={
            "created_by": OBJECTIVE_AGENT_LEAF_TASK_VERSION,
            "direct_owner_agent_id": agent_state.agent_id,
            "direct_owner_node_id": agent_state.node_id,
            "does_not_create_objective_tree_node": True,
            "does_not_create_runtime_task": True,
            "does_not_execute_leaf": True,
        },
    )


def validate_objective_agent_leaf_task(
    task: ObjectiveAgentLeafTask,
) -> ObjectiveAgentLeafTaskValidationResult:
    if task is None:
        return ObjectiveAgentLeafTaskValidationResult(
            is_valid=False,
            blocking_flags=["missing_leaf_task"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if task.version != OBJECTIVE_AGENT_LEAF_TASK_VERSION:
        blocking_flags.append("unexpected_leaf_task_version")

    if not _clean_text(task.leaf_task_id):
        blocking_flags.append("missing_leaf_task_id")

    if not _clean_text(task.owner_agent_id):
        blocking_flags.append("missing_owner_agent_id")

    if not _clean_text(task.owner_node_id):
        blocking_flags.append("missing_owner_node_id")

    if not _clean_text(task.label):
        blocking_flags.append("missing_leaf_label")

    if not _clean_text(task.instruction):
        blocking_flags.append("missing_leaf_instruction")

    if not _clean_text(task.expected_artifact_type):
        warning_flags.append("missing_expected_artifact_type")

    if task.leaf_kind != OBJECTIVE_AGENT_LEAF_KIND_ONE_SHOT:
        blocking_flags.append("invalid_leaf_kind")

    if task.status not in _ALLOWED_LEAF_STATUSES:
        blocking_flags.append("invalid_leaf_status")

    if task.source_cycle_index < 0:
        blocking_flags.append("invalid_negative_source_cycle_index")

    return ObjectiveAgentLeafTaskValidationResult(
        is_valid=not blocking_flags,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def register_objective_agent_leaf_task(
    *,
    registry: Optional[ObjectiveAgentLeafTaskRegistry],
    leaf_task: ObjectiveAgentLeafTask,
) -> ObjectiveAgentLeafTaskRegistry:
    if registry is None:
        registry = make_objective_agent_leaf_task_registry()

    validation = validate_objective_agent_leaf_task(leaf_task)

    if not validation.is_valid:
        return registry

    leaf_tasks_by_id = dict(registry.leaf_tasks_by_id)
    leaf_task_ids_by_owner_agent_id = {
        owner_id: list(leaf_ids)
        for owner_id, leaf_ids
        in registry.leaf_task_ids_by_owner_agent_id.items()
    }

    leaf_tasks_by_id[leaf_task.leaf_task_id] = leaf_task

    owner_leaf_ids = leaf_task_ids_by_owner_agent_id.setdefault(
        leaf_task.owner_agent_id,
        [],
    )

    if leaf_task.leaf_task_id not in owner_leaf_ids:
        owner_leaf_ids.append(leaf_task.leaf_task_id)

    return replace(
        registry,
        leaf_tasks_by_id=leaf_tasks_by_id,
        leaf_task_ids_by_owner_agent_id=leaf_task_ids_by_owner_agent_id,
    )


def get_objective_agent_leaf_task(
    registry: ObjectiveAgentLeafTaskRegistry,
    leaf_task_id: str,
) -> Optional[ObjectiveAgentLeafTask]:
    if registry is None:
        return None

    return registry.leaf_tasks_by_id.get(_clean_text(leaf_task_id))


def get_direct_leaf_tasks_for_agent(
    registry: ObjectiveAgentLeafTaskRegistry,
    agent_id: str,
) -> list[ObjectiveAgentLeafTask]:
    if registry is None:
        return []

    cleaned_agent_id = _clean_text(agent_id)
    leaf_ids = registry.leaf_task_ids_by_owner_agent_id.get(cleaned_agent_id, [])

    tasks: list[ObjectiveAgentLeafTask] = []

    for leaf_id in leaf_ids:
        task = registry.leaf_tasks_by_id.get(leaf_id)

        if task is not None:
            tasks.append(task)

    return tasks


def attach_leaf_task_ref_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    leaf_task: ObjectiveAgentLeafTask,
    updated_at: Optional[str] = None,
) -> tuple[ObjectiveAgentState, ObjectiveAgentLeafAttachmentResult]:
    """
    Attach a direct leaf task ref to the owning agent state.

    This updates ObjectiveAgentState only. It does not execute the leaf and
    does not mutate ObjectiveTree.
    """

    state_validation = validate_objective_agent_state(agent_state)
    leaf_validation = validate_objective_agent_leaf_task(leaf_task)

    blocking_flags = [
        *state_validation.blocking_flags,
        *leaf_validation.blocking_flags,
    ]
    warning_flags = [
        *state_validation.warning_flags,
        *leaf_validation.warning_flags,
    ]

    if leaf_task.owner_agent_id != agent_state.agent_id:
        blocking_flags.append("leaf_owner_agent_mismatch")

    if leaf_task.owner_node_id != agent_state.node_id:
        blocking_flags.append("leaf_owner_node_mismatch")

    if blocking_flags:
        return agent_state, ObjectiveAgentLeafAttachmentResult(
            version=OBJECTIVE_AGENT_LEAF_TASK_VERSION,
            attached=False,
            agent_id=agent_state.agent_id,
            node_id=agent_state.node_id,
            node_label=agent_state.node_label,
            leaf_task_id=leaf_task.leaf_task_id,
            leaf_label=leaf_task.label,
            direct_leaf_count=len(agent_state.leaf_task_refs),
            message="Leaf task ref could not be attached to agent state.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
        )

    leaf_refs = list(agent_state.leaf_task_refs)

    if leaf_task.leaf_task_id not in leaf_refs:
        leaf_refs.append(leaf_task.leaf_task_id)

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()

    updated_state = replace(
        agent_state,
        leaf_task_refs=leaf_refs,
        updated_at=actual_updated_at,
        metadata={
            **dict(agent_state.metadata),
            "leaf_task_contract_version": OBJECTIVE_AGENT_LEAF_TASK_VERSION,
            "latest_direct_leaf_task_ref": leaf_task.leaf_task_id,
            "direct_leaf_task_count": len(leaf_refs),
            "leaf_tasks_are_direct_owner_only": True,
        },
    )

    return updated_state, ObjectiveAgentLeafAttachmentResult(
        version=OBJECTIVE_AGENT_LEAF_TASK_VERSION,
        attached=True,
        agent_id=updated_state.agent_id,
        node_id=updated_state.node_id,
        node_label=updated_state.node_label,
        leaf_task_id=leaf_task.leaf_task_id,
        leaf_label=leaf_task.label,
        direct_leaf_count=len(updated_state.leaf_task_refs),
        message=(
            f"Leaf task {leaf_task.label} attached directly to "
            f"{updated_state.node_label} agent state."
        ),
        warning_flags=warning_flags,
        blocking_flags=[],
    )


def validate_objective_agent_leaf_task_registry(
    registry: ObjectiveAgentLeafTaskRegistry,
) -> ObjectiveAgentLeafTaskRegistryValidationResult:
    if registry is None:
        return ObjectiveAgentLeafTaskRegistryValidationResult(
            is_valid=False,
            blocking_flags=["missing_leaf_task_registry"],
        )

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if registry.version != OBJECTIVE_AGENT_LEAF_TASK_REGISTRY_VERSION:
        blocking_flags.append("unexpected_leaf_task_registry_version")

    for leaf_task_id, task in registry.leaf_tasks_by_id.items():
        if task.leaf_task_id != leaf_task_id:
            blocking_flags.append(f"{leaf_task_id}:leaf_task_id_mismatch")

        validation = validate_objective_agent_leaf_task(task)

        if not validation.is_valid:
            blocking_flags.extend(
                f"{leaf_task_id}:{flag}"
                for flag in validation.blocking_flags
            )

        warning_flags.extend(
            f"{leaf_task_id}:{flag}"
            for flag in validation.warning_flags
        )

        owner_ids = registry.leaf_task_ids_by_owner_agent_id.get(
            task.owner_agent_id,
            [],
        )

        if leaf_task_id not in owner_ids:
            blocking_flags.append(f"{leaf_task_id}:missing_owner_index")

    for owner_id, leaf_ids in registry.leaf_task_ids_by_owner_agent_id.items():
        if not _clean_text(owner_id):
            blocking_flags.append("blank_owner_agent_id")

        for leaf_id in leaf_ids:
            task = registry.leaf_tasks_by_id.get(leaf_id)

            if task is None:
                blocking_flags.append(f"{owner_id}:missing_leaf_task:{leaf_id}")
                continue

            if task.owner_agent_id != owner_id:
                blocking_flags.append(f"{leaf_id}:owner_index_mismatch")

    return ObjectiveAgentLeafTaskRegistryValidationResult(
        is_valid=not blocking_flags,
        leaf_task_count=len(registry.leaf_tasks_by_id),
        owner_count=len(registry.leaf_task_ids_by_owner_agent_id),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_leaf_task(task: ObjectiveAgentLeafTask) -> str:
    validation = validate_objective_agent_leaf_task(task)

    lines = [
        "OBJECTIVE AGENT LEAF TASK",
        "=========================",
        f"Version: {task.version}",
        f"Leaf task: {task.leaf_task_id}",
        f"Owner agent: {task.owner_agent_id}",
        f"Owner node: {task.owner_node_label} [{task.owner_node_id}]",
        f"Label: {task.label}",
        f"Status: {task.status}",
        f"Kind: {task.leaf_kind}",
        f"Source cycle index: {task.source_cycle_index}",
        f"Expected artifact type: {task.expected_artifact_type}",
        f"Valid: {validation.is_valid}",
        "",
        "Instruction:",
        task.instruction,
    ]

    if task.produced_artifact_ref:
        lines.extend(["", "Produced artifact ref:", task.produced_artifact_ref])

    if task.produced_summary:
        lines.extend(["", "Produced summary:", task.produced_summary])

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_leaf_task_registry_summary(
    registry: ObjectiveAgentLeafTaskRegistry,
) -> str:
    validation = validate_objective_agent_leaf_task_registry(registry)

    lines = [
        "OBJECTIVE AGENT LEAF TASK REGISTRY",
        "==================================",
        f"Version: {registry.version if registry else ''}",
        f"Leaf tasks: {validation.leaf_task_count}",
        f"Owners: {validation.owner_count}",
        f"Valid: {validation.is_valid}",
    ]

    if registry is not None and registry.leaf_tasks_by_id:
        lines.extend(["", "Leaf tasks:"])

        for leaf_task_id, task in registry.leaf_tasks_by_id.items():
            lines.append(
                f"- {task.label} [{leaf_task_id}] -> "
                f"{task.owner_node_label} ({task.status})"
            )

    if validation.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in validation.warning_flags)

    if validation.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in validation.blocking_flags)

    return "\n".join(lines).strip()