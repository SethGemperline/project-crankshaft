from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    ObjectiveAgentState,
)
from objective_agent_behavior_cycle import (
    OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
    ObjectiveAgentBehaviorCycleResult,
    run_objective_agent_behavior_cycle,
)
from objective_agent_decision_policy import (
    OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
    ObjectiveAgentDecisionPolicyResult,
    evaluate_objective_agent_decision_policy,
)
from objective_agent_leaf_task import (
    OBJECTIVE_AGENT_LEAF_TASK_VERSION,
    ObjectiveAgentLeafTask,
    ObjectiveAgentLeafTaskRegistry,
    attach_leaf_task_ref_to_agent_state,
    build_objective_agent_leaf_task_for_agent,
    make_objective_agent_leaf_task_registry,
    register_objective_agent_leaf_task,
)
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    ObjectiveAgentLeafRequestDraft,
    ObjectiveAgentProviderProfile,
)
from objective_agent_provider_runtime import ObjectiveAgentProviderAdapter
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    refresh_objective_agent_node_metadata_from_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.6
# AGENT-CHOSEN LEAF REQUEST REALIZATION
# ============================================================
#
# Purpose:
# - Let provider-backed ObjectiveAgent behavior request direct leaf tasks.
# - Policy-gate the provider leaf request.
# - Convert approved leaf request drafts into real ObjectiveAgentLeafTask records.
# - Attach created leaf refs to the requesting agent state.
# - Refresh lightweight ObjectiveTree node metadata.
#
# Boundary:
# - Leaf request realization only.
# - Default provider path remains deterministic/local.
# - No live Ollama/provider call unless a caller explicitly passes such adapter later.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION = (
    "v5_17_6_agent_chosen_leaf_request_realization"
)

OBJECTIVE_AGENT_LEAF_REQUEST_REALIZATION_STATUS_CREATED = "leaf_tasks_created"
OBJECTIVE_AGENT_LEAF_REQUEST_REALIZATION_STATUS_BLOCKED = "leaf_request_blocked"


@dataclass(frozen=True)
class ObjectiveAgentRealizedLeafRequest:
    index: int

    draft_label: str
    draft_instruction: str
    draft_expected_artifact_type: str
    draft_reason: str = ""

    leaf_task_id: str = ""
    leaf_registered: bool = False
    leaf_ref_attached: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafRequestRealizationResult:
    version: str
    realized: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str

    agent_id: str = ""

    behavior_cycle_ran: bool = False
    policy_allowed: bool = False
    policy_status: str = ""

    provider_decision_type: str = ""
    provider_next_action: str = ""

    requested_leaf_count: int = 0
    realized_leaf_count: int = 0

    realized_leaf_requests: list[ObjectiveAgentRealizedLeafRequest] = field(
        default_factory=list
    )
    created_leaf_task_ids: list[str] = field(default_factory=list)

    node_metadata_refreshed: bool = False
    registry_state_count: int = 0
    leaf_registry_task_count: int = 0

    behavior_cycle_result: Optional[ObjectiveAgentBehaviorCycleResult] = None
    policy_result: Optional[ObjectiveAgentDecisionPolicyResult] = None
    updated_state: Optional[ObjectiveAgentState] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.behavior_cycle_result is not None:
            payload["behavior_cycle_result"] = self.behavior_cycle_result.to_dict()

        if self.policy_result is not None:
            payload["policy_result"] = self.policy_result.to_dict()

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
    objective_node_id: str = "",
    objective_node_label: str = "",
    agent_id: str = "",
    behavior_cycle_result: Optional[ObjectiveAgentBehaviorCycleResult] = None,
    policy_result: Optional[ObjectiveAgentDecisionPolicyResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentLeafRequestRealizationResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentLeafRequestRealizationResult(
        version=OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
        realized=False,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=(
            _clean_text(objective_node_label)
            or _node_label(tree, cleaned_node_id)
        ),
        agent_id=agent_id,
        behavior_cycle_ran=(
            bool(behavior_cycle_result.ran)
            if behavior_cycle_result is not None
            else False
        ),
        policy_allowed=(
            bool(policy_result.allowed)
            if policy_result is not None
            else False
        ),
        policy_status=(
            _clean_text(policy_result.policy_status)
            if policy_result is not None
            else ""
        ),
        provider_decision_type=(
            _clean_text(behavior_cycle_result.decision_type)
            if behavior_cycle_result is not None
            else ""
        ),
        provider_next_action=(
            _clean_text(behavior_cycle_result.next_recommended_action)
            if behavior_cycle_result is not None
            else ""
        ),
        behavior_cycle_result=behavior_cycle_result,
        policy_result=policy_result,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def _leaf_task_from_draft(
    *,
    agent_state: ObjectiveAgentState,
    draft: ObjectiveAgentLeafRequestDraft,
    created_at: Optional[str] = None,
) -> ObjectiveAgentLeafTask:
    return build_objective_agent_leaf_task_for_agent(
        agent_state=agent_state,
        label=draft.label,
        instruction=draft.instruction,
        expected_artifact_type=draft.expected_artifact_type,
        created_at=created_at,
    )


def realize_leaf_request_drafts_for_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    leaf_request_drafts: list[ObjectiveAgentLeafRequestDraft],
    created_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentState,
    ObjectiveAgentLeafTaskRegistry,
    list[ObjectiveAgentRealizedLeafRequest],
]:
    """
    Convert approved leaf request drafts into real pending leaf task records.

    This creates and registers ObjectiveAgentLeafTask records and attaches their
    refs to the owning agent state. It does not execute those leaf tasks.
    """

    if leaf_registry is None:
        leaf_registry = make_objective_agent_leaf_task_registry()

    updated_state = agent_state
    realized: list[ObjectiveAgentRealizedLeafRequest] = []

    for index, draft in enumerate(leaf_request_drafts):
        leaf_task = _leaf_task_from_draft(
            agent_state=updated_state,
            draft=draft,
            created_at=created_at,
        )

        leaf_registry = register_objective_agent_leaf_task(
            registry=leaf_registry,
            leaf_task=leaf_task,
        )

        leaf_registered = leaf_task.leaf_task_id in leaf_registry.leaf_tasks_by_id

        attached_state, attach_result = attach_leaf_task_ref_to_agent_state(
            agent_state=updated_state,
            leaf_task=leaf_task,
            updated_at=created_at,
        )

        if attach_result.attached:
            updated_state = attached_state

        realized.append(
            ObjectiveAgentRealizedLeafRequest(
                index=index,
                draft_label=draft.label,
                draft_instruction=draft.instruction,
                draft_expected_artifact_type=draft.expected_artifact_type,
                draft_reason=draft.reason,
                leaf_task_id=leaf_task.leaf_task_id,
                leaf_registered=leaf_registered,
                leaf_ref_attached=attach_result.attached,
                warning_flags=list(attach_result.warning_flags),
                blocking_flags=list(attach_result.blocking_flags),
            )
        )

    return updated_state, leaf_registry, realized


def run_objective_agent_leaf_request_realization(
    *,
    tree: Any,
    agent_registry: Optional[ObjectiveAgentRegistry],
    leaf_registry: Optional[ObjectiveAgentLeafTaskRegistry],
    objective_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    request_id: Optional[str] = None,
    request_note: str = "Please test leaf behavior.",
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[
    ObjectiveAgentRegistry,
    ObjectiveAgentLeafTaskRegistry,
    ObjectiveAgentLeafRequestRealizationResult,
]:
    """
    Run one behavior cycle that must request leaf work, policy-gate it, then
    realize approved leaf request drafts as pending leaf tasks.
    """

    if agent_registry is None:
        agent_registry = make_objective_agent_registry()

    if leaf_registry is None:
        leaf_registry = make_objective_agent_leaf_task_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                message="Cannot realize leaf request: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                message="Cannot realize leaf request: objective node missing.",
                blocking_flags=["objective_node_missing"],
            ),
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    node_label = _node_label(tree, cleaned_node_id)

    agent_registry, behavior_result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=agent_registry,
        objective_node_id=cleaned_node_id,
        provider_profile=provider_profile,
        adapter=adapter,
        allowed_decision_types=[OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK],
        request_id=request_id,
        request_note=request_note,
        max_calls=max_calls,
        max_steps=max_steps,
        max_tokens=max_tokens,
        temperature=temperature,
        started_at=actual_started_at,
        completed_at=actual_completed_at,
    )

    if not behavior_result.ran or behavior_result.structured_result is None:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                agent_id=behavior_result.agent_id,
                behavior_cycle_result=behavior_result,
                message="Cannot realize leaf request: behavior cycle did not produce applicable result.",
                warning_flags=list(behavior_result.warning_flags),
                blocking_flags=list(
                    behavior_result.blocking_flags
                    or ["behavior_cycle_not_applicable"]
                ),
            ),
        )

    if behavior_result.decision_type != OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                agent_id=behavior_result.agent_id,
                behavior_cycle_result=behavior_result,
                message="Cannot realize leaf request: provider decision was not request_leaf_task.",
                blocking_flags=["provider_decision_not_leaf_request"],
                warning_flags=list(behavior_result.warning_flags),
            ),
        )

    policy_result = evaluate_objective_agent_decision_policy(
        structured_result=behavior_result.structured_result,
        context=behavior_result.context,
        agent_state=behavior_result.updated_state,
    )

    if not policy_result.allowed or policy_result.approved_next_action != OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                agent_id=behavior_result.agent_id,
                behavior_cycle_result=behavior_result,
                policy_result=policy_result,
                message="Cannot realize leaf request: decision policy blocked leaf creation.",
                warning_flags=[
                    *behavior_result.warning_flags,
                    *policy_result.warning_flags,
                ],
                blocking_flags=list(
                    policy_result.blocking_flags
                    or ["leaf_request_policy_blocked"]
                ),
            ),
        )

    current_state = get_objective_agent_state_for_node(
        agent_registry,
        cleaned_node_id,
    )

    if current_state is None:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                agent_id=behavior_result.agent_id,
                behavior_cycle_result=behavior_result,
                policy_result=policy_result,
                message="Cannot realize leaf request: agent state missing after behavior cycle.",
                blocking_flags=["missing_agent_state_after_behavior_cycle"],
            ),
        )

    leaf_request_drafts = list(behavior_result.structured_result.leaf_requests)

    if not leaf_request_drafts:
        return (
            agent_registry,
            leaf_registry,
            _blocked_result(
                tree=tree,
                objective_node_id=cleaned_node_id,
                objective_node_label=node_label,
                agent_id=current_state.agent_id,
                behavior_cycle_result=behavior_result,
                policy_result=policy_result,
                message="Cannot realize leaf request: no leaf request drafts are present.",
                blocking_flags=["missing_leaf_request_drafts"],
            ),
        )

    updated_state, leaf_registry, realized_requests = realize_leaf_request_drafts_for_agent_state(
        agent_state=current_state,
        leaf_registry=leaf_registry,
        leaf_request_drafts=leaf_request_drafts,
        created_at=actual_completed_at,
    )

    created_leaf_task_ids = [
        item.leaf_task_id
        for item in realized_requests
        if item.leaf_registered and item.leaf_ref_attached
    ]

    realization_blocking_flags: list[str] = []
    realization_warning_flags: list[str] = []

    for item in realized_requests:
        realization_warning_flags.extend(item.warning_flags)
        realization_blocking_flags.extend(item.blocking_flags)

        if not item.leaf_registered:
            realization_blocking_flags.append(
                f"leaf_request_{item.index}:leaf_registration_failed"
            )

        if not item.leaf_ref_attached:
            realization_blocking_flags.append(
                f"leaf_request_{item.index}:leaf_ref_attachment_failed"
            )

    realization_status = (
        OBJECTIVE_AGENT_LEAF_REQUEST_REALIZATION_STATUS_CREATED
        if not realization_blocking_flags
        else OBJECTIVE_AGENT_LEAF_REQUEST_REALIZATION_STATUS_BLOCKED
    )

    updated_state = replace(
        updated_state,
        status=(
            updated_state.status
            if not realization_blocking_flags
            else OBJECTIVE_AGENT_STATUS_BLOCKED
        ),
        warning_flags=[
            *list(updated_state.warning_flags),
            *realization_warning_flags,
        ],
        blocking_flags=[
            *list(updated_state.blocking_flags),
            *realization_blocking_flags,
        ],
        metadata={
            **dict(updated_state.metadata),
            "leaf_request_bridge_version": OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
            "leaf_request_realization_status": realization_status,
            "leaf_task_contract_version": OBJECTIVE_AGENT_LEAF_TASK_VERSION,
            "requested_leaf_count": len(leaf_request_drafts),
            "realized_leaf_count": len(created_leaf_task_ids),
            "realized_leaf_task_ids": list(created_leaf_task_ids),
            "realized_leaf_requests": [
                item.to_dict()
                for item in realized_requests
            ],
            "policy_gate_version": OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
            "policy_result_payload": policy_result.to_dict(),
            "behavior_cycle_version": OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
            "does_not_execute_leaf_task": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
        },
    )

    agent_registry = update_objective_agent_state_in_registry(
        registry=agent_registry,
        state=updated_state,
    )

    refresh_result = refresh_objective_agent_node_metadata_from_registry(
        tree=tree,
        registry=agent_registry,
        objective_node_id=cleaned_node_id,
        bound_at=actual_completed_at,
    )

    node = tree.get_node(cleaned_node_id)
    metadata = getattr(node, "metadata", {}) or {}
    agent_metadata = metadata.get("v5_16_objective_agent", {})

    if isinstance(agent_metadata, dict):
        agent_metadata["leaf_request_bridge_version"] = (
            OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION
        )
        agent_metadata["requested_leaf_count"] = len(leaf_request_drafts)
        agent_metadata["realized_leaf_count"] = len(created_leaf_task_ids)
        agent_metadata["realized_leaf_task_ids"] = list(created_leaf_task_ids)
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(agent_registry)

    realized = (
        not realization_blocking_flags
        and refresh_result.bound
        and registry_validation.is_valid
        and len(created_leaf_task_ids) == len(leaf_request_drafts)
    )

    return (
        agent_registry,
        leaf_registry,
        ObjectiveAgentLeafRequestRealizationResult(
            version=OBJECTIVE_AGENT_LEAF_REQUEST_BRIDGE_VERSION,
            realized=realized,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=updated_state.agent_id,
            behavior_cycle_ran=behavior_result.ran,
            policy_allowed=policy_result.allowed,
            policy_status=policy_result.policy_status,
            provider_decision_type=behavior_result.decision_type,
            provider_next_action=behavior_result.next_recommended_action,
            requested_leaf_count=len(leaf_request_drafts),
            realized_leaf_count=len(created_leaf_task_ids),
            realized_leaf_requests=realized_requests,
            created_leaf_task_ids=created_leaf_task_ids,
            node_metadata_refreshed=refresh_result.bound,
            registry_state_count=len(agent_registry.states_by_node_id),
            leaf_registry_task_count=len(leaf_registry.leaf_tasks_by_id),
            behavior_cycle_result=behavior_result,
            policy_result=policy_result,
            updated_state=updated_state,
            message=(
                f"{node_label} realized {len(created_leaf_task_ids)} provider-requested leaf task(s)."
                if realized
                else f"{node_label} leaf request realization did not complete cleanly."
            ),
            warning_flags=[
                *behavior_result.warning_flags,
                *policy_result.warning_flags,
                *realization_warning_flags,
                *registry_validation.warning_flags,
            ],
            blocking_flags=[
                *realization_blocking_flags,
                *registry_validation.blocking_flags,
            ],
        ),
    )


def format_objective_agent_leaf_request_realization_result(
    result: ObjectiveAgentLeafRequestRealizationResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT LEAF REQUEST REALIZATION RESULT",
        "================================================",
        f"Version: {result.version}",
        f"Realized: {result.realized}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Behavior cycle ran: {result.behavior_cycle_ran}",
        f"Policy allowed: {result.policy_allowed}",
        f"Policy status: {result.policy_status}",
        f"Provider decision: {result.provider_decision_type}",
        f"Provider next action: {result.provider_next_action}",
        f"Requested leaves: {result.requested_leaf_count}",
        f"Realized leaves: {result.realized_leaf_count}",
        f"Leaf registry task count: {result.leaf_registry_task_count}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.realized_leaf_requests:
        lines.extend(["", "Realized leaf requests:"])
        for item in result.realized_leaf_requests:
            lines.append(
                f"- {item.draft_label}: registered={item.leaf_registered}, "
                f"attached={item.leaf_ref_attached}, ref={item.leaf_task_id}"
            )

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()