from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_child_answer_context_runtime import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION,
)
from objective_agent_child_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
)
from objective_agent_child_answer_packet_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_HANDLER_VERSION,
)
from objective_agent_child_question_prerequisite_completion_runtime_handler import (
    OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
)
from objective_agent_runtime_handler_registry import (
    OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED,
)
from objective_agent_v5_27_child_answer_chain_runtime_proof import (
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION,
    run_objective_agent_v5_27_child_answer_chain_runtime_proof,
)


# ============================================================
# PROJECT CRANKSHAFT V5.27.7
# CHILD-ANSWER RUNTIME CHAIN FREEZE
# ============================================================
#
# What this module does:
# - Freezes the deterministic V5.27 child-answer runtime chain.
# - Confirms V5.27 has:
#     handler registry
#     child answer context runtime handler layer
#     child answer packet runtime handler adapter
#     child answer consumption runtime handler adapter
#     child-question prerequisite completion runtime handler adapter
#     fixed-tree bounded loop proof
#
# Boundary:
# - Freeze/report validation only.
# - Does not build uphill answers.
# - Does not consume uphill answers.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_VERSION = (
    "v5_27_7_child_answer_chain_freeze"
)

OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_KIND = (
    "objective_agent_v5_27_child_answer_chain_freeze"
)

OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_PASSED = (
    "v5_27_child_answer_chain_freeze_passed"
)
OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_BLOCKED = (
    "v5_27_child_answer_chain_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV527ChildAnswerChainFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord] = field(
        default_factory=list
    )

    child_answer_chain_proof_passed: bool = False
    child_answer_chain_proof_status: str = ""

    loop_ran: bool = False
    loop_stop_reason: str = ""
    attempted_step_count: int = 0
    completed_step_count: int = 0
    failed_step_count: int = 0
    pause_step_count: int = 0

    history_built: bool = False
    history_record_count: int = 0
    history_step_types: list[str] = field(default_factory=list)

    routed_child_question_count: int = 0
    answer_context_count: int = 0
    built_child_answer_count: int = 0
    consumed_child_answer_count: int = 0
    completed_child_question_prerequisite_count: int = 0

    workflow_id: str = ""
    workflow_status_after: str = ""
    workflow_ready_to_answer_uphill: bool = False
    workflow_complete_prerequisite_count: int = 0
    workflow_pending_prerequisite_count: int = 0

    child_nodes_with_answers: list[str] = field(default_factory=list)

    # V5.27 components.
    has_handler_registry: bool = False
    has_child_answer_context_runtime: bool = False
    has_child_answer_packet_handler: bool = False
    has_child_answer_consumption_handler: bool = False
    has_child_question_prerequisite_completion_handler: bool = False
    has_child_answer_chain_runtime_proof: bool = False

    # V5.27 intended behavior.
    runs_bounded_loop: bool = True
    uses_handler_registry: bool = True
    builds_child_answer_packets: bool = True
    consumes_child_answers: bool = True
    completes_child_question_prerequisites: bool = True
    reaches_ready_to_answer_uphill: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False

    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    judgment_control_enabled: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)

        payload["module_records"] = [
            record.to_dict()
            for record in self.module_records
        ]

        return payload


def build_objective_agent_v5_27_child_answer_chain_module_inventory() -> list[
    ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord
]:
    return [
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.1",
            module_name="objective_agent_runtime_handler_registry.py",
            version=OBJECTIVE_AGENT_RUNTIME_HANDLER_REGISTRY_VERSION,
            purpose="Defines deterministic runtime handler registry and executor-compatible handler map export.",
        ),
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.2",
            module_name="objective_agent_child_answer_context_runtime.py",
            version=OBJECTIVE_AGENT_CHILD_ANSWER_CONTEXT_RUNTIME_VERSION,
            purpose="Builds child answer contexts from routed child questions and prepares scanner-compatible answer context reports.",
        ),
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.3",
            module_name="objective_agent_child_answer_packet_runtime_handler.py",
            version=OBJECTIVE_AGENT_CHILD_ANSWER_PACKET_RUNTIME_HANDLER_VERSION,
            purpose="Wraps existing child answer packet backend as an executor-compatible runtime handler.",
        ),
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.4",
            module_name="objective_agent_child_answer_consumption_runtime_handler.py",
            version=OBJECTIVE_AGENT_CHILD_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
            purpose="Wraps existing child answer consumption backend as an executor-compatible runtime handler.",
        ),
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.5",
            module_name="objective_agent_child_question_prerequisite_completion_runtime_handler.py",
            version=OBJECTIVE_AGENT_CHILD_QUESTION_PREREQUISITE_COMPLETION_RUNTIME_HANDLER_VERSION,
            purpose="Wraps existing child-question prerequisite completion backend as an executor-compatible runtime handler.",
        ),
        ObjectiveAgentV527ChildAnswerChainFreezeModuleRecord(
            slice_label="V5.27.6",
            module_name="objective_agent_v5_27_child_answer_chain_runtime_proof.py",
            version=OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_VERSION,
            purpose="Proves fixed-tree child-answer runtime chain through bounded loop.",
        ),
    ]


def objective_agent_v5_27_child_answer_chain_freeze_boundary_summary() -> list[str]:
    return [
        "V5.27.7 freezes the deterministic child-answer runtime chain.",
        "It confirms the V5.27.1 handler registry exists.",
        "It confirms the V5.27.2 child answer context runtime layer exists.",
        "It confirms the V5.27.3 child answer packet runtime handler adapter exists.",
        "It confirms the V5.27.4 child answer consumption runtime handler adapter exists.",
        "It confirms the V5.27.5 child-question prerequisite completion runtime handler adapter exists.",
        "It confirms the V5.27.6 fixed-tree child-answer runtime proof passes.",
        "It proves the bounded loop runs answer_child_question, consume_child_answer, and complete_child_question_prerequisite.",
        "It proves child answer packets are built.",
        "It proves child answers are consumed at the asking node.",
        "It proves child-question prerequisites become complete.",
        "It proves workflow readiness reaches ready_to_answer_uphill.",
        "It does not build uphill answers.",
        "It does not consume uphill answers.",
        "It does not create, execute, or consume leaf work.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def run_objective_agent_v5_27_child_answer_chain_freeze_validation(
    *,
    report_id: str = "v5_27_7_child_answer_chain_freeze",
) -> tuple[object, object, object, object, ObjectiveAgentV527ChildAnswerChainFreezeReport]:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_27_child_answer_chain_module_inventory()

    tree, registry, loop_report, history_report, proof = (
        run_objective_agent_v5_27_child_answer_chain_runtime_proof(
            report_id="v5_27_7_child_answer_chain_runtime_proof",
            parent_node_label="Story Outline",
            asking_node_label="Character System",
        )
    )

    warning_flags.extend(proof.warning_flags)
    blocking_flags.extend(proof.blocking_flags)

    expected_labels = [
        "V5.27.1",
        "V5.27.2",
        "V5.27.3",
        "V5.27.4",
        "V5.27.5",
        "V5.27.6",
    ]

    observed_labels = [
        record.slice_label
        for record in inventory
    ]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_27_child_answer_chain_module_inventory_order_mismatch")

    if proof.status != OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_RUNTIME_PROOF_STATUS_PASSED:
        blocking_flags.append("v5_27_child_answer_chain_runtime_proof_not_passed")

    loop_boundary_ok = all(
        [
            not loop_report.creates_runtime_tasks,
            not loop_report.mutates_runtime_topology,
            not loop_report.mutates_objective_tree_structure,
            not loop_report.recursive_execution_started,
            not loop_report.calls_live_provider,
            not loop_report.judgment_control_enabled,
            not loop_report.organic_growth_enabled,
        ]
    )

    proof_boundary_ok = all(
        [
            not proof.builds_uphill_answers,
            not proof.consumes_uphill_answers,
            not proof.creates_leaf_tasks,
            not proof.executes_leaf_tasks,
            not proof.consumes_leaf_results,
            not proof.creates_runtime_tasks,
            not proof.mutates_runtime_topology,
            not proof.mutates_objective_tree_structure,
            not proof.recursive_execution_started,
            not proof.calls_live_provider,
            not proof.judgment_control_enabled,
            not proof.organic_growth_enabled,
        ]
    )

    if not loop_boundary_ok:
        blocking_flags.append("v5_27_runtime_loop_boundary_check_failed")

    if not proof_boundary_ok:
        blocking_flags.append("v5_27_child_answer_chain_proof_boundary_check_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 6
        and proof.passed
        and loop_report.ran
        and loop_report.final_stop_reason == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_MAX_STEPS_REACHED
        and loop_report.attempted_step_count == 3
        and loop_report.completed_step_count == 3
        and loop_report.failed_step_count == 0
        and history_report.built
        and history_report.total_history_records == 3
        and proof.routed_child_question_count == 3
        and proof.answer_context_count == 3
        and proof.built_child_answer_count == 3
        and proof.consumed_child_answer_count == 3
        and proof.completed_child_question_prerequisite_count == 3
        and proof.workflow_ready_to_answer_uphill
        and proof.workflow_complete_prerequisite_count == 3
        and proof.workflow_pending_prerequisite_count == 0
        and loop_boundary_ok
        and proof_boundary_ok
    )

    report = ObjectiveAgentV527ChildAnswerChainFreezeReport(
        version=OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_27_CHILD_ANSWER_CHAIN_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        child_answer_chain_proof_passed=proof.passed,
        child_answer_chain_proof_status=proof.status,
        loop_ran=loop_report.ran,
        loop_stop_reason=loop_report.final_stop_reason,
        attempted_step_count=loop_report.attempted_step_count,
        completed_step_count=loop_report.completed_step_count,
        failed_step_count=loop_report.failed_step_count,
        pause_step_count=loop_report.pause_step_count,
        history_built=history_report.built,
        history_record_count=history_report.total_history_records,
        history_step_types=list(proof.history_step_types),
        routed_child_question_count=proof.routed_child_question_count,
        answer_context_count=proof.answer_context_count,
        built_child_answer_count=proof.built_child_answer_count,
        consumed_child_answer_count=proof.consumed_child_answer_count,
        completed_child_question_prerequisite_count=(
            proof.completed_child_question_prerequisite_count
        ),
        workflow_id=proof.workflow_id,
        workflow_status_after=proof.workflow_status_after,
        workflow_ready_to_answer_uphill=proof.workflow_ready_to_answer_uphill,
        workflow_complete_prerequisite_count=proof.workflow_complete_prerequisite_count,
        workflow_pending_prerequisite_count=proof.workflow_pending_prerequisite_count,
        child_nodes_with_answers=list(proof.child_nodes_with_answers),
        has_handler_registry=True,
        has_child_answer_context_runtime=True,
        has_child_answer_packet_handler=True,
        has_child_answer_consumption_handler=True,
        has_child_question_prerequisite_completion_handler=True,
        has_child_answer_chain_runtime_proof=True,
        runs_bounded_loop=True,
        uses_handler_registry=True,
        builds_child_answer_packets=True,
        consumes_child_answers=True,
        completes_child_question_prerequisites=True,
        reaches_ready_to_answer_uphill=True,
        deterministic_control_only=True,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            "V5.27 child-answer chain freeze passed: child answers were built, consumed, prerequisites completed, and the workflow reached ready_to_answer_uphill."
            if passed
            else "V5.27 child-answer chain freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, loop_report, history_report, report


def format_objective_agent_v5_27_child_answer_chain_freeze_report(
    report: ObjectiveAgentV527ChildAnswerChainFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.27 CHILD-ANSWER CHAIN FREEZE",
        "================================================",
        f"Version: {report.version}",
        f"Passed: {report.passed}",
        f"Status: {report.status}",
        f"Report id: {report.report_id}",
        "",
        "Module inventory:",
        f"- Count: {report.module_inventory_count}",
    ]

    for record in report.module_records:
        lines.append(
            f"- {record.slice_label}: {record.module_name} "
            f"({record.version})"
        )

    lines.extend(
        [
            "",
            "Child-answer runtime proof:",
            f"- Passed: {report.child_answer_chain_proof_passed}",
            f"- Status: {report.child_answer_chain_proof_status}",
            f"- Loop ran: {report.loop_ran}",
            f"- Stop reason: {report.loop_stop_reason}",
            f"- Attempted steps: {report.attempted_step_count}",
            f"- Completed steps: {report.completed_step_count}",
            f"- Failed steps: {report.failed_step_count}",
            f"- Pause steps: {report.pause_step_count}",
            "",
            "Runtime history:",
            f"- Built: {report.history_built}",
            f"- Records: {report.history_record_count}",
            f"- Step types: {', '.join(report.history_step_types)}",
            "",
            "Child-answer chain:",
            f"- Routed child questions: {report.routed_child_question_count}",
            f"- Answer contexts: {report.answer_context_count}",
            f"- Built child answers: {report.built_child_answer_count}",
            f"- Consumed child answers: {report.consumed_child_answer_count}",
            f"- Completed child-question prerequisites: {report.completed_child_question_prerequisite_count}",
            f"- Child nodes with answers: {', '.join(report.child_nodes_with_answers)}",
            "",
            "Workflow:",
            f"- Workflow id: {report.workflow_id}",
            f"- Status after: {report.workflow_status_after}",
            f"- Ready uphill: {report.workflow_ready_to_answer_uphill}",
            f"- Complete prerequisites: {report.workflow_complete_prerequisite_count}",
            f"- Pending prerequisites: {report.workflow_pending_prerequisite_count}",
            "",
            "Runtime components:",
            f"- Handler registry: {report.has_handler_registry}",
            f"- Child answer context runtime: {report.has_child_answer_context_runtime}",
            f"- Child answer packet handler: {report.has_child_answer_packet_handler}",
            f"- Child answer consumption handler: {report.has_child_answer_consumption_handler}",
            f"- Child-question prerequisite completion handler: {report.has_child_question_prerequisite_completion_handler}",
            f"- Child-answer chain runtime proof: {report.has_child_answer_chain_runtime_proof}",
            "",
            "Runtime behavior:",
            f"- Runs bounded loop: {report.runs_bounded_loop}",
            f"- Uses handler registry: {report.uses_handler_registry}",
            f"- Builds child answer packets: {report.builds_child_answer_packets}",
            f"- Consumes child answers: {report.consumes_child_answers}",
            f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
            f"- Reaches ready_to_answer_uphill: {report.reaches_ready_to_answer_uphill}",
            f"- Deterministic control only: {report.deterministic_control_only}",
            "",
            "Protected boundaries:",
            f"- Builds uphill answers: {report.builds_uphill_answers}",
            f"- Consumes uphill answers: {report.consumes_uphill_answers}",
            f"- Creates leaf tasks: {report.creates_leaf_tasks}",
            f"- Executes leaf tasks: {report.executes_leaf_tasks}",
            f"- Consumes leaf results: {report.consumes_leaf_results}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Recursive execution started: {report.recursive_execution_started}",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Judgment control enabled: {report.judgment_control_enabled}",
            f"- Organic growth enabled: {report.organic_growth_enabled}",
        ]
    )

    if report.message:
        lines.extend(["", "Message:", report.message])

    if report.blocking_flags:
        lines.extend(["", "Blocking flags:"])
        lines.extend(f"- {flag}" for flag in report.blocking_flags)

    if report.warning_flags:
        lines.extend(["", "Warning flags:"])
        lines.extend(f"- {flag}" for flag in report.warning_flags)

    return "\n".join(lines).strip()