from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent import ObjectiveAgentState
from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
    ObjectiveAgentDownhillAnswerCycleContext,
    build_downhill_answer_cycle_context,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.22.1
# QUESTION RESPONSE STRATEGY CONTRACT
# ============================================================
#
# What this module does:
# - Given a child/workstream answer context, decide what kind of response
#   strategy the agent should use.
# - Defines a bounded strategy menu:
#     answer_from_state
#     ask_child_question
#     spawn_leaf_request
#     ask_human
#     block_needs_context
#
# What this module does NOT do:
# - It does not route new downhill questions.
# - It does not spawn leaf tasks.
# - It does not generate final answers.
# - It does not consume answers.
# - It does not recursively execute the tree-growth runtime.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION = (
    "v5_22_1_question_response_strategy_contract"
)

OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE = (
    "answer_from_state"
)
OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION = (
    "ask_child_question"
)
OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST = (
    "spawn_leaf_request"
)
OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN = "ask_human"
OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT = (
    "block_needs_context"
)

OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BUILT = (
    "question_response_strategy_built"
)
OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BLOCKED = (
    "question_response_strategy_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentQuestionResponseStrategy:
    version: str
    built: bool

    strategy_id: str
    decision: str
    status: str

    tree_id: str
    target_node_id: str
    target_node_label: str
    target_agent_id: str

    question_id: str
    source_node_id: str
    source_node_label: str
    question_kind: str
    question_text: str

    reason: str = ""
    recommended_next_action: str = ""
    expected_result_direction: str = "uphill"

    can_answer_from_state: bool = False
    needs_child_question: bool = False
    needs_leaf_request: bool = False
    needs_human_input: bool = False
    needs_more_context: bool = False

    proposed_child_question_targets: list[str] = field(default_factory=list)
    proposed_leaf_request_summary: str = ""
    proposed_human_question: str = ""

    child_local_state_summary: str = ""
    child_latest_artifact_ref: str = ""

    context_kind: str = OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONTEXT_KIND
    context_version: str = OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION

    built_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentQuestionResponseStrategyBuildResult:
    version: str
    built: bool

    tree_id: str
    target_node_id: str
    target_node_label: str

    question_id: str = ""
    strategy_id: str = ""
    decision: str = ""

    answer_context_built: bool = False
    strategy_built: bool = False

    target_agent_id: str = ""
    target_state_present: bool = False

    strategy: Optional[ObjectiveAgentQuestionResponseStrategy] = None
    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.strategy is not None:
            payload["strategy"] = self.strategy.to_dict()

        if self.answer_context is not None:
            payload["answer_context"] = self.answer_context.to_dict()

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


def _child_ids(tree: Any, node_id: str) -> list[str]:
    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return []

    if node_id not in tree.nodes_by_id:
        return []

    node = tree.get_node(node_id)

    return list(getattr(node, "child_objective_node_ids", []) or [])


def _blocked_result(
    *,
    tree: Any = None,
    target_node_id: str = "",
    target_node_label: str = "",
    target_agent_id: str = "",
    question_id: str = "",
    answer_context: Optional[ObjectiveAgentDownhillAnswerCycleContext] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentQuestionResponseStrategyBuildResult:
    cleaned_target_id = _clean_text(target_node_id)

    if answer_context is not None:
        cleaned_target_id = _clean_text(answer_context.target_node_id)
        question_id = _clean_text(answer_context.question_id) or question_id
        target_agent_id = _clean_text(answer_context.target_agent_id) or target_agent_id

    return ObjectiveAgentQuestionResponseStrategyBuildResult(
        version=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=(
            _clean_text(target_node_label)
            or _clean_text(getattr(answer_context, "target_node_label", ""))
            or _node_label(tree, cleaned_target_id)
        ),
        question_id=_clean_text(question_id),
        answer_context_built=bool(answer_context.built) if answer_context else False,
        target_agent_id=target_agent_id,
        answer_context=answer_context,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def valid_question_response_strategy_decisions() -> set[str]:
    return {
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT,
    }


def validate_question_response_strategy_decision(decision: str) -> bool:
    return _clean_text(decision) in valid_question_response_strategy_decisions()


def infer_question_response_strategy_decision(
    *,
    tree: Any,
    target_node_id: str,
    answer_context: ObjectiveAgentDownhillAnswerCycleContext,
    preferred_decision: str = "",
) -> str:
    """
    Deterministic V5.22.1 strategy inference.

    This is deliberately simple and bounded. A later provider/runtime layer can
    choose among the same strategy menu, but the menu itself stays stable.
    """

    cleaned_preferred = _clean_text(preferred_decision)

    if cleaned_preferred:
        if validate_question_response_strategy_decision(cleaned_preferred):
            return cleaned_preferred

        return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT

    question_text = _clean_text(answer_context.question_text).lower()
    requested_output = _clean_text(answer_context.requested_output).lower()
    context_summary = _clean_text(answer_context.context_summary).lower()
    local_state = _clean_text(answer_context.child_local_state_summary)
    latest_artifact_ref = _clean_text(answer_context.child_latest_artifact_ref)

    has_children = bool(_child_ids(tree, target_node_id))

    if "ask human" in question_text or "human" in requested_output:
        return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN

    if "leaf" in question_text or "local task" in requested_output:
        return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST

    if (
        has_children
        and (
            "ask child" in question_text
            or "children" in question_text
            or "child" in requested_output
            or "downstream" in context_summary
        )
    ):
        return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION

    if local_state or latest_artifact_ref:
        return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE

    return OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT


def build_question_response_strategy_from_answer_context(
    *,
    tree: Any,
    answer_context: ObjectiveAgentDownhillAnswerCycleContext,
    target_state: Optional[ObjectiveAgentState] = None,
    preferred_decision: str = "",
    strategy_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentQuestionResponseStrategy:
    """
    Build the bounded strategy object from an answer context.

    This does not execute the strategy.
    """

    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    decision = infer_question_response_strategy_decision(
        tree=tree,
        target_node_id=answer_context.target_node_id,
        answer_context=answer_context,
        preferred_decision=preferred_decision,
    )

    warning_flags: list[str] = list(answer_context.warning_flags)
    blocking_flags: list[str] = []

    if not validate_question_response_strategy_decision(decision):
        decision = OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
        blocking_flags.append("invalid_question_response_strategy_decision")

    if decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT:
        blocking_flags.append("question_response_strategy_needs_context")

    child_ids = _child_ids(tree, answer_context.target_node_id)

    proposed_child_question_targets = (
        child_ids
        if decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
        else []
    )

    proposed_leaf_request_summary = (
        f"Create local leaf work for question {answer_context.question_id}: "
        f"{answer_context.question_text}"
        if decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
        else ""
    )

    proposed_human_question = (
        f"{answer_context.target_node_label} needs human input for: "
        f"{answer_context.question_text}"
        if decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN
        else ""
    )

    reason = {
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE: (
            "Target agent has enough local state or artifact context to answer uphill."
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION: (
            "Target agent has child nodes and should ask one or more immediate children before answering."
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST: (
            "Target agent needs bounded local leaf work before answering."
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN: (
            "Target agent needs human input before answering."
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT: (
            "Target agent does not have enough state, child target, leaf plan, or human input to proceed."
        ),
    }[decision]

    recommended_next_action = {
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE: (
            "build_uphill_answer_packet"
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION: (
            "draft_downhill_child_question_plan"
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST: (
            "draft_leaf_request_plan"
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN: (
            "draft_human_question"
        ),
        OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT: (
            "block_until_context_available"
        ),
    }[decision]

    actual_strategy_id = _clean_text(strategy_id) or (
        f"question_response_strategy_{answer_context.target_node_id}_{answer_context.question_id}"
    )

    built = decision != OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT

    return ObjectiveAgentQuestionResponseStrategy(
        version=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
        built=built,
        strategy_id=actual_strategy_id,
        decision=decision,
        status=(
            OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BUILT
            if built
            else OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_STATUS_BLOCKED
        ),
        tree_id=answer_context.tree_id,
        target_node_id=answer_context.target_node_id,
        target_node_label=answer_context.target_node_label,
        target_agent_id=answer_context.target_agent_id,
        question_id=answer_context.question_id,
        source_node_id=answer_context.source_node_id,
        source_node_label=answer_context.source_node_label,
        question_kind=answer_context.question_kind,
        question_text=answer_context.question_text,
        reason=reason,
        recommended_next_action=recommended_next_action,
        expected_result_direction="uphill",
        can_answer_from_state=(
            decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE
        ),
        needs_child_question=(
            decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION
        ),
        needs_leaf_request=(
            decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST
        ),
        needs_human_input=(
            decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN
        ),
        needs_more_context=(
            decision == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
        ),
        proposed_child_question_targets=proposed_child_question_targets,
        proposed_leaf_request_summary=proposed_leaf_request_summary,
        proposed_human_question=proposed_human_question,
        child_local_state_summary=_clean_text(answer_context.child_local_state_summary),
        child_latest_artifact_ref=_clean_text(answer_context.child_latest_artifact_ref),
        context_kind=answer_context.context_kind,
        context_version=answer_context.version,
        built_at=actual_built_at,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_question_response_strategy_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    preferred_decision: str = "",
    strategy_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentQuestionResponseStrategyBuildResult:
    """
    Build a V5.22.1 response strategy for a target agent's active question.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            message="Cannot build question response strategy: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            message="Cannot build question response strategy: target node missing.",
            blocking_flags=["target_node_missing"],
        )

    answer_context = build_downhill_answer_cycle_context(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
        built_at=actual_built_at,
    )

    if not answer_context.built:
        return _blocked_result(
            tree=tree,
            target_node_id=cleaned_target_id,
            target_node_label=answer_context.target_node_label,
            target_agent_id=answer_context.target_agent_id,
            question_id=answer_context.question_id,
            answer_context=answer_context,
            message="Cannot build question response strategy: answer context was not built.",
            warning_flags=list(answer_context.warning_flags),
            blocking_flags=list(
                answer_context.blocking_flags
                or ["downhill_answer_context_not_built"]
            ),
        )

    target_state = get_objective_agent_state_for_node(
        registry,
        cleaned_target_id,
    )

    strategy = build_question_response_strategy_from_answer_context(
        tree=tree,
        answer_context=answer_context,
        target_state=target_state,
        preferred_decision=preferred_decision,
        strategy_id=strategy_id,
        built_at=actual_built_at,
    )

    registry_validation = validate_objective_agent_registry(registry)

    warning_flags = [
        *strategy.warning_flags,
        *registry_validation.warning_flags,
    ]

    blocking_flags = [
        *strategy.blocking_flags,
        *registry_validation.blocking_flags,
    ]

    built = bool(strategy.built and registry_validation.is_valid and not blocking_flags)

    return ObjectiveAgentQuestionResponseStrategyBuildResult(
        version=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        target_node_id=cleaned_target_id,
        target_node_label=_node_label(tree, cleaned_target_id),
        question_id=answer_context.question_id,
        strategy_id=strategy.strategy_id,
        decision=strategy.decision,
        answer_context_built=answer_context.built,
        strategy_built=strategy.built,
        target_agent_id=answer_context.target_agent_id,
        target_state_present=target_state is not None,
        strategy=strategy,
        answer_context=answer_context,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{answer_context.target_node_label} response strategy selected: {strategy.decision}."
            if built
            else f"{answer_context.target_node_label} response strategy was blocked: {strategy.decision}."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_question_response_strategy(
    strategy: ObjectiveAgentQuestionResponseStrategy,
) -> str:
    lines = [
        "QUESTION RESPONSE STRATEGY",
        "==========================",
        f"Version: {strategy.version}",
        f"Built: {strategy.built}",
        f"Strategy id: {strategy.strategy_id}",
        f"Decision: {strategy.decision}",
        f"Status: {strategy.status}",
        f"Target: {strategy.target_node_label} [{strategy.target_node_id}]",
        f"Target agent: {strategy.target_agent_id}",
        f"Question id: {strategy.question_id}",
        f"Source: {strategy.source_node_label} [{strategy.source_node_id}]",
        f"Expected result direction: {strategy.expected_result_direction}",
        f"Recommended next action: {strategy.recommended_next_action}",
        f"Can answer from state: {strategy.can_answer_from_state}",
        f"Needs child question: {strategy.needs_child_question}",
        f"Needs leaf request: {strategy.needs_leaf_request}",
        f"Needs human input: {strategy.needs_human_input}",
        f"Needs more context: {strategy.needs_more_context}",
        f"Built at: {strategy.built_at}",
    ]

    if strategy.reason:
        lines.extend(["", "Reason:", strategy.reason])

    if strategy.question_text:
        lines.extend(["", "Question:", strategy.question_text])

    if strategy.proposed_child_question_targets:
        lines.extend(["", "Proposed child question targets:"])
        lines.extend(f"- {target}" for target in strategy.proposed_child_question_targets)

    if strategy.proposed_leaf_request_summary:
        lines.extend(["", "Proposed leaf request:", strategy.proposed_leaf_request_summary])

    if strategy.proposed_human_question:
        lines.extend(["", "Proposed human question:", strategy.proposed_human_question])

    if strategy.child_local_state_summary:
        lines.extend(["", "Child local state summary:", strategy.child_local_state_summary])

    if strategy.child_latest_artifact_ref:
        lines.extend(["", "Child latest artifact ref:", strategy.child_latest_artifact_ref])

    if strategy.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in strategy.warning_flags)

    if strategy.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in strategy.blocking_flags)

    return "\n".join(lines).strip()


def format_question_response_strategy_build_result(
    result: ObjectiveAgentQuestionResponseStrategyBuildResult,
) -> str:
    lines = [
        "QUESTION RESPONSE STRATEGY BUILD RESULT",
        "=======================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Target: {result.target_node_label} [{result.target_node_id}]",
        f"Question id: {result.question_id}",
        f"Strategy id: {result.strategy_id}",
        f"Decision: {result.decision}",
        f"Answer context built: {result.answer_context_built}",
        f"Strategy built: {result.strategy_built}",
        f"Target agent: {result.target_agent_id}",
        f"Target state present: {result.target_state_present}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.strategy is not None:
        lines.extend(["", "Strategy:", format_question_response_strategy(result.strategy)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()