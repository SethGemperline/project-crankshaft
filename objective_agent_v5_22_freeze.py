from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_downhill_propagation_plan import (
    OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
    ObjectiveAgentDownhillPropagationPlanBuildResult,
    build_downhill_propagation_plan_for_target_agent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
)
from objective_agent_downhill_question_router import build_and_route_downhill_question
from objective_agent_leaf_need_plan import (
    OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
    ObjectiveAgentLeafNeedPlanBuildResult,
    build_leaf_need_plan_for_target_agent,
)
from objective_agent_mixed_question_handling_plan import (
    OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
    ObjectiveAgentMixedQuestionHandlingPlanBuildResult,
    build_mixed_question_handling_plan_for_target_agent,
)
from objective_agent_question_response_strategy import (
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
    OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
    ObjectiveAgentQuestionResponseStrategyBuildResult,
    build_question_response_strategy_for_target_agent,
    valid_question_response_strategy_decisions,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    get_objective_agent_state_for_node,
    make_objective_agent_registry,
    update_objective_agent_state_in_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.22.5
# RECURSIVE CLARIFICATION FOUNDATION FREEZE
# ============================================================
#
# What this module does:
# - Freeze-validates the V5.22 non-executing planning foundation for recursive
#   clarification / seed-tree growth:
#     question response strategy ->
#     child-question propagation plan ->
#     leaf need plan ->
#     mixed handling plan.
#
# What this module does NOT do:
# - It does not recursively execute plans.
# - It does not route planned child questions.
# - It does not create real leaf task records.
# - It does not execute leaf tasks.
# - It does not ask the human through UI.
# - It does not generate final answers.
# - It does not consume answers.
# - It does not execute a provider/model.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_V5_22_FREEZE_VERSION = (
    "v5_22_5_recursive_clarification_foundation_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV522ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV522FreezeReport:
    version: str
    passed: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str
    target_node_id: str
    target_node_label: str

    strategy_contract_present: bool = False
    propagation_plan_present: bool = False
    leaf_need_plan_present: bool = False
    mixed_plan_present: bool = False

    strategy_decision_count: int = 0
    strategy_answer_from_state_built: bool = False
    strategy_ask_child_built: bool = False
    strategy_spawn_leaf_built: bool = False
    strategy_ask_human_built: bool = False
    strategy_block_needs_context_built: bool = False

    propagation_plan_built: bool = False
    planned_child_question_count: int = 0

    leaf_need_plan_built: bool = False
    planned_leaf_need_count: int = 0

    mixed_plan_built: bool = False
    mixed_prerequisite_count: int = 0
    mixed_child_question_count: int = 0
    mixed_leaf_need_count: int = 0
    mixed_human_input_count: int = 0

    recursive_foundation_ready: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV522ModuleRecord] = field(default_factory=list)

    answer_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    ask_child_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    spawn_leaf_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    ask_human_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None
    block_strategy_result: Optional[ObjectiveAgentQuestionResponseStrategyBuildResult] = None

    propagation_plan_result: Optional[ObjectiveAgentDownhillPropagationPlanBuildResult] = None
    leaf_need_plan_result: Optional[ObjectiveAgentLeafNeedPlanBuildResult] = None
    mixed_plan_result: Optional[ObjectiveAgentMixedQuestionHandlingPlanBuildResult] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.answer_strategy_result is not None:
            payload["answer_strategy_result"] = (
                self.answer_strategy_result.to_dict()
            )

        if self.ask_child_strategy_result is not None:
            payload["ask_child_strategy_result"] = (
                self.ask_child_strategy_result.to_dict()
            )

        if self.spawn_leaf_strategy_result is not None:
            payload["spawn_leaf_strategy_result"] = (
                self.spawn_leaf_strategy_result.to_dict()
            )

        if self.ask_human_strategy_result is not None:
            payload["ask_human_strategy_result"] = (
                self.ask_human_strategy_result.to_dict()
            )

        if self.block_strategy_result is not None:
            payload["block_strategy_result"] = self.block_strategy_result.to_dict()

        if self.propagation_plan_result is not None:
            payload["propagation_plan_result"] = (
                self.propagation_plan_result.to_dict()
            )

        if self.leaf_need_plan_result is not None:
            payload["leaf_need_plan_result"] = self.leaf_need_plan_result.to_dict()

        if self.mixed_plan_result is not None:
            payload["mixed_plan_result"] = self.mixed_plan_result.to_dict()

        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _tree_id(tree: Any) -> str:
    return _clean_text(getattr(tree, "tree_id", ""))


def _find_node_by_label(tree: Any, label: str) -> Any:
    for node in tree.nodes_by_id.values():
        if _clean_text(getattr(node, "label", "")) == label:
            return node

    raise ValueError(f"missing_node_label:{label}")


def build_objective_agent_v5_22_module_inventory() -> list[ObjectiveAgentV522ModuleRecord]:
    return [
        ObjectiveAgentV522ModuleRecord(
            slice_label="V5.22.1",
            module_name="objective_agent_question_response_strategy.py",
            version=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_VERSION,
            purpose="Define the bounded response strategy menu for a node receiving a question.",
        ),
        ObjectiveAgentV522ModuleRecord(
            slice_label="V5.22.2",
            module_name="objective_agent_downhill_propagation_plan.py",
            version=OBJECTIVE_AGENT_DOWNHILL_PROPAGATION_PLAN_VERSION,
            purpose="Plan immediate-child questions when a node needs downstream input.",
        ),
        ObjectiveAgentV522ModuleRecord(
            slice_label="V5.22.3",
            module_name="objective_agent_leaf_need_plan.py",
            version=OBJECTIVE_AGENT_LEAF_NEED_PLAN_VERSION,
            purpose="Plan bounded local leaf work when a node needs local support before answering.",
        ),
        ObjectiveAgentV522ModuleRecord(
            slice_label="V5.22.4",
            module_name="objective_agent_mixed_question_handling_plan.py",
            version=OBJECTIVE_AGENT_MIXED_QUESTION_HANDLING_PLAN_VERSION,
            purpose="Combine child questions, leaf needs, and human input into one prerequisite plan.",
        ),
    ]


def objective_agent_v5_22_boundary_summary() -> list[str]:
    return [
        "V5.22 validates the recursive clarification foundation as planning only.",
        "A node can choose how to respond to a received question.",
        "A node can plan immediate-child questions before answering uphill.",
        "A node can plan local leaf work before answering uphill.",
        "A node can plan human input before answering uphill.",
        "A node can combine multiple prerequisite branches into a mixed plan.",
        "The V5.22 freeze path does not recursively execute the tree-growth runtime.",
        "The V5.22 freeze path does not route planned child questions.",
        "The V5.22 freeze path does not create real leaf task records.",
        "The V5.22 freeze path does not execute leaf tasks.",
        "The V5.22 freeze path does not ask the human through UI.",
        "The V5.22 freeze path does not generate final answers.",
        "The V5.22 freeze path does not consume answers.",
        "No live AI/provider call is required by the V5.22 freeze path.",
        "No network call is required by the V5.22 freeze path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def _build_and_route_strategy_question(
    *,
    tree: Any,
    registry: ObjectiveAgentRegistry,
    parent_node_id: str,
    target_node_id: str,
    question_id: str,
    question_text: str,
    requested_output: str,
    context_summary: str,
    created_at: str,
    routed_at: str,
) -> ObjectiveAgentRegistry:
    registry, build_result, route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=question_text,
        reason="V5.22 freeze validation strategy setup.",
        requested_output=requested_output,
        context_summary=context_summary,
        question_id=question_id,
        created_at=created_at,
        routed_at=routed_at,
    )

    if not build_result.built or not route_result.routed:
        raise RuntimeError(
            f"failed_to_route_strategy_question:{question_id}:"
            f"{build_result.blocking_flags}:{route_result.blocking_flags}"
        )

    return registry


def _seed_target_state_for_answer_from_state(
    *,
    registry: ObjectiveAgentRegistry,
    target_node_id: str,
) -> ObjectiveAgentRegistry:
    state = get_objective_agent_state_for_node(
        registry,
        target_node_id,
    )

    if state is None:
        return registry

    updated_state = state.__class__(
        **{
            **state.to_dict(),
            "local_state_summary": (
                "V5.22 freeze seeded local state summary for answer_from_state."
            ),
            "latest_agent_artifact_ref": "v5_22_freeze_seeded_local_artifact",
        }
    )

    return update_objective_agent_state_in_registry(
        registry=registry,
        state=updated_state,
    )


def run_objective_agent_v5_22_freeze_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    parent_node_label: str = "Story Outline",
    target_node_label: str = "Character System",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentV522FreezeReport]:
    inventory = build_objective_agent_v5_22_module_inventory()

    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            registry,
            ObjectiveAgentV522FreezeReport(
                version=OBJECTIVE_AGENT_V5_22_FREEZE_VERSION,
                passed=False,
                tree_id="",
                parent_node_id="",
                parent_node_label=parent_node_label,
                target_node_id="",
                target_node_label=target_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_22_boundary_summary(),
                message="V5.22 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        parent_node = _find_node_by_label(tree, parent_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV522FreezeReport(
                version=OBJECTIVE_AGENT_V5_22_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                parent_node_id="",
                parent_node_label=parent_node_label,
                target_node_id="",
                target_node_label=target_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_22_boundary_summary(),
                message="V5.22 freeze validation blocked: parent node missing.",
                blocking_flags=["parent_node_label_missing"],
            ),
        )

    try:
        target_node = _find_node_by_label(tree, target_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV522FreezeReport(
                version=OBJECTIVE_AGENT_V5_22_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                parent_node_id=parent_node.objective_node_id,
                parent_node_label=parent_node_label,
                target_node_id="",
                target_node_label=target_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_22_boundary_summary(),
                message="V5.22 freeze validation blocked: target node missing.",
                blocking_flags=["target_node_label_missing"],
            ),
        )

    parent_node_id = parent_node.objective_node_id
    target_node_id = target_node.objective_node_id

    warnings: list[str] = []
    blockers: list[str] = []

    # Build one routed question per strategy case so tests remain deterministic
    # and one case cannot consume/modify another case's pending context.
    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_answer_from_state_question",
        question_text="Can you answer this from your current state?",
        requested_output="Answer from state.",
        context_summary="V5.22 answer-from-state strategy proof.",
        created_at="2026-06-05T14:40:00+00:00",
        routed_at="2026-06-05T14:41:00+00:00",
    )
    registry = _seed_target_state_for_answer_from_state(
        registry=registry,
        target_node_id=target_node_id,
    )

    answer_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_answer_from_state_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ANSWER_FROM_STATE,
        built_at="2026-06-05T14:42:00+00:00",
    )

    warnings.extend(answer_strategy_result.warning_flags)
    blockers.extend(answer_strategy_result.blocking_flags)

    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_ask_child_question",
        question_text="Ask child nodes for character detail before answering.",
        requested_output="Use child information before answering.",
        context_summary="V5.22 ask-child strategy proof.",
        created_at="2026-06-05T14:43:00+00:00",
        routed_at="2026-06-05T14:44:00+00:00",
    )

    ask_child_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_ask_child_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_CHILD_QUESTION,
        built_at="2026-06-05T14:45:00+00:00",
    )

    warnings.extend(ask_child_strategy_result.warning_flags)
    blockers.extend(ask_child_strategy_result.blocking_flags)

    propagation_plan_result = build_downhill_propagation_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_ask_child_question",
        plan_id="v5_22_5_downhill_propagation_plan",
        built_at="2026-06-05T14:46:00+00:00",
    )

    warnings.extend(propagation_plan_result.warning_flags)
    blockers.extend(propagation_plan_result.blocking_flags)

    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_spawn_leaf_question",
        question_text="Create local leaf work before answering.",
        requested_output="Draft local task work before answering.",
        context_summary="V5.22 spawn-leaf strategy proof.",
        created_at="2026-06-05T14:47:00+00:00",
        routed_at="2026-06-05T14:48:00+00:00",
    )

    spawn_leaf_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_spawn_leaf_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_SPAWN_LEAF_REQUEST,
        built_at="2026-06-05T14:49:00+00:00",
    )

    warnings.extend(spawn_leaf_strategy_result.warning_flags)
    blockers.extend(spawn_leaf_strategy_result.blocking_flags)

    leaf_need_plan_result = build_leaf_need_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_spawn_leaf_question",
        plan_id="v5_22_5_leaf_need_plan",
        built_at="2026-06-05T14:50:00+00:00",
    )

    warnings.extend(leaf_need_plan_result.warning_flags)
    blockers.extend(leaf_need_plan_result.blocking_flags)

    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_ask_human_question",
        question_text="Ask human for intent before answering.",
        requested_output="Ask human.",
        context_summary="V5.22 human-input strategy proof.",
        created_at="2026-06-05T14:51:00+00:00",
        routed_at="2026-06-05T14:52:00+00:00",
    )

    ask_human_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_ask_human_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_ASK_HUMAN,
        built_at="2026-06-05T14:53:00+00:00",
    )

    warnings.extend(ask_human_strategy_result.warning_flags)
    blockers.extend(ask_human_strategy_result.blocking_flags)

    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_block_needs_context_question",
        question_text="This should block without enough context.",
        requested_output="Return blocked strategy.",
        context_summary="V5.22 block strategy proof.",
        created_at="2026-06-05T14:54:00+00:00",
        routed_at="2026-06-05T14:55:00+00:00",
    )

    block_strategy_result = build_question_response_strategy_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_block_needs_context_question",
        preferred_decision=OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT,
        built_at="2026-06-05T14:56:00+00:00",
    )

    # A block strategy is expected to produce a blocking flag; do not treat that
    # expected block as a freeze failure.
    warnings.extend(block_strategy_result.warning_flags)
    expected_block_flags = {
        "question_response_strategy_needs_context",
    }
    unexpected_block_flags = [
        flag
        for flag in block_strategy_result.blocking_flags
        if flag not in expected_block_flags
    ]
    blockers.extend(unexpected_block_flags)

    registry = _build_and_route_strategy_question(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        target_node_id=target_node_id,
        question_id="v5_22_5_mixed_question",
        question_text=(
            "Before answering, ask child nodes for character details and create "
            "local leaf work for synthesis support."
        ),
        requested_output="Plan child questions and local leaf work before answering.",
        context_summary="V5.22 mixed prerequisite strategy proof.",
        created_at="2026-06-05T14:57:00+00:00",
        routed_at="2026-06-05T14:58:00+00:00",
    )

    mixed_plan_result = build_mixed_question_handling_plan_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=target_node_id,
        selected_question_id="v5_22_5_mixed_question",
        include_child_questions=True,
        include_leaf_need=True,
        include_human_input=True,
        plan_id="v5_22_5_mixed_question_handling_plan",
        built_at="2026-06-05T14:59:00+00:00",
    )

    warnings.extend(mixed_plan_result.warning_flags)
    blockers.extend(mixed_plan_result.blocking_flags)

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    unique_warnings = list(dict.fromkeys(warnings))
    unique_blockers = list(dict.fromkeys(blockers))

    strategy_decisions = valid_question_response_strategy_decisions()

    recursive_foundation_ready = bool(
        answer_strategy_result.built
        and ask_child_strategy_result.built
        and spawn_leaf_strategy_result.built
        and ask_human_strategy_result.built
        and block_strategy_result.decision
        == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
        and block_strategy_result.built is False
        and propagation_plan_result.built
        and leaf_need_plan_result.built
        and mixed_plan_result.built
    )

    passed = bool(
        recursive_foundation_ready
        and registry_validation.is_valid
        and not unique_blockers
    )

    return (
        registry,
        ObjectiveAgentV522FreezeReport(
            version=OBJECTIVE_AGENT_V5_22_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            parent_node_id=parent_node_id,
            parent_node_label=_clean_text(getattr(parent_node, "label", "")),
            target_node_id=target_node_id,
            target_node_label=_clean_text(getattr(target_node, "label", "")),
            strategy_contract_present=True,
            propagation_plan_present=True,
            leaf_need_plan_present=True,
            mixed_plan_present=True,
            strategy_decision_count=len(strategy_decisions),
            strategy_answer_from_state_built=answer_strategy_result.built,
            strategy_ask_child_built=ask_child_strategy_result.built,
            strategy_spawn_leaf_built=spawn_leaf_strategy_result.built,
            strategy_ask_human_built=ask_human_strategy_result.built,
            strategy_block_needs_context_built=(
                block_strategy_result.decision
                == OBJECTIVE_AGENT_QUESTION_RESPONSE_STRATEGY_DECISION_BLOCK_NEEDS_CONTEXT
            ),
            propagation_plan_built=propagation_plan_result.built,
            planned_child_question_count=(
                propagation_plan_result.planned_question_count
            ),
            leaf_need_plan_built=leaf_need_plan_result.built,
            planned_leaf_need_count=leaf_need_plan_result.planned_leaf_count,
            mixed_plan_built=mixed_plan_result.built,
            mixed_prerequisite_count=mixed_plan_result.prerequisite_plan_count,
            mixed_child_question_count=mixed_plan_result.planned_child_question_count,
            mixed_leaf_need_count=mixed_plan_result.planned_leaf_need_count,
            mixed_human_input_count=mixed_plan_result.planned_human_input_count,
            recursive_foundation_ready=recursive_foundation_ready,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            answer_strategy_result=answer_strategy_result,
            ask_child_strategy_result=ask_child_strategy_result,
            spawn_leaf_strategy_result=spawn_leaf_strategy_result,
            ask_human_strategy_result=ask_human_strategy_result,
            block_strategy_result=block_strategy_result,
            propagation_plan_result=propagation_plan_result,
            leaf_need_plan_result=leaf_need_plan_result,
            mixed_plan_result=mixed_plan_result,
            boundary_summary=objective_agent_v5_22_boundary_summary(),
            message=(
                "V5.22 recursive clarification foundation freeze validation passed."
                if passed
                else "V5.22 recursive clarification foundation freeze validation failed."
            ),
            warning_flags=unique_warnings,
            blocking_flags=unique_blockers,
        ),
    )


def format_objective_agent_v5_22_freeze_report(
    report: ObjectiveAgentV522FreezeReport,
) -> str:
    lines = [
        "V5.22 RECURSIVE CLARIFICATION FOUNDATION FREEZE REPORT",
        "======================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Parent: {report.parent_node_label} [{report.parent_node_id}]",
        f"Target: {report.target_node_label} [{report.target_node_id}]",
        "",
        "Core modules:",
        f"- Question response strategy: {report.strategy_contract_present}",
        f"- Downhill propagation plan: {report.propagation_plan_present}",
        f"- Leaf need plan: {report.leaf_need_plan_present}",
        f"- Mixed handling plan: {report.mixed_plan_present}",
        "",
        "Strategy coverage:",
        f"- Strategy decisions: {report.strategy_decision_count}",
        f"- answer_from_state built: {report.strategy_answer_from_state_built}",
        f"- ask_child_question built: {report.strategy_ask_child_built}",
        f"- spawn_leaf_request built: {report.strategy_spawn_leaf_built}",
        f"- ask_human built: {report.strategy_ask_human_built}",
        f"- block_needs_context verified: {report.strategy_block_needs_context_built}",
        "",
        "Planning coverage:",
        f"- Propagation plan built: {report.propagation_plan_built}",
        f"- Planned child questions: {report.planned_child_question_count}",
        f"- Leaf need plan built: {report.leaf_need_plan_built}",
        f"- Planned leaf needs: {report.planned_leaf_need_count}",
        f"- Mixed plan built: {report.mixed_plan_built}",
        f"- Mixed prerequisites: {report.mixed_prerequisite_count}",
        f"- Mixed child questions: {report.mixed_child_question_count}",
        f"- Mixed leaf needs: {report.mixed_leaf_need_count}",
        f"- Mixed human inputs: {report.mixed_human_input_count}",
        f"- Recursive foundation ready: {report.recursive_foundation_ready}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.22 module inventory:"])
        for item in report.module_inventory:
            lines.append(
                f"- {item.slice_label}: {item.module_name} -> {item.version}"
            )

    if report.boundary_summary:
        lines.extend(["", "Boundary summary:"])
        lines.extend(f"- {item}" for item in report.boundary_summary)

    if report.warning_flags:
        lines.extend(["", "Warnings:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    return "\n".join(lines).strip()