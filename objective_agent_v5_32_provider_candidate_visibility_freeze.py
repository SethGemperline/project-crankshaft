from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from objective_agent_provider_candidate_runtime_visibility_handler import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE,
    build_provider_candidate_runtime_visibility_handler_report,
    validate_provider_candidate_runtime_visibility_handler_report,
)
from objective_agent_provider_candidate_visibility_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
    build_provider_candidate_visibility_registry_adapter_report,
    validate_provider_candidate_visibility_registry_adapter_report,
)
from objective_agent_provider_candidate_visibility_executor_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION,
    run_provider_candidate_visibility_executor_proof,
)
from objective_agent_provider_candidate_visibility_executor_trace_matrix import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION,
    run_provider_candidate_visibility_executor_trace_matrix,
)


# ============================================================
# PROJECT CRANKSHAFT V5.32.5
# PROVIDER CANDIDATE RUNTIME VISIBILITY BOUNDARY FREEZE
# ============================================================
#
# What this module does:
# - Freezes the V5.32 provider-candidate runtime visibility boundary.
# - Confirms the visibility handler contract is valid.
# - Confirms the registry adapter is valid.
# - Confirms executor proof passes.
# - Confirms trace matrix passes.
#
# Boundary:
# - Freeze/report validation only.
# - Does not consume child answers.
# - Does not complete child-question prerequisites.
# - Does not roll prerequisite readiness.
# - Does not build or consume uphill answers.
# - Does not mark workflow ready.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow or node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.


OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION = (
    "v5_32_5_provider_candidate_runtime_visibility_boundary_freeze"
)

OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_KIND = (
    "objective_agent_v5_32_provider_candidate_runtime_visibility_boundary_freeze"
)

OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_PASSED = (
    "v5_32_provider_candidate_visibility_freeze_passed"
)
OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_BLOCKED = (
    "v5_32_provider_candidate_visibility_freeze_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord:
    slice_label: str
    module_name: str
    version: str
    purpose: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentV532ProviderCandidateVisibilityFreezeReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    module_inventory_count: int = 0
    module_records: list[
        ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord
    ] = field(default_factory=list)

    visibility_handler_valid: bool = False
    visibility_handler_built: bool = False
    visibility_handler_version: str = ""
    visibility_handler_status: str = ""

    registry_adapter_valid: bool = False
    registry_adapter_built: bool = False
    registry_adapter_version: str = ""
    registry_adapter_status: str = ""
    registry_handler_registered: bool = False
    registry_handler_callable: bool = False
    registry_exported_handler_callable: bool = False

    executor_proof_passed: bool = False
    executor_proof_version: str = ""
    executor_proof_status: str = ""
    executor_used: bool = False
    executed_exactly_one_step: bool = False
    holder_has_visible_material: bool = False
    visible_material_status: str = ""
    provider_output_remains_untrusted: bool = True
    requires_later_runtime_handler_for_consumption: bool = True

    trace_matrix_passed: bool = False
    trace_matrix_version: str = ""
    trace_matrix_status: str = ""
    trace_matrix_record_count: int = 0
    trace_matrix_success_record_count: int = 0
    trace_matrix_blocked_safety_record_count: int = 0
    trace_matrix_visible_material_record_count: int = 0
    trace_matrix_non_consuming_record_count: int = 0
    trace_matrix_non_mutating_record_count: int = 0

    # V5.32 intended behavior.
    freezes_visibility_handler: bool = True
    freezes_visibility_registry_adapter: bool = True
    freezes_visibility_executor_proof: bool = True
    freezes_visibility_trace_matrix: bool = True

    provider_candidate_intake_can_enter_runtime_handler_space: bool = True
    runtime_can_make_candidate_visible: bool = True
    visibility_created_by_explicit_handler: bool = True
    visibility_can_execute_through_one_step_executor: bool = True
    visibility_is_not_consumption: bool = True
    later_handler_required_for_consumption: bool = True
    provider_output_untrusted_after_visibility: bool = True

    proves_no_child_answer_consumption: bool = True
    proves_no_prerequisite_completion: bool = True
    proves_no_readiness_rollup: bool = True
    proves_no_workflow_ready_mark: bool = True
    proves_no_trusted_state_mutation: bool = True

    # Protected boundaries.
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    runs_runtime_loop: bool = False
    scans_runtime_state: bool = False

    mutates_agent_registry: bool = False
    mutates_leaf_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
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


def build_objective_agent_v5_32_provider_candidate_visibility_module_inventory() -> list[
    ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord
]:
    return [
        ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord(
            slice_label="V5.32.1",
            module_name="objective_agent_provider_candidate_runtime_visibility_handler.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBILITY_HANDLER_VERSION,
            purpose="Defines explicit runtime visibility handler and visible material contract.",
        ),
        ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord(
            slice_label="V5.32.2",
            module_name="objective_agent_provider_candidate_visibility_registry_adapter.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_VERSION,
            purpose="Registers the visibility handler in the runtime handler registry.",
        ),
        ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord(
            slice_label="V5.32.3",
            module_name="objective_agent_provider_candidate_visibility_executor_proof.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_VERSION,
            purpose="Proves visibility handler can execute through the one-step executor.",
        ),
        ObjectiveAgentV532ProviderCandidateVisibilityFreezeModuleRecord(
            slice_label="V5.32.4",
            module_name="objective_agent_provider_candidate_visibility_executor_trace_matrix.py",
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_VERSION,
            purpose="Traces executor success, registry readiness, missing-intake block, and unsafe-visible block.",
        ),
    ]


def objective_agent_v5_32_provider_candidate_visibility_freeze_boundary_summary() -> list[str]:
    return [
        "V5.32.5 freezes the provider candidate runtime visibility boundary.",
        "It confirms provider candidate runtime intake can enter runtime-handler space.",
        "It confirms the visibility handler contract is valid.",
        "It confirms the visibility handler can be registered in the runtime handler registry.",
        "It confirms the registered visibility handler can execute through the one-step executor.",
        "It confirms runtime-visible provider candidate material is stored in the holder.",
        "It confirms provider output remains untrusted after visibility.",
        "It confirms a later runtime handler is still required before consumption.",
        "It confirms visibility is not child-answer consumption.",
        "It confirms visibility is not child-question prerequisite completion.",
        "It confirms visibility is not prerequisite readiness rollup.",
        "It confirms visibility is not workflow-ready marking.",
        "It confirms visibility is not trusted-state mutation.",
        "It confirms the V5.32 trace matrix passes.",
        "It does not run a runtime loop.",
        "It does not scan runtime state.",
        "It does not consume child answers.",
        "It does not complete child-question prerequisites.",
        "It does not roll prerequisite readiness.",
        "It does not build or consume uphill answers.",
        "It does not mark workflow ready.",
        "It does not mutate workflow or node metadata.",
        "It does not create RuntimeTasks.",
        "It does not mutate RuntimeTopology.",
        "It does not mutate ObjectiveTree structure.",
        "It does not call live Ollama/provider.",
        "It does not route or control Artificial Judgment.",
        "It does not enable organic growth.",
    ]


def run_objective_agent_v5_32_provider_candidate_visibility_freeze_validation(
    *,
    report_id: str = "v5_32_5_provider_candidate_visibility_boundary_freeze",
) -> ObjectiveAgentV532ProviderCandidateVisibilityFreezeReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    inventory = build_objective_agent_v5_32_provider_candidate_visibility_module_inventory()

    expected_labels = [
        "V5.32.1",
        "V5.32.2",
        "V5.32.3",
        "V5.32.4",
    ]

    observed_labels = [record.slice_label for record in inventory]

    if observed_labels != expected_labels:
        blocking_flags.append("v5_32_visibility_inventory_order_mismatch")

    visibility_handler_report = build_provider_candidate_runtime_visibility_handler_report(
        report_id="v5_32_5_visibility_handler_report",
    )
    visibility_handler_validation = validate_provider_candidate_runtime_visibility_handler_report(
        visibility_handler_report
    )

    registry_adapter_report = build_provider_candidate_visibility_registry_adapter_report(
        report_id="v5_32_5_visibility_registry_adapter_report",
        holder={},
    )
    registry_adapter_validation = validate_provider_candidate_visibility_registry_adapter_report(
        registry_adapter_report
    )

    executor_proof = run_provider_candidate_visibility_executor_proof(
        report_id="v5_32_5_visibility_executor_proof",
    )

    trace_matrix = run_provider_candidate_visibility_executor_trace_matrix(
        report_id="v5_32_5_visibility_trace_matrix",
    )

    warning_flags.extend(
        f"visibility_handler:{flag}"
        for flag in visibility_handler_validation.warning_flags
    )
    warning_flags.extend(
        f"registry_adapter:{flag}"
        for flag in registry_adapter_validation.warning_flags
    )
    warning_flags.extend(
        f"executor_proof:{flag}"
        for flag in executor_proof.warning_flags
    )
    warning_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix.warning_flags
    )

    blocking_flags.extend(
        f"visibility_handler:{flag}"
        for flag in visibility_handler_validation.blocking_flags
    )
    blocking_flags.extend(
        f"registry_adapter:{flag}"
        for flag in registry_adapter_validation.blocking_flags
    )
    blocking_flags.extend(
        f"executor_proof:{flag}"
        for flag in executor_proof.blocking_flags
    )
    blocking_flags.extend(
        f"trace_matrix:{flag}"
        for flag in trace_matrix.blocking_flags
    )

    non_consumption_ok = all(
        [
            not visibility_handler_report.consumes_child_answers,
            not visibility_handler_report.completes_child_question_prerequisites,
            not visibility_handler_report.rolls_prerequisite_readiness,
            not visibility_handler_report.builds_uphill_answers,
            not visibility_handler_report.consumes_uphill_answers,
            not visibility_handler_report.marks_workflow_ready,
            not registry_adapter_report.consumes_child_answers,
            not registry_adapter_report.completes_child_question_prerequisites,
            not registry_adapter_report.rolls_prerequisite_readiness,
            not registry_adapter_report.builds_uphill_answers,
            not registry_adapter_report.consumes_uphill_answers,
            not registry_adapter_report.marks_workflow_ready,
            not executor_proof.consumes_child_answers,
            not executor_proof.completes_child_question_prerequisites,
            not executor_proof.rolls_prerequisite_readiness,
            not executor_proof.builds_uphill_answers,
            not executor_proof.consumes_uphill_answers,
            not executor_proof.marks_workflow_ready,
            not trace_matrix.consumes_child_answers,
            not trace_matrix.completes_child_question_prerequisites,
            not trace_matrix.rolls_prerequisite_readiness,
            not trace_matrix.builds_uphill_answers,
            not trace_matrix.consumes_uphill_answers,
            not trace_matrix.marks_workflow_ready,
        ]
    )

    mutation_ok = all(
        [
            not visibility_handler_report.mutates_agent_registry,
            not visibility_handler_report.mutates_workflow,
            not visibility_handler_report.mutates_node_metadata,
            not visibility_handler_report.creates_runtime_tasks,
            not visibility_handler_report.mutates_runtime_topology,
            not visibility_handler_report.mutates_objective_tree_structure,
            not registry_adapter_report.mutates_agent_registry,
            not registry_adapter_report.mutates_workflow,
            not registry_adapter_report.mutates_node_metadata,
            not registry_adapter_report.creates_runtime_tasks,
            not registry_adapter_report.mutates_runtime_topology,
            not registry_adapter_report.mutates_objective_tree_structure,
            not executor_proof.mutates_agent_registry,
            not executor_proof.mutates_leaf_registry,
            not executor_proof.mutates_workflow,
            not executor_proof.mutates_node_metadata,
            not executor_proof.creates_runtime_tasks,
            not executor_proof.mutates_runtime_topology,
            not executor_proof.mutates_objective_tree_structure,
            not trace_matrix.mutates_agent_registry,
            not trace_matrix.mutates_workflow,
            not trace_matrix.mutates_node_metadata,
            not trace_matrix.creates_runtime_tasks,
            not trace_matrix.mutates_runtime_topology,
            not trace_matrix.mutates_objective_tree_structure,
        ]
    )

    runtime_boundary_ok = all(
        [
            not registry_adapter_report.runs_runtime_loop,
            not executor_proof.runs_loop,
            not executor_proof.scans_runtime_state,
            not executor_proof.calls_live_provider,
            not executor_proof.routes_or_controls_judgment,
            not executor_proof.organic_growth_enabled,
            not trace_matrix.runs_runtime_loop,
            not trace_matrix.scans_runtime_state,
            not trace_matrix.calls_live_provider,
            not trace_matrix.routes_or_controls_judgment,
            not trace_matrix.organic_growth_enabled,
        ]
    )

    if not non_consumption_ok:
        blocking_flags.append("v5_32_visibility_freeze_non_consumption_boundary_failed")

    if not mutation_ok:
        blocking_flags.append("v5_32_visibility_freeze_mutation_boundary_failed")

    if not runtime_boundary_ok:
        blocking_flags.append("v5_32_visibility_freeze_runtime_boundary_failed")

    passed = bool(
        not blocking_flags
        and len(inventory) == 4
        and visibility_handler_validation.is_valid
        and visibility_handler_report.built
        and registry_adapter_validation.is_valid
        and registry_adapter_report.built
        and registry_adapter_report.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_REGISTRY_ADAPTER_STATUS_READY
        and registry_adapter_report.handler_registered
        and registry_adapter_report.handler_callable
        and registry_adapter_report.exported_handler_callable
        and executor_proof.passed
        and executor_proof.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_PROOF_STATUS_PASSED
        and executor_proof.uses_runtime_executor
        and executor_proof.executed_exactly_one_step
        and executor_proof.holder_has_visible_material
        and executor_proof.visible_material_status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_RUNTIME_VISIBLE_MATERIAL_STATUS_VISIBLE
        and executor_proof.provider_output_remains_untrusted
        and executor_proof.requires_later_runtime_handler_for_consumption
        and trace_matrix.passed
        and trace_matrix.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_VISIBILITY_EXECUTOR_TRACE_MATRIX_STATUS_PASSED
        and trace_matrix.trace_record_count == 4
        and trace_matrix.success_record_count == 2
        and trace_matrix.blocked_safety_record_count == 2
        and trace_matrix.visible_material_record_count == 2
        and trace_matrix.non_consuming_record_count == 3
        and trace_matrix.non_mutating_record_count == 3
        and non_consumption_ok
        and mutation_ok
        and runtime_boundary_ok
    )

    return ObjectiveAgentV532ProviderCandidateVisibilityFreezeReport(
        version=OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_VERSION,
        passed=passed,
        report_id=report_id,
        report_kind=OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_KIND,
        status=(
            OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_V5_32_PROVIDER_CANDIDATE_VISIBILITY_FREEZE_STATUS_BLOCKED
        ),
        module_inventory_count=len(inventory),
        module_records=inventory,
        visibility_handler_valid=visibility_handler_validation.is_valid,
        visibility_handler_built=visibility_handler_report.built,
        visibility_handler_version=visibility_handler_report.version,
        visibility_handler_status=visibility_handler_report.status,
        registry_adapter_valid=registry_adapter_validation.is_valid,
        registry_adapter_built=registry_adapter_report.built,
        registry_adapter_version=registry_adapter_report.version,
        registry_adapter_status=registry_adapter_report.status,
        registry_handler_registered=registry_adapter_report.handler_registered,
        registry_handler_callable=registry_adapter_report.handler_callable,
        registry_exported_handler_callable=registry_adapter_report.exported_handler_callable,
        executor_proof_passed=executor_proof.passed,
        executor_proof_version=executor_proof.version,
        executor_proof_status=executor_proof.status,
        executor_used=executor_proof.uses_runtime_executor,
        executed_exactly_one_step=executor_proof.executed_exactly_one_step,
        holder_has_visible_material=executor_proof.holder_has_visible_material,
        visible_material_status=executor_proof.visible_material_status,
        provider_output_remains_untrusted=executor_proof.provider_output_remains_untrusted,
        requires_later_runtime_handler_for_consumption=(
            executor_proof.requires_later_runtime_handler_for_consumption
        ),
        trace_matrix_passed=trace_matrix.passed,
        trace_matrix_version=trace_matrix.version,
        trace_matrix_status=trace_matrix.status,
        trace_matrix_record_count=trace_matrix.trace_record_count,
        trace_matrix_success_record_count=trace_matrix.success_record_count,
        trace_matrix_blocked_safety_record_count=trace_matrix.blocked_safety_record_count,
        trace_matrix_visible_material_record_count=trace_matrix.visible_material_record_count,
        trace_matrix_non_consuming_record_count=trace_matrix.non_consuming_record_count,
        trace_matrix_non_mutating_record_count=trace_matrix.non_mutating_record_count,
        freezes_visibility_handler=True,
        freezes_visibility_registry_adapter=True,
        freezes_visibility_executor_proof=True,
        freezes_visibility_trace_matrix=True,
        provider_candidate_intake_can_enter_runtime_handler_space=True,
        runtime_can_make_candidate_visible=True,
        visibility_created_by_explicit_handler=True,
        visibility_can_execute_through_one_step_executor=True,
        visibility_is_not_consumption=True,
        later_handler_required_for_consumption=True,
        provider_output_untrusted_after_visibility=True,
        proves_no_child_answer_consumption=True,
        proves_no_prerequisite_completion=True,
        proves_no_readiness_rollup=True,
        proves_no_workflow_ready_mark=True,
        proves_no_trusted_state_mutation=True,
        consumes_child_answers=False,
        completes_child_question_prerequisites=False,
        rolls_prerequisite_readiness=False,
        builds_uphill_answers=False,
        consumes_uphill_answers=False,
        marks_workflow_ready=False,
        runs_runtime_loop=False,
        scans_runtime_state=False,
        mutates_agent_registry=False,
        mutates_leaf_registry=False,
        mutates_workflow=False,
        mutates_node_metadata=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.32 provider candidate visibility boundary freeze passed: runtime can make provider candidate intake visible through an explicit handler without consumption or state mutation."
            if passed
            else "V5.32 provider candidate visibility boundary freeze was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_objective_agent_v5_32_provider_candidate_visibility_freeze_report(
    report: ObjectiveAgentV532ProviderCandidateVisibilityFreezeReport,
) -> str:
    lines = [
        "OBJECTIVE AGENT V5.32 PROVIDER CANDIDATE VISIBILITY BOUNDARY FREEZE",
        "====================================================================",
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
            "Visibility handler:",
            f"- Valid: {report.visibility_handler_valid}",
            f"- Built: {report.visibility_handler_built}",
            f"- Version: {report.visibility_handler_version}",
            f"- Status: {report.visibility_handler_status}",
            "",
            "Registry adapter:",
            f"- Valid: {report.registry_adapter_valid}",
            f"- Built: {report.registry_adapter_built}",
            f"- Version: {report.registry_adapter_version}",
            f"- Status: {report.registry_adapter_status}",
            f"- Handler registered: {report.registry_handler_registered}",
            f"- Handler callable: {report.registry_handler_callable}",
            f"- Exported handler callable: {report.registry_exported_handler_callable}",
            "",
            "Executor proof:",
            f"- Passed: {report.executor_proof_passed}",
            f"- Version: {report.executor_proof_version}",
            f"- Status: {report.executor_proof_status}",
            f"- Executor used: {report.executor_used}",
            f"- Executed exactly one step: {report.executed_exactly_one_step}",
            f"- Holder has visible material: {report.holder_has_visible_material}",
            f"- Visible material status: {report.visible_material_status}",
            f"- Provider output remains untrusted: {report.provider_output_remains_untrusted}",
            f"- Requires later consumption handler: {report.requires_later_runtime_handler_for_consumption}",
            "",
            "Trace matrix:",
            f"- Passed: {report.trace_matrix_passed}",
            f"- Version: {report.trace_matrix_version}",
            f"- Status: {report.trace_matrix_status}",
            f"- Record count: {report.trace_matrix_record_count}",
            f"- Success record count: {report.trace_matrix_success_record_count}",
            f"- Blocked safety record count: {report.trace_matrix_blocked_safety_record_count}",
            f"- Visible material record count: {report.trace_matrix_visible_material_record_count}",
            f"- Non-consuming record count: {report.trace_matrix_non_consuming_record_count}",
            f"- Non-mutating record count: {report.trace_matrix_non_mutating_record_count}",
            "",
            "Freeze behavior:",
            f"- Freezes visibility handler: {report.freezes_visibility_handler}",
            f"- Freezes registry adapter: {report.freezes_visibility_registry_adapter}",
            f"- Freezes executor proof: {report.freezes_visibility_executor_proof}",
            f"- Freezes trace matrix: {report.freezes_visibility_trace_matrix}",
            f"- Candidate intake can enter runtime-handler space: {report.provider_candidate_intake_can_enter_runtime_handler_space}",
            f"- Runtime can make candidate visible: {report.runtime_can_make_candidate_visible}",
            f"- Visibility created by explicit handler: {report.visibility_created_by_explicit_handler}",
            f"- Visibility can execute through one-step executor: {report.visibility_can_execute_through_one_step_executor}",
            f"- Visibility is not consumption: {report.visibility_is_not_consumption}",
            f"- Later handler required for consumption: {report.later_handler_required_for_consumption}",
            f"- Provider output untrusted after visibility: {report.provider_output_untrusted_after_visibility}",
            "",
            "Non-consumption guarantees:",
            f"- Consumes child answers: {report.consumes_child_answers}",
            f"- Completes child-question prerequisites: {report.completes_child_question_prerequisites}",
            f"- Rolls prerequisite readiness: {report.rolls_prerequisite_readiness}",
            f"- Builds uphill answers: {report.builds_uphill_answers}",
            f"- Consumes uphill answers: {report.consumes_uphill_answers}",
            f"- Marks workflow ready: {report.marks_workflow_ready}",
            "",
            "Protected boundaries:",
            f"- Runs runtime loop: {report.runs_runtime_loop}",
            f"- Scans runtime state: {report.scans_runtime_state}",
            f"- Mutates workflow: {report.mutates_workflow}",
            f"- Mutates node metadata: {report.mutates_node_metadata}",
            f"- Creates RuntimeTasks: {report.creates_runtime_tasks}",
            f"- Mutates RuntimeTopology: {report.mutates_runtime_topology}",
            f"- Mutates ObjectiveTree structure: {report.mutates_objective_tree_structure}",
            f"- Calls live provider: {report.calls_live_provider}",
            f"- Routes/controls Judgment: {report.routes_or_controls_judgment}",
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