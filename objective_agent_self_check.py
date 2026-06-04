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
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    ObjectiveAgentProviderProfile,
    ObjectiveAgentStructuredResult,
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
# PROJECT CRANKSHAFT V5.17.7
# OBJECTIVEAGENT SELF-CHECK / REFLECTION GATE
# ============================================================
#
# Purpose:
# - Evaluate the provider structured result's local self-check.
# - Record whether the agent thinks its own output matches assignment,
#   respects parent objective, is sufficient for the next step, and has
#   acceptable confidence.
# - Block unsafe/low-quality provider results before later packetization,
#   leaf realization, or parent consumption layers rely on them.
#
# Boundary:
# - Local self-check / reflection gate only.
# - This is not Artificial Judgment.
# - No embedding comparison.
# - No sibling conversation.
# - No live AI/provider calls by default.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No packet creation.
# - No parent/root synthesis generation.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_SELF_CHECK_VERSION = (
    "v5_17_7_objective_agent_self_check_reflection_gate"
)

OBJECTIVE_AGENT_SELF_CHECK_STATUS_PASSED = "self_check_passed"
OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED = "self_check_warned"
OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED = "self_check_blocked"

DEFAULT_SELF_CHECK_MIN_CONFIDENCE = 0.5


@dataclass(frozen=True)
class ObjectiveAgentSelfCheckGateResult:
    version: str
    evaluated: bool
    passed: bool

    self_check_status: str

    decision_type: str
    next_recommended_action: str

    confidence: float = 0.0
    min_confidence: float = DEFAULT_SELF_CHECK_MIN_CONFIDENCE

    matches_assignment: bool = False
    respects_parent_objective: bool = False
    sufficient_for_next_step: bool = False

    drift_risk: str = "unknown"
    sibling_conflict_risk: str = "unknown"

    missing_information: list[str] = field(default_factory=list)
    recommended_revision: str = ""
    self_check_note: str = ""

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    reflection_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentSelfCheckedBehaviorCycleResult:
    version: str
    ran: bool

    tree_id: str
    objective_node_id: str
    objective_node_label: str
    agent_id: str = ""

    behavior_cycle_ran: bool = False
    self_check_passed: bool = False
    self_check_status: str = ""

    decision_type: str = ""
    next_recommended_action: str = ""

    status_after: str = ""
    cycle_index: int = 0

    node_metadata_refreshed: bool = False
    registry_state_count: int = 0

    behavior_cycle_result: Optional[ObjectiveAgentBehaviorCycleResult] = None
    self_check_result: Optional[ObjectiveAgentSelfCheckGateResult] = None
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


def _decision_can_be_insufficient_without_blocking(decision_type: str) -> bool:
    return decision_type in {
        OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
        OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
        OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    }


def evaluate_objective_agent_self_check(
    *,
    structured_result: ObjectiveAgentStructuredResult,
    min_confidence: float = DEFAULT_SELF_CHECK_MIN_CONFIDENCE,
) -> ObjectiveAgentSelfCheckGateResult:
    """
    Evaluate the local self-check inside one structured provider result.

    This is intentionally local reflection, not Artificial Judgment. It does not
    compare embeddings, sibling messages, or objective-field geometry.
    """

    if structured_result is None:
        return ObjectiveAgentSelfCheckGateResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            evaluated=False,
            passed=False,
            self_check_status=OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED,
            decision_type="",
            next_recommended_action="",
            message="Self-check gate blocked: structured result is missing.",
            blocking_flags=["missing_structured_result"],
        )

    decision_type = structured_result.decision_type
    next_action = structured_result.next_recommended_action
    self_check = structured_result.self_check

    if self_check is None:
        return ObjectiveAgentSelfCheckGateResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            evaluated=True,
            passed=False,
            self_check_status=OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED,
            decision_type=decision_type,
            next_recommended_action=next_action,
            message="Self-check gate blocked: structured result has no self-check.",
            blocking_flags=["missing_self_check"],
        )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []
    reflection_notes: list[str] = []

    confidence = float(self_check.confidence or structured_result.confidence or 0.0)
    min_conf = float(min_confidence)

    if not self_check.matches_assignment:
        blocking_flags.append("self_check_assignment_mismatch")

    if not self_check.respects_parent_objective:
        blocking_flags.append("self_check_parent_objective_mismatch")

    if confidence < min_conf:
        blocking_flags.append("self_check_confidence_below_minimum")

    if not self_check.sufficient_for_next_step:
        if _decision_can_be_insufficient_without_blocking(decision_type):
            warning_flags.append("self_check_not_sufficient_but_action_is_supportive")
            reflection_notes.append(
                "Insufficient output is acceptable because the chosen decision seeks support."
            )
        else:
            blocking_flags.append("self_check_not_sufficient_for_next_step")

    drift_risk = _clean_text(self_check.drift_risk).lower() or "unknown"
    sibling_risk = _clean_text(self_check.sibling_conflict_risk).lower() or "unknown"

    if drift_risk in {"high", "severe"}:
        blocking_flags.append("self_check_high_drift_risk")
    elif drift_risk in {"medium", "unknown"}:
        warning_flags.append(f"self_check_drift_risk_{drift_risk}")

    if sibling_risk in {"high", "severe"}:
        warning_flags.append("self_check_high_sibling_conflict_risk")
        reflection_notes.append(
            "High sibling-conflict risk is recorded for future coordination/Judgment layers."
        )
    elif sibling_risk in {"medium", "unknown"}:
        warning_flags.append(f"self_check_sibling_conflict_risk_{sibling_risk}")

    if self_check.missing_information:
        warning_flags.append("self_check_missing_information_present")

    if self_check.recommended_revision:
        reflection_notes.append("Agent supplied a recommended revision.")

    if self_check.self_check_note:
        reflection_notes.append(self_check.self_check_note)

    passed = not blocking_flags

    if passed and warning_flags:
        status = OBJECTIVE_AGENT_SELF_CHECK_STATUS_WARNED
    elif passed:
        status = OBJECTIVE_AGENT_SELF_CHECK_STATUS_PASSED
    else:
        status = OBJECTIVE_AGENT_SELF_CHECK_STATUS_BLOCKED

    return ObjectiveAgentSelfCheckGateResult(
        version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
        evaluated=True,
        passed=passed,
        self_check_status=status,
        decision_type=decision_type,
        next_recommended_action=next_action,
        confidence=confidence,
        min_confidence=min_conf,
        matches_assignment=bool(self_check.matches_assignment),
        respects_parent_objective=bool(self_check.respects_parent_objective),
        sufficient_for_next_step=bool(self_check.sufficient_for_next_step),
        drift_risk=drift_risk,
        sibling_conflict_risk=sibling_risk,
        missing_information=list(self_check.missing_information),
        recommended_revision=self_check.recommended_revision,
        self_check_note=self_check.self_check_note,
        message=(
            f"Self-check gate passed for {decision_type}."
            if passed
            else f"Self-check gate blocked {decision_type}."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        reflection_notes=reflection_notes,
    )


def apply_self_check_result_to_agent_state(
    *,
    agent_state: ObjectiveAgentState,
    self_check_result: ObjectiveAgentSelfCheckGateResult,
    updated_at: Optional[str] = None,
) -> ObjectiveAgentState:
    """
    Record the local self-check gate result on ObjectiveAgentState.

    If the gate blocks, the agent state becomes blocked. This does not undo
    prior cycle history; it records the reflection layer outcome.
    """

    actual_updated_at = _clean_text(updated_at) or _utc_now_iso()

    merged_warning_flags = [
        *list(agent_state.warning_flags),
        *list(self_check_result.warning_flags),
    ]
    merged_blocking_flags = [
        *list(agent_state.blocking_flags),
        *list(self_check_result.blocking_flags),
    ]

    status_after = (
        agent_state.status
        if self_check_result.passed
        else OBJECTIVE_AGENT_STATUS_BLOCKED
    )

    return replace(
        agent_state,
        status=status_after,
        warning_flags=merged_warning_flags,
        blocking_flags=merged_blocking_flags,
        metadata={
            **dict(agent_state.metadata),
            "self_check_gate_version": OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            "self_check_status": self_check_result.self_check_status,
            "self_check_passed": self_check_result.passed,
            "self_check_confidence": self_check_result.confidence,
            "self_check_min_confidence": self_check_result.min_confidence,
            "self_check_matches_assignment": self_check_result.matches_assignment,
            "self_check_respects_parent_objective": (
                self_check_result.respects_parent_objective
            ),
            "self_check_sufficient_for_next_step": (
                self_check_result.sufficient_for_next_step
            ),
            "self_check_drift_risk": self_check_result.drift_risk,
            "self_check_sibling_conflict_risk": (
                self_check_result.sibling_conflict_risk
            ),
            "self_check_missing_information": list(
                self_check_result.missing_information
            ),
            "self_check_recommended_revision": (
                self_check_result.recommended_revision
            ),
            "self_check_reflection_notes": list(self_check_result.reflection_notes),
            "self_check_payload": self_check_result.to_dict(),
            "self_check_updated_at": actual_updated_at,
            "self_check_is_not_artificial_judgment": True,
            "does_not_compare_embeddings": True,
            "does_not_route_or_control_judgment": True,
        },
    )


def run_objective_agent_self_checked_behavior_cycle(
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
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentSelfCheckedBehaviorCycleResult]:
    """
    Run one behavior cycle and then apply the V5.17.7 self-check gate.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_node_id = _clean_text(objective_node_id)

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return registry, ObjectiveAgentSelfCheckedBehaviorCycleResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            ran=False,
            tree_id="",
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            message="Cannot run self-checked cycle: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_node_id not in tree.nodes_by_id:
        return registry, ObjectiveAgentSelfCheckedBehaviorCycleResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            ran=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label="",
            message="Cannot run self-checked cycle: objective node missing.",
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
        return registry, ObjectiveAgentSelfCheckedBehaviorCycleResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            ran=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=behavior_result.agent_id,
            behavior_cycle_ran=behavior_result.ran,
            behavior_cycle_result=behavior_result,
            message="Self-checked cycle blocked: behavior cycle did not produce applicable structured result.",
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

    current_state = get_objective_agent_state_for_node(registry, cleaned_node_id)

    if current_state is None:
        return registry, ObjectiveAgentSelfCheckedBehaviorCycleResult(
            version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
            ran=False,
            tree_id=_tree_id(tree),
            objective_node_id=cleaned_node_id,
            objective_node_label=node_label,
            agent_id=behavior_result.agent_id,
            behavior_cycle_ran=behavior_result.ran,
            self_check_passed=self_check_result.passed,
            self_check_status=self_check_result.self_check_status,
            behavior_cycle_result=behavior_result,
            self_check_result=self_check_result,
            message="Self-checked cycle blocked: agent state missing after behavior cycle.",
            blocking_flags=["missing_agent_state_after_behavior_cycle"],
        )

    updated_state = apply_self_check_result_to_agent_state(
        agent_state=current_state,
        self_check_result=self_check_result,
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
        agent_metadata["self_check_gate_version"] = OBJECTIVE_AGENT_SELF_CHECK_VERSION
        agent_metadata["self_check_status"] = self_check_result.self_check_status
        agent_metadata["self_check_passed"] = self_check_result.passed
        agent_metadata["self_check_confidence"] = self_check_result.confidence
        agent_metadata["self_check_drift_risk"] = self_check_result.drift_risk
        agent_metadata["self_check_sibling_conflict_risk"] = (
            self_check_result.sibling_conflict_risk
        )
        metadata["v5_16_objective_agent"] = agent_metadata
        node.metadata = metadata

    registry_validation = validate_objective_agent_registry(registry)

    ran = (
        behavior_result.ran
        and self_check_result.passed
        and refresh_result.bound
        and registry_validation.is_valid
        and updated_state.status == OBJECTIVE_AGENT_STATUS_READY
    )

    return registry, ObjectiveAgentSelfCheckedBehaviorCycleResult(
        version=OBJECTIVE_AGENT_SELF_CHECK_VERSION,
        ran=ran,
        tree_id=_tree_id(tree),
        objective_node_id=cleaned_node_id,
        objective_node_label=node_label,
        agent_id=updated_state.agent_id,
        behavior_cycle_ran=behavior_result.ran,
        self_check_passed=self_check_result.passed,
        self_check_status=self_check_result.self_check_status,
        decision_type=behavior_result.decision_type,
        next_recommended_action=behavior_result.next_recommended_action,
        status_after=updated_state.status,
        cycle_index=updated_state.cycle_index,
        node_metadata_refreshed=refresh_result.bound,
        registry_state_count=len(registry.states_by_node_id),
        behavior_cycle_result=behavior_result,
        self_check_result=self_check_result,
        updated_state=updated_state,
        message=(
            f"{node_label} self-checked behavior cycle passed."
            if ran
            else f"{node_label} self-checked behavior cycle blocked or warned."
        ),
        warning_flags=[
            *behavior_result.warning_flags,
            *self_check_result.warning_flags,
            *registry_validation.warning_flags,
        ],
        blocking_flags=[
            *self_check_result.blocking_flags,
            *registry_validation.blocking_flags,
        ],
    )


def format_objective_agent_self_check_gate_result(
    result: ObjectiveAgentSelfCheckGateResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT SELF-CHECK GATE RESULT",
        "======================================",
        f"Version: {result.version}",
        f"Evaluated: {result.evaluated}",
        f"Passed: {result.passed}",
        f"Status: {result.self_check_status}",
        f"Decision: {result.decision_type}",
        f"Next action: {result.next_recommended_action}",
        f"Confidence: {result.confidence}",
        f"Min confidence: {result.min_confidence}",
        f"Matches assignment: {result.matches_assignment}",
        f"Respects parent objective: {result.respects_parent_objective}",
        f"Sufficient for next step: {result.sufficient_for_next_step}",
        f"Drift risk: {result.drift_risk}",
        f"Sibling conflict risk: {result.sibling_conflict_risk}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.missing_information:
        lines.extend(["", "Missing information:"])
        lines.extend(f"- {item}" for item in result.missing_information)

    if result.recommended_revision:
        lines.extend(["", "Recommended revision:", result.recommended_revision])

    if result.reflection_notes:
        lines.extend(["", "Reflection notes:"])
        lines.extend(f"- {note}" for note in result.reflection_notes)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()


def format_objective_agent_self_checked_behavior_cycle_result(
    result: ObjectiveAgentSelfCheckedBehaviorCycleResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT SELF-CHECKED BEHAVIOR CYCLE RESULT",
        "==================================================",
        f"Version: {result.version}",
        f"Ran: {result.ran}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Behavior cycle ran: {result.behavior_cycle_ran}",
        f"Self-check passed: {result.self_check_passed}",
        f"Self-check status: {result.self_check_status}",
        f"Decision: {result.decision_type}",
        f"Next action: {result.next_recommended_action}",
        f"Status after: {result.status_after}",
        f"Cycle index: {result.cycle_index}",
        f"Node metadata refreshed: {result.node_metadata_refreshed}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.self_check_result is not None:
        lines.extend(["", format_objective_agent_self_check_gate_result(result.self_check_result)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()