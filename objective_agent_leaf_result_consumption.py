from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any, Optional

from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED,
    ObjectiveAgentLeafConsumptionResult,
    ObjectiveAgentLeafTaskRegistry,
    consume_completed_leaf_task_result_into_agent_state,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
    register_objective_agent_leaf_task,
    validate_objective_agent_leaf_task_registry,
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
# PROJECT CRANKSHAFT V5.23.8
# AGENT CONSUMES LEAF RESULT
# ============================================================
#
# What this module does:
# - Consumes completed direct leaf task results into the owning ObjectiveAgent.
# - Uses the existing V5.16.7 leaf consumption helper.
# - Updates the owning ObjectiveAgent state with the leaf artifact ref.
# - Marks consumed leaf task refs on the owning ObjectiveAgent state.
# - Marks completed leaf task records as consumed in the leaf registry.
# - Refreshes lightweight ObjectiveTree node metadata for the owning agent.
#
# Boundary:
# - Leaf result consumption only.
# - Consumes completed direct leaf task results into the direct owning agent.
# - Mutates owning ObjectiveAgent state.
# - Mutates leaf task registry by marking consumed leaves consumed.
# - Refreshes lightweight ObjectiveTree node metadata.
# - Does not execute leaf tasks.
# - Does not create leaf result artifacts.
# - Does not route child questions.
# - Does not build child/parent packets.
# - Does not build uphill answer packets.
# - Does not consume answers at a parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION = (
    "v5_23_8_agent_consumes_leaf_result"
)

OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_CONSUMED = (
    "leaf_results_consumed_by_owner_agent"
)
OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED = (
    "leaf_result_consumption_blocked"
)

OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_KIND = "agent_leaf_result_consumption"


@dataclass(frozen=True)
class ObjectiveAgentLeafResultConsumptionRecord:
    leaf_task_id: str
    consumption_attempted: bool
    consumed: bool

    owner_agent_id: str
    owner_node_id: str
    owner_node_label: str

    leaf_label: str = ""
    artifact_ref: str = ""
    produced_summary: str = ""

    leaf_status_before: str = ""
    leaf_status_after: str = ""

    owner_consumed_leaf_count_after: int = 0
    owner_latest_artifact_ref_after: str = ""

    consumption_result: Optional[ObjectiveAgentLeafConsumptionResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.consumption_result is not None:
            payload["consumption_result"] = self.consumption_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentLeafResultConsumptionRuntimeResult:
    version: str
    consumed: bool

    consumption_id: str
    consumption_kind: str
    status: str

    tree_id: str
    owner_node_id: str
    owner_node_label: str
    owner_agent_id: str = ""

    requested_leaf_task_ids: list[str] = field(default_factory=list)
    attempted_leaf_count: int = 0
    consumed_leaf_count: int = 0
    blocked_leaf_count: int = 0

    consumed_leaf_task_ids: list[str] = field(default_factory=list)
    consumed_artifact_refs: list[str] = field(default_factory=list)

    consumption_records: list[ObjectiveAgentLeafResultConsumptionRecord] = field(
        default_factory=list
    )

    updated_agent_registry: Optional[ObjectiveAgentRegistry] = None
    updated_leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None

    agent_registry_valid: bool = False
    leaf_registry_valid: bool = False

    agent_registry_state_count_before: int = 0
    agent_registry_state_count_after: int = 0
    leaf_registry_task_count_before: int = 0
    leaf_registry_task_count_after: int = 0

    owner_leaf_ref_count_before: int = 0
    owner_leaf_ref_count_after: int = 0
    owner_consumed_leaf_ref_count_before: int = 0
    owner_consumed_leaf_ref_count_after: int = 0
    owner_artifact_ref_count_before: int = 0
    owner_artifact_ref_count_after: int = 0

    owner_latest_artifact_ref_before: str = ""
    owner_latest_artifact_ref_after: str = ""

    node_metadata_refreshed: bool = False

    # V5.23.8 intended mutations.
    consumes_leaf_results: bool = False
    marks_leaf_tasks_consumed: bool = False
    mutates_owner_agent_state: bool = False
    attaches_artifacts_to_owner_agent_state: bool = False
    mutates_leaf_task_registry: bool = False

    # Protected boundaries.
    executes_leaf_tasks: bool = False
    creates_leaf_result_artifacts: bool = False
    routes_child_questions: bool = False
    builds_child_or_parent_packets: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    mutates_runtime_topology: bool = False
    creates_runtime_tasks: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["consumption_records"] = [
            record.to_dict()
            for record in self.consumption_records
        ]

        if self.updated_agent_registry is not None:
            payload["updated_agent_registry"] = self.updated_agent_registry.to_dict()

        if self.updated_leaf_registry is not None:
            payload["updated_leaf_registry"] = self.updated_leaf_registry.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    cleaned_node_id = _clean_text(node_id)

    if cleaned_node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(cleaned_node_id)
    return _clean_text(getattr(node, "label", "")) or cleaned_node_id


def _leaf_registry_count(leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry]) -> int:
    if leaf_registry is None:
        return 0

    return len(leaf_registry.leaf_tasks_by_id)


def _owner_state_counts(
    *,
    agent_registry: ObjectiveAgentRegistry,
    owner_node_id: str,
) -> tuple[int, int, int, str]:
    state = get_objective_agent_state_for_node(
        agent_registry,
        owner_node_id,
    )

    if state is None:
        return 0, 0, 0, ""

    return (
        len(state.leaf_task_refs),
        len(state.consumed_leaf_task_refs),
        len(state.owned_artifact_refs),
        state.latest_agent_artifact_ref,
    )


def validate_leaf_result_consumption_inputs(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    owner_node_id: str,
    leaf_task_ids: Optional[list[str]] = None,
) -> list[str]:
    blockers: list[str] = []

    cleaned_owner_node_id = _clean_text(owner_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blockers.append("missing_objective_tree")
    elif cleaned_owner_node_id not in tree.nodes_by_id:
        blockers.append("owner_node_missing")

    if agent_registry is None:
        blockers.append("missing_objective_agent_registry")

    if leaf_registry is None:
        blockers.append("missing_leaf_task_registry")

    if not cleaned_owner_node_id:
        blockers.append("missing_owner_node_id")

    owner_state = None

    if agent_registry is not None and cleaned_owner_node_id:
        owner_state = get_objective_agent_state_for_node(
            agent_registry,
            cleaned_owner_node_id,
        )

        if owner_state is None:
            blockers.append("missing_owner_agent_state")

    if leaf_task_ids is not None:
        cleaned_ids = [_clean_text(leaf_task_id) for leaf_task_id in leaf_task_ids]

        if not cleaned_ids:
            blockers.append("missing_leaf_task_ids")

        for leaf_task_id in cleaned_ids:
            if not leaf_task_id:
                blockers.append("blank_leaf_task_id")
                continue

            if owner_state is not None and leaf_task_id not in owner_state.leaf_task_refs:
                blockers.append(f"leaf_task_not_attached_to_owner:{leaf_task_id}")

            if owner_state is not None and leaf_task_id in owner_state.consumed_leaf_task_refs:
                blockers.append(f"leaf_task_already_consumed_by_owner:{leaf_task_id}")

            if leaf_registry is not None:
                leaf_task = get_objective_agent_leaf_task(
                    leaf_registry,
                    leaf_task_id,
                )

                if leaf_task is None:
                    blockers.append(f"missing_leaf_task:{leaf_task_id}")
                    continue

                if leaf_task.owner_node_id != cleaned_owner_node_id:
                    blockers.append(f"leaf_owner_node_mismatch:{leaf_task_id}")

                if leaf_task.status != OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE:
                    blockers.append(f"leaf_task_not_complete:{leaf_task_id}")

                if not _clean_text(leaf_task.produced_artifact_ref):
                    blockers.append(f"missing_leaf_artifact_ref:{leaf_task_id}")

    return blockers


def _blocked_result(
    *,
    tree: Any = None,
    agent_registry: Optional[ObjectiveAgentRegistry] = None,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None,
    owner_node_id: str = "",
    leaf_task_ids: Optional[list[str]] = None,
    consumption_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentLeafResultConsumptionRuntimeResult:
    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()
    cleaned_owner_node_id = _clean_text(owner_node_id)

    owner_state = get_objective_agent_state_for_node(
        current_agent_registry,
        cleaned_owner_node_id,
    )

    leaf_ref_count, consumed_count, artifact_count, latest_artifact_ref = (
        _owner_state_counts(
            agent_registry=current_agent_registry,
            owner_node_id=cleaned_owner_node_id,
        )
    )

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    return ObjectiveAgentLeafResultConsumptionRuntimeResult(
        version=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
        consumed=False,
        consumption_id=(
            _clean_text(consumption_id)
            or f"leaf_result_consumption_blocked_{cleaned_owner_node_id or 'missing_owner'}"
        ),
        consumption_kind=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_KIND,
        status=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED,
        tree_id=_tree_id(tree),
        owner_node_id=cleaned_owner_node_id,
        owner_node_label=(
            _clean_text(getattr(owner_state, "node_label", ""))
            or _node_label(tree, cleaned_owner_node_id)
        ),
        owner_agent_id=_clean_text(getattr(owner_state, "agent_id", "")),
        requested_leaf_task_ids=list(leaf_task_ids or []),
        updated_agent_registry=current_agent_registry,
        updated_leaf_registry=current_leaf_registry,
        agent_registry_valid=agent_registry_validation.is_valid,
        leaf_registry_valid=leaf_registry_validation.is_valid,
        agent_registry_state_count_before=len(current_agent_registry.states_by_node_id),
        agent_registry_state_count_after=len(current_agent_registry.states_by_node_id),
        leaf_registry_task_count_before=_leaf_registry_count(current_leaf_registry),
        leaf_registry_task_count_after=_leaf_registry_count(current_leaf_registry),
        owner_leaf_ref_count_before=leaf_ref_count,
        owner_leaf_ref_count_after=leaf_ref_count,
        owner_consumed_leaf_ref_count_before=consumed_count,
        owner_consumed_leaf_ref_count_after=consumed_count,
        owner_artifact_ref_count_before=artifact_count,
        owner_artifact_ref_count_after=artifact_count,
        owner_latest_artifact_ref_before=latest_artifact_ref,
        owner_latest_artifact_ref_after=latest_artifact_ref,
        message=message,
        warning_flags=[
            *list(warning_flags or []),
            *list(agent_registry_validation.warning_flags),
            *list(leaf_registry_validation.warning_flags),
        ],
        blocking_flags=[
            *list(blocking_flags),
            *list(agent_registry_validation.blocking_flags),
            *list(leaf_registry_validation.blocking_flags),
        ],
    )


def _select_owner_completed_leaf_task_ids(
    *,
    agent_registry: ObjectiveAgentRegistry,
    leaf_registry: ObjectiveAgentLeafTaskRegistry,
    owner_node_id: str,
    leaf_task_ids: Optional[list[str]],
) -> list[str]:
    if leaf_task_ids is not None:
        return [_clean_text(leaf_task_id) for leaf_task_id in leaf_task_ids]

    owner_state = get_objective_agent_state_for_node(
        agent_registry,
        owner_node_id,
    )

    if owner_state is None:
        return []

    selected: list[str] = []

    for leaf_task_id in owner_state.leaf_task_refs:
        if leaf_task_id in owner_state.consumed_leaf_task_refs:
            continue

        leaf_task = get_objective_agent_leaf_task(
            leaf_registry,
            leaf_task_id,
        )

        if leaf_task is None:
            continue

        if leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE:
            selected.append(leaf_task_id)

    return selected


def _mark_leaf_task_consumed(
    *,
    leaf_registry: ObjectiveAgentLeafTaskRegistry,
    leaf_task_id: str,
    consumed_at: Optional[str],
    consumed_by_agent_cycle_index: int,
) -> ObjectiveAgentLeafTaskRegistry:
    leaf_task = get_objective_agent_leaf_task(
        leaf_registry,
        leaf_task_id,
    )

    if leaf_task is None:
        return leaf_registry

    actual_consumed_at = _clean_text(consumed_at)

    updated_leaf_task = replace(
        leaf_task,
        status=OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED,
        consumed_by_agent_cycle_index=consumed_by_agent_cycle_index,
        consumed_at=actual_consumed_at,
        updated_at=actual_consumed_at or leaf_task.updated_at,
        metadata={
            **dict(leaf_task.metadata or {}),
            "leaf_result_consumption_version": OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
            "leaf_execution_version": OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
            "consumed_by_owner_agent": True,
            "consumed_by_agent_cycle_index": consumed_by_agent_cycle_index,
            "leaf_result_consumed_at": actual_consumed_at,
        },
    )

    return register_objective_agent_leaf_task(
        registry=leaf_registry,
        leaf_task=updated_leaf_task,
    )


def consume_owner_leaf_results_one_layer(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    owner_node_id: str,
    leaf_task_ids: Optional[list[str]] = None,
    consumption_id: str = "",
    consumed_at: Optional[str] = None,
    refreshed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentLeafResultConsumptionRuntimeResult,
]:
    """
    Consume completed direct leaf results into one owning ObjectiveAgent.

    This updates the owner agent state and marks leaf records consumed. It does
    not execute leaves, create result artifacts, packetize upward, or recurse.
    """

    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()
    cleaned_owner_node_id = _clean_text(owner_node_id)

    selected_leaf_task_ids = _select_owner_completed_leaf_task_ids(
        agent_registry=current_agent_registry,
        leaf_registry=current_leaf_registry,
        owner_node_id=cleaned_owner_node_id,
        leaf_task_ids=leaf_task_ids,
    )

    input_blockers = validate_leaf_result_consumption_inputs(
        tree=tree,
        agent_registry=current_agent_registry,
        leaf_registry=current_leaf_registry,
        owner_node_id=cleaned_owner_node_id,
        leaf_task_ids=selected_leaf_task_ids,
    )

    owner_state_before = get_objective_agent_state_for_node(
        current_agent_registry,
        cleaned_owner_node_id,
    )

    if input_blockers:
        result = _blocked_result(
            tree=tree,
            agent_registry=current_agent_registry,
            leaf_registry=current_leaf_registry,
            owner_node_id=cleaned_owner_node_id,
            leaf_task_ids=selected_leaf_task_ids,
            consumption_id=consumption_id,
            message="Cannot consume owner leaf results: inputs are invalid.",
            blocking_flags=input_blockers,
        )
        return current_agent_registry, current_leaf_registry, result

    if owner_state_before is None:
        result = _blocked_result(
            tree=tree,
            agent_registry=current_agent_registry,
            leaf_registry=current_leaf_registry,
            owner_node_id=cleaned_owner_node_id,
            leaf_task_ids=selected_leaf_task_ids,
            consumption_id=consumption_id,
            message="Cannot consume owner leaf results: owner state is missing.",
            blocking_flags=["missing_owner_agent_state"],
        )
        return current_agent_registry, current_leaf_registry, result

    agent_registry_state_count_before = len(current_agent_registry.states_by_node_id)
    leaf_registry_task_count_before = _leaf_registry_count(current_leaf_registry)

    owner_leaf_ref_count_before = len(owner_state_before.leaf_task_refs)
    owner_consumed_leaf_ref_count_before = len(owner_state_before.consumed_leaf_task_refs)
    owner_artifact_ref_count_before = len(owner_state_before.owned_artifact_refs)
    owner_latest_artifact_ref_before = owner_state_before.latest_agent_artifact_ref

    current_owner_state = owner_state_before
    records: list[ObjectiveAgentLeafResultConsumptionRecord] = []

    for leaf_task_id in selected_leaf_task_ids:
        leaf_task_before = get_objective_agent_leaf_task(
            current_leaf_registry,
            leaf_task_id,
        )

        if leaf_task_before is None:
            records.append(
                ObjectiveAgentLeafResultConsumptionRecord(
                    leaf_task_id=leaf_task_id,
                    consumption_attempted=False,
                    consumed=False,
                    owner_agent_id=current_owner_state.agent_id,
                    owner_node_id=current_owner_state.node_id,
                    owner_node_label=current_owner_state.node_label,
                    blocking_flags=["missing_leaf_task"],
                )
            )
            continue

        updated_owner_state, consumption_result = (
            consume_completed_leaf_task_result_into_agent_state(
                agent_state=current_owner_state,
                leaf_task=leaf_task_before,
                consumed_at=consumed_at,
            )
        )

        consumed = consumption_result.consumed

        if consumed:
            current_owner_state = updated_owner_state
            current_leaf_registry = _mark_leaf_task_consumed(
                leaf_registry=current_leaf_registry,
                leaf_task_id=leaf_task_id,
                consumed_at=consumed_at,
                consumed_by_agent_cycle_index=current_owner_state.cycle_index,
            )

        leaf_task_after = get_objective_agent_leaf_task(
            current_leaf_registry,
            leaf_task_id,
        )

        records.append(
            ObjectiveAgentLeafResultConsumptionRecord(
                leaf_task_id=leaf_task_id,
                consumption_attempted=True,
                consumed=consumed,
                owner_agent_id=consumption_result.agent_id,
                owner_node_id=consumption_result.node_id,
                owner_node_label=consumption_result.node_label,
                leaf_label=consumption_result.leaf_label,
                artifact_ref=consumption_result.artifact_ref,
                produced_summary=_clean_text(getattr(leaf_task_before, "produced_summary", "")),
                leaf_status_before=leaf_task_before.status,
                leaf_status_after=_clean_text(getattr(leaf_task_after, "status", "")),
                owner_consumed_leaf_count_after=consumption_result.consumed_leaf_count,
                owner_latest_artifact_ref_after=current_owner_state.latest_agent_artifact_ref,
                consumption_result=consumption_result,
                warning_flags=list(consumption_result.warning_flags),
                blocking_flags=list(consumption_result.blocking_flags),
            )
        )

    current_agent_registry = update_objective_agent_state_in_registry(
        registry=current_agent_registry,
        state=current_owner_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=current_agent_registry,
        objective_node_id=cleaned_owner_node_id,
        bound_at=refreshed_at or consumed_at,
    )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for record in records:
        warning_flags.extend(record.warning_flags)
        blocking_flags.extend(record.blocking_flags)

    attempted_count = len(
        [
            record
            for record in records
            if record.consumption_attempted
        ]
    )
    consumed_count = len(
        [
            record
            for record in records
            if record.consumed
        ]
    )
    blocked_count = len(
        [
            record
            for record in records
            if not record.consumed
        ]
    )

    consumed_leaf_task_ids = [
        record.leaf_task_id
        for record in records
        if record.consumed
    ]
    consumed_artifact_refs = [
        record.artifact_ref
        for record in records
        if record.consumed and record.artifact_ref
    ]

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    consumed = bool(
        consumed_count == attempted_count
        and attempted_count > 0
        and not blocking_flags
        and refresh_result.bound
        and agent_registry_validation.is_valid
        and leaf_registry_validation.is_valid
    )

    return (
        current_agent_registry,
        current_leaf_registry,
        ObjectiveAgentLeafResultConsumptionRuntimeResult(
            version=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_VERSION,
            consumed=consumed,
            consumption_id=(
                _clean_text(consumption_id)
                or f"leaf_result_consumption_{cleaned_owner_node_id}"
            ),
            consumption_kind=OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_KIND,
            status=(
                OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_CONSUMED
                if consumed
                else OBJECTIVE_AGENT_LEAF_RESULT_CONSUMPTION_STATUS_BLOCKED
            ),
            tree_id=_tree_id(tree),
            owner_node_id=cleaned_owner_node_id,
            owner_node_label=current_owner_state.node_label,
            owner_agent_id=current_owner_state.agent_id,
            requested_leaf_task_ids=list(selected_leaf_task_ids),
            attempted_leaf_count=attempted_count,
            consumed_leaf_count=consumed_count,
            blocked_leaf_count=blocked_count,
            consumed_leaf_task_ids=consumed_leaf_task_ids,
            consumed_artifact_refs=consumed_artifact_refs,
            consumption_records=records,
            updated_agent_registry=current_agent_registry,
            updated_leaf_registry=current_leaf_registry,
            agent_registry_valid=agent_registry_validation.is_valid,
            leaf_registry_valid=leaf_registry_validation.is_valid,
            agent_registry_state_count_before=agent_registry_state_count_before,
            agent_registry_state_count_after=len(current_agent_registry.states_by_node_id),
            leaf_registry_task_count_before=leaf_registry_task_count_before,
            leaf_registry_task_count_after=_leaf_registry_count(current_leaf_registry),
            owner_leaf_ref_count_before=owner_leaf_ref_count_before,
            owner_leaf_ref_count_after=len(current_owner_state.leaf_task_refs),
            owner_consumed_leaf_ref_count_before=owner_consumed_leaf_ref_count_before,
            owner_consumed_leaf_ref_count_after=len(current_owner_state.consumed_leaf_task_refs),
            owner_artifact_ref_count_before=owner_artifact_ref_count_before,
            owner_artifact_ref_count_after=len(current_owner_state.owned_artifact_refs),
            owner_latest_artifact_ref_before=owner_latest_artifact_ref_before,
            owner_latest_artifact_ref_after=current_owner_state.latest_agent_artifact_ref,
            node_metadata_refreshed=refresh_result.bound,
            consumes_leaf_results=consumed,
            marks_leaf_tasks_consumed=consumed,
            mutates_owner_agent_state=consumed,
            attaches_artifacts_to_owner_agent_state=consumed,
            mutates_leaf_task_registry=consumed,
            executes_leaf_tasks=False,
            creates_leaf_result_artifacts=False,
            routes_child_questions=False,
            builds_child_or_parent_packets=False,
            builds_uphill_answer=False,
            consumes_uphill_answer_at_parent=False,
            mutates_runtime_topology=False,
            creates_runtime_tasks=False,
            mutates_objective_tree_structure=False,
            recursive_execution_started=False,
            calls_live_provider=False,
            judgment_control_enabled=False,
            message=(
                f"Consumed {consumed_count} completed leaf result(s) into {current_owner_state.node_label}."
                if consumed
                else "Leaf result consumption did not complete cleanly."
            ),
            warning_flags=[
                *warning_flags,
                *list(agent_registry_validation.warning_flags),
                *list(leaf_registry_validation.warning_flags),
                *list(refresh_result.warning_flags),
            ],
            blocking_flags=[
                *blocking_flags,
                *list(agent_registry_validation.blocking_flags),
                *list(leaf_registry_validation.blocking_flags),
                *list(refresh_result.blocking_flags),
            ],
        ),
    )


def format_leaf_result_consumption_runtime_result(
    result: ObjectiveAgentLeafResultConsumptionRuntimeResult,
) -> str:
    lines = [
        "AGENT LEAF RESULT CONSUMPTION",
        "=============================",
        f"Version: {result.version}",
        f"Consumed: {result.consumed}",
        f"Status: {result.status}",
        f"Owner: {result.owner_node_label} [{result.owner_agent_id}]",
        f"Requested leaves: {len(result.requested_leaf_task_ids)}",
        f"Attempted leaves: {result.attempted_leaf_count}",
        f"Consumed leaves: {result.consumed_leaf_count}",
        f"Blocked leaves: {result.blocked_leaf_count}",
        f"Owner leaf refs: {result.owner_leaf_ref_count_before} -> {result.owner_leaf_ref_count_after}",
        f"Owner consumed leaf refs: {result.owner_consumed_leaf_ref_count_before} -> {result.owner_consumed_leaf_ref_count_after}",
        f"Owner artifact refs: {result.owner_artifact_ref_count_before} -> {result.owner_artifact_ref_count_after}",
        f"Latest artifact: {result.owner_latest_artifact_ref_after}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
        "",
        "Execution boundary:",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Marks leaf tasks consumed: {result.marks_leaf_tasks_consumed}",
        f"- Mutates owner agent state: {result.mutates_owner_agent_state}",
        f"- Attaches artifacts to owner agent state: {result.attaches_artifacts_to_owner_agent_state}",
        f"- Mutates leaf task registry: {result.mutates_leaf_task_registry}",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Creates leaf result artifacts: {result.creates_leaf_result_artifacts}",
        f"- Routes child questions: {result.routes_child_questions}",
        f"- Builds child/parent packets: {result.builds_child_or_parent_packets}",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.consumed_leaf_task_ids:
        lines.extend(["", "Consumed leaf task ids:"])
        lines.extend(f"- {leaf_id}" for leaf_id in result.consumed_leaf_task_ids)

    if result.consumed_artifact_refs:
        lines.extend(["", "Consumed artifact refs:"])
        lines.extend(f"- {artifact_ref}" for artifact_ref in result.consumed_artifact_refs)

    if result.consumption_records:
        lines.extend(["", "Consumption records:"])

        for record in result.consumption_records:
            lines.append(f"- {record.leaf_label} [{record.leaf_task_id}]")
            lines.append(f"  Consumed: {record.consumed}")
            lines.append(f"  Leaf status: {record.leaf_status_before} -> {record.leaf_status_after}")
            lines.append(f"  Artifact: {record.artifact_ref}")

            if record.produced_summary:
                lines.append(f"  Summary: {record.produced_summary}")

            if record.blocking_flags:
                lines.append(
                    "  Blocking flags: "
                    + ", ".join(record.blocking_flags)
                )

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    return "\n".join(lines).strip()


def objective_agent_leaf_result_consumption_boundary_summary() -> list[str]:
    return [
        "V5.23.8 consumes completed direct leaf results into the owning ObjectiveAgent.",
        "It uses the existing V5.16.7 leaf consumption helper.",
        "It updates the owning ObjectiveAgent state with consumed leaf refs.",
        "It attaches consumed leaf artifact refs to the owning ObjectiveAgent state.",
        "It updates latest_agent_artifact_ref and local_state_summary on the owner.",
        "It marks completed leaf task records consumed in the leaf task registry.",
        "It refreshes lightweight node metadata for the owning agent.",
        "It does not execute leaf tasks.",
        "It does not create leaf result artifacts.",
        "It does not route child questions.",
        "It does not build child/parent packets.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"Leaf consumption helper version: {OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION}.",
    ]