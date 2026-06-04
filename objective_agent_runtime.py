from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Callable, Optional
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
    format_objective_agent_state_compact,
    objective_agent_state_with_cycle_record,
    objective_agent_state_with_status,
    validate_objective_agent_state,
)
from objective_agent_registry import (
    OBJECTIVE_AGENT_REGISTRY_VERSION,
    ObjectiveAgentRegistry,
    acquire_or_initialize_objective_agent_state_for_node,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)
from objective_agent_cycle_budget import (
    OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
    normalize_objective_agent_cycle_budget,
    spend_objective_agent_cycle_budget,
    validate_objective_agent_cycle_budget,
)


# ============================================================
# PROJECT CRANKSHAFT V5.16.3 / V5.16.5
# SINGLE OBJECTIVE AGENT ACTIVATION CYCLE + BUDGET GATE
# ============================================================
#
# Purpose:
# - Activate one ObjectiveTree node-agent for one bounded cycle.
# - Build a local chainmail-style activation context.
# - Enforce the V5.16.5 ObjectiveAgent cycle budget.
# - Run a deterministic fake/provider-shaped cycle result.
# - Save updated ObjectiveAgentState into the registry.
# - Refresh lightweight ObjectiveTree node metadata from registry state.
#
# Boundary:
# - One-cycle backend proof only.
# - No live AI/provider network call required.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf-task execution.
# - No parent-agent synthesis yet.
# - No autonomous tree traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_RUNTIME_VERSION = (
    "v5_16_3_single_objective_agent_activation_cycle"
)

OBJECTIVE_AGENT_CONTEXT_VERSION = (
    "v5_16_3_objective_agent_activation_context"
)

OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE = (
    "v5_16_3_deterministic_fake_agent_cycle_provider"
)


@dataclass(frozen=True)
class ObjectiveAgentActivationContext:
    version: str

    tree_id: str
    node_id: str
    node_label: str
    node_depth: int
    node_description: str

    agent_id: str
    agent_role: str
    assignment: str
    prior_status: str
    prior_cycle_index: int
    prior_local_state_summary: str
    prior_latest_cycle_note: str
    prior_artifact_refs: list[str] = field(default_factory=list)

    parent_node_id: str = ""
    parent_label: str = ""

    sibling_node_refs: list[str] = field(default_factory=list)
    sibling_labels: list[str] = field(default_factory=list)

    immediate_child_refs: list[str] = field(default_factory=list)
    immediate_child_labels: list[str] = field(default_factory=list)

    context_scope_note: str = (
        "Local chainmail context only: own state, parent, siblings, and "
        "immediate children. No full-tree raw context flood."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentCycleProviderResult:
    provider_source: str
    succeeded: bool

    cycle_note: str
    local_state_summary: str

    status_after: str = OBJECTIVE_AGENT_STATUS_READY
    stop_reason: str = OBJECTIVE_AGENT_STOP_REASON_READY

    produced_artifact_refs: list[str] = field(default_factory=list)
    produced_artifact_text: str = ""

    created_leaf_refs: list[str] = field(default_factory=list)
    consumed_leaf_refs: list[str] = field(default_factory=list)

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    raw_provider_payload: Any = None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["raw_provider_payload"] = str(self.raw_provider_payload or "")
        return payload


@dataclass(frozen=True)
class ObjectiveAgentActivationResult:
    version: str
    activated: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""
    cycle_index: int = 0

    status_before: str = ""
    status_after: str = ""
    stop_reason: str = ""

    provider_source: str = ""
    produced_artifact_refs: list[str] = field(default_factory=list)
    created_leaf_refs: list[str] = field(default_factory=list)
    consumed_leaf_refs: list[str] = field(default_factory=list)

    context_built: bool = False
    registry_state_count: int = 0
    metadata_refreshed: bool = False

    cycle_note: str = ""
    local_state_summary: str = ""
    message: str = ""

    updated_state: Optional[ObjectiveAgentState] = None
    context: Optional[ObjectiveAgentActivationContext] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.updated_state is not None:
            payload["updated_state"] = self.updated_state.to_dict()

        if self.context is not None:
            payload["context"] = self.context.to_dict()

        return payload


ObjectiveAgentCycleProvider = Callable[
    [ObjectiveAgentActivationContext, ObjectiveAgentState, ObjectiveAgentCycleBudget],
    ObjectiveAgentCycleProviderResult | dict[str, Any] | str,
]


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _safe_node_label(node: Any) -> str:
    return _clean_text(getattr(node, "label", "")) or _clean_text(
        getattr(node, "objective_node_id", "")
    )


def _make_artifact_ref(node_id: str, cycle_index: int) -> str:
    cleaned_node_id = _clean_text(node_id) or "missing_node"
    return f"agent_artifact_{cleaned_node_id}_cycle_{cycle_index}_{uuid4().hex[:8]}"


def _blocked_result(
    *,
    tree_id: str = "",
    objective_node_id: str = "",
    objective_node_label: str = "",
    agent_id: str = "",
    message: str,
    blocking_flags: list[str],
    registry: Optional[ObjectiveAgentRegistry] = None,
) -> ObjectiveAgentActivationResult:
    return ObjectiveAgentActivationResult(
        version=OBJECTIVE_AGENT_RUNTIME_VERSION,
        activated=False,
        tree_id=tree_id,
        objective_node_id=objective_node_id,
        objective_node_label=objective_node_label,
        agent_id=agent_id,
        registry_state_count=(
            len(registry.states_by_node_id)
            if registry is not None
            else 0
        ),
        message=message,
        blocking_flags=list(blocking_flags),
    )


def build_objective_agent_activation_context(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    objective_node_id: str,
) -> ObjectiveAgentActivationContext:
    """
    Build the local context package for one ObjectiveAgent activation.

    This intentionally uses local chainmail context:
    - selected node;
    - current agent state;
    - parent;
    - siblings;
    - immediate children.

    It does not dump the whole ObjectiveTree.
    """

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        raise ValueError("missing_objective_tree")

    if cleaned_node_id not in tree.nodes_by_id:
        raise ValueError("objective_node_missing")

    state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state is None:
        raise ValueError("missing_agent_state_for_node")

    node = tree.get_node(cleaned_node_id)
    tree_id = _clean_text(getattr(tree, "tree_id", ""))

    parent_node_id = _clean_text(getattr(node, "parent_objective_node_id", ""))
    parent_label = ""

    if parent_node_id and parent_node_id in tree.nodes_by_id:
        parent_label = _safe_node_label(tree.get_node(parent_node_id))

    sibling_refs: list[str] = []
    sibling_labels: list[str] = []

    if parent_node_id and parent_node_id in tree.nodes_by_id:
        for sibling in tree.get_children(parent_node_id):
            sibling_id = _clean_text(getattr(sibling, "objective_node_id", ""))
            if not sibling_id or sibling_id == cleaned_node_id:
                continue

            sibling_refs.append(sibling_id)
            sibling_labels.append(_safe_node_label(sibling))

    child_refs: list[str] = []
    child_labels: list[str] = []

    for child in tree.get_children(cleaned_node_id):
        child_id = _clean_text(getattr(child, "objective_node_id", ""))
        if not child_id:
            continue

        child_refs.append(child_id)
        child_labels.append(_safe_node_label(child))

    return ObjectiveAgentActivationContext(
        version=OBJECTIVE_AGENT_CONTEXT_VERSION,
        tree_id=tree_id,
        node_id=cleaned_node_id,
        node_label=_safe_node_label(node),
        node_depth=int(getattr(node, "depth", 0) or 0),
        node_description=_clean_text(getattr(node, "description", "")),
        agent_id=state.agent_id,
        agent_role=state.role,
        assignment=state.assignment,
        prior_status=state.status,
        prior_cycle_index=state.cycle_index,
        prior_local_state_summary=state.local_state_summary,
        prior_latest_cycle_note=state.latest_cycle_note,
        prior_artifact_refs=list(state.owned_artifact_refs),
        parent_node_id=parent_node_id,
        parent_label=parent_label,
        sibling_node_refs=sibling_refs,
        sibling_labels=sibling_labels,
        immediate_child_refs=child_refs,
        immediate_child_labels=child_labels,
    )


def deterministic_fake_objective_agent_cycle_provider(
    context: ObjectiveAgentActivationContext,
    state: ObjectiveAgentState,
    budget: ObjectiveAgentCycleBudget,
) -> ObjectiveAgentCycleProviderResult:
    """
    Deterministic fake provider-shaped result for V5.16.3.

    This proves the activation pipeline without a live provider call.
    """

    next_cycle_index = int(state.cycle_index or 0) + 1
    artifact_ref = _make_artifact_ref(context.node_id, next_cycle_index)

    sibling_text = (
        ", ".join(context.sibling_labels)
        if context.sibling_labels
        else "no immediate siblings"
    )

    child_text = (
        ", ".join(context.immediate_child_labels)
        if context.immediate_child_labels
        else "no immediate children"
    )

    produced_text = (
        f"{context.node_label} agent cycle {next_cycle_index}: "
        f"assignment='{context.assignment}'. "
        f"Parent='{context.parent_label or 'none'}'. "
        f"Siblings={sibling_text}. Children={child_text}."
    )

    return ObjectiveAgentCycleProviderResult(
        provider_source=OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE,
        succeeded=True,
        cycle_note=(
            f"{context.node_label} completed deterministic single-agent "
            f"activation cycle {next_cycle_index}."
        ),
        local_state_summary=produced_text,
        status_after=OBJECTIVE_AGENT_STATUS_READY,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
        produced_artifact_refs=[artifact_ref],
        produced_artifact_text=produced_text,
        warning_flags=[],
        blocking_flags=[],
    )


def _provider_result_from_raw(
    raw_result: ObjectiveAgentCycleProviderResult | dict[str, Any] | str,
    *,
    fallback_provider_source: str,
) -> ObjectiveAgentCycleProviderResult:
    if isinstance(raw_result, ObjectiveAgentCycleProviderResult):
        return raw_result

    if isinstance(raw_result, str):
        text = _clean_text(raw_result)

        return ObjectiveAgentCycleProviderResult(
            provider_source=fallback_provider_source,
            succeeded=bool(text),
            cycle_note=text or "Provider returned no text.",
            local_state_summary=text,
            status_after=(
                OBJECTIVE_AGENT_STATUS_READY
                if text
                else OBJECTIVE_AGENT_STATUS_BLOCKED
            ),
            stop_reason=(
                OBJECTIVE_AGENT_STOP_REASON_READY
                if text
                else OBJECTIVE_AGENT_STOP_REASON_BLOCKED
            ),
            produced_artifact_refs=[],
            produced_artifact_text=text,
            blocking_flags=[] if text else ["empty_provider_text"],
            raw_provider_payload=raw_result,
        )

    if isinstance(raw_result, dict):
        succeeded = bool(raw_result.get("succeeded", True))

        return ObjectiveAgentCycleProviderResult(
            provider_source=_clean_text(
                raw_result.get("provider_source", fallback_provider_source)
            ),
            succeeded=succeeded,
            cycle_note=_clean_text(raw_result.get("cycle_note", "")),
            local_state_summary=_clean_text(
                raw_result.get("local_state_summary", "")
            ),
            status_after=_clean_text(
                raw_result.get(
                    "status_after",
                    OBJECTIVE_AGENT_STATUS_READY
                    if succeeded
                    else OBJECTIVE_AGENT_STATUS_BLOCKED,
                )
            ),
            stop_reason=_clean_text(
                raw_result.get(
                    "stop_reason",
                    OBJECTIVE_AGENT_STOP_REASON_READY
                    if succeeded
                    else OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
                )
            ),
            produced_artifact_refs=list(raw_result.get("produced_artifact_refs", [])),
            produced_artifact_text=_clean_text(
                raw_result.get("produced_artifact_text", "")
            ),
            created_leaf_refs=list(raw_result.get("created_leaf_refs", [])),
            consumed_leaf_refs=list(raw_result.get("consumed_leaf_refs", [])),
            warning_flags=list(raw_result.get("warning_flags", [])),
            blocking_flags=list(raw_result.get("blocking_flags", [])),
            raw_provider_payload=raw_result,
        )

    return ObjectiveAgentCycleProviderResult(
        provider_source=fallback_provider_source,
        succeeded=False,
        cycle_note="Provider returned an unsupported result type.",
        local_state_summary="",
        status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
        stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
        blocking_flags=["unsupported_provider_result_type"],
        raw_provider_payload=raw_result,
    )


def activate_single_objective_agent_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    provider: Optional[ObjectiveAgentCycleProvider] = None,
    cycle_budget: Optional[ObjectiveAgentCycleBudget] = None,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentActivationResult]:
    """
    Activate one ObjectiveAgent for one bounded cycle.

    V5.16.3 uses a deterministic fake provider by default. A caller may pass a
    fake/scripted provider for tests, but this function does not require or
    perform a live model/network call.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            registry=registry,
            objective_node_id=cleaned_node_id,
            message="Cannot activate ObjectiveAgent: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    tree_id = _clean_text(getattr(tree, "tree_id", ""))

    if not cleaned_node_id:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            message="Cannot activate ObjectiveAgent: objective_node_id is missing.",
            blocking_flags=["missing_objective_node_id"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            message="Cannot activate ObjectiveAgent: node does not exist.",
            blocking_flags=["objective_node_missing"],
        )

    node = tree.get_node(cleaned_node_id)
    node_label = _safe_node_label(node)

    registry, binding_result = acquire_or_initialize_objective_agent_state_for_node(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        bind_to_node_metadata=True,
        created_at=started_at,
        bound_at=started_at,
    )

    if not binding_result.bound:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            message="Cannot activate ObjectiveAgent: node binding failed.",
            blocking_flags=list(binding_result.blocking_flags),
        )

    state_before = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if state_before is None:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            message="Cannot activate ObjectiveAgent: registry state missing after binding.",
            blocking_flags=["missing_agent_state_after_binding"],
        )

    state_validation = validate_objective_agent_state(state_before)

    if not state_validation.is_valid:
        return registry, _blocked_result(
            registry=registry,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=state_before.agent_id,
            message="Cannot activate ObjectiveAgent: state failed validation.",
            blocking_flags=list(state_validation.blocking_flags),
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at

    budget = normalize_objective_agent_cycle_budget(
        cycle_budget,
        default_max_calls=1,
        default_max_steps=1,
    )

    budget_validation = validate_objective_agent_cycle_budget(budget)

    budget_gate_blocking_flags = list(budget_validation.blocking_flags)

    if budget_validation.calls_remaining <= 0:
        budget_gate_blocking_flags.append("max_calls_exhausted")

    if budget_validation.steps_remaining <= 0:
        budget_gate_blocking_flags.append("max_steps_exhausted")

    if not budget_validation.can_continue:
        blocked_state = objective_agent_state_with_cycle_record(
            state_before,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            cycle_note=(
                "ObjectiveAgent activation blocked before provider call: "
                "cycle budget exhausted."
            ),
            warning_flags=list(budget_validation.warning_flags),
            blocking_flags=list(budget_gate_blocking_flags),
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
                "runtime_version": OBJECTIVE_AGENT_RUNTIME_VERSION,
                "cycle_budget_version": OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
                "budget_blocked_before_provider": True,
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

        return registry, ObjectiveAgentActivationResult(
            version=OBJECTIVE_AGENT_RUNTIME_VERSION,
            activated=False,
            tree_id=tree_id,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=blocked_state.agent_id,
            cycle_index=blocked_state.cycle_index,
            status_before=state_before.status,
            status_after=blocked_state.status,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            provider_source="budget_gate",
            produced_artifact_refs=[],
            created_leaf_refs=[],
            consumed_leaf_refs=[],
            context_built=False,
            registry_state_count=len(registry.states_by_node_id),
            metadata_refreshed=refresh_result.bound,
            cycle_note=blocked_state.latest_cycle_note,
            local_state_summary=blocked_state.local_state_summary,
            message=(
                f"ObjectiveAgent {node_label} activation blocked before provider call: "
                "cycle budget exhausted."
            ),
            updated_state=blocked_state,
            context=None,
            warning_flags=list(budget_validation.warning_flags),
            blocking_flags=list(budget_gate_blocking_flags),
        )

    active_state = objective_agent_state_with_status(
        state_before,
        status=OBJECTIVE_AGENT_STATUS_ACTIVE,
        readiness="running_single_cycle",
        note="",
        updated_at=actual_started_at,
    )

    active_state = replace(
        active_state,
        metadata={
            **dict(active_state.metadata),
            "last_activation_note": (
                "ObjectiveAgent activated for one V5.16.3 cycle."
            ),
            "last_activation_started_at": actual_started_at,
            "preserves_prior_latest_cycle_note_for_context": True,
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

    provider_callable = provider or deterministic_fake_objective_agent_cycle_provider

    budget_use_result = spend_objective_agent_cycle_budget(
        budget,
        calls=1,
        steps=1,
        success_stop_reason=OBJECTIVE_AGENT_STOP_REASON_READY,
    )
    spent_budget = budget_use_result.budget_after

    if not budget_use_result.allowed:
        provider_result = ObjectiveAgentCycleProviderResult(
            provider_source="budget_gate",
            succeeded=False,
            cycle_note=(
                "ObjectiveAgent activation blocked: cycle budget cannot cover "
                "provider step."
            ),
            local_state_summary=active_state.local_state_summary,
            status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
            stop_reason=OBJECTIVE_AGENT_STOP_REASON_BUDGET_EXHAUSTED,
            produced_artifact_refs=[],
            warning_flags=list(budget_use_result.warning_flags),
            blocking_flags=list(budget_use_result.blocking_flags),
            raw_provider_payload=budget_use_result.to_dict(),
        )
    else:
        try:
            provider_raw_result = provider_callable(context, active_state, spent_budget)
            provider_result = _provider_result_from_raw(
                provider_raw_result,
                fallback_provider_source=OBJECTIVE_AGENT_FAKE_PROVIDER_SOURCE,
            )
        except Exception as exc:
            provider_result = ObjectiveAgentCycleProviderResult(
                provider_source="provider_exception",
                succeeded=False,
                cycle_note=f"Provider failed: {exc}",
                local_state_summary="",
                status_after=OBJECTIVE_AGENT_STATUS_BLOCKED,
                stop_reason=OBJECTIVE_AGENT_STOP_REASON_BLOCKED,
                blocking_flags=["provider_exception"],
                raw_provider_payload=str(exc),
            )

    status_after = (
        provider_result.status_after
        if provider_result.succeeded
        else OBJECTIVE_AGENT_STATUS_BLOCKED
    )

    stop_reason = (
        provider_result.stop_reason
        if provider_result.succeeded
        else OBJECTIVE_AGENT_STOP_REASON_BLOCKED
    )

    updated_state = objective_agent_state_with_cycle_record(
        active_state,
        status_after=status_after,
        stop_reason=stop_reason,
        cycle_note=provider_result.cycle_note,
        produced_artifact_refs=provider_result.produced_artifact_refs,
        consumed_leaf_refs=provider_result.consumed_leaf_refs,
        created_leaf_refs=provider_result.created_leaf_refs,
        warning_flags=provider_result.warning_flags,
        blocking_flags=provider_result.blocking_flags,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    updated_state = replace(
        updated_state,
        local_state_summary=(
            provider_result.local_state_summary
            or updated_state.local_state_summary
        ),
        cycle_budget=spent_budget,
        metadata={
            **dict(updated_state.metadata),
            "runtime_version": OBJECTIVE_AGENT_RUNTIME_VERSION,
            "provider_source": provider_result.provider_source,
            "single_cycle_activation": True,
            "cycle_budget_version": OBJECTIVE_AGENT_CYCLE_BUDGET_VERSION,
            "cycle_budget": spent_budget.to_dict(),
            "budget_use_result": budget_use_result.to_dict(),
            "produced_artifact_text": provider_result.produced_artifact_text,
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

    registry_validation = validate_objective_agent_registry(registry)

    warning_flags = [
        *provider_result.warning_flags,
        *state_validation.warning_flags,
        *registry_validation.warning_flags,
    ]

    blocking_flags = [
        *provider_result.blocking_flags,
        *registry_validation.blocking_flags,
    ]

    activated = (
        provider_result.succeeded
        and registry_validation.is_valid
        and refresh_result.bound
    )

    return registry, ObjectiveAgentActivationResult(
        version=OBJECTIVE_AGENT_RUNTIME_VERSION,
        activated=activated,
        tree_id=tree_id,
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=updated_state.agent_id,
        cycle_index=updated_state.cycle_index,
        status_before=state_before.status,
        status_after=updated_state.status,
        stop_reason=stop_reason,
        provider_source=provider_result.provider_source,
        produced_artifact_refs=list(provider_result.produced_artifact_refs),
        created_leaf_refs=list(provider_result.created_leaf_refs),
        consumed_leaf_refs=list(provider_result.consumed_leaf_refs),
        context_built=True,
        registry_state_count=len(registry.states_by_node_id),
        metadata_refreshed=refresh_result.bound,
        cycle_note=provider_result.cycle_note,
        local_state_summary=updated_state.local_state_summary,
        message=(
            f"ObjectiveAgent {node_label} completed one activation cycle."
            if activated
            else f"ObjectiveAgent {node_label} activation ended blocked."
        ),
        updated_state=updated_state,
        context=context,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_activation_context(
    context: ObjectiveAgentActivationContext,
) -> str:
    lines = [
        "OBJECTIVE AGENT ACTIVATION CONTEXT",
        "==================================",
        f"Version: {context.version}",
        f"Node: {context.node_label} [{context.node_id}]",
        f"Agent: {context.agent_id}",
        f"Role: {context.agent_role}",
        f"Depth: {context.node_depth}",
        f"Prior status: {context.prior_status}",
        f"Prior cycle index: {context.prior_cycle_index}",
        f"Parent: {context.parent_label or '(none)'}",
        (
            "Siblings: "
            + (
                ", ".join(context.sibling_labels)
                if context.sibling_labels
                else "(none)"
            )
        ),
        (
            "Immediate children: "
            + (
                ", ".join(context.immediate_child_labels)
                if context.immediate_child_labels
                else "(none)"
            )
        ),
        "",
        "Assignment:",
        context.assignment,
        "",
        "Scope:",
        context.context_scope_note,
    ]

    if context.prior_latest_cycle_note:
        lines.extend(["", "Prior latest cycle note:", context.prior_latest_cycle_note])

    return "\n".join(lines).strip()


def format_objective_agent_activation_result(
    result: ObjectiveAgentActivationResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT ACTIVATION RESULT",
        "=================================",
        f"Version: {result.version}",
        f"Activated: {result.activated}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Cycle index: {result.cycle_index}",
        f"Status: {result.status_before} -> {result.status_after}",
        f"Stop reason: {result.stop_reason}",
        f"Provider source: {result.provider_source}",
        f"Context built: {result.context_built}",
        f"Metadata refreshed: {result.metadata_refreshed}",
        f"Registry states: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.cycle_note:
        lines.extend(["", "Cycle note:", result.cycle_note])

    if result.local_state_summary:
        lines.extend(["", "Local state summary:", result.local_state_summary])

    if result.produced_artifact_refs:
        lines.extend(["", "Produced artifact refs:"])
        lines.extend(f"- {ref}" for ref in result.produced_artifact_refs)

    if result.created_leaf_refs:
        lines.extend(["", "Created leaf refs:"])
        lines.extend(f"- {ref}" for ref in result.created_leaf_refs)

    if result.consumed_leaf_refs:
        lines.extend(["", "Consumed leaf refs:"])
        lines.extend(f"- {ref}" for ref in result.consumed_leaf_refs)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    if result.updated_state is not None:
        lines.extend(["", format_objective_agent_state_compact(result.updated_state)])

    return "\n".join(lines).strip()