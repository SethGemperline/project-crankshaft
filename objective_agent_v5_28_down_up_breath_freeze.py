from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_ready_uphill_answer_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION,
)
from objective_agent_ready_uphill_answer_consumption_runtime_handler import (
    OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
)
from objective_agent_runtime_loop_contract import (
    OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
)
from objective_agent_v5_28_full_down_up_breath_proof import (
    OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_VERSION,
    run_objective_agent_v5_28_full_down_up_breath_proof,
)
from objective_agent_v5_28_uphill_runtime_chain_proof import (
    OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION,
    run_objective_agent_v5_28_uphill_runtime_chain_proof,
)


# ============================================================
# PROJECT CRANKSHAFT V5.28.5
# FIXED-TREE DOWN/UP RUNTIME BREATH FREEZE
# ============================================================
#
# What this module does:
# - Freezes V5.28 as the fixed-tree deterministic runtime breath.
# - Confirms V5.28 has:
#     ready uphill answer runtime handler adapter
#     ready uphill answer consumption runtime handler adapter
#     fixed-tree uphill runtime chain proof
#     full fixed-tree down/up breath proof
# - Confirms one full loop can run:
#     answer_child_question
#     consume_child_answer
#     complete_child_question_prerequisite
#     answer_uphill
#     consume_uphill_answer
#
# Boundary:
# - Freeze/report validation only.
# - Does not create organic child nodes.
# - Does not create leaf tasks.
# - Does not execute leaf tasks.
# - Does not consume leaf results.
# - Does not build parent/higher packets beyond parent consumption.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not mutate ObjectiveTree structure.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_VERSION = (
    "v5_28_5_down_up_breath_freeze"
)

OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_KIND = (
    "objective_agent_v5_28_down_up_breath_freeze"
)

OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_PASSED = (
    "v5_28_down_up_breath_freeze_passed"
)
OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_BLOCKED = (
    "v5_28_down_up_breath_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV528DownUpBreathFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV528DownUpBreathFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[ObjectiveAgentV528DownUpBreathFreezeModuleRecord] = field(
        default_factory=list
    )

    uphill_chain_proof_passed: bool = False
    uphill_chain_proof_status: str = ""

    full_breath_proof_passed: bool = False
    full_breath_proof_status: str = ""

    full_loop_ran: bool = False
    full_loop_stop_reason: str = ""
    full_attempted_step_count: int = 0
    full_completed_step_count: int = 0
    full_failed_step_count: int = 0
    full_pause_step_count: int = 0

    full_history_built: bool = False
    full_history_record_count: int = 0
    full_history_step_types: list[str] = field(default_factory=list)

    routed_child_question_count: int = 0
    answer_context_count: int = 0
    built_child_answer_count: int = 0
    consumed_child_answer_count: int = 0
    completed_child_question_prerequisite_count: int = 0

    workflow_id: str = ""
    workflow_ready_to_answer_uphill: bool = False
    workflow_complete_prerequisite_count: int = 0
    workflow_pending_prerequisite_count: int = 0

    ready_answer_built: bool = False
    ready_answer_packet_id: str = ""
    ready_answer_consumed: bool = False
    consumed_uphill_answer_count: int = 0

    child_nodes_with_answers: list[str] = field(default_factory=list)

    # V5.28 components.
    has_ready_uphill_answer_handler: bool = False
    has_ready_uphill_answer_consumption_handler: bool = False
    has_uphill_runtime_chain_proof: bool = False
    has_full_down_up_breath_proof: bool = False

    # V5.28 intended behavior.
    runs_full_bounded_loop: bool = True
    completes_downward_child_answer_side: bool = True
    completes_upward_answer_side: bool = True
    reaches_parent_consumption: bool = True
    builds_runtime_history: bool = True
    deterministic_control_only: bool = True

    # Protected boundaries.
    creates_organic_child_nodes: bool = False
    creates_leaf_tasks: bool = False
    executes_leaf_tasks: bool = False
    consumes_leaf_results: bool = False
    builds_parent_or_higher_packets: bool = False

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


def build_objective_agent_v5_28_down_up_breath_module_inventory() -> list[
    ObjectiveAgentV528DownUpBreathFreezeModuleRecord
]:
    return [
        ObjectiveAgentV528DownUpBreathFreezeModuleRecord(
            slice_label="V5.28.1",
            module_name="objective_agent_ready_uphill_answer_runtime_handler.py",
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_RUNTIME_HANDLER_VERSION,
            purpose="Wraps existing ready uphill answer backend as an executor-compatible runtime handler.",
        ),
        ObjectiveAgentV528DownUpBreathFreezeModuleRecord(
            slice_label="V5.28.2",
            module_name="objective_agent_ready_uphill_answer_consumption_runtime_handler.py",
            version=OBJECTIVE_AGENT_READY_UPHILL_ANSWER_CONSUMPTION_RUNTIME_HANDLER_VERSION,
            purpose="Wraps existing ready uphill answer consumption backend as an executor-compatible runtime handler.",
        ),
        ObjectiveAgentV528DownUpBreathFreezeModuleRecord(
            slice_label="V5.28.3",
            module_name="objective_agent_v5_28_uphill_runtime_chain_proof.py",
            version=OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_VERSION,
            purpose="Proves fixed-tree uphill runtime chain through the bounded loop.",
        ),
        ObjectiveAgentV528DownUpBreathFreezeModuleRecord(
            slice_label="V5.28.4",
            module_name="objective_agent_v5_28_full_down_up_breath_proof.py",
            version=OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_VERSION,
            purpose="Proves one full fixed-tree down/up runtime breath through the bounded loop.",
        ),
    ]


def objective_agent_v5_28_down_up_breath_freeze_boundary_summary() -> list[str]:
    return [
        "V5.28.5 freezes the fixed-tree deterministic down/up runtime breath.",
        "It confirms the V5.28.1 ready uphill answer runtime handler adapter exists.",
        "It confirms the V5.28.2 ready uphill answer consumption runtime handler adapter exists.",
        "It confirms the V5.28.3 fixed-tree uphill runtime chain proof passes.",
        "It confirms the V5.28.4 full fixed-tree down/up breath proof passes.",
        "It proves the full bounded loop runs answer_child_question, consume_child_answer, complete_child_question_prerequisite, answer_uphill, and consume_uphill_answer.",
        "It proves child answer packets are built.",
        "It proves child answers are consumed at the asking node.",
        "It proves child-question prerequisites become complete.",
        "It proves the workflow becomes ready_to_answer_uphill.",
        "It proves the source agent builds an uphill answer packet.",
        "It proves the parent/source node consumes that uphill answer packet.",
        "It does not create organic child nodes.",
        "It does not create, execute, or consume leaf work.",
        "It does not build parent/higher packets beyond parent consumption.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not start recursive execution.",
        "It does not call a live provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def run_objective_agent_v5_28_down_up_breath_freeze_validation(
    *,
    report_id: str = "v5_28_5_down_up_breath_freeze",
) -> tuple[
    object,
    object,
    object,
    object,
    ObjectiveAgentV528DownUpBreathFreezeReport,
]:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_28_down_up_breath_module_inventory()

    _, _, uphill_loop_report, uphill_history_report, uphill_proof = (
        run_objective_agent_v5_28_uphill_runtime_chain_proof(
            report_id="v5_28_5_uphill_runtime_chain_proof",
        )
    )

    tree, registry, full_loop_report, full_history_report, full_proof = (
        run_objective_agent_v5_28_full_down_up_breath_proof(
            report_id="v5_28_5_full_down_up_breath_proof",
            parent_node_label="Story Outline",
            source_node_label="Character System",
        )
    )

    warning_flags.extend(uphill_proof.warning_flags)
    warning_flags.extend(full_proof.warning_flags)

    blocking_flags.extend(uphill_proof.blocking_flags)
    blocking_flags.extend(full_proof.blocking_flags)

    expected_labels = [
        "V5.28.1",
        "V5.28.2",
        "V5.28.3",
        "V5.28.4",
    ]

    observed_labels = [
        record.slice_label
        for record in inventory
    ]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_28_down_up_breath_module_inventory_order_mismatch")

    if uphill_proof.status != OBJECTIVE_AGENT_V5_28_UPHILL_RUNTIME_CHAIN_PROOF_STATUS_PASSED:
        blocking_flags.append("v5_28_uphill_runtime_chain_proof_not_passed")

    if full_proof.status != OBJECTIVE_AGENT_V5_28_FULL_DOWN_UP_BREATH_PROOF_STATUS_PASSED:
        blocking_flags.append("v5_28_full_down_up_breath_proof_not_passed")

    full_loop_boundary_ok = all(
        [
            not full_loop_report.creates_runtime_tasks,
            not full_loop_report.mutates_runtime_topology,
            not full_loop_report.mutates_objective_tree_structure,
            not full_loop_report.recursive_execution_started,
            not full_loop_report.calls_live_provider,
            not full_loop_report.judgment_control_enabled,
            not full_loop_report.organic_growth_enabled,
        ]
    )

    full_proof_boundary_ok = all(
        [
            not full_proof.creates_organic_child_nodes,
            not full_proof.creates_leaf_tasks,
            not full_proof.executes_leaf_tasks,
            not full_proof.consumes_leaf_results,
            not full_proof.builds_parent_or_higher_packets,
            not full_proof.creates_runtime_tasks,
            not full_proof.mutates_runtime_topology,
            not full_proof.mutates_objective_tree_structure,
            not full_proof.recursive_execution_started,
            not full_proof.calls_live_provider,
            not full_proof.judgment_control_enabled,
            not full_proof.organic_growth_enabled,
        ]
    )

    if not full_loop_boundary_ok:
        blocking_flags.append("v5_28_full_loop_boundary_check_failed")

    if not full_proof_boundary_ok:
        blocking_flags.append("v5_28_full_proof_boundary_check_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 4
        and uphill_proof.passed
        and full_proof.passed
        and full_loop_report.ran
        and full_loop_report.final_stop_reason
        == OBJECTIVE_AGENT_RUNTIME_LOOP_STOP_REASON_COMPLETED_TARGET_CHAIN
        and full_loop_report.attempted_step_count == 5
        and full_loop_report.completed_step_count == 5
        and full_loop_report.failed_step_count == 0
        and full_history_report.built
        and full_history_report.total_history_records == 5
        and full_proof.history_step_types == [
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_CHILD_QUESTION,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_CHILD_ANSWER,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPLETE_CHILD_QUESTION_PREREQUISITE,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_UPHILL_ANSWER,
        ]
        and full_proof.built_child_answer_count == 3
        and full_proof.consumed_child_answer_count == 3
        and full_proof.completed_child_question_prerequisite_count == 3
        and full_proof.workflow_ready_to_answer_uphill
        and full_proof.ready_answer_built
        and full_proof.ready_answer_consumed
        and full_proof.consumed_uphill_answer_count == 1
        and full_loop_boundary_ok
        and full_proof_boundary_ok
    )

    report = ObjectiveAgentV528DownUpBreathFreezeReport(
        version=OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_28_DOWN_UP_BREATH_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        uphill_chain_proof_passed=uphill_proof.passed,
        uphill_chain_proof_status=uphill_proof.status,
        full_breath_proof_passed=full_proof.passed,
        full_breath_proof_status=full_proof.status,
        full_loop_ran=full_loop_report.ran,
        full_loop_stop_reason=full_loop_report.final_stop_reason,
        full_attempted_step_count=full_loop_report.attempted_step_count,
        full_completed_step_count=full_loop_report.completed_step_count,
        full_failed_step_count=full_loop_report.failed_step_count,
        full_pause_step_count=full_loop_report.pause_step_count,
        full_history_built=full_history_report.built,
        full_history_record_count=full_history_report.total_history_records,
        full_history_step_types=list(full_proof.history_step_types),
        routed_child_question_count=full_proof.routed_child_question_count,
        answer_context_count=full_proof.answer_context_count,
        built_child_answer_count=full_proof.built_child_answer_count,
        consumed_child_answer_count=full_proof.consumed_child_answer_count,
        completed_child_question_prerequisite_count=(
            full_proof.completed_child_question_prerequisite_count
        ),
        workflow_id=full_proof.workflow_id,
        workflow_ready_to_answer_uphill=full_proof.workflow_ready_to_answer_uphill,
        workflow_complete_prerequisite_count=(
            full_proof.workflow_complete_prerequisite_count
        ),
        workflow_pending_prerequisite_count=(
            full_proof.workflow_pending_prerequisite_count
        ),
        ready_answer_built=full_proof.ready_answer_built,
        ready_answer_packet_id=full_proof.ready_answer_packet_id,
        ready_answer_consumed=full_proof.ready_answer_consumed,
        consumed_uphill_answer_count=full_proof.consumed_uphill_answer_count,
        child_nodes_with_answers=list(full_proof.child_nodes_with_answers),
        has_ready_uphill_answer_handler=True,
        has_ready_uphill_answer_consumption_handler=True,
        has_uphill_runtime_chain_proof=True,
        has_full_down_up_breath_proof=True,
        runs_full_bounded_loop=True,
        completes_downward_child_answer_side=True,
        completes_upward_answer_side=True,
        reaches_parent_consumption=True,
        builds_runtime_history=True,
        deterministic_control_only=True,
        creates_organic_child_nodes=False,
        creates_leaf_tasks=False,
        executes_leaf_tasks=False,
        consumes_leaf_results=False,
        builds_parent_or_higher_packets=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        judgment_control_enabled=False,
        organic_growth_enabled=False,
        message=(
            "V5.28 down/up breath freeze passed: the fixed-tree runtime completed child answers, prerequisite completion, uphill answer build, and parent consumption."
            if passed
            else "V5.28 down/up breath freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )

    return tree, registry, full_loop_report, full_history_report, report


def format_objective_agent_v5_28_down_up_breath_freeze_report(
    report: ObjectiveAgentV528DownUpBreathFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.28 DOWN/UP RUNTIME BREATH FREEZE",
        "====================================================",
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
            "Proofs:",
            f"- Uphill chain proof passed: {report.uphill_chain_proof_passed}",
            f"- Uphill chain proof status: {report.uphill_chain_proof_status}",
            f"- Full breath proof passed: {report.full_breath_proof_passed}",
            f"- Full breath proof status: {report.full_breath_proof_status}",
            "",
            "Full loop:",
            f"- Ran: {report.full_loop_ran}",
            f"- Stop reason: {report.full_loop_stop_reason}",
            f"- Attempted steps: {report.full_attempted_step_count}",
            f"- Completed steps: {report.full_completed_step_count}",
            f"- Failed steps: {report.full_failed_step_count}",
            f"- Pause steps: {report.full_pause_step_count}",
            "",
            "Runtime history:",
            f"- Built: {report.full_history_built}",
            f"- Records: {report.full_history_record_count}",
            f"- Step types: {', '.join(report.full_history_step_types)}",
            "",
            "Downward child-answer side:",
            f"- Routed child questions: {report.routed_child_question_count}",
            f"- Answer contexts: {report.answer_context_count}",
            f"- Built child answers: {report.built_child_answer_count}",
            f"- Consumed child answers: {report.consumed_child_answer_count}",
            f"- Completed child-question prerequisites: {report.completed_child_question_prerequisite_count}",
            f"- Child nodes with answers: {', '.join(report.child_nodes_with_answers)}",
            "",
            "Workflow readiness:",
            f"- Workflow id: {report.workflow_id}",
            f"- Ready uphill: {report.workflow_ready_to_answer_uphill}",
            f"- Complete prerequisites: {report.workflow_complete_prerequisite_count}",
            f"- Pending prerequisites: {report.workflow_pending_prerequisite_count}",
            "",
            "Upward answer side:",
            f"- Ready answer built: {report.ready_answer_built}",
            f"- Ready answer packet id: {report.ready_answer_packet_id}",
            f"- Ready answer consumed: {report.ready_answer_consumed}",
            f"- Consumed uphill answers: {report.consumed_uphill_answer_count}",
            "",
            "Runtime components:",
            f"- Ready uphill answer handler: {report.has_ready_uphill_answer_handler}",
            f"- Ready uphill answer consumption handler: {report.has_ready_uphill_answer_consumption_handler}",
            f"- Uphill runtime chain proof: {report.has_uphill_runtime_chain_proof}",
            f"- Full down/up breath proof: {report.has_full_down_up_breath_proof}",
            "",
            "Runtime behavior:",
            f"- Runs full bounded loop: {report.runs_full_bounded_loop}",
            f"- Completes downward child-answer side: {report.completes_downward_child_answer_side}",
            f"- Completes upward answer side: {report.completes_upward_answer_side}",
            f"- Reaches parent consumption: {report.reaches_parent_consumption}",
            f"- Builds runtime history: {report.builds_runtime_history}",
            f"- Deterministic control only: {report.deterministic_control_only}",
            "",
            "Protected boundaries:",
            f"- Creates organic child nodes: {report.creates_organic_child_nodes}",
            f"- Creates leaf tasks: {report.creates_leaf_tasks}",
            f"- Executes leaf tasks: {report.executes_leaf_tasks}",
            f"- Consumes leaf results: {report.consumes_leaf_results}",
            f"- Builds parent/higher packets: {report.builds_parent_or_higher_packets}",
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