from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_DORMANT,
    OBJECTIVE_AGENT_STATUS_READY,
    OBJECTIVE_AGENT_STOP_REASON_READY,
    ObjectiveAgentCycleBudget,
    ObjectiveAgentState,
    objective_agent_state_with_status,
    validate_objective_agent_state,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
)
from objective_agent_runtime import (
    OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE,
    OBJECTIVE_AGENT_RUNTIME_VERSION,
    ObjectiveAgentActivationContext,
    ObjectiveAgentActivationResult,
    ObjectiveAgentCycleProviderResult,
    activate_single_objective_agent_cycle,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.4
# OBJECTIVE AGENT SLEEP / WAKE REACTIVATION PROOF
# ============================================================
#
# Purpose:
# - Prove one ObjectiveAgent can activate, persist state, sleep/dormant,
#   wake/reactivate, and continue with prior state/cycle history visible.
# - Preserve the idea that the model is not continuously alive; the agent is
#   persistent state plus repeated bounded activation cycles.
#
# Boundary:
# - Backend sleep/wake proof only.
# - No live AI/provider network call required.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent-agent synthesis.
# - No autonomous tree traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_SLEEP_WAKE_VERSION = (
    "v5_16_4_objective_agent_sleep_wake_reactivation_proof"
)

OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE = (
    "v5_16_4_sleep_wake_reactivation_provider"
)


@dataclass(frozen=True)
class ObjectiveAgentSleepResult:
    version: str
    slept: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    status_before: str = ""
    status_after: str = ""
    cycle_index: int = 0
    metadata_refreshed: bool = False

    sleep_note: str = ""
    message: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentWakeReactivationResult:
    version: str
    reactivated: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    status_before_wake: str = ""
    status_after_reactivation: str = ""

    prior_cycle_index_seen: int = 0
    new_cycle_index: int = 0

    prior_artifact_refs_seen: list[str] = field(default_factory=list)
    produced_artifact_refs: list[str] = field(default_factory=list)

    prior_cycle_note_seen: str = ""
    new_cycle_note: str = ""

    continued_from_prior_state: bool = False
    activation_result: Optional[ObjectiveAgentActivationResult] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.activation_result is not None:
            payload["activation_result"] = self.activation_result.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _node_label(tree: Any, node_id: str) -> str:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return ""

    if node_id not in tree.nodes_by_id:
        return ""

    node = tree.get_node(node_id)
    return _clean_text(getattr(node, "label", "")) or node_id


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _blocked_sleep_result(
    *,
    tree: Any = None,
    objective_node_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentSleepResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentSleepResult(
        version=OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
        slept=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=_node_label(tree, cleaned_node_id),
        message=message,
        blocking_flags=list(blocking_flags),
    )


def _blocked_wake_result(
    *,
    tree: Any = None,
    objective_node_id: str = "",
    message: str,
    blocking_flags: list[str],
) -> ObjectiveAgentWakeReactivationResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentWakeReactivationResult(
        version=OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
        reactivated=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=_node_label(tree, cleaned_node_id),
        message=message,
        blocking_flags=list(blocking_flags),
    )


def put_objective_agent_to_sleep(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
    sleep_note: str = "",
    slept_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentSleepResult]:
    """
    Mark a registered ObjectiveAgent dormant while preserving all prior state.

    This is the explicit sleep half of the V5.16.4 proof.
    """

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_sleep_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot sleep ObjectiveAgent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_sleep_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot sleep ObjectiveAgent: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state is None:
        return registry, _blocked_sleep_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot sleep ObjectiveAgent: no agent state exists for node.",
            blocking_flags=["missing_agent_state_for_node"],
        )

    validation = validate_objective_agent_state(state)

    if not validation.is_valid:
        return registry, _blocked_sleep_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot sleep ObjectiveAgent: state failed validation.",
            blocking_flags=list(validation.blocking_flags),
        )

    actual_slept_at = _clean_text(slept_at) or _utc_now_iso()
    actual_sleep_note = (
        _clean_text(sleep_note)
        or f"{state.node_label} agent is dormant after cycle {state.cycle_index}."
    )

    sleeping_state = objective_agent_state_with_status(
        state,
        status=OBJECTIVE_AGENT_STATUS_DORMANT,
        readiness="sleeping_until_next_activation",
        note="",
        updated_at=actual_slept_at,
    )

    sleeping_state = replace(
        sleeping_state,
        metadata={
            **dict(sleeping_state.metadata),
            "sleep_wake_version": OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
            "last_sleep_note": actual_sleep_note,
            "last_slept_at": actual_slept_at,
            "preserves_latest_cycle_note": True,
        },
    )

    registry = update_objective_agent_state_in_registry(
        registry=registry,
        state=sleeping_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        bound_at=actual_slept_at,
    )

    slept = refresh_result.bound

    return registry, ObjectiveAgentSleepResult(
        version=OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
        slept=slept,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=sleeping_state.node_label,
        agent_id=sleeping_state.agent_id,
        status_before=state.status,
        status_after=sleeping_state.status,
        cycle_index=sleeping_state.cycle_index,
        metadata_refreshed=refresh_result.bound,
        sleep_note=actual_sleep_note,
        message=(
            f"ObjectiveAgent {sleeping_state.node_label} slept after cycle "
            f"{sleeping_state.cycle_index}."
            if slept
            else f"ObjectiveAgent {sleeping_state.node_label} sleep metadata refresh failed."
        ),
        warning_flags=list(validation.warning_flags),
        blocking_flags=[] if slept else list(refresh_result.blocking_flags),
    )


def sleep_wake_reactivation_provider(
    context: ObjectiveAgentActivationContext,
    state: ObjectiveAgentState,
    budget: ObjectiveAgentCycleBudget,
) -> ObjectiveAgentCycleProviderResult:
    """
    Deterministic provider-shaped result that must see prior state.

    It proves the wake cycle is not starting from scratch.
    """

    prior_cycle_index = int(context.prior_cycle_index or 0)
    prior_artifacts = list(context.prior_artifact_refs)

    if prior_cycle_index <= 0:
        return ObjectiveAgentCycleProviderResult(
            provider_source=OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE,
            succeeded=False,
            cycle_note="Reactivation blocked: no prior cycle index was visible.",
            local_state_summary="",
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason="missing_prior_cycle_state",
            blocking_flags=["missing_prior_cycle_state"],
        )

    if not prior_artifacts:
        return ObjectiveAgentCycleProviderResult(
            provider_source=OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE,
            succeeded=False,
            cycle_note="Reactivation blocked: no prior artifact refs were visible.",
            local_state_summary="",
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason="missing_prior_artifact_refs",
            blocking_flags=["missing_prior_artifact_refs"],
        )

    next_cycle_index = prior_cycle_index + 1
    artifact_ref = (
        f"agent_artifact_{context.node_id}_reactivated_cycle_{next_cycle_index}"
    )

    summary = (
        f"{context.node_label} continued from prior cycle {prior_cycle_index}. "
        f"Prior artifacts seen: {', '.join(prior_artifacts)}. "
        f"Prior note: {context.prior_latest_cycle_note or '(none)'}"
    )

    return ObjectiveAgentCycleProviderResult(
        provider_source=OBJECTIVE_AGENT_REACTIVATION_PROVIDER_SOURCE,
        succeeded=True,
        cycle_note=(
            f"{context.node_label} woke and continued from cycle "
            f"{prior_cycle_index} into cycle {next_cycle_index}."
        ),
        local_state_summary=summary,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        produced_artifact_refs=[artifact_ref],
        produced_artifact_text=summary,
        warning_flags=[],
        blocking_flags=[],
    )


def wake_and_reactivate_objective_agent(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
    cycle_budget: Optional[ObjectiveAgentCycleBudget] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentWakeReactivationResult]:
    """
    Wake a dormant ObjectiveAgent and run one reactivation cycle.

    The provider used here requires prior cycle/artifact context, so a passing
    result proves the agent continued from saved state.
    """

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_wake_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot wake ObjectiveAgent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_wake_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot wake ObjectiveAgent: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    state_before = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state_before is None:
        return registry, _blocked_wake_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot wake ObjectiveAgent: no agent state exists for node.",
            blocking_flags=["missing_agent_state_for_node"],
        )

    prior_status = state_before.status
    prior_cycle_index = state_before.cycle_index
    prior_artifact_refs = list(state_before.owned_artifact_refs)
    prior_cycle_note = state_before.latest_cycle_note

    registry, activation_result = activate_single_objective_agent_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        provider=sleep_wake_reactivation_provider,
        cycle_budget=cycle_budget or ObjectiveAgentCycleBudget(max_calls=1, max_steps=1),
        started_at=started_at,
        completed_at=completed_at,
    )

    updated_state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    continued = (
        activation_result.activated
        and activation_result.context is not None
        and activation_result.context.prior_cycle_index == prior_cycle_index
        and prior_cycle_index > 0
        and bool(prior_artifact_refs)
        and all(
            ref in activation_result.context.prior_artifact_refs
            for ref in prior_artifact_refs
        )
        and updated_state is not None
        and updated_state.cycle_index == prior_cycle_index + 1
    )

    return registry, ObjectiveAgentWakeReactivationResult(
        version=OBJECTIVE_AGENT_SLEEP_WAKE_VERSION,
        reactivated=continued,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=_node_label(tree, cleaned_node_id),
        agent_id=state_before.agent_id,
        status_before_wake=prior_status,
        status_after_reactivation=(
            updated_state.status if updated_state is not None else ""
        ),
        prior_cycle_index_seen=(
            activation_result.context.prior_cycle_index
            if activation_result.context is not None
            else 0
        ),
        new_cycle_index=(
            updated_state.cycle_index if updated_state is not None else 0
        ),
        prior_artifact_refs_seen=(
            list(activation_result.context.prior_artifact_refs)
            if activation_result.context is not None
            else []
        ),
        produced_artifact_refs=list(activation_result.produced_artifact_refs),
        prior_cycle_note_seen=(
            activation_result.context.prior_latest_cycle_note
            if activation_result.context is not None
            else ""
        ),
        new_cycle_note=activation_result.cycle_note,
        continued_from_prior_state=continued,
        activation_result=activation_result,
        message=(
            f"ObjectiveAgent {_node_label(tree, cleaned_node_id)} woke and continued "
            f"from prior cycle {prior_cycle_index}."
            if continued
            else f"ObjectiveAgent {_node_label(tree, cleaned_node_id)} wake/reactivation did not prove continuation."
        ),
        warning_flags=list(activation_result.warning_flags),
        blocking_flags=list(activation_result.blocking_flags),
    )


def format_objective_agent_sleep_result(result: ObjectiveAgentSleepResult) -> str:
    lines = [
        "OBJECTIVE AGENT SLEEP RESULT",
        "============================",
        f"Version: {result.version}",
        f"Slept: {result.slept}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Metadata refreshed: {result.metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.sleep_note:
        lines.extend(["", "Sleep note:", result.sleep_note])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_wake_reactivation_result(
    result: ObjectiveAgentWakeReactivationResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT WAKE / REACTIVATION RESULT",
        "==========================================",
        f"Version: {result.version}",
        f"Reactivated: {result.reactivated}",
        f"Continued from prior state: {result.continued_from_prior_state}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Status: {result.status_before_wake} -> {result.status_after_reactivation}",
        f"Prior cycle index seen: {result.prior_cycle_index_seen}",
        f"New cycle index: {result.new_cycle_index}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.prior_artifact_refs_seen:
        lines.extend(["", "Prior artifact refs seen:"])
        lines.extend(f"- {ref}" for ref in result.prior_artifact_refs_seen)

    if result.produced_artifact_refs:
        lines.extend(["", "Produced artifact refs:"])
        lines.extend(f"- {ref}" for ref in result.produced_artifact_refs)

    if result.prior_cycle_note_seen:
        lines.extend(["", "Prior cycle note seen:", result.prior_cycle_note_seen])

    if result.new_cycle_note:
        lines.extend(["", "New cycle note:", result.new_cycle_note])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()