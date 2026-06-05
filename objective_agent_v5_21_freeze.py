from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent import OBJECTIVE_AGENT_METADATA_KEY
from objective_agent_downhill_answer import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
    ObjectiveAgentDownhillAnswerBuildResult,
    build_downhill_answer_packet_for_target_agent,
)
from objective_agent_downhill_answer_consumption import (
    OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
    ObjectiveAgentDownhillAnswerConsumptionResult,
    consume_downhill_answer_packet_at_parent,
)
from objective_agent_downhill_question import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
)
from objective_agent_downhill_question_intake import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
    ObjectiveAgentDownhillQuestionIntakeApplyResult,
    prepare_downhill_question_answer_context_for_target_agent,
)
from objective_agent_downhill_question_router import (
    OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
    ObjectiveAgentDownhillQuestionBuildResult,
    ObjectiveAgentDownhillQuestionRouteResult,
    build_and_route_downhill_question,
)
from objective_agent_registry import (
    ObjectiveAgentRegistry,
    make_objective_agent_registry,
    validate_objective_agent_registry,
)


# ============================================================
# PROJECT CRANKSHAFT V5.21.6
# DOWNHILL / UPHILL CLARIFICATION FREEZE
# ============================================================
#
# What this module does:
# - Freeze-validates the complete V5.21 clarification loop:
#     parent asks downhill ->
#     child receives routed question ->
#     child prepares answer context ->
#     child builds uphill answer packet ->
#     parent consumes answer.
#
# What this module does NOT do:
# - It does not recursively propagate questions through multiple tree levels.
# - It does not spawn leaf tasks from questions.
# - It does not execute live providers/models.
# - It does not create RuntimeTasks.
# - It does not mutate RuntimeTopology.
# - It does not change ObjectiveTree structure.
# - It does not execute leaf tasks.
# - It does not call live Ollama.
# - It does not route or control Artificial Judgment.


OBJECTIVE_AGENT_V5_21_FREEZE_VERSION = (
    "v5_21_6_downhill_uphill_clarification_freeze"
)


@dataclass(frozen=True)
class ObjectiveAgentV521ModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV521FreezeReport:
    version: str
    passed: bool

    tree_id: str
    parent_node_id: str
    parent_node_label: str
    child_node_id: str
    child_node_label: str

    downhill_question_contract_present: bool = False
    downhill_question_router_present: bool = False
    child_question_intake_present: bool = False
    child_answer_packet_present: bool = False
    parent_answer_consumption_present: bool = False

    question_built: bool = False
    question_routed: bool = False
    question_id: str = ""

    child_intake_applied: bool = False
    child_answer_context_ready: bool = False

    child_answer_packet_built: bool = False
    answer_packet_id: str = ""
    answer_direction: str = ""

    parent_answer_consumed: bool = False
    consumed_answer_count: int = 0

    parent_node_metadata_refreshed: bool = False
    child_node_metadata_refreshed: bool = False

    clarification_loop_completed: bool = False

    registry_valid: bool = False
    registry_state_count: int = 0

    module_count: int = 0
    module_inventory: list[ObjectiveAgentV521ModuleRecord] = field(default_factory=list)

    question_build_result: Optional[ObjectiveAgentDownhillQuestionBuildResult] = None
    question_route_result: Optional[ObjectiveAgentDownhillQuestionRouteResult] = None
    child_intake_result: Optional[ObjectiveAgentDownhillQuestionIntakeApplyResult] = None
    child_answer_result: Optional[ObjectiveAgentDownhillAnswerBuildResult] = None
    parent_consumption_result: Optional[ObjectiveAgentDownhillAnswerConsumptionResult] = None

    boundary_summary: list[str] = field(default_factory=list)

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        if self.question_build_result is not None:
            payload["question_build_result"] = self.question_build_result.to_dict()

        if self.question_route_result is not None:
            payload["question_route_result"] = self.question_route_result.to_dict()

        if self.child_intake_result is not None:
            payload["child_intake_result"] = self.child_intake_result.to_dict()

        if self.child_answer_result is not None:
            payload["child_answer_result"] = self.child_answer_result.to_dict()

        if self.parent_consumption_result is not None:
            payload["parent_consumption_result"] = (
                self.parent_consumption_result.to_dict()
            )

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


def build_objective_agent_v5_21_module_inventory() -> list[ObjectiveAgentV521ModuleRecord]:
    return [
        ObjectiveAgentV521ModuleRecord(
            slice_label="V5.21.1",
            module_name="objective_agent_downhill_question.py",
            version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION,
            purpose="Define and validate a structured immediate-child downhill question packet.",
        ),
        ObjectiveAgentV521ModuleRecord(
            slice_label="V5.21.2",
            module_name="objective_agent_downhill_question_router.py",
            version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION,
            purpose="Route a drafted downhill question into the target child/workstream agent state.",
        ),
        ObjectiveAgentV521ModuleRecord(
            slice_label="V5.21.3",
            module_name="objective_agent_downhill_question_intake.py",
            version=OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION,
            purpose="Let the child inspect pending questions and prepare answer-cycle context.",
        ),
        ObjectiveAgentV521ModuleRecord(
            slice_label="V5.21.4",
            module_name="objective_agent_downhill_answer.py",
            version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION,
            purpose="Build an uphill child answer packet and mark the pending question answered.",
        ),
        ObjectiveAgentV521ModuleRecord(
            slice_label="V5.21.5",
            module_name="objective_agent_downhill_answer_consumption.py",
            version=OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION,
            purpose="Consume the child answer packet at the parent and update parent state.",
        ),
    ]


def objective_agent_v5_21_boundary_summary() -> list[str]:
    return [
        "V5.21 validates the first complete downhill/uphill clarification loop.",
        "Questions move down from parent/higher nodes to immediate child/workstream nodes.",
        "Answers move up from child/workstream nodes to the parent that asked.",
        "The V5.21 freeze path proves a single-hop generic clarification loop.",
        "The target must be an immediate child of the question source.",
        "The parent must consume an answer from its immediate child only.",
        "V5.21 does not recursively propagate questions through multiple tree levels.",
        "V5.21 does not spawn leaf tasks from questions.",
        "No live AI/provider call is required by the V5.21 freeze path.",
        "No network call is required by the V5.21 freeze path.",
        "No RuntimeTask creation is performed.",
        "No RuntimeTopology mutation is performed.",
        "No ObjectiveTree structural mutation is performed.",
        "No UI changes are required.",
        "No Artificial Judgment routing/control is performed.",
    ]


def run_objective_agent_v5_21_freeze_validation(
    *,
    tree: Any,
    registry: Optional[ObjectiveAgentRegistry] = None,
    parent_node_label: str = "Story Outline",
    child_node_label: str = "Character System",
) -> tuple[ObjectiveAgentRegistry, ObjectiveAgentV521FreezeReport]:
    inventory = build_objective_agent_v5_21_module_inventory()

    if registry is None:
        registry = make_objective_agent_registry()

    if tree is None or not isinstance(getattr(tree, "nodes_by_id", None), dict):
        return (
            registry,
            ObjectiveAgentV521FreezeReport(
                version=OBJECTIVE_AGENT_V5_21_FREEZE_VERSION,
                passed=False,
                tree_id="",
                parent_node_id="",
                parent_node_label=parent_node_label,
                child_node_id="",
                child_node_label=child_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_21_boundary_summary(),
                message="V5.21 freeze validation blocked: ObjectiveTree is missing.",
                blocking_flags=["missing_objective_tree"],
            ),
        )

    try:
        parent_node = _find_node_by_label(tree, parent_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV521FreezeReport(
                version=OBJECTIVE_AGENT_V5_21_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                parent_node_id="",
                parent_node_label=parent_node_label,
                child_node_id="",
                child_node_label=child_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_21_boundary_summary(),
                message="V5.21 freeze validation blocked: parent node missing.",
                blocking_flags=["parent_node_label_missing"],
            ),
        )

    try:
        child_node = _find_node_by_label(tree, child_node_label)
    except ValueError:
        return (
            registry,
            ObjectiveAgentV521FreezeReport(
                version=OBJECTIVE_AGENT_V5_21_FREEZE_VERSION,
                passed=False,
                tree_id=_tree_id(tree),
                parent_node_id=parent_node.objective_node_id,
                parent_node_label=parent_node_label,
                child_node_id="",
                child_node_label=child_node_label,
                module_count=len(inventory),
                module_inventory=inventory,
                boundary_summary=objective_agent_v5_21_boundary_summary(),
                message="V5.21 freeze validation blocked: child node missing.",
                blocking_flags=["child_node_label_missing"],
            ),
        )

    parent_node_id = parent_node.objective_node_id
    child_node_id = child_node.objective_node_id

    warnings: list[str] = []
    blockers: list[str] = []

    registry, question_build_result, question_route_result = build_and_route_downhill_question(
        tree=tree,
        registry=registry,
        source_node_id=parent_node_id,
        target_node_id=child_node_id,
        question_kind=OBJECTIVE_AGENT_DOWNHILL_QUESTION_KIND_CLARIFICATION,
        question_text=(
            "What clarification should this child/workstream return uphill to "
            "support the parent objective?"
        ),
        reason=(
            "V5.21 freeze validation needs a complete downhill/uphill "
            "clarification exchange."
        ),
        requested_output="Return one concise uphill answer packet.",
        context_summary=(
            "This is a single-hop freeze proof: parent asks immediate child, "
            "child answers uphill, parent consumes the answer."
        ),
        question_id="v5_21_6_freeze_downhill_question",
        created_at="2026-06-05T13:00:00+00:00",
        routed_at="2026-06-05T13:01:00+00:00",
    )

    warnings.extend(question_build_result.warning_flags)
    blockers.extend(question_build_result.blocking_flags)
    warnings.extend(question_route_result.warning_flags)
    blockers.extend(question_route_result.blocking_flags)

    registry, child_intake_result = prepare_downhill_question_answer_context_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=child_node_id,
        selected_question_id="v5_21_6_freeze_downhill_question",
        built_at="2026-06-05T13:02:00+00:00",
        applied_at="2026-06-05T13:03:00+00:00",
    )

    warnings.extend(child_intake_result.warning_flags)
    blockers.extend(child_intake_result.blocking_flags)

    registry, child_answer_result = build_downhill_answer_packet_for_target_agent(
        tree=tree,
        registry=registry,
        target_node_id=child_node_id,
        selected_question_id="v5_21_6_freeze_downhill_question",
        answer_packet_id="v5_21_6_freeze_uphill_answer_packet",
        built_at="2026-06-05T13:04:00+00:00",
        answered_at="2026-06-05T13:05:00+00:00",
    )

    warnings.extend(child_answer_result.warning_flags)
    blockers.extend(child_answer_result.blocking_flags)

    registry, parent_consumption_result = consume_downhill_answer_packet_at_parent(
        tree=tree,
        registry=registry,
        parent_node_id=parent_node_id,
        child_node_id=child_node_id,
        consumed_at="2026-06-05T13:06:00+00:00",
    )

    warnings.extend(parent_consumption_result.warning_flags)
    blockers.extend(parent_consumption_result.blocking_flags)

    registry_validation = validate_objective_agent_registry(registry)
    warnings.extend(registry_validation.warning_flags)
    blockers.extend(registry_validation.blocking_flags)

    parent_metadata = getattr(parent_node, "metadata", {}) or {}
    parent_payload = parent_metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(parent_payload, dict):
        parent_payload["v5_21_freeze_version"] = OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
        parent_payload["v5_21_freeze_validated"] = True
        parent_payload["downhill_question_version"] = OBJECTIVE_AGENT_DOWNHILL_QUESTION_VERSION
        parent_payload["downhill_question_router_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_ROUTER_VERSION
        )
        parent_payload["downhill_question_intake_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_QUESTION_INTAKE_VERSION
        )
        parent_payload["downhill_answer_version"] = OBJECTIVE_AGENT_DOWNHILL_ANSWER_VERSION
        parent_payload["downhill_answer_consumption_version"] = (
            OBJECTIVE_AGENT_DOWNHILL_ANSWER_CONSUMPTION_VERSION
        )
        parent_payload["v5_21_question_built"] = question_build_result.built
        parent_payload["v5_21_question_routed"] = question_route_result.routed
        parent_payload["v5_21_child_intake_applied"] = child_intake_result.applied
        parent_payload["v5_21_child_answer_packet_built"] = child_answer_result.built
        parent_payload["v5_21_parent_answer_consumed"] = (
            parent_consumption_result.consumed
        )
        parent_payload["v5_21_clarification_loop_completed"] = (
            parent_consumption_result.consumed
        )
        parent_payload["v5_21_question_id"] = question_build_result.question_id
        parent_payload["v5_21_answer_packet_id"] = (
            child_answer_result.answer_packet_id
        )
        parent_metadata[OBJECTIVE_AGENT_METADATA_KEY] = parent_payload
        parent_node.metadata = parent_metadata

    child_metadata = getattr(child_node, "metadata", {}) or {}
    child_payload = child_metadata.get(OBJECTIVE_AGENT_METADATA_KEY, {})

    if isinstance(child_payload, dict):
        child_payload["v5_21_freeze_version"] = OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
        child_payload["v5_21_freeze_validated"] = True
        child_payload["v5_21_question_received"] = question_route_result.routed
        child_payload["v5_21_child_intake_applied"] = child_intake_result.applied
        child_payload["v5_21_child_answer_packet_built"] = child_answer_result.built
        child_payload["v5_21_answer_consumed_by_parent"] = (
            parent_consumption_result.consumed
        )
        child_payload["v5_21_question_id"] = question_build_result.question_id
        child_payload["v5_21_answer_packet_id"] = child_answer_result.answer_packet_id
        child_metadata[OBJECTIVE_AGENT_METADATA_KEY] = child_payload
        child_node.metadata = child_metadata

    parent_payload = getattr(parent_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )
    child_payload = getattr(child_node, "metadata", {}).get(
        OBJECTIVE_AGENT_METADATA_KEY,
        {},
    )

    parent_node_metadata_refreshed = (
        isinstance(parent_payload, dict)
        and parent_payload.get("v5_21_freeze_version")
        == OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
        and parent_payload.get("v5_21_clarification_loop_completed") is True
    )

    child_node_metadata_refreshed = (
        isinstance(child_payload, dict)
        and child_payload.get("v5_21_freeze_version")
        == OBJECTIVE_AGENT_V5_21_FREEZE_VERSION
        and child_payload.get("v5_21_answer_consumed_by_parent") is True
    )

    clarification_loop_completed = bool(
        question_build_result.built
        and question_route_result.routed
        and child_intake_result.applied
        and child_answer_result.built
        and parent_consumption_result.consumed
    )

    passed = bool(
        clarification_loop_completed
        and parent_node_metadata_refreshed
        and child_node_metadata_refreshed
        and registry_validation.is_valid
        and not blockers
    )

    return (
        registry,
        ObjectiveAgentV521FreezeReport(
            version=OBJECTIVE_AGENT_V5_21_FREEZE_VERSION,
            passed=passed,
            tree_id=_tree_id(tree),
            parent_node_id=parent_node_id,
            parent_node_label=_clean_text(getattr(parent_node, "label", "")),
            child_node_id=child_node_id,
            child_node_label=_clean_text(getattr(child_node, "label", "")),
            downhill_question_contract_present=True,
            downhill_question_router_present=True,
            child_question_intake_present=True,
            child_answer_packet_present=True,
            parent_answer_consumption_present=True,
            question_built=question_build_result.built,
            question_routed=question_route_result.routed,
            question_id=question_build_result.question_id,
            child_intake_applied=child_intake_result.applied,
            child_answer_context_ready=child_intake_result.answer_context_ready,
            child_answer_packet_built=child_answer_result.built,
            answer_packet_id=child_answer_result.answer_packet_id,
            answer_direction=child_answer_result.answer_direction,
            parent_answer_consumed=parent_consumption_result.consumed,
            consumed_answer_count=parent_consumption_result.consumed_answer_count,
            parent_node_metadata_refreshed=parent_node_metadata_refreshed,
            child_node_metadata_refreshed=child_node_metadata_refreshed,
            clarification_loop_completed=clarification_loop_completed,
            registry_valid=registry_validation.is_valid,
            registry_state_count=len(registry.states_by_node_id),
            module_count=len(inventory),
            module_inventory=inventory,
            question_build_result=question_build_result,
            question_route_result=question_route_result,
            child_intake_result=child_intake_result,
            child_answer_result=child_answer_result,
            parent_consumption_result=parent_consumption_result,
            boundary_summary=objective_agent_v5_21_boundary_summary(),
            message=(
                "V5.21 downhill/uphill clarification freeze validation passed."
                if passed
                else "V5.21 downhill/uphill clarification freeze validation failed."
            ),
            warning_flags=warnings,
            blocking_flags=blockers,
        ),
    )


def format_objective_agent_v5_21_freeze_report(
    report: ObjectiveAgentV521FreezeReport,
) -> str:
    lines = [
        "V5.21 DOWNHILL / UPHILL CLARIFICATION FREEZE REPORT",
        "====================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Tree: {report.tree_id}",
        f"Parent: {report.parent_node_label} [{report.parent_node_id}]",
        f"Child: {report.child_node_label} [{report.child_node_id}]",
        "",
        "Core modules:",
        f"- Downhill question contract: {report.downhill_question_contract_present}",
        f"- Downhill question router: {report.downhill_question_router_present}",
        f"- Child question intake: {report.child_question_intake_present}",
        f"- Child answer packet: {report.child_answer_packet_present}",
        f"- Parent answer consumption: {report.parent_answer_consumption_present}",
        "",
        "Clarification loop validation path:",
        f"- Question built: {report.question_built}",
        f"- Question routed: {report.question_routed}",
        f"- Question id: {report.question_id}",
        f"- Child intake applied: {report.child_intake_applied}",
        f"- Child answer context ready: {report.child_answer_context_ready}",
        f"- Child answer packet built: {report.child_answer_packet_built}",
        f"- Answer packet id: {report.answer_packet_id}",
        f"- Answer direction: {report.answer_direction}",
        f"- Parent answer consumed: {report.parent_answer_consumed}",
        f"- Consumed answer count: {report.consumed_answer_count}",
        f"- Parent metadata refreshed: {report.parent_node_metadata_refreshed}",
        f"- Child metadata refreshed: {report.child_node_metadata_refreshed}",
        f"- Clarification loop completed: {report.clarification_loop_completed}",
        f"- Registry valid: {report.registry_valid}",
        f"- Registry state count: {report.registry_state_count}",
        f"- Module count: {report.module_count}",
    ]

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.module_inventory:
        lines.extend(["", "V5.21 module inventory:"])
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