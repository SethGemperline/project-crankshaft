from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import ObjectiveAgentState
from objective_agent_chainmail_context import ObjectiveAgentChainmailContext
from objective_agent_provider_contract import (
    OBJECTIVE_AGENT_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_DECISION_BLOCKED,
    OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS,
    OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD,
    OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT,
    OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK,
    OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK,
    OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS,
    OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR,
    OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
    OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET,
    OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF,
    OBJECTIVE_AGENT_NEXT_ACTION_REVISE,
    OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT,
    OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE,
    OBJECTIVE_AGENT_NEXT_ACTION_WAIT,
    ObjectiveAgentStructuredResult,
    validate_objective_agent_leaf_request_draft,
    validate_objective_agent_structured_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.17.5
# OBJECTIVEAGENT DECISION POLICY GATE
# ============================================================
#
# Purpose:
# - Convert provider structured decisions into policy-gated ObjectiveAgent
#   runtime action recommendations.
# - Keep provider output advisory until Crankshaft validates current context.
# - Prevent unsafe/autonomous runtime behavior from raw model output.
#
# Boundary:
# - Decision policy/evaluation only.
# - No live AI/provider calls.
# - No UI changes.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - No leaf task execution.
# - No packet creation.
# - No parent/root synthesis generation.
# - No old parent_synthesis.py / upward_synthesis.py attachment.
# - No autonomous traversal.
# - No Judgment routing/control.


OBJECTIVE_AGENT_DECISION_POLICY_VERSION = (
    "v5_17_5_objective_agent_decision_policy_gate"
)

OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED = "allowed"
OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED = "blocked"
OBJECTIVE_AGENT_POLICY_STATUS_NEEDS_HUMAN = "needs_human"
OBJECTIVE_AGENT_POLICY_STATUS_WAITING = "waiting"


@dataclass(frozen=True)
class ObjectiveAgentDecisionPolicyResult:
    version: str
    evaluated: bool

    decision_type: str
    requested_next_action: str
    approved_next_action: str

    policy_status: str
    allowed: bool

    agent_id: str = ""
    objective_node_id: str = ""
    objective_node_label: str = ""

    artifact_allowed: bool = False
    leaf_request_allowed: bool = False
    human_question_allowed: bool = False
    wait_allowed: bool = False
    consume_child_packets_allowed: bool = False
    packetize_allowed: bool = False
    revise_allowed: bool = False

    leaf_request_count: int = 0
    human_question_count: int = 0
    blocker_count: int = 0

    message: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    policy_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _context_child_ready(context: Optional[ObjectiveAgentChainmailContext]) -> bool:
    if context is None:
        return False

    if not context.child_refs:
        return False

    return (
        context.immediate_child_packet_ready_count == len(context.child_refs)
        and context.immediate_child_packet_missing_count == 0
    )


def _context_has_missing_child_packets(
    context: Optional[ObjectiveAgentChainmailContext],
) -> bool:
    if context is None:
        return False

    return context.immediate_child_packet_missing_count > 0


def _context_parent_packet_ready(
    context: Optional[ObjectiveAgentChainmailContext],
) -> bool:
    if context is None:
        return False

    return context.selected_node_child_packet_ready or context.selected_node_parent_packet_ready


def _has_prior_artifact_or_summary(
    *,
    context: Optional[ObjectiveAgentChainmailContext],
    agent_state: Optional[ObjectiveAgentState],
    structured_result: ObjectiveAgentStructuredResult,
) -> bool:
    if _clean_text(structured_result.artifact_summary):
        return True

    if _clean_text(structured_result.artifact_text):
        return True

    if _clean_text(structured_result.packet_ready_summary):
        return True

    if context is not None:
        if _clean_text(context.latest_agent_artifact_ref):
            return True

        if _clean_text(context.prior_local_state_summary):
            return True

    if agent_state is not None:
        if _clean_text(agent_state.latest_agent_artifact_ref):
            return True

        if _clean_text(agent_state.local_state_summary):
            return True

    return False


def evaluate_objective_agent_decision_policy(
    *,
    structured_result: ObjectiveAgentStructuredResult,
    context: Optional[ObjectiveAgentChainmailContext] = None,
    agent_state: Optional[ObjectiveAgentState] = None,
) -> ObjectiveAgentDecisionPolicyResult:
    """
    Evaluate whether a provider-suggested ObjectiveAgent decision is allowed.

    This does not execute the action. It only approves, blocks, or redirects the
    next action that later runtime code may apply.
    """

    validation = validate_objective_agent_structured_result(structured_result)

    warning_flags = list(validation.warning_flags)
    blocking_flags = list(validation.blocking_flags)
    policy_notes: list[str] = []

    if structured_result is None:
        return ObjectiveAgentDecisionPolicyResult(
            version=OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
            evaluated=False,
            decision_type="",
            requested_next_action="",
            approved_next_action=OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
            policy_status=OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED,
            allowed=False,
            message="Decision policy blocked: structured result is missing.",
            blocking_flags=["missing_structured_result"],
        )

    agent_id = ""
    node_id = ""
    node_label = ""

    if context is not None:
        agent_id = context.agent_id
        node_id = context.objective_node_id
        node_label = context.objective_node_label
    elif agent_state is not None:
        agent_id = agent_state.agent_id
        node_id = agent_state.node_id
        node_label = agent_state.node_label

    decision_type = structured_result.decision_type
    requested_next_action = structured_result.next_recommended_action
    approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_BLOCK
    policy_status = OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED

    artifact_allowed = False
    leaf_request_allowed = False
    human_question_allowed = False
    wait_allowed = False
    consume_child_packets_allowed = False
    packetize_allowed = False
    revise_allowed = False

    if not validation.is_valid:
        return ObjectiveAgentDecisionPolicyResult(
            version=OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
            evaluated=True,
            decision_type=decision_type,
            requested_next_action=requested_next_action,
            approved_next_action=OBJECTIVE_AGENT_NEXT_ACTION_BLOCK,
            policy_status=OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED,
            allowed=False,
            agent_id=agent_id,
            objective_node_id=node_id,
            objective_node_label=node_label,
            leaf_request_count=len(structured_result.leaf_requests),
            human_question_count=len(structured_result.questions_for_human),
            blocker_count=len(structured_result.blockers),
            message="Decision policy blocked: structured result validation failed.",
            warning_flags=warning_flags,
            blocking_flags=blocking_flags,
            policy_notes=policy_notes,
        )

    if context is not None and decision_type not in context.allowed_decision_types:
        blocking_flags.append("decision_not_allowed_by_chainmail_context")

    if decision_type == OBJECTIVE_AGENT_DECISION_PRODUCE_LOCAL_ARTIFACT:
        if _clean_text(structured_result.artifact_summary) and _clean_text(
            structured_result.artifact_text
        ):
            artifact_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_SAVE_STATE
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("local_artifact_result_can_be_saved")
        else:
            blocking_flags.append("produce_local_artifact_missing_artifact_content")

    elif decision_type == OBJECTIVE_AGENT_DECISION_REQUEST_LEAF_TASK:
        valid_leaf_count = 0

        for index, request in enumerate(structured_result.leaf_requests):
            request_validation = validate_objective_agent_leaf_request_draft(request)

            warning_flags.extend(
                f"leaf_request_{index}:{flag}"
                for flag in request_validation.warning_flags
            )
            blocking_flags.extend(
                f"leaf_request_{index}:{flag}"
                for flag in request_validation.blocking_flags
            )

            if request_validation.is_valid:
                valid_leaf_count += 1

        if valid_leaf_count > 0:
            leaf_request_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_CREATE_LEAF
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("valid_direct_agent_owned_leaf_request_present")
        else:
            blocking_flags.append("no_valid_leaf_request_draft")

    elif decision_type == OBJECTIVE_AGENT_DECISION_ASK_HUMAN:
        if structured_result.questions_for_human:
            human_question_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_ASK_OPERATOR
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_NEEDS_HUMAN
            policy_notes.append("human_question_recording_allowed")
        else:
            blocking_flags.append("ask_human_missing_question_payload")

    elif decision_type == OBJECTIVE_AGENT_DECISION_WAIT_FOR_CHILD_PACKETS:
        if context is None:
            blocking_flags.append("wait_for_child_packets_requires_context")
        elif _context_has_missing_child_packets(context):
            wait_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_WAIT
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_WAITING
            policy_notes.append("waiting_allowed_because_child_packets_missing")
        else:
            warning_flags.append("wait_requested_but_no_missing_child_packets")
            wait_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_WAIT
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_WAITING

    elif decision_type == OBJECTIVE_AGENT_DECISION_CONSUME_CHILD_PACKETS:
        if context is None:
            blocking_flags.append("consume_child_packets_requires_context")
        elif not context.child_refs:
            blocking_flags.append("consume_child_packets_requires_immediate_children")
        elif _context_child_ready(context):
            consume_child_packets_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_RUN_PARENT
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("all_immediate_child_packets_ready")
        else:
            blocking_flags.append("consume_child_packets_blocked_missing_child_packets")

    elif decision_type == OBJECTIVE_AGENT_DECISION_PACKETIZE_UPWARD:
        if _clean_text(structured_result.packet_ready_summary):
            packetize_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("packet_ready_summary_present")
        elif _has_prior_artifact_or_summary(
            context=context,
            agent_state=agent_state,
            structured_result=structured_result,
        ):
            packetize_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_BUILD_PACKET
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("prior_artifact_or_summary_supports_packetize")
        else:
            blocking_flags.append("packetize_requires_summary_or_artifact")

    elif decision_type == OBJECTIVE_AGENT_DECISION_REVISE_FROM_FEEDBACK:
        if structured_result.artifact_text or structured_result.artifact_summary:
            revise_allowed = True
            approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_REVISE
            policy_status = OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED
            policy_notes.append("revision_payload_present")
        else:
            blocking_flags.append("revise_from_feedback_missing_revision_payload")

    elif decision_type == OBJECTIVE_AGENT_DECISION_BLOCKED:
        approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_BLOCK
        policy_status = OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED
        blocking_flags.extend(structured_result.blockers or ["provider_reported_blocked"])
        policy_notes.append("provider_reported_blocked_decision")

    else:
        blocking_flags.append("unsupported_policy_decision_type")

    allowed = (
        not blocking_flags
        and policy_status
        in {
            OBJECTIVE_AGENT_POLICY_STATUS_ALLOWED,
            OBJECTIVE_AGENT_POLICY_STATUS_NEEDS_HUMAN,
            OBJECTIVE_AGENT_POLICY_STATUS_WAITING,
        }
    )

    if not allowed and approved_next_action != OBJECTIVE_AGENT_NEXT_ACTION_BLOCK:
        approved_next_action = OBJECTIVE_AGENT_NEXT_ACTION_BLOCK
        policy_status = OBJECTIVE_AGENT_POLICY_STATUS_BLOCKED

    return ObjectiveAgentDecisionPolicyResult(
        version=OBJECTIVE_AGENT_DECISION_POLICY_VERSION,
        evaluated=True,
        decision_type=decision_type,
        requested_next_action=requested_next_action,
        approved_next_action=approved_next_action,
        policy_status=policy_status,
        allowed=allowed,
        agent_id=agent_id,
        objective_node_id=node_id,
        objective_node_label=node_label,
        artifact_allowed=artifact_allowed,
        leaf_request_allowed=leaf_request_allowed,
        human_question_allowed=human_question_allowed,
        wait_allowed=wait_allowed,
        consume_child_packets_allowed=consume_child_packets_allowed,
        packetize_allowed=packetize_allowed,
        revise_allowed=revise_allowed,
        leaf_request_count=len(structured_result.leaf_requests),
        human_question_count=len(structured_result.questions_for_human),
        blocker_count=len(structured_result.blockers),
        message=(
            f"Decision policy allowed {decision_type}."
            if allowed
            else f"Decision policy blocked {decision_type}."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        policy_notes=policy_notes,
    )


def format_objective_agent_decision_policy_result(
    result: ObjectiveAgentDecisionPolicyResult,
) -> str:
    lines = [
        "OBJECTIVE AGENT DECISION POLICY RESULT",
        "======================================",
        f"Version: {result.version}",
        f"Evaluated: {result.evaluated}",
        f"Allowed: {result.allowed}",
        f"Policy status: {result.policy_status}",
        f"Node: {result.objective_node_label} [{result.objective_node_id}]",
        f"Agent: {result.agent_id}",
        f"Decision: {result.decision_type}",
        f"Requested next action: {result.requested_next_action}",
        f"Approved next action: {result.approved_next_action}",
        f"Leaf requests: {result.leaf_request_count}",
        f"Human questions: {result.human_question_count}",
        f"Blockers: {result.blocker_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.policy_notes:
        lines.extend(["", "Policy notes:"])
        lines.extend(f"- {note}" for note in result.policy_notes)

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()