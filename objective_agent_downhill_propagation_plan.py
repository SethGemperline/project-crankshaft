from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
    ObjectiveAgentDownhillQuestionPacket,
    build_downhill_question_packet,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
    ObjectiveAgentQuestionResponseStrategy,
    ObjectiveAgentQuestionResponseStrategyBuildResult,
    build_question_response_strategy_for_target_agent,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.22.2
# DOWNHILL PROPAGATION PLAN
# ============================================================
#
# What this module does:
# - Converts an ask_child_question response strategy into a non-executing
#   downhill propagation plan.
# - Builds planned question packets from a node to its own immediate children.
#
# What this module does NOT do:
# - It does not route planned questions.
# - It does not answer planned questions.
# - It does not spawn leaf tasks.
# - It does not recursively execute the tree-growth runtime.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION = (
    "v5_22_2_downhill_question_propagation_plan"
)

OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED = (
    "downhill_propagation_plan_built"
)
OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_BLOCKED = (
    "downhill_propagation_plan_blocked"
)

OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND = "downhill_child_question_plan"


@dataclass(frozen=True)
class ObjectiveAgentPlannedDownhillChildQuestion:
    planned_question_id: str
    source_node_id: str
    source_node_label: str
    target_node_id: str
    target_node_label: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str

    question_kind: str
    question_text: str
    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    planned_packet: Optional[ObjectiveAgentDownhillQuestionPacket] = None

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.planned_packet is not None:
            payload["planned_packet"] = self.planned_packet.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentDownhillPropagationPlan:
    version: str
    built: bool

    plan_id: str
    plan_kind: str
    status: str

    tree_id: str
    source_node_id: str
    source_node_label: str
    source_agent_id: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str
    parent_question_text: str

    strategy_id: str
    strategy_decision: str

    immediate_child_count: int = 0
    planned_question_count: int = 0

    planned_questions: list[ObjectiveAgentPlannedDownhillChildQuestion] = field(
        default_factory=list
    )

    execute_required_later: bool = True
    routing_required_later: bool = True
    expected_answer_direction: str = "uphill"

    built_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["planned_questions"] = [
            question.to_dict()
            for question in self.planned_questions
        ]
        return payload


@dataclass(frozen=True)
class ObjectiveAgentDownhillPropagationPlanBuildResult:
    version: str
    built: bool

    tree_id: str
    source_node_id: str
    source_node_label: str

    parent_question_id: str = ""
    plan_id: str = ""
    strategy_id: str = ""
    strategy_decision: str = ""

    strategy_built: bool = False
    propagation_plan_built: bool = False

    immediate_child_count: int = 0
    planned_question_count: int = 0

    strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    plan: Optional[ObjectiveAgentDownhillPropagationPlan] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.strategy_result is not None:
            payload["strategy_result"] = self.strategy_result.to_dict()

        if self.plan is not None:
            payload["plan"] = self.plan.to_dict()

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
    source_node_id: str = "",
    source_node_label: str = "",
    parent_question_id: str = "",
    strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None,
    plan: Optional[ObjectiveAgentDownhillPropagationPlan] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentDownhillPropagationPlanBuildResult:
    cleaned_source_id = _clean_text(source_node_id)

    if strategy_result is not None:
        cleaned_source_id = _clean_text(strategy_result.target_node_id) or cleaned_source_id
        parent_question_id = _clean_text(strategy_result.question_id) or parent_question_id

    return ObjectiveAgentDownhillPropagationPlanBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=(
            _clean_text(source_node_label)
            or _clean_text(getattr(strategy_result, "target_node_label", ""))
            or _node_label(tree, cleaned_source_id)
        ),
        parent_question_id=_clean_text(parent_question_id),
        strategy_id=_clean_text(getattr(strategy_result, "strategy_id", "")) if strategy_result else "",
        strategy_decision=_clean_text(getattr(strategy_result, "decision", "")) if strategy_result else "",
        strategy_built=bool(strategy_result.built) if strategy_result else False,
        propagation_plan_built=bool(plan.built) if plan else False,
        immediate_child_count=len(_child_ids(tree, cleaned_source_id)),
        planned_question_count=(
            len(plan.planned_questions)
            if plan is not None
            else 0
        ),
        strategy_result=strategy_result,
        plan=plan,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_strategy_for_downhill_propagation_plan(
    strategy: Optional[ObjectiveAgentQuestionResponseStrategy],
) -> list[str]:
    blockers: list[str] = []

    if strategy is None:
        return ["missing_question_response_strategy"]

    if strategy.version != OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION:
        blockers.append("invalid_question_response_strategy_version")

    if not strategy.built:
        blockers.append("question_response_strategy_not_built")

    if strategy.decision != OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION:
        blockers.append("strategy_decision_not_ask_child_question")

    if not strategy.needs_child_question:
        blockers.append("strategy_does_not_need_child_question")

    if not _clean_text(strategy.question_id):
        blockers.append("missing_parent_question_id")

    if not _clean_text(strategy.target_node_id):
        blockers.append("missing_strategy_target_node_id")

    return blockers


def build_planned_child_question_from_strategy(
    *,
    tree: Any,
    strategy: ObjectiveAgentQuestionResponseStrategy,
    target_child_node_id: str,
    planned_question_id: str = "",
    created_at: Optional[str] = None,
) -> ObjectiveAgentPlannedDownhillChildQuestion:
    actual_created_at = _clean_text(created_at) or _utc_now_iso()
    source_node_id = strategy.target_node_id
    child_label = _node_label(tree, target_child_node_id)
    actual_planned_id = _clean_text(planned_question_id) or (
        f"planned_downhill_question_{source_node_id}_{target_child_node_id}_{uuid4().hex[:8]}"
    )

    question_text = (
        f"Parent question {strategy.question_id} requires child input. "
        f"From your local role, what detail should {strategy.target_node_label} "
        f"use when answering: {strategy.question_text}"
    )

    reason = (
        f"{strategy.target_node_label} selected ask_child_question while handling "
        f"question {strategy.question_id}."
    )

    requested_output = (
        "Return one bounded answer packet that can move uphill to the asking node."
    )

    context_summary = (
        f"This is a planned propagation question from {strategy.target_node_label} "
        f"to immediate child {child_label}. It is not routed yet."
    )

    build_result = build_downhill_question_packet(
        tree=tree,
        source_node_id=source_node_id,
        target_node_id=target_child_node_id,
        question_text=question_text,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        reason=reason,
        requested_output=requested_output,
        context_summary=context_summary,
        created_at=actual_created_at,
        question_id=actual_planned_id,
    )

    return ObjectiveAgentPlannedDownhillChildQuestion(
        planned_question_id=actual_planned_id,
        source_node_id=source_node_id,
        source_node_label=strategy.target_node_label,
        target_node_id=target_child_node_id,
        target_node_label=child_label,
        parent_question_id=strategy.question_id,
        parent_source_node_id=strategy.source_node_id,
        parent_source_node_label=strategy.source_node_label,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=question_text,
        reason=reason,
        requested_output=requested_output,
        context_summary=context_summary,
        planned_packet=build_result.packet,
        warning_flags=list(build_result.warning_flags),
        blocking_flags=list(build_result.blocking_flags),
    )


def build_downhill_propagation_plan_from_strategy(
    *,
    tree: Any,
    strategy: ObjectiveAgentQuestionResponseStrategy,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentDownhillPropagationPlan:
    actual_built_at = _clean_text(built_at) or _utc_now_iso()
    blockers = validate_strategy_for_downhill_propagation_plan(strategy)
    warning_flags = list(getattr(strategy, "warning_flags", []) or [])

    source_node_id = _clean_text(getattr(strategy, "target_node_id", ""))
    child_ids = _child_ids(tree, source_node_id)

    if not child_ids:
        blockers.append("source_node_has_no_immediate_children")

    planned_questions: list[ObjectiveAgentPlannedDownhillChildQuestion] = []

    if not blockers:
        requested_targets = [
            target
            for target in strategy.proposed_child_question_targets
            if target in child_ids
        ]

        if not requested_targets:
            requested_targets = child_ids

        for child_id in requested_targets:
            planned = build_planned_child_question_from_strategy(
                tree=tree,
                strategy=strategy,
                target_child_node_id=child_id,
                created_at=actual_built_at,
            )
            planned_questions.append(planned)
            warning_flags.extend(planned.warning_flags)
            blockers.extend(planned.blocking_flags)

    actual_plan_id = _clean_text(plan_id) or (
        f"downhill_propagation_plan_{source_node_id}_{strategy.question_id}"
    )

    built = bool(not blockers and planned_questions)

    return ObjectiveAgentDownhillPropagationPlan(
        version=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
        built=built,
        plan_id=actual_plan_id,
        plan_kind=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_KIND,
        status=(
            OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_PLANNED
            if built
            else OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_STATUS_BLOCKED
        ),
        tree_id=_tree_id(tree),
        source_node_id=source_node_id,
        source_node_label=strategy.target_node_label,
        source_agent_id=strategy.target_agent_id,
        parent_question_id=strategy.question_id,
        parent_source_node_id=strategy.source_node_id,
        parent_source_node_label=strategy.source_node_label,
        parent_question_text=strategy.question_text,
        strategy_id=strategy.strategy_id,
        strategy_decision=strategy.decision,
        immediate_child_count=len(child_ids),
        planned_question_count=len(planned_questions),
        planned_questions=planned_questions,
        execute_required_later=True,
        routing_required_later=True,
        expected_answer_direction="uphill",
        built_at=actual_built_at,
        warning_flags=warning_flags,
        blocking_flags=blockers,
    )


def build_downhill_propagation_plan_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentDownhillPropagationPlanBuildResult:
    """
    Build a propagation plan for a target agent that should ask its children.

    This uses V5.22.1 strategy selection with preferred ask_child_question.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build downhill propagation plan: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build downhill propagation plan: target/source node missing.",
            blocking_flags=["target_node_missing"],
        )

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at=actual_built_at,
    )

    if not strategy_result.built or strategy_result.strategy is None:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            strategy_result=strategy_result,
            message="Cannot build downhill propagation plan: response strategy was not built.",
            warning_flags=list(strategy_result.warning_flags),
            blocking_flags=list(
                strategy_result.blocking_flags
                or ["question_response_strategy_not_built"]
            ),
        )

    plan = build_downhill_propagation_plan_from_strategy(
        tree=tree,
        strategy=strategy_result.strategy,
        plan_id=plan_id,
        built_at=actual_built_at,
    )

    registry_validation = validate_objective_agent_registry(registry)

    warnings = [
        *plan.warning_flags,
        *registry_validation.warning_flags,
    ]
    blockers = [
        *plan.blocking_flags,
        *registry_validation.blocking_flags,
    ]

    built = bool(plan.built and registry_validation.is_valid and not blockers)

    return ObjectiveAgentDownhillPropagationPlanBuildResult(
        version=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_target_id,
        source_node_label=_node_label(tree, cleaned_target_id),
        parent_question_id=strategy_result.question_id,
        plan_id=plan.plan_id,
        strategy_id=strategy_result.strategy_id,
        strategy_decision=strategy_result.decision,
        strategy_built=strategy_result.built,
        propagation_plan_built=plan.built,
        immediate_child_count=plan.immediate_child_count,
        planned_question_count=plan.planned_question_count,
        strategy_result=strategy_result,
        plan=plan,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{_node_label(tree, cleaned_target_id)} planned {plan.planned_question_count} downhill child question(s)."
            if built
            else f"{_node_label(tree, cleaned_target_id)} downhill propagation plan was blocked."
        ),
        warning_flags=warnings,
        blocking_flags=blockers,
    )


def format_downhill_propagation_plan(
    plan: ObjectiveAgentDownhillPropagationPlan,
) -> str:
    lines = [
        "DOWNHILL PROPAGATION PLAN",
        "=========================",
        f"Version: {plan.version}",
        f"Built: {plan.built}",
        f"Plan id: {plan.plan_id}",
        f"Plan kind: {plan.plan_kind}",
        f"Status: {plan.status}",
        f"Source: {plan.source_node_label} [{plan.source_node_id}]",
        f"Parent question id: {plan.parent_question_id}",
        f"Strategy id: {plan.strategy_id}",
        f"Strategy decision: {plan.strategy_decision}",
        f"Immediate children: {plan.immediate_child_count}",
        f"Planned questions: {plan.planned_question_count}",
        f"Execute required later: {plan.execute_required_later}",
        f"Routing required later: {plan.routing_required_later}",
        f"Expected answer direction: {plan.expected_answer_direction}",
        f"Built at: {plan.built_at}",
    ]

    if plan.parent_question_text:
        lines.extend(["", "Parent question:", plan.parent_question_text])

    if plan.planned_questions:
        lines.extend(["", "Planned child questions:"])
        for question in plan.planned_questions:
            lines.append(
                f"- {question.target_node_label}: {question.planned_question_id}"
            )
            lines.append(f"  {question.question_text}")

    if plan.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in plan.warning_flags)

    if plan.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in plan.blocking_flags)

    return "\n".join(lines).strip()


def format_downhill_propagation_plan_build_result(
    result: ObjectiveAgentDownhillPropagationPlanBuildResult,
) -> str:
    lines = [
        "DOWNHILL PROPAGATION PLAN BUILD RESULT",
        "======================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Parent question id: {result.parent_question_id}",
        f"Plan id: {result.plan_id}",
        f"Strategy id: {result.strategy_id}",
        f"Strategy decision: {result.strategy_decision}",
        f"Strategy built: {result.strategy_built}",
        f"Propagation plan built: {result.propagation_plan_built}",
        f"Immediate children: {result.immediate_child_count}",
        f"Planned questions: {result.planned_question_count}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.plan is not None:
        lines.extend(["", "Plan:", format_downhill_propagation_plan(result.plan)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()