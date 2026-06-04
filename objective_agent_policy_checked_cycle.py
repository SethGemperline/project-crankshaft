from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import (
    OBJECTIVE_AGENT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_STATUS_READY,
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
from objective_agent_provider_contract import (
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
from objective_agent_self_check import (
    DEFAULT_SELF_CHECK_MIN_CONFIDENCE,
    OBJECTIVE_AGENT_SELF_CHECK_VERSION,
    ObjectiveAgentSelfCheckGateResult,
    evaluate_objective_agent_self_check,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.8
# OBJECTIVEAGENT POLICY-CHECKED BEHAVIOR CYCLE
# ============================================================
#
# Purpose:
# - Run one provider-backed ObjectiveAgent behavior cycle.
# - Evaluate the structured result through the self-check gate.
# - Evaluate the structured result through the decision policy gate.
# - Mark the resulting ObjectiveAgent state as trusted/blocked for follow-up.
#
# Boundary:
# - Backend behavior validation wrapper only.
# - Default provider path remains deterministic/local.
# - No live provider call unless a caller explicitly passes such adapter later.
# - No UI changes.
# - No runtime-task creation.
# - No topology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No packet creation.
# - No parent/root synthesis generation.
# - No old synthesis artifact attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION = (
    "v5_17_8_objective_agent_policy_checked_behavior_cycle"
)

OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED = "trusted_behavior_result"
OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED = "blocked_behavior_result"


@dataclass(frozen=True)
class ObjectiveAgentPolicyCheckedCycleResult:
    version: str
    ran: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str
    agent_id: str = ""

    behavior_cycle_ran: bool = False
    self_check_passed: bool = False
    policy_allowed: bool = False

    behavior_status: str = ""
    self_check_status: str = ""
    policy_status: str = ""
    trusted_status: str = ""

    decision_type: str = ""
    requested_next_action: str = ""
    approved_next_action: str = ""

    status_after: str = ""
    cycle_index: int = 0

    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    behavior_cycle_result: Optional[ObjectiveAgentBehaviorCycleResult] = None
    self_check_result: Optional[ObjectiveAgentSelfCheckGateResult] = None
    policy_result: Optional[ObjectiveAgentDecisionPolicyResult] = None
    updated_state: Optional[ObjectiveAgentState] = None

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.behavior_cycle_result is not None:
            payload["behavior_cycle_result"] = self.behavior_cycle_result.to_dict()

        if self.self_check_result is not None:
            payload["self_check_result"] = self.self_check_result.to_dict()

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
    self_check_result: Optional[ObjectiveAgentSelfCheckGateResult] = None,
    policy_result: Optional[ObjectiveAgentDecisionPolicyResult] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentPolicyCheckedCycleResult:
    cleaned_node_id = _clean_text(objective_node_id)

    return ObjectiveAgentPolicyCheckedCycleResult(
        version=OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
        ran=False,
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
        self_check_passed=(
            bool(self_check_result.passed)
            if self_check_result is not None
            else False
        ),
        policy_allowed=(
            bool(policy_result.allowed)
            if policy_result is not None
            else False
        ),
        self_check_status=(
            _clean_text(self_check_result.self_check_status)
            if self_check_result is not None
            else ""
        ),
        policy_status=(
            _clean_text(policy_result.policy_status)
            if policy_result is not None
            else ""
        ),
        behavior_cycle_result=behavior_cycle_result,
        self_check_result=self_check_result,
        policy_result=policy_result,
        trusted_status=OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def apply_policy_checked_result_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    self_check_result: ObjectiveAgentSelfCheckGateResult,
    policy_result: ObjectiveAgentDecisionPolicyResult,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Record self-check and policy-gate results on ObjectiveAgentState.

    This is a trust marker only. It does not execute leaves, build packets, or
    run parent/higher behavior.
    """

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()

    trusted = bool(self_check_result.passed and policy_result.allowed)
    trusted_status = (
        OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
        if trusted
        else OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    )

    merged_warning_flags = [
        *list(agent_state.warning_flags),
        *list(self_check_result.warning_flags),
        *list(policy_result.warning_flags),
    ]

    merged_blocking_flags = [
        *list(agent_state.blocking_flags),
        *list(self_check_result.blocking_flags),
        *list(policy_result.blocking_flags),
    ]

    status_after = (
        agent_state.status
        if trusted
        else OBJECTIVE_AGENT_STATUS_BLOCKED
    )

    return replace(
        agent_state,
        status=status_after,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(agent_state.metadata),
            "policy_checked_cycle_version": OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
            "policy_checked_status": trusted_status,
            "policy_checked_trusted": trusted,
            "policy_checked_updated_at": actual_updated_at,
            "behavior_cycle_version": OBJECTIVE_AGENT_BEHAVIOR_CYCLE_VERSION,
            "self_check_gate_version": OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            "decision_policy_version": OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
            "self_check_status": self_check_result.self_check_status,
            "self_check_passed": self_check_result.passed,
            "policy_status": policy_result.policy_status,
            "policy_allowed": policy_result.allowed,
            "policy_approved_next_action": policy_result.approved_next_action,
            "policy_requested_next_action": policy_result.requested_next_action,
            "policy_decision_type": policy_result.decision_type,
            "policy_notes": list(policy_result.policy_notes),
            "self_check_payload": self_check_result.to_dict(),
            "policy_result_payload": policy_result.to_dict(),
            "provider_output_is_advisory_until_policy_checked": True,
            "does_not_execute_leaf_task": True,
            "does_not_build_packet": True,
            "does_not_create_runtime_task": True,
            "does_not_mutate_runtime_topology": True,
            "does_not_route_or_control_judgment": True,
        },
    )


def run_objective_agent_policy_checked_behavior_cycle(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    objective_node_id: str,
    provider_profile: Optional[ObjectiveAgentProviderProfile] = None,
    adapter: Optional[ObjectiveAgentProviderAdapter] = None,
    allowed_decision_types: Optional[list[str]] = None,
    request_id: Optional[str] = None,
    request_note: str = "",
    max_calls: int = 1,
    max_steps: int = 1,
    max_tokens: int = 0,
    temperature: float = 0.2,
    min_confidence: float = DEFAULT_SELF_CHECK_MIN_CONFIDENCE,
    started_at: Optional[str] = None,
    completed_at: Optional[str] = None,
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentPolicyCheckedCycleResult]:
    """
    Run one provider behavior cycle and then trust-gate it through self-check
    and decision policy.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run policy-checked cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            message="Cannot run policy-checked cycle: objective node missing.",
            blocking_flags=["objective_node_missing"],
        )

    actual_started_at = _clean_text(started_at) or _utc_now_iso()
    actual_completed_at = _clean_text(completed_at) or actual_started_at
    node_label = _node_label(tree, cleaned_node_id)

    registry, behavior_result = run_objective_agent_behavior_cycle(
        tree=tree,
        registry=registry,
        objective_node_id=cleaned_node_id,
        provider_profile=provider_profile,
        adapter=adapter,
        allowed_decision_types=allowed_decision_types,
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
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=behavior_result.agent_id,
            behavior_cycle_result=behavior_result,
            message="Policy-checked cycle blocked: behavior cycle did not produce applicable structured result.",
            warning_flags=list(behavior_result.warning_flags),
            blocking_flags=list(
                behavior_result.blocking_flags
                or ["behavior_cycle_not_applicable"]
            ),
        )

    self_check_result = evaluate_objective_agent_self_check(
        structured_result=behavior_result.structured_result,
        min_confidence=min_confidence,
    )

    policy_result = evaluate_objective_agent_decision_policy(
        structured_result=behavior_result.structured_result,
        context=behavior_result.context,
        agent_state=behavior_result.updated_state,
    )

    current_state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if current_state is None:
        return registry, _blocked_result(
            tree=tree,
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=behavior_result.agent_id,
            behavior_cycle_result=behavior_result,
            self_check_result=self_check_result,
            policy_result=policy_result,
            message="Policy-checked cycle blocked: agent state missing after behavior cycle.",
            blocking_flags=["missing_agent_state_after_behavior_cycle"],
        )

    updated_state = apply_policy_checked_result_to_agent_state(
        agent_state=current_state,
        self_check_result=self_check_result,
        policy_result=policy_result,
        updated_at=actual_completed_at,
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
        agent_metadata["policy_checked_cycle_version"] = (
            OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION
        )
        agent_metadata["policy_checked_status"] = updated_state.metadata.get(
            "policy_checked_status",
            "",
        )
        agent_metadata["policy_checked_trusted"] = updated_state.metadata.get(
            "policy_checked_trusted",
            False,
        )
        agent_metadata["policy_approved_next_action"] = policy_result.approved_next_action
        agent_metadata["policy_decision_type"] = policy_result.decision_type
        agent_metadata["self_check_status"] = self_check_result.self_check_status
        agent_metadata["self_check_passed"] = self_check_result.passed
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        behavior_result.ran
        and self_check_result.passed
        and policy_result.allowed
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    )

    trusted_status = (
        OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_TRUSTED
        if ran
        else OBJECTIVE_AGENT_POLICY_CHECKED_STATUS_BLOCKED
    )

    return registry, ObjectiveAgentPolicyCheckedCycleResult(
        version=OBJECTIVE_AGENT_POLICY_CHECKED_CYCLE_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=updated_state.agent_id,
        behavior_cycle_ran=behavior_result.ran,
        self_check_passed=self_check_result.passed,
        policy_allowed=policy_result.allowed,
        behavior_status=behavior_result.status_after,
        self_check_status=self_check_result.self_check_status,
        policy_status=policy_result.policy_status,
        trusted_status=trusted_status,
        decision_type=policy_result.decision_type,
        requested_next_action=policy_result.requested_next_action,
        approved_next_action=policy_result.approved_next_action,
        status_after=updated_state.status,
        cycle_index=updated_state.cycle_index,
        node_metadata_refreshed=refresh_result.bound,
        registry_state_count=len(registry.states_by_node_id),
        behavior_cycle_result=behavior_result,
        self_check_result=self_check_result,
        policy_result=policy_result,
        updated_state=updated_state,
        message=(
            f"{node_label} policy-checked behavior cycle trusted "
            f"{policy_result.decision_type}."
            if ran
            else f"{node_label} policy-checked behavior cycle blocked or warned."
        ),
        warning_flags=[
            *behavior_result.warning_flags,
            *self_check_result.warning_flags,
            *policy_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *self_check_result.blocking_flags,
            *policy_result.blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_objective_agent_policy_checked_cycle_result(
    result: ObjectiveAgentPolicyCheckedCycleResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT POLICY-CHECKED BEHAVIOR CYCLE RESULT",
        "====================================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Behavior cycle ran: {result.behavior_cycle_ran}",
        f"Self-check passed: {result.self_check_passed}",
        f"Policy allowed: {result.policy_allowed}",
        f"Trusted status: {result.trusted_status}",
        f"Decision: {result.decision_type}",
        f"Requested next action: {result.requested_next_action}",
        f"Approved next action: {result.approved_next_action}",
        f"Status after: {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.self_check_result is not None:
        lines.extend(
            [
                "",
                "Self-check:",
                f"- Status: {result.self_check_result.self_check_status}",
                f"- Passed: {result.self_check_result.passed}",
                f"- Confidence: {result.self_check_result.confidence}",
            ]
        )

    if result.policy_result is not None:
        lines.extend(
            [
                "",
                "Policy:",
                f"- Status: {result.policy_result.policy_status}",
                f"- Allowed: {result.policy_result.allowed}",
                f"- Approved next action: {result.policy_result.approved_next_action}",
            ]
        )

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()