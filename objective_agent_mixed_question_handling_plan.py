from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    ObjectiveAgentDownhillPropagationPlan,
    ObjectiveAgentDownhillPropagationPlanBuildResult,
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    ObjectiveAgentLeafNeedPlan,
    ObjectiveAgentLeafNeedPlanBuildResult,
    build_leaf_need_plan_for_target_agent,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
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
# PROJECT CRANKSHAFT V5.22.4
# MIXED QUESTION HANDLING PLAN
# ============================================================
#
# What this module does:
# - Builds a non-executing mixed plan for a node that needs multiple forms of
#   preparation before answering a downhill question uphill.
# - Can combine:
#     ask child question plan
#     leaf need plan
#     human input need
#
# What this module does NOT do:
# - It does not route planned questions.
# - It does not create real leaf task records.
# - It does not execute leaf tasks.
# - It does not ask the human.
# - It does not generate final answers.
# - It does not consume answers.
# - It does not recursively execute the tree-growth runtime.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION = (
    "v5_22_4_mixed_question_handling_plan"
)

OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED = (
    "mixed_question_handling_plan_built"
)
OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_BLOCKED = (
    "mixed_question_handling_plan_blocked"
)

OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND = (
    "mixed_question_response_prerequisite_plan"
)


@dataclass(frozen=True)
class ObjectiveAgentHumanInputNeed:
    human_need_id: str
    source_node_id: str
    source_node_label: str

    parent_question_id: str
    parent_source_node_id: str
    parent_source_node_label: str

    human_question: str
    reason: str = ""
    requested_output: str = ""
    context_summary: str = ""

    answer_required_before_uphill_response: bool = True
    expected_result_direction: str = "human_then_local_then_uphill"

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentMixedQuestionHandlingPlan:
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

    include_child_questions: bool = False
    include_leaf_need: bool = False
    include_human_input: bool = False

    child_question_plan: Optional[ObjectiveAgentDownhillPropagationPlan] = None
    leaf_need_plan: Optional[ObjectiveAgentLeafNeedPlan] = None
    human_input_need: Optional[ObjectiveAgentHumanInputNeed] = None

    prerequisite_plan_count: int = 0
    planned_child_question_count: int = 0
    planned_leaf_need_count: int = 0
    planned_human_input_count: int = 0

    execute_required_later: bool = True
    all_prerequisites_required_before_answer: bool = True
    expected_result_direction: str = "prerequisites_then_uphill"

    built_at: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.child_question_plan is not None:
            payload["child_question_plan"] = self.child_question_plan.to_dict()

        if self.leaf_need_plan is not None:
            payload["leaf_need_plan"] = self.leaf_need_plan.to_dict()

        if self.human_input_need is not None:
            payload["human_input_need"] = self.human_input_need.to_dict()

        return payload


@dataclass(frozen=True)
class ObjectiveAgentMixedQuestionHandlingPlanBuildResult:
    version: str
    built: bool

    tree_id: str
    source_node_id: str
    source_node_label: str

    parent_question_id: str = ""
    plan_id: str = ""

    child_question_plan_built: bool = False
    leaf_need_plan_built: bool = False
    human_input_need_built: bool = False
    mixed_plan_built: bool = False

    prerequisite_plan_count: int = 0
    planned_child_question_count: int = 0
    planned_leaf_need_count: int = 0
    planned_human_input_count: int = 0

    child_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    leaf_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    human_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None

    child_question_plan_result: Optional[ObjectiveAgentDownhillPropagationPlanBuildResult] = None
    leaf_need_plan_result: Optional[ObjectiveAgentLeafNeedPlanBuildResult] = None

    plan: Optional[ObjectiveAgentMixedQuestionHandlingPlan] = None

    registry_valid: bool = False
    registry_state_count: int = 0

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.child_strategy_result is not None:
            payload["child_strategy_result"] = self.child_strategy_result.to_dict()

        if self.leaf_strategy_result is not None:
            payload["leaf_strategy_result"] = self.leaf_strategy_result.to_dict()

        if self.human_strategy_result is not None:
            payload["human_strategy_result"] = self.human_strategy_result.to_dict()

        if self.child_question_plan_result is not None:
            payload["child_question_plan_result"] = (
                self.child_question_plan_result.to_dict()
            )

        if self.leaf_need_plan_result is not None:
            payload["leaf_need_plan_result"] = self.leaf_need_plan_result.to_dict()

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
    plan: Optional[ObjectiveAgentMixedQuestionHandlingPlan] = None,
    message: str,
    blocking_flags: list[str],
    warning_flags: Optional[list[str]] = None,
) -> ObjectiveAgentMixedQuestionHandlingPlanBuildResult:
    cleaned_source_id = _clean_text(source_node_id)

    return ObjectiveAgentMixedQuestionHandlingPlanBuildResult(
        version=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
        built=False,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=(
            _clean_text(source_node_label)
            or _node_label(tree, cleaned_source_id)
        ),
        parent_question_id=_clean_text(parent_question_id),
        plan_id=_clean_text(getattr(plan, "plan_id", "")) if plan else "",
        mixed_plan_built=bool(plan.built) if plan else False,
        prerequisite_plan_count=(
            plan.prerequisite_plan_count
            if plan is not None
            else 0
        ),
        planned_child_question_count=(
            plan.planned_child_question_count
            if plan is not None
            else 0
        ),
        planned_leaf_need_count=(
            plan.planned_leaf_need_count
            if plan is not None
            else 0
        ),
        planned_human_input_count=(
            plan.planned_human_input_count
            if plan is not None
            else 0
        ),
        plan=plan,
        message=message,
        warning_flags=list(warning_flags or []),
        blocking_flags=list(blocking_flags),
    )


def build_human_input_need_from_strategy(
    *,
    strategy: ObjectiveAgentQuestionResponseStrategy,
    human_need_id: str = "",
) -> ObjectiveAgentHumanInputNeed:
    actual_human_need_id = _clean_text(human_need_id) or (
        f"human_input_need_{strategy.target_node_id}_{strategy.question_id}"
    )

    human_question = (
        _clean_text(strategy.proposed_human_question)
        or (
            f"{strategy.target_node_label} needs human clarification before "
            f"answering question {strategy.question_id}: {strategy.question_text}"
        )
    )

    return ObjectiveAgentHumanInputNeed(
        human_need_id=actual_human_need_id,
        source_node_id=strategy.target_node_id,
        source_node_label=strategy.target_node_label,
        parent_question_id=strategy.question_id,
        parent_source_node_id=strategy.source_node_id,
        parent_source_node_label=strategy.source_node_label,
        human_question=human_question,
        reason=(
            f"{strategy.target_node_label} selected ask_human while handling "
            f"question {strategy.question_id}."
        ),
        requested_output=(
            "Human should provide the missing clarification needed before the "
            "agent answers uphill."
        ),
        context_summary=(
            "This human input need is planned only. It is not asked through UI yet."
        ),
        answer_required_before_uphill_response=True,
        expected_result_direction="human_then_local_then_uphill",
        warning_flags=list(strategy.warning_flags),
        blocking_flags=[],
    )


def build_mixed_question_handling_plan(
    *,
    tree: Any,
    source_node_id: str,
    parent_question_id: str,
    child_question_plan: Optional[ObjectiveAgentDownhillPropagationPlan] = None,
    leaf_need_plan: Optional[ObjectiveAgentLeafNeedPlan] = None,
    human_input_need: Optional[ObjectiveAgentHumanInputNeed] = None,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentMixedQuestionHandlingPlan:
    actual_built_at = _clean_text(built_at) or _utc_now_iso()
    cleaned_source_id = _clean_text(source_node_id)
    cleaned_parent_question_id = _clean_text(parent_question_id)

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if not cleaned_source_id:
        blocking_flags.append("missing_source_node_id")

    if not cleaned_parent_question_id:
        blocking_flags.append("missing_parent_question_id")

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        blocking_flags.append("missing_objective_tree")

    if (
        tree is not None
        and isinstance(getattr(tree, "nodes_by_id", None), dict)
        and cleaned_source_id
        and cleaned_source_id not in tree.nodes_by_id
    ):
        blocking_flags.append("source_node_missing")

    if child_question_plan is None and leaf_need_plan is None and human_input_need is None:
        blocking_flags.append("no_mixed_prerequisites_planned")

    if child_question_plan is not None:
        warning_flags.extend(child_question_plan.warning_flags)
        blocking_flags.extend(child_question_plan.blocking_flags)

        if not child_question_plan.built:
            blocking_flags.append("child_question_plan_not_built")

        if child_question_plan.parent_question_id != cleaned_parent_question_id:
            blocking_flags.append("child_question_plan_parent_question_mismatch")

    if leaf_need_plan is not None:
        warning_flags.extend(leaf_need_plan.warning_flags)
        blocking_flags.extend(leaf_need_plan.blocking_flags)

        if not leaf_need_plan.built:
            blocking_flags.append("leaf_need_plan_not_built")

        if leaf_need_plan.parent_question_id != cleaned_parent_question_id:
            blocking_flags.append("leaf_need_plan_parent_question_mismatch")

    if human_input_need is not None:
        warning_flags.extend(human_input_need.warning_flags)
        blocking_flags.extend(human_input_need.blocking_flags)

        if human_input_need.parent_question_id != cleaned_parent_question_id:
            blocking_flags.append("human_input_need_parent_question_mismatch")

    parent_source_node_id = ""
    parent_source_node_label = ""
    parent_question_text = ""
    source_agent_id = ""

    if child_question_plan is not None:
        parent_source_node_id = child_question_plan.parent_source_node_id
        parent_source_node_label = child_question_plan.parent_source_node_label
        parent_question_text = child_question_plan.parent_question_text
        source_agent_id = child_question_plan.source_agent_id
    elif leaf_need_plan is not None:
        parent_source_node_id = leaf_need_plan.parent_source_node_id
        parent_source_node_label = leaf_need_plan.parent_source_node_label
        parent_question_text = leaf_need_plan.parent_question_text
        source_agent_id = leaf_need_plan.source_agent_id
    elif human_input_need is not None:
        parent_source_node_id = human_input_need.parent_source_node_id
        parent_source_node_label = human_input_need.parent_source_node_label
        parent_question_text = human_input_need.human_question

    planned_child_question_count = (
        child_question_plan.planned_question_count
        if child_question_plan is not None
        else 0
    )
    planned_leaf_need_count = (
        leaf_need_plan.planned_leaf_count
        if leaf_need_plan is not None
        else 0
    )
    planned_human_input_count = 1 if human_input_need is not None else 0

    prerequisite_plan_count = sum(
        [
            1 if child_question_plan is not None else 0,
            1 if leaf_need_plan is not None else 0,
            1 if human_input_need is not None else 0,
        ]
    )

    actual_plan_id = _clean_text(plan_id) or (
        f"mixed_question_handling_plan_{cleaned_source_id}_{cleaned_parent_question_id}"
    )

    built = bool(not blocking_flags and prerequisite_plan_count > 0)

    return ObjectiveAgentMixedQuestionHandlingPlan(
        version=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
        built=built,
        plan_id=actual_plan_id,
        plan_kind=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_KIND,
        status=(
            OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_PLANNED
            if built
            else OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_STATUS_BLOCKED
        ),
        tree_id=_tree_id(tree),
        source_node_id=cleaned_source_id,
        source_node_label=_node_label(tree, cleaned_source_id),
        source_agent_id=source_agent_id,
        parent_question_id=cleaned_parent_question_id,
        parent_source_node_id=parent_source_node_id,
        parent_source_node_label=parent_source_node_label,
        parent_question_text=parent_question_text,
        include_child_questions=child_question_plan is not None,
        include_leaf_need=leaf_need_plan is not None,
        include_human_input=human_input_need is not None,
        child_question_plan=child_question_plan,
        leaf_need_plan=leaf_need_plan,
        human_input_need=human_input_need,
        prerequisite_plan_count=prerequisite_plan_count,
        planned_child_question_count=planned_child_question_count,
        planned_leaf_need_count=planned_leaf_need_count,
        planned_human_input_count=planned_human_input_count,
        execute_required_later=True,
        all_prerequisites_required_before_answer=True,
        expected_result_direction="prerequisites_then_uphill",
        built_at=actual_built_at,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def build_mixed_question_handling_plan_for_target_agent(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry],
    target_node_id: str,
    selected_question_id: Optional[str] = None,
    include_child_questions: bool = True,
    include_leaf_need: bool = True,
    include_human_input: bool = False,
    plan_id: str = "",
    built_at: Optional[str] = None,
) -> ObjectiveAgentMixedQuestionHandlingPlanBuildResult:
    if registry is None:
        registry = make_objective_agent_registry()

    cleaned_target_id = _clean_text(target_node_id)
    actual_built_at = _clean_text(built_at) or _utc_now_iso()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build mixed question handling plan: ObjectiveTree is missing.",
            blocking_flags=["missing_objective_tree"],
        )

    if cleaned_target_id not in tree.nodes_by_id:
        return _blocked_result(
            tree=tree,
            source_node_id=cleaned_target_id,
            message="Cannot build mixed question handling plan: target/source node missing.",
            blocking_flags=["target_node_missing"],
        )

    child_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    leaf_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    human_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    child_plan_result: Optional[ObjectiveAgentDownhillPropagationPlanBuildResult] = None
    leaf_plan_result: Optional[ObjectiveAgentLeafNeedPlanBuildResult] = None
    human_input_need: Optional[ObjectiveAgentHumanInputNeed] = None

    warnings: list[str] = []
    blockers: list[str] = []

    if include_child_questions:
        child_plan_result = build_downhill_propagation_plan_for_target_agent(
            tree=tree,
            registry=registry,
            target_node_id=cleaned_target_id,
            selected_question_id=selected_question_id,
            built_at=actual_built_at,
        )
        child_strategy_result = child_plan_result.strategy_result
        warnings.extend(child_plan_result.warning_flags)

        if not child_plan_result.built:
            blockers.extend(
                child_plan_result.blocking_flags
                or ["child_question_plan_not_built"]
            )

    if include_leaf_need:
        leaf_plan_result = build_leaf_need_plan_for_target_agent(
            tree=tree,
            registry=registry,
            target_node_id=cleaned_target_id,
            selected_question_id=selected_question_id,
            built_at=actual_built_at,
        )
        leaf_strategy_result = leaf_plan_result.strategy_result
        warnings.extend(leaf_plan_result.warning_flags)

        if not leaf_plan_result.built:
            blockers.extend(
                leaf_plan_result.blocking_flags
                or ["leaf_need_plan_not_built"]
            )

    if include_human_input:
        human_strategy_result = build_question_response_strategy_for_target_agent(
            tree=tree,
            registry=registry,
            target_node_id=cleaned_target_id,
            selected_question_id=selected_question_id,
            preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
            built_at=actual_built_at,
        )
        warnings.extend(human_strategy_result.warning_flags)

        if not human_strategy_result.built or human_strategy_result.strategy is None:
            blockers.extend(
                human_strategy_result.blocking_flags
                or ["human_strategy_not_built"]
            )
        else:
            human_input_need = build_human_input_need_from_strategy(
                strategy=human_strategy_result.strategy,
            )

    if (
        not include_child_questions
        and not include_leaf_need
        and not include_human_input
    ):
        blockers.append("no_mixed_plan_branches_requested")

    parent_question_id = _clean_text(selected_question_id)

    if not parent_question_id:
        for candidate in [
            child_strategy_result,
            leaf_strategy_result,
            human_strategy_result,
        ]:
            if candidate is not None and candidate.question_id:
                parent_question_id = candidate.question_id
                break

    plan = build_mixed_question_handling_plan(
        tree=tree,
        source_node_id=cleaned_target_id,
        parent_question_id=parent_question_id,
        child_question_plan=(
            child_plan_result.plan
            if child_plan_result is not None and child_plan_result.built
            else None
        ),
        leaf_need_plan=(
            leaf_plan_result.plan
            if leaf_plan_result is not None and leaf_plan_result.built
            else None
        ),
        human_input_need=human_input_need,
        plan_id=plan_id,
        built_at=actual_built_at,
    )

    warnings.extend(plan.warning_flags)
    blockers.extend(plan.blocking_flags)

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    # Remove duplicates while preserving order.
    unique_warnings = list(dict.fromkeys(warnings))
    unique_blockers = list(dict.fromkeys(blockers))

    built = bool(plan.built and registry_validation.is_valid and not unique_blockers)

    return ObjectiveAgentMixedQuestionHandlingPlanBuildResult(
        version=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
        built=built,
        tree_id=_tree_id(tree),
        source_node_id=cleaned_target_id,
        source_node_label=_node_label(tree, cleaned_target_id),
        parent_question_id=parent_question_id,
        plan_id=plan.plan_id,
        child_question_plan_built=(
            child_plan_result.built
            if child_plan_result is not None
            else False
        ),
        leaf_need_plan_built=(
            leaf_plan_result.built
            if leaf_plan_result is not None
            else False
        ),
        human_input_need_built=human_input_need is not None,
        mixed_plan_built=plan.built,
        prerequisite_plan_count=plan.prerequisite_plan_count,
        planned_child_question_count=plan.planned_child_question_count,
        planned_leaf_need_count=plan.planned_leaf_need_count,
        planned_human_input_count=plan.planned_human_input_count,
        child_strategy_result=child_strategy_result,
        leaf_strategy_result=leaf_strategy_result,
        human_strategy_result=human_strategy_result,
        child_question_plan_result=child_plan_result,
        leaf_need_plan_result=leaf_plan_result,
        plan=plan,
        registry_valid=registry_validation.is_valid,
        registry_state_count=len(registry.states_by_node_id),
        message=(
            f"{_node_label(tree, cleaned_target_id)} built a mixed question handling plan with "
            f"{plan.prerequisite_plan_count} prerequisite branch(es)."
            if built
            else f"{_node_label(tree, cleaned_target_id)} mixed question handling plan was blocked."
        ),
        warning_flags=unique_warnings,
        blocking_flags=unique_blockers,
    )


def format_mixed_question_handling_plan(
    plan: ObjectiveAgentMixedQuestionHandlingPlan,
) -> str:
    lines = [
        "MIXED QUESTION HANDLING PLAN",
        "============================",
        f"Version: {plan.version}",
        f"Built: {plan.built}",
        f"Plan id: {plan.plan_id}",
        f"Plan kind: {plan.plan_kind}",
        f"Status: {plan.status}",
        f"Source: {plan.source_node_label} [{plan.source_node_id}]",
        f"Parent question id: {plan.parent_question_id}",
        f"Include child questions: {plan.include_child_questions}",
        f"Include leaf need: {plan.include_leaf_need}",
        f"Include human input: {plan.include_human_input}",
        f"Prerequisite plan count: {plan.prerequisite_plan_count}",
        f"Planned child questions: {plan.planned_child_question_count}",
        f"Planned leaf needs: {plan.planned_leaf_need_count}",
        f"Planned human inputs: {plan.planned_human_input_count}",
        f"Execute required later: {plan.execute_required_later}",
        f"All prerequisites required before answer: {plan.all_prerequisites_required_before_answer}",
        f"Expected result direction: {plan.expected_result_direction}",
        f"Built at: {plan.built_at}",
    ]

    if plan.parent_question_text:
        lines.extend(["", "Parent question:", plan.parent_question_text])

    if plan.child_question_plan is not None:
        lines.extend(
            [
                "",
                "Child question branch:",
                f"- plan id: {plan.child_question_plan.plan_id}",
                f"- planned questions: {plan.child_question_plan.planned_question_count}",
            ]
        )

    if plan.leaf_need_plan is not None:
        lines.extend(
            [
                "",
                "Leaf need branch:",
                f"- plan id: {plan.leaf_need_plan.plan_id}",
                f"- planned leaf needs: {plan.leaf_need_plan.planned_leaf_count}",
            ]
        )

    if plan.human_input_need is not None:
        lines.extend(
            [
                "",
                "Human input branch:",
                f"- need id: {plan.human_input_need.human_need_id}",
                f"- question: {plan.human_input_need.human_question}",
            ]
        )

    if plan.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in plan.warning_flags)

    if plan.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in plan.blocking_flags)

    return "\n".join(lines).strip()


def format_mixed_question_handling_plan_build_result(
    result: ObjectiveAgentMixedQuestionHandlingPlanBuildResult,
) -> str:
    lines = [
        "MIXED QUESTION HANDLING PLAN BUILD RESULT",
        "=========================================",
        f"Version: {result.version}",
        f"Built: {result.built}",
        f"Source: {result.source_node_label} [{result.source_node_id}]",
        f"Parent question id: {result.parent_question_id}",
        f"Plan id: {result.plan_id}",
        f"Child question plan built: {result.child_question_plan_built}",
        f"Leaf need plan built: {result.leaf_need_plan_built}",
        f"Human input need built: {result.human_input_need_built}",
        f"Mixed plan built: {result.mixed_plan_built}",
        f"Prerequisite plan count: {result.prerequisite_plan_count}",
        f"Planned child questions: {result.planned_child_question_count}",
        f"Planned leaf needs: {result.planned_leaf_need_count}",
        f"Planned human inputs: {result.planned_human_input_count}",
        f"Registry valid: {result.registry_valid}",
        f"Registry state count: {result.registry_state_count}",
    ]

    if result.message:
        lines.extend(["", "Message:", result.message])

    if result.plan is not None:
        lines.extend(["", "Plan:", format_mixed_question_handling_plan(result.plan)])

    if result.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in result.warning_flags)

    if result.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in result.blocking_flags)

    return "\n".join(lines).strip()