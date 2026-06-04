from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_ACTIVE,
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
    OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
    ObjectiveAgentState,
    objective_agent_state_with_cycle_record,
    objective_agent_state_with_status,
    validate_objective_agent_state,
)
from objective_agent_cycle_budget import (
    OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
    normalize_objective_agent_cycle_budget,
    spend_objective_agent_cycle_budget,
    validate_objective_agent_cycle_budget,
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
from objective_agent_runtime import (
    ObjectiveAgentActivationContext,
    build_objective_agent_activation_context,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.14
# BOUNDED MULTI-STEP OBJECTIVE AGENT CYCLE PROOF
# ============================================================
#
# Purpose:
# - Prove an ObjectiveAgent can run a bounded multi-step cycle.
# - Spend the V5.16.5 cycle budget over several deterministic substeps.
# - Record substep notes, artifact refs, created leaf refs, and budget usage.
# - Save one completed ObjectiveAgent cycle into the registry.
# - Refresh lightweight ObjectiveTree node metadata from updated agent state.
#
# Boundary:
# - Backend deterministic multi-step proof only.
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


OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION = (
    "v5_16_14_bounded_multi_step_objective_agent_cycle"
)

OBJECTIVE_AGENT_BOUNDED_SCRIPTED_SOURCE = (
    "v5_16_14_deterministic_scripted_substep_runner"
)


@dataclass(frozen=True)
class ObjectiveAgentBoundedCycleSubstep:
    substep_id: str
    label: str
    instruction: str

    calls_required: int = 1
    steps_required: int = 1

    produced_summary: str = ""
    produced_artifact_ref: str = ""
    created_leaf_ref: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentBoundedCycleSubstepResult:
    substep_id: str
    label: str

    ran: bool
    budget_allowed: bool

    calls_required: int
    steps_required: int
    calls_used_after: int
    steps_used_after: int

    produced_summary: str = ""
    produced_artifact_ref: str = ""
    created_leaf_ref: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentBoundedCycleResult:
    version: str
    ran: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str
    agent_id: str = ""

    status_before: str = ""
    status_after: str = ""
    stop_reason: str = ""

    cycle_index: int = 0
    substep_count: int = 0
    completed_substep_count: int = 0

    produced_artifact_refs: list[str] = field(default_factory=list)
    created_leaf_refs: list[str] = field(default_factory=list)

    budget_max_calls: int = 0
    budget_calls_used: int = 0
    budget_max_steps: int = 0
    budget_steps_used: int = 0

    context_built: bool = False
    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    cycle_note: str = ""
    local_state_summary: str = ""

    substep_results: list[ObjectiveAgentBoundedCycleSubstepResult] = field(
        default_factory=list
    )

    updated_state: Optional[ObjectiveAgentState] = None
    context: Optional[ObjectiveAgentActivationContext] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

        if self.context is not None:
            payload["context"] = self.context.to_dict()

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


def _make_substep_artifact_ref(
    *,
    node_id: str,
    cycle_index: int,
    substep_index: int,
) -> str:
    cleaned_node_id = _clean_text(node_id) or "missing_node"

    return (
        f"bounded_agent_artifact_{cleaned_node_id}_"
        f"cycle_{cycle_index}_step_{substep_index}_{uuid4().hex[:8]}"
    )


def _blocked_result(
    *,
    tree: Any = None,
    objective_node_id: str = "",
    agent_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentBoundedCycleResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentBoundedCycleResult(
        version=OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
        ran=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=_node_label(tree, cleaned_node_id),
        agent_id=agent_id,
        message=message,
        blocking_flags=list(blocking_flags),
    )


def build_default_bounded_agent_substeps_for_node(
    *,
    node_label: str,
) -> list[ObjectiveAgentBoundedCycleSubstep]:
    """
    Build the default deterministic three-substep proof script.

    This is intentionally generic enough for any ObjectiveAgent node.
    """

    cleaned_label = _clean_text(node_label) or "ObjectiveAgent"

    return [
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="inspect_assignment",
            label="Inspect assignment",
            instruction=f"Review {cleaned_label}'s assignment and local context.",
            produced_summary=(
                f"{cleaned_label} inspected its assignment and immediate context."
            ),
        ),
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="draft_local_plan",
            label="Draft local plan",
            instruction=f"Draft a small local plan for {cleaned_label}.",
            produced_summary=(
                f"{cleaned_label} drafted a compact local plan."
            ),
        ),
        ObjectiveAgentBoundedCycleSubstep(
            substep_id="produce_agent_artifact",
            label="Produce agent artifact",
            instruction=f"Produce one bounded artifact for {cleaned_label}.",
            produced_summary=(
                f"{cleaned_label} produced a bounded multi-step cycle artifact."
            ),
        ),
    ]


def run_bounded_objective_agent_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    substeps: Optional[list[ObjectiveAgentBoundedCycleSubstep]] = None,
    cycle_budget: Optional[ObjectiveAgentCycleBudget] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentBoundedCycleResult]:
    """
    Run one bounded multi-step ObjectiveAgent cycle.

    This records one ObjectiveAgent cycle with multiple deterministic substeps
    inside it. It proves budgeted multi-step behavior without a live provider.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run bounded ObjectiveAgent cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run bounded ObjectiveAgent cycle: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    node_label = _node_label(tree, cleaned_node_id)
    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        bind_to_node_metadata=True,
        created_at=actual_started_at,
        bound_at=actual_started_at,
    )

    if not binding_result.bound:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run bounded ObjectiveAgent cycle: agent binding failed.",
            blocking_flags=list(binding_result.blocking_flags),
        )

    state_before = get_objective_agent_state_for_node(
        registry,
        cleaned_node_id,
    )

    if state_before is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run bounded ObjectiveAgent cycle: agent state missing.",
            blocking_flags=["missing_agent_state_for_node"],
        )

    state_validation = validate_objective_agent_state(state_before)

    if not state_validation.is_valid:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            agent_id=state_before.agent_id,
            message="Cannot run bounded ObjectiveAgent cycle: agent state invalid.",
            blocking_flags=list(state_validation.blocking_flags),
        )

    script = list(substeps or build_default_bounded_agent_substeps_for_node(
        node_label=node_label,
    ))

    budget = normalize_objective_agent_cycle_budget(
        cycle_budget,
        default_max_calls=len(script) or 1,
        default_max_steps=len(script) or 1,
    )

    budget_validation = validate_objective_agent_cycle_budget(budget)

    if not budget_validation.can_continue:
        blocked_state = objective_agent_state_with_cycle_record(
            state_before,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            cycle_note=(
                "Bounded ObjectiveAgent cycle blocked before substeps: "
                "cycle budget exhausted."
            ),
            warning_flags=list(budget_validation.warning_flags),
            blocking_flags=list(
                budget_validation.blocking_flags
                or ["bounded_cycle_budget_exhausted_before_start"]
            ),
            started_at=actual_started_at,
            completed_at=actual_completed_at,
        )

        exhausted_budget = replace(
            budget,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
        )

        blocked_state = replace(
            blocked_state,
            cycle_budget=exhausted_budget,
            metadata={
                **dict(blocked_state.metadata),
                "bounded_cycle_version": OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
                "cycle_budget_version": OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
                "bounded_cycle_blocked_before_substeps": True,
                "cycle_budget": exhausted_budget.to_dict(),
            },
        )

        registry = update_objective_agent_state_in_registry(
            registry=registry,
            state=blocked_state,
        )

        refresh_result = refresh_objective_agent_node_metadata_from_registry(
            tree=tree,
            registry=registry,
            objective_node_id=cleaned_node_id,
            bound_at=actual_completed_at,
        )

        return registry, ObjectiveAgentBoundedCycleResult(
            version=OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
            ran=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=blocked_state.agent_id,
            status_before=state_before.status,
            status_after=blocked_state.status,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            cycle_index=blocked_state.cycle_index,
            budget_max_calls=exhausted_budget.max_calls,
            budget_calls_used=exhausted_budget.calls_used,
            budget_max_steps=exhausted_budget.max_steps,
            budget_steps_used=exhausted_budget.steps_used,
            context_built=False,
            node_metadata_refreshed=refresh_result.bound,
            registry_state_count=len(registry.states_by_node_id),
            cycle_note=blocked_state.latest_cycle_note,
            updated_state=blocked_state,
            message=(
                f"{node_label} bounded cycle blocked before substeps: "
                "budget exhausted."
            ),
            warning_flags=list(budget_validation.warning_flags),
            blocking_flags=list(
                budget_validation.blocking_flags
                or ["bounded_cycle_budget_exhausted_before_start"]
            ),
        )

    active_state = objective_agent_state_with_status(
        state_before,
        status=OBJECTIVE_AGENT_STATUS_ACTIVE,
        readiness="running_bounded_multi_step_cycle",
        note="",
        updated_at=actual_started_at,
    )

    active_state = replace(
        active_state,
        metadata={
            **dict(active_state.metadata),
            "bounded_cycle_version": OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
            "last_bounded_cycle_started_at": actual_started_at,
            "preserves_prior_latest_cycle_note_for_bounded_context": True,
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=active_state,
    )

    context = build_objective_agent_activation_context(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
    )

    next_cycle_index = int(state_before.cycle_index or 0) + 1
    current_budget = budget
    substep_results: list[ObjectiveAgentBoundedCycleSubstepResult] = []
    produced_summaries: list[str] = []
    produced_artifact_refs: list[str] = []
    created_leaf_refs: list[str] = []
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    for substep_index, substep in enumerate(script, start=1):
        use_result = spend_objective_agent_cycle_budget(
            current_budget,
            calls=substep.calls_required,
            steps=substep.steps_required,
            success_stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        )
        current_budget = use_result.budget_after

        if not use_result.allowed:
            blocking_flags.extend(use_result.blocking_flags)

            substep_results.append(
                ObjectiveAgentBoundedCycleSubstepResult(
                    substep_id=substep.substep_id,
                    label=substep.label,
                    ran=False,
                    budget_allowed=False,
                    calls_required=substep.calls_required,
                    steps_required=substep.steps_required,
                    calls_used_after=current_budget.calls_used,
                    steps_used_after=current_budget.steps_used,
                    warning_flags=list(use_result.warning_flags),
                    blocking_flags=list(use_result.blocking_flags),
                )
            )
            break

        artifact_ref = _clean_text(substep.produced_artifact_ref)

        if not artifact_ref:
            artifact_ref = _make_substep_artifact_ref(
                node_id=cleaned_node_id,
                cycle_index=next_cycle_index,
                substep_index=substep_index,
            )

        leaf_ref = _clean_text(substep.created_leaf_ref)
        summary = (
            _clean_text(substep.produced_summary)
            or f"{node_label} completed substep {substep_index}: {substep.label}."
        )

        produced_summaries.append(summary)
        produced_artifact_refs.append(artifact_ref)

        if leaf_ref:
            created_leaf_refs.append(leaf_ref)

        substep_results.append(
            ObjectiveAgentBoundedCycleSubstepResult(
                substep_id=substep.substep_id,
                label=substep.label,
                ran=True,
                budget_allowed=True,
                calls_required=substep.calls_required,
                steps_required=substep.steps_required,
                calls_used_after=current_budget.calls_used,
                steps_used_after=current_budget.steps_used,
                produced_summary=summary,
                produced_artifact_ref=artifact_ref,
                created_leaf_ref=leaf_ref,
                warning_flags=list(use_result.warning_flags),
                blocking_flags=[],
            )
        )

    completed_substeps = [result for result in substep_results if result.ran]
    all_substeps_completed = len(completed_substeps) == len(script)

    status_after = (
        OBJECTIVE_AGENT_STATUS_READY
        if all_substeps_completed
        else OBJECTIVE_AGENT_STATUS_BLOCKED
    )

    stop_reason = (
        OBJECTIVE_AGENT_STOP_REASON_READY
        if all_substeps_completed
        else OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED
    )

    if not all_substeps_completed and not blocking_flags:
        blocking_flags.append("bounded_cycle_stopped_before_all_substeps")

    cycle_note = (
        f"{node_label} completed bounded multi-step cycle with "
        f"{len(completed_substeps)}/{len(script)} substep(s)."
    )

    local_state_summary = "\n".join(
        f"- {summary}" for summary in produced_summaries
    ).strip()

    updated_state = objective_agent_state_with_cycle_record(
        active_state,
        status_after=status_after,
        stop_reason=stop_reason,
        cycle_note=cycle_note,
        produced_artifact_refs=produced_artifact_refs,
        consumed_leaf_refs=[],
        created_leaf_refs=created_leaf_refs,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    updated_state = replace(
        updated_state,
        local_state_summary=local_state_summary,
        latest_agent_artifact_ref=(
            produced_artifact_refs[-1]
            if produced_artifact_refs
            else updated_state.latest_agent_artifact_ref
        ),
        cycle_budget=current_budget,
        metadata={
            **dict(updated_state.metadata),
            "bounded_cycle_version": OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
            "bounded_scripted_source": OBJECTIVE_AGENT_BOUNDED_SCRIPTED_SOURCE,
            "cycle_budget_version": OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
            "cycle_budget": current_budget.to_dict(),
            "substep_count": len(script),
            "completed_substep_count": len(completed_substeps),
            "substep_results": [
                substep_result.to_dict()
                for substep_result in substep_results
            ],
            "bounded_cycle_all_substeps_completed": all_substeps_completed,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        bound_at=actual_completed_at,
    )

    node = tree.get_node(cleaned_node_id)
    metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = metadata.get("v5_16_objective_agent", {})

    if isinstance(agent_metadata, dict):
        agent_metadata["bounded_cycle_version"] = OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION
        agent_metadata["bounded_cycle_substep_count"] = len(script)
        agent_metadata["bounded_cycle_completed_substep_count"] = len(completed_substeps)
        agent_metadata["bounded_cycle_all_substeps_completed"] = all_substeps_completed
        agent_metadata["bounded_cycle_calls_used"] = current_budget.calls_used
        agent_metadata["bounded_cycle_steps_used"] = current_budget.steps_used
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        all_substeps_completed
        and refresh_result.bound
        and registry_validation.is_valid
    )

    return registry, ObjectiveAgentBoundedCycleResult(
        version=OBJECTIVE_AGENT_BOUNDED_CYCLE_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=updated_state.agent_id,
        status_before=state_before.status,
        status_after=updated_state.status,
        stop_reason=stop_reason,
        cycle_index=updated_state.cycle_index,
        substep_count=len(script),
        completed_substep_count=len(completed_substeps),
        produced_artifact_refs=produced_artifact_refs,
        created_leaf_refs=created_leaf_refs,
        budget_max_calls=current_budget.max_calls,
        budget_calls_used=current_budget.calls_used,
        budget_max_steps=current_budget.max_steps,
        budget_steps_used=current_budget.steps_used,
        context_built=True,
        node_metadata_refreshed=refresh_result.bound,
        registry_state_count=len(registry.states_by_node_id),
        cycle_note=cycle_note,
        local_state_summary=local_state_summary,
        substep_results=substep_results,
        updated_state=updated_state,
        context=context,
        message=(
            f"{node_label} completed bounded multi-step cycle."
            if ran
            else f"{node_label} bounded multi-step cycle stopped before completion."
        ),
        warning_flags=[
            *warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_bounded_objective_agent_cycle_result(
    result: ObjectiveAgentBoundedCycleResult,
) -> str:
    lines = [
        "BOUNDED OBJECTIVE AGENT CYCLE RESULT",
        "====================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Stop reason: {result.stop_reason}",
        f"Substeps: {result.completed_substep_count}/{result.substep_count}",
        f"Budget calls: {result.budget_calls_used}/{result.budget_max_calls}",
        f"Budget steps: {result.budget_steps_used}/{result.budget_max_steps}",
        f"Context built: {result.context_built}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.cycle_note:
        lines.extend(["", "Cycle note:", result.cycle_note])

    if result.substep_results:
        lines.extend(["", "Substep results:"])
        for substep_result in result.substep_results:
            lines.append(
                f"- {substep_result.label}: ran={substep_result.ran}, "
                f"calls={substep_result.calls_used_after}, "
                f"steps={substep_result.steps_used_after}"
            )

    if result.local_state_summary:
        lines.extend(["", "Local state summary:", result.local_state_summary])

    if result.produced_artifact_refs:
        lines.extend(["", "Produced artifact refs:"])
        lines.extend(f"- {ref}" for ref in result.produced_artifact_refs)

    if result.created_leaf_refs:
        lines.extend(["", "Created leaf refs:"])
        lines.extend(f"- {ref}" for ref in result.created_leaf_refs)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()