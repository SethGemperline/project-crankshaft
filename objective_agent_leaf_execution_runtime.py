from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION,
    OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE,
    OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED,
    OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
    OBJECTIVE_AGENT_LEAF_STATUS_READY,
    ObjectiveAgentLeafTaskExecutionResult,
    ObjectiveAgentLeafTaskRegistry,
    execute_and_update_objective_agent_leaf_task,
    get_objective_agent_leaf_task,
    make_objective_agent_leaf_task_registry,
    validate_objective_agent_leaf_task_registry,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.23.7
# LEAF EXECUTION / RESULT CAPTURE
# ============================================================
#
# What this module does:
# - Executes already-realized direct ObjectiveAgent leaf tasks.
# - Uses the existing deterministic V5.16.7 leaf task executor.
# - Stores result artifact refs/summaries on the completed leaf task record.
# - Updates the ObjectiveAgentLeafTaskRegistry with completed leaf records.
#
# Boundary:
# - Leaf execution/result capture only.
# - Executes registered direct leaf task records.
# - Mutates the leaf task registry by updating leaf task status/result fields.
# - Does not consume leaf results into the owning ObjectiveAgent state.
# - Does not mark leaves consumed.
# - Does not update ObjectiveAgent owned artifacts.
# - Does not build child/parent packets.
# - Does not route child questions.
# - Does not build uphill answer packets.
# - Does not consume answers at a parent.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.


OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION = (
    "v5_23_7_leaf_execution_result_capture"
)

OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_EXECUTED = (
    "leaf_execution_results_captured"
)
OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED = (
    "leaf_execution_result_capture_blocked"
)

OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_KIND = "leaf_execution_result_capture"


@dataclass(frozen=True)
class ObjectiveAgentLeafExecutionRuntimeRecord:
    leaf_task_id: str
    execution_attempted: bool
    executed: bool

    owner_agent_id: str
    owner_node_id: str
    owner_node_label: str

    leaf_label: str = ""

    status_before: str = ""
    status_after: str = ""

    artifact_ref: str = ""
    artifact_kind: str = ""
    produced_summary: str = ""
    produced_content: str = ""

    execution_result: Optional[ObjectiveAgentLeafTaskExecutionResult] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.execution_result is not None:
            payload["execution_result"] = self.execution_result.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentLeafExecutionRuntimeResult:
    version: str
    executed: bool

    execution_id: str
    execution_kind: str
    status: str

    tree_id: str
    owner_node_id: str
    owner_node_label: str
    owner_agent_id: str = ""

    requested_leaf_task_ids: list[str] = field(default_factory=list)
    attempted_leaf_count: int = 0
    executed_leaf_count: int = 0
    blocked_leaf_count: int = 0

    completed_leaf_task_ids: list[str] = field(default_factory=list)
    artifact_refs: list[str] = field(default_factory=list)

    execution_records: list[ObjectiveAgentLeafExecutionRuntimeRecord] = field(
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

    # V5.23.7 intended mutation.
    executes_leaf_tasks: bool = False
    captures_leaf_result_artifacts: bool = False
    mutates_leaf_task_registry: bool = False

    # Protected boundaries.
    consumes_leaf_results: bool = False
    marks_leaf_tasks_consumed: bool = False
    mutates_owner_agent_state: bool = False
    attaches_artifacts_to_owner_agent_state: bool = False
    routes_child_questions: bool = False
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

        payload["execution_records"] = [
            record.to_dict()
            for record in self.execution_records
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
) -> tuple[int, int]:
    state = get_objective_agent_state_for_node(
        agent_registry,
        owner_node_id,
    )

    if state is None:
        return 0, 0

    return len(state.leaf_task_refs), len(state.consumed_leaf_task_refs)


def validate_leaf_execution_runtime_inputs(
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

    if agent_registry is not None and cleaned_owner_node_id:
        owner_state = get_objective_agent_state_for_node(
            agent_registry,
            cleaned_owner_node_id,
        )

        if owner_state is None:
            blockers.append("missing_owner_agent_state")
        elif leaf_task_ids is not None:
            for leaf_task_id in leaf_task_ids:
                cleaned_leaf_task_id = _clean_text(leaf_task_id)

                if cleaned_leaf_task_id not in owner_state.leaf_task_refs:
                    blockers.append(
                        f"leaf_task_not_attached_to_owner:{cleaned_leaf_task_id}"
                    )

    if leaf_task_ids is not None:
        cleaned_ids = [_clean_text(leaf_task_id) for leaf_task_id in leaf_task_ids]

        if not cleaned_ids:
            blockers.append("missing_leaf_task_ids")

        for leaf_task_id in cleaned_ids:
            if not leaf_task_id:
                blockers.append("blank_leaf_task_id")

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

                if leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_COMPLETE:
                    blockers.append(f"leaf_task_already_complete:{leaf_task_id}")

                if leaf_task.status == OBJECTIVE_AGENT_LEAF_STATUS_CONSUMED:
                    blockers.append(f"leaf_task_already_consumed:{leaf_task_id}")

    return blockers


def _blocked_result(
    *,
    tree: Any = None,
    agent_registry: Optional[ObjectiveAgentRegistry] = None,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry] = None,
    owner_node_id: str = "",
    leaf_task_ids: Optional[list[str]] = None,
    execution_id: str = "",
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentLeafExecutionRuntimeResult:
    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()
    cleaned_owner_node_id = _clean_text(owner_node_id)

    owner_state = get_objective_agent_state_for_node(
        current_agent_registry,
        cleaned_owner_node_id,
    )

    owner_leaf_ref_count, owner_consumed_count = _owner_state_counts(
        agent_registry=current_agent_registry,
        owner_node_id=cleaned_owner_node_id,
    )

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    return ObjectiveAgentLeafExecutionRuntimeResult(
        version=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION,
        executed=False,
        execution_id=(
            _clean_text(execution_id)
            or f"leaf_execution_blocked_{cleaned_owner_node_id or 'missing_owner'}"
        ),
        execution_kind=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_KIND,
        status=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED,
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
        owner_leaf_ref_count_before=owner_leaf_ref_count,
        owner_leaf_ref_count_after=owner_leaf_ref_count,
        owner_consumed_leaf_ref_count_before=owner_consumed_count,
        owner_consumed_leaf_ref_count_after=owner_consumed_count,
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


def _select_owner_leaf_task_ids(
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
        leaf_task = get_objective_agent_leaf_task(
            leaf_registry,
            leaf_task_id,
        )

        if leaf_task is None:
            continue

        if leaf_task.status in {
            OBJECTIVE_AGENT_LEAF_STATUS_PROPOSED,
            OBJECTIVE_AGENT_LEAF_STATUS_READY,
        }:
            selected.append(leaf_task_id)

    return selected


def execute_owner_leaf_tasks_one_layer(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    owner_node_id: str,
    leaf_task_ids: Optional[list[str]] = None,
    execution_id: str = "",
    executed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentLeafExecutionRuntimeResult,
]:
    """
    Execute one owner agent's realized leaf tasks.

    This updates leaf task records to complete and captures result artifacts.
    It does not consume those results into the owning agent state.
    """

    current_agent_registry = agent_registry or make_objective_agent_registry()
    current_leaf_registry = leaf_registry or make_objective_agent_leaf_task_registry()
    cleaned_owner_node_id = _clean_text(owner_node_id)

    selected_leaf_task_ids = _select_owner_leaf_task_ids(
        agent_registry=current_agent_registry,
        leaf_registry=current_leaf_registry,
        owner_node_id=cleaned_owner_node_id,
        leaf_task_ids=leaf_task_ids,
    )

    input_blockers = validate_leaf_execution_runtime_inputs(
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
            execution_id=execution_id,
            message="Cannot execute owner leaf tasks: inputs are invalid.",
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
            execution_id=execution_id,
            message="Cannot execute owner leaf tasks: owner state is missing.",
            blocking_flags=["missing_owner_agent_state"],
        )
        return current_agent_registry, current_leaf_registry, result

    agent_registry_state_count_before = len(current_agent_registry.states_by_node_id)
    leaf_registry_task_count_before = _leaf_registry_count(current_leaf_registry)
    owner_leaf_ref_count_before = len(owner_state_before.leaf_task_refs)
    owner_consumed_leaf_ref_count_before = len(owner_state_before.consumed_leaf_task_refs)

    records: list[ObjectiveAgentLeafExecutionRuntimeRecord] = []

    for leaf_task_id in selected_leaf_task_ids:
        leaf_task_before = get_objective_agent_leaf_task(
            current_leaf_registry,
            leaf_task_id,
        )

        if leaf_task_before is None:
            records.append(
                ObjectiveAgentLeafExecutionRuntimeRecord(
                    leaf_task_id=leaf_task_id,
                    execution_attempted=False,
                    executed=False,
                    owner_agent_id=owner_state_before.agent_id,
                    owner_node_id=owner_state_before.node_id,
                    owner_node_label=owner_state_before.node_label,
                    blocking_flags=["missing_leaf_task"],
                )
            )
            continue

        current_leaf_registry, execution_result = execute_and_update_objective_agent_leaf_task(
            registry=current_leaf_registry,
            leaf_task_id=leaf_task_id,
            executed_at=executed_at,
        )

        records.append(
            ObjectiveAgentLeafExecutionRuntimeRecord(
                leaf_task_id=leaf_task_id,
                execution_attempted=True,
                executed=execution_result.executed,
                owner_agent_id=execution_result.owner_agent_id,
                owner_node_id=execution_result.owner_node_id,
                owner_node_label=execution_result.owner_node_label,
                leaf_label=execution_result.leaf_label,
                status_before=execution_result.status_before,
                status_after=execution_result.status_after,
                artifact_ref=execution_result.artifact_ref,
                artifact_kind=execution_result.artifact_kind,
                produced_summary=execution_result.produced_summary,
                produced_content=execution_result.produced_content,
                execution_result=execution_result,
                warning_flags=list(execution_result.warning_flags),
                blocking_flags=list(execution_result.blocking_flags),
            )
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
            if record.execution_attempted
        ]
    )
    executed_count = len(
        [
            record
            for record in records
            if record.executed
        ]
    )
    blocked_count = len(
        [
            record
            for record in records
            if not record.executed
        ]
    )

    completed_leaf_task_ids = [
        record.leaf_task_id
        for record in records
        if record.executed
    ]
    artifact_refs = [
        record.artifact_ref
        for record in records
        if record.artifact_ref
    ]

    owner_state_after = get_objective_agent_state_for_node(
        current_agent_registry,
        cleaned_owner_node_id,
    )

    owner_leaf_ref_count_after = (
        len(owner_state_after.leaf_task_refs)
        if owner_state_after is not None
        else 0
    )
    owner_consumed_leaf_ref_count_after = (
        len(owner_state_after.consumed_leaf_task_refs)
        if owner_state_after is not None
        else 0
    )

    agent_registry_validation = validate_objective_agent_registry(current_agent_registry)
    leaf_registry_validation = validate_objective_agent_leaf_task_registry(
        current_leaf_registry
    )

    executed = bool(
        executed_count == attempted_count
        and attempted_count > 0
        and not blocking_flags
        and agent_registry_validation.is_valid
        and leaf_registry_validation.is_valid
    )

    result = ObjectiveAgentLeafExecutionRuntimeResult(
        version=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_VERSION,
        executed=executed,
        execution_id=(
            _clean_text(execution_id)
            or f"leaf_execution_{cleaned_owner_node_id}"
        ),
        execution_kind=OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_KIND,
        status=(
            OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_EXECUTED
            if executed
            else OBJECTIVE_AGENT_LEAF_EXECUTION_RUNTIME_STATUS_BLOCKED
        ),
        tree_id=_tree_id(tree),
        owner_node_id=cleaned_owner_node_id,
        owner_node_label=owner_state_before.node_label,
        owner_agent_id=owner_state_before.agent_id,
        requested_leaf_task_ids=list(selected_leaf_task_ids),
        attempted_leaf_count=attempted_count,
        executed_leaf_count=executed_count,
        blocked_leaf_count=blocked_count,
        completed_leaf_task_ids=completed_leaf_task_ids,
        artifact_refs=artifact_refs,
        execution_records=records,
        updated_agent_registry=current_agent_registry,
        updated_leaf_registry=current_leaf_registry,
        agent_registry_valid=agent_registry_validation.is_valid,
        leaf_registry_valid=leaf_registry_validation.is_valid,
        agent_registry_state_count_before=agent_registry_state_count_before,
        agent_registry_state_count_after=len(current_agent_registry.states_by_node_id),
        leaf_registry_task_count_before=leaf_registry_task_count_before,
        leaf_registry_task_count_after=_leaf_registry_count(current_leaf_registry),
        owner_leaf_ref_count_before=owner_leaf_ref_count_before,
        owner_leaf_ref_count_after=owner_leaf_ref_count_after,
        owner_consumed_leaf_ref_count_before=owner_consumed_leaf_ref_count_before,
        owner_consumed_leaf_ref_count_after=owner_consumed_leaf_ref_count_after,
        executes_leaf_tasks=executed,
        captures_leaf_result_artifacts=executed,
        mutates_leaf_task_registry=executed,
        consumes_leaf_results=False,
        marks_leaf_tasks_consumed=False,
        mutates_owner_agent_state=False,
        attaches_artifacts_to_owner_agent_state=False,
        routes_child_questions=False,
        builds_uphill_answer=False,
        consumes_uphill_answer_at_parent=False,
        mutates_runtime_topology=False,
        creates_runtime_tasks=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        message=(
            f"Executed {executed_count} leaf task(s) for {owner_state_before.node_label}."
            if executed
            else "Leaf execution did not complete cleanly."
        ),
        warning_flags=[
            *warning_flags,
            *list(agent_registry_validation.warning_flags),
            *list(leaf_registry_validation.warning_flags),
        ],
        blocking_flags=[
            *blocking_flags,
            *list(agent_registry_validation.blocking_flags),
            *list(leaf_registry_validation.blocking_flags),
        ],
    )

    return current_agent_registry, current_leaf_registry, result


def format_leaf_execution_runtime_result(
    result: ObjectiveAgentLeafExecutionRuntimeResult,
) -> str:
    lines = [
        "LEAF EXECUTION / RESULT CAPTURE",
        "===============================",
        f"Version: {result.version}",
        f"Executed: {result.executed}",
        f"Status: {result.status}",
        f"Owner: {result.owner_node_label} [{result.owner_agent_id}]",
        f"Requested leaves: {len(result.requested_leaf_task_ids)}",
        f"Attempted leaves: {result.attempted_leaf_count}",
        f"Executed leaves: {result.executed_leaf_count}",
        f"Blocked leaves: {result.blocked_leaf_count}",
        f"Leaf registry tasks: {result.leaf_registry_task_count_before} -> {result.leaf_registry_task_count_after}",
        f"Owner leaf refs: {result.owner_leaf_ref_count_before} -> {result.owner_leaf_ref_count_after}",
        f"Owner consumed leaf refs: {result.owner_consumed_leaf_ref_count_before} -> {result.owner_consumed_leaf_ref_count_after}",
        "",
        "Execution boundary:",
        f"- Executes leaf tasks: {result.executes_leaf_tasks}",
        f"- Captures leaf result artifacts: {result.captures_leaf_result_artifacts}",
        f"- Mutates leaf task registry: {result.mutates_leaf_task_registry}",
        f"- Consumes leaf results: {result.consumes_leaf_results}",
        f"- Marks leaf tasks consumed: {result.marks_leaf_tasks_consumed}",
        f"- Mutates owner agent state: {result.mutates_owner_agent_state}",
        f"- Attaches artifacts to owner agent state: {result.attaches_artifacts_to_owner_agent_state}",
        f"- Routes child questions: {result.routes_child_questions}",
        f"- Builds uphill answer: {result.builds_uphill_answer}",
        f"- Creates RuntimeTasks: {result.creates_runtime_tasks}",
        f"- Mutates RuntimeTopology: {result.mutates_runtime_topology}",
        f"- Mutates ObjectiveTree structure: {result.mutates_objective_tree_structure}",
        f"- Recursive execution started: {result.recursive_execution_started}",
    ]

    if result.completed_leaf_task_ids:
        lines.extend(["", "Completed leaf task ids:"])
        lines.extend(f"- {leaf_id}" for leaf_id in result.completed_leaf_task_ids)

    if result.artifact_refs:
        lines.extend(["", "Captured artifact refs:"])
        lines.extend(f"- {artifact_ref}" for artifact_ref in result.artifact_refs)

    if result.execution_records:
        lines.extend(["", "Execution records:"])

        for record in result.execution_records:
            lines.append(f"- {record.leaf_label} [{record.leaf_task_id}]")
            lines.append(f"  Executed: {record.executed}")
            lines.append(f"  Status: {record.status_before} -> {record.status_after}")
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


def objective_agent_leaf_execution_runtime_boundary_summary() -> list[str]:
    return [
        "V5.23.7 executes realized leaf tasks and captures result artifacts.",
        "It uses the existing deterministic V5.16.7 leaf task executor.",
        "It updates ObjectiveAgentLeafTask records to complete.",
        "It stores produced artifact refs and summaries on leaf task records.",
        "It mutates the leaf task registry only.",
        "It does not consume leaf results into the owning ObjectiveAgent state.",
        "It does not mark leaf tasks consumed.",
        "It does not attach result artifacts to ObjectiveAgent state.",
        "It does not route child questions.",
        "It does not build uphill answer packets.",
        "It does not consume answers at a parent.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "No live AI/provider call.",
        "No Artificial Judgment routing/control.",
        f"Leaf executor version: {OBJECTIVE_AGENT_LEAF_EXECUTION_VERSION}.",
    ]