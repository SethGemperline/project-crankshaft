from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import uuid4

from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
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
# PROJECT CRANKSHAFT V5.22.3
# LEAF NEED PLAN
# ============================================================
#
# What this module does:
# - Converts a spawn_leaf_request response strategy into a non-executing
#   leaf need plan.
# - Describes what bounded local work the agent needs before answering uphill.
#
# What this module does NOT do:
# - It does not create a real leaf task record.
# - It does not execute a leaf task.
# - It does not route questions.
# - It does not generate final answers.
# - It does not consume answers.
# - It does not recursively execute the tree-growth runtime.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION = (
    "v5_22_3_question_response_leaf_need_plan"
)

OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED = "leaf_need_plan_built"
OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_BLOCKED = "leaf_need_plan_blocked"

OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND = "question_response_leaf_need_plan"


@dataclass(frozen=True)
class ObjectiveAgentPlannedLeafNeed:
    planned_leaf_id: str
    source_node_id: str
    source_node_label: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str

    leaf_summary: str
    leaf_instruction: str
    expected_artifact_kind: str = "local_question_support_artifact"

    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    execute_required_later: bool = True
    artifact_required_for_answer: bool = True
    expected_result_direction: str = "local_then_uphill"

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentLeafNeedPlan:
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

    planned_leaf_count: int = 0
    planned_leaf_needs: list[ObjectiveAgentPlannedLeafNeed] = field(default_factory=list)

    execute_required_later: bool = True
    leaf_realization_required_later: bool = True
    expected_result_direction: str = "local_then_uphill"

    built_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["planned_leaf_needs"] = [
            leaf.to_dict()
            for leaf in self.planned_leaf_needs
        ]
        return payload


@dataclass(frozen=True)
class ObjectiveAgentLeafNeedPlanBuildResult:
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
    leaf_need_plan_built: bool = False

    planned_leaf_count: int = 0

    strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    plan: Optional[ObjectiveAgentLeafNeedPlan] = None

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


def _blocked_result(
    *,
    tree: Any = None,
    source_node_id: str = "",
    source_node_label: str = "",
    parent_question_id: str = "",
    strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None,
    plan: Optional[ObjectiveAgentLeafNeedPlan] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentLeafNeedPlanBuildResult:
    cleaned_source_id = _clean_text(source_node_id)

    if strategy_result is not None:
        cleaned_source_id = _clean_text(strategy_result.target_node_id) or cleaned_source_id
        parent_question_id = _clean_text(strategy_result.question_id) or parent_question_id

    return ObjectiveAgentLeafNeedPlanBuildResult(
        version=OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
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
        leaf_need_plan_built=bool(plan.built) if plan else False,
        planned_leaf_count=(
            len(plan.planned_leaf_needs)
            if plan is not None
            else 0
        ),
        strategy_result=strategy_result,
        plan=plan,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def validate_strategy_for_leaf_need_plan(
    strategy: Optional[ObjectiveAgentQuestionResponseStrategy],
) -> list[str]:
    blockers: list[str] = []

    if strategy is None:
        return ["missing_question_response_strategy"]

    if strategy.version != OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION:
        blockers.append("invalid_question_response_strategy_version")

    if not strategy.built:
        blockers.append("question_response_strategy_not_built")

    if strategy.decision != OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST:
        blockers.append("strategy_decision_not_spawn_leaf_request")

    if not strategy.needs_leaf_request:
        blockers.append("strategy_does_not_need_leaf_request")

    if not _clean_text(strategy.question_id):
        blockers.append("missing_parent_question_id")

    if not _clean_text(strategy.target_node_id):
        blockers.append("missing_strategy_target_node_id")

    return blockers


def build_planned_leaf_need_from_strategy(
    *,
    strategy: ObjectiveAgentQuestionResponseStrategy,
    planned_leaf_id: str = "",
) -> ObjectiveAgentPlannedLeafNeed:
    actual_planned_leaf_id = _clean_text(planned_leaf_id) or (
        f"planned_leaf_need_{strategy.target_node_id}_{strategy.question_id}_{uuid4().hex[:8]}"
    )

    leaf_summary = (
        _clean_text(strategy.proposed_leaf_request_summary)
        or f"Local leaf work needed for question {strategy.question_id}."
    )

    leaf_instruction = (
        f"Perform bounded local work for {strategy.target_node_label} so it can answer "
        f"question {strategy.question_id} from {strategy.source_node_label}: "
        f"{strategy.question_text}"
    )

    requested_output = (
        "Return a compact local artifact that the source node can use before "
        "building its uphill answer packet."
    )

    context_summary = (
        f"This planned leaf need belongs to {strategy.target_node_label}. "
        "It is not a RuntimeTask and is not executed yet."
    )

    return ObjectiveAgentPlannedLeafNeed(
        planned_leaf_id=actual_planned_leaf_id,
        source_node_id=strategy.target_node_id,
        source_node_label=strategy.target_node_label,
        parent_question_id=strategy.question_id,
        parent_source_node_id=strategy.source_node_id,
        parent_source_node_label=strategy.source_node_label,
        leaf_summary=leaf_summary,
        leaf_instruction=leaf_instruction,
        expected_artifact_kind="local_question_support_artifact",
        reason=(
            f"{strategy.target_node_label} selected spawn_leaf_request while handling "
            f"question {strategy.question_id}."
        ),
        requested_output=requested_output,
        context_summary=context_summary,
        execute_required_later=True,
        artifact_required_for_answer=True,
        expected_result_direction="local_then_uphill",
        warning_flags=list(strategy.warning_flags),
        blocking_flags=[],
    )


def build_leaf_need_plan_from_strategy(
    *,
    tree: Any,
    strategy: ObjectiveAgentQuestionResponseStrategy,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentLeafNeedPlan:
    actual_built_at = _clean_text(built_at) or _utc_now_iso()
    blockers = validate_strategy_for_leaf_need_plan(strategy)
    warning_flags = list(getattr(strategy, "warning_flags", []) or [])

    planned_leaf_needs: list[ObjectiveAgentPlannedLeafNeed] = []

    if not blockers:
        planned_leaf = build_planned_leaf_need_from_strategy(
            strategy=strategy,
        )
        planned_leaf_needs.append(planned_leaf)
        warning_flags.extend(planned_leaf.warning_flags)
        blockers.extend(planned_leaf.blocking_flags)

    actual_plan_id = _clean_text(plan_id) or (
        f"leaf_need_plan_{strategy.target_node_id}_{strategy.question_id}"
    )

    built = bool(not blockers and planned_leaf_needs)

    return ObjectiveAgentLeafNeedPlan(
        version=OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
        built=built,
        plan_id=actual_plan_id,
        plan_kind=OBJECTIVE_AGENT_LEAF_NEED_PLAN_KIND,
        status=(
            OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_PLANNED
            if built
            else OBJECTIVE_AGENT_LEAF_NEED_PLAN_STATUS_BLOCKED
        ),
        tree_id=_tree_id(tree),
        source_node_id=strategy.target_node_id,
        source_node_label=strategy.target_node_label,
        source_agent_id=strategy.target_agent_id,
        parent_question_id=strategy.question_id,
        parent_source_node_id=strategy.source_node_id,
        parent_source_node_label=strategy.source_node_label,
        parent_question_text=strategy.question_text,
        strategy_id=strategy.strategy_id,
        strategy_decision=strategy.decision,
        planned_leaf_count=len(planned_leaf_needs),
        planned_leaf_needs=planned_leaf_needs,
        execute_required_later=True,
        leaf_realization_required_later=True,
        expected_result_direction="local_then_uphill",
        built_at=actual_built_at,
        warning_flags=warning_flags,
        blocking_flags=blockers,
    )


def build_leaf_need_plan_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentLeafNeedPlanBuildResult:
    """
    Build a non-executing leaf need plan for a target agent.

    This uses V5.22.1 strategy selection with preferred spawn_leaf_request.
    """

    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build leaf need plan: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build leaf need plan: target/source node missing.",
            blocking_flags=["target_node_missing"],
        )

    strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=cleaned_target_id,
        selected_question_id=selected_question_id,
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at=actual_built_at,
    )

    if not strategy_result.built or strategy_result.strategy is None:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            strategy_result=strategy_result,
            message="Cannot build leaf need plan: response strategy was not built.",
            warning_flags=list(strategy_result.warning_flags),
            blocking_flags=list(
                strategy_result.blocking_flags
                or ["question_response_strategy_not_built"]
            ),
        )

    plan = build_leaf_need_plan_from_strategy(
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

    return ObjectiveAgentLeafNeedPlanBuildResult(
        version=OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_target_id,
        source_node_label=_node_label(tree, cleaned_target_id),
        parent_question_id=strategy_result.question_id,
        plan_id=plan.plan_id,
        strategy_id=strategy_result.strategy_id,
        strategy_decision=strategy_result.decision,
        strategy_built=strategy_result.built,
        leaf_need_plan_built=plan.built,
        planned_leaf_count=plan.planned_leaf_count,
        strategy_result=strategy_result,
        plan=plan,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{_node_label(tree, cleaned_target_id)} planned {plan.planned_leaf_count} local leaf need(s)."
            if built
            else f"{_node_label(tree, cleaned_target_id)} leaf need plan was blocked."
        ),
        warning_flags=warnings,
        blocking_flags=blockers,
    )


def format_leaf_need_plan(plan: ObjectiveAgentLeafNeedPlan) -> str:
    lines = [
        "LEAF NEED PLAN",
        "==============",
        f"Version: {plan.version}",
        f"Built: {plan.built}",
        f"Plan id: {plan.plan_id}",
        f"Plan kind: {plan.plan_kind}",
        f"Status: {plan.status}",
        f"Source: {plan.source_node_label} [{plan.source_node_id}]",
        f"Parent question id: {plan.parent_question_id}",
        f"Strategy id: {plan.strategy_id}",
        f"Strategy decision: {plan.strategy_decision}",
        f"Planned leaf needs: {plan.planned_leaf_count}",
        f"Execute required later: {plan.execute_required_later}",
        f"Leaf realization required later: {plan.leaf_realization_required_later}",
        f"Expected result direction: {plan.expected_result_direction}",
        f"Built at: {plan.built_at}",
    ]

    if plan.parent_question_text:
        lines.extend(["", "Parent question:", plan.parent_question_text])

    if plan.planned_leaf_needs:
        lines.extend(["", "Planned leaf needs:"])
        for leaf in plan.planned_leaf_needs:
            lines.append(f"- {leaf.planned_leaf_id}: {leaf.leaf_summary}")
            lines.append(f"  {leaf.leaf_instruction}")

    if plan.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in plan.warning_flags)

    if plan.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in plan.blocking_flags)

    return "\n".join(lines).strip()


def format_leaf_need_plan_build_result(
    result: ObjectiveAgentLeafNeedPlanBuildResult,
) -> str:
    lines = [
        "LEAF NEED PLAN BUILD RESULT",
        "===========================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Parent question id: {result.parent_question_id}",
        f"Plan id: {result.plan_id}",
        f"Strategy id: {result.strategy_id}",
        f"Strategy decision: {result.strategy_decision}",
        f"Strategy built: {result.strategy_built}",
        f"Leaf need plan built: {result.leaf_need_plan_built}",
        f"Planned leaf count: {result.planned_leaf_count}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.plan is not None:
        lines.extend(["", "Plan:", format_leaf_need_plan(result.plan)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()