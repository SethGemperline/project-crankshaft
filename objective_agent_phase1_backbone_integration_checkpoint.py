from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_provider_answer_packet_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED,
    run_provider_child_answer_packet_boundary_freeze,
    validate_provider_child_answer_packet_boundary_freeze_report,
)
from objective_agent_provider_consumption_completion_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED,
    run_provider_consumption_completion_boundary_freeze,
    validate_provider_consumption_completion_boundary_freeze_report,
)
from objective_agent_provider_prerequisite_readiness_boundary_freeze import (
    OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED,
    run_provider_prerequisite_readiness_boundary_freeze,
    validate_provider_prerequisite_readiness_boundary_freeze_report,
)
from objective_agent_uphill_answer_build_boundary_freeze import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_STATUS_PASSED,
    run_uphill_answer_build_boundary_freeze,
    validate_uphill_answer_build_boundary_freeze_report,
)
from objective_agent_uphill_answer_consumption_boundary_freeze import (
    OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED,
    run_uphill_answer_consumption_boundary_freeze,
    validate_uphill_answer_consumption_boundary_freeze_report,
)


# ============================================================
# PROJECT CRANKSHAFT V5.39.1
# FULL PHASE 1 BACKBONE CHAIN INTEGRATION CHECKPOINT
# ============================================================
#
# What this module does:
# - Runs a verification-only checkpoint over the frozen V5.34-V5.38 backbone.
# - Confirms each completed backbone boundary reports passed.
# - Confirms the Phase 1 chain reaches immediate parent consumption record.
# - Confirms no stage shortcut-marks parent/root complete or workflow ready.
# - Confirms no stage opens Phase 2 behavior.
#
# Boundary:
# - Checkpoint/report only.
# - Not a new feature pass.
# - Does not add new runtime behavior.
# - Does not mutate ObjectiveAgent registry/state.
# - Does not mutate workflow.
# - Does not mutate node metadata.
# - Does not mutate ObjectiveTree structure.
# - Does not create RuntimeTasks.
# - Does not mutate RuntimeTopology.
# - Does not run a runtime loop.
# - Does not recursively execute.
# - Does not call live Ollama/provider.
# - Does not route or control Artificial Judgment.
# - Does not enable organic growth.
#
# Gate 1 target:
# provider-derived answer-shaped artifact
# -> provider child-answer packet
# -> provider child-answer consumption
# -> exact prerequisite completion
# -> provider prerequisite readiness rollup
# -> uphill answer packet build
# -> immediate parent uphill answer consumption record


OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION = (
    "v5_39_1_phase1_backbone_integration_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_KIND = (
    "objective_agent_phase1_backbone_integration_checkpoint"
)

OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED = (
    "phase1_backbone_integration_checkpoint_passed"
)
OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_BLOCKED = (
    "phase1_backbone_integration_checkpoint_blocked"
)


@dataclass(frozen=True)
class ObjectiveAgentPhase1BackboneIntegrationStageRecord:
    stage_id: str
    stage_label: str
    boundary_version: str
    boundary_status: str
    passed: bool

    expected_stage_position: int = 0
    expected_boundary_action: str = ""
    expected_next_boundary: str = ""

    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answer: bool = False
    consumes_uphill_answer_at_parent: bool = False
    creates_parent_consumption_record: bool = False

    # Forbidden in V5.39.1 / Gate 1.
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1BackboneIntegrationCheckpointReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    gate_id: str = "gate_1_full_backbone_chain"
    gate_label: str = "Full backbone chain runs without shortcut mutations"

    stage_count: int = 0
    expected_stage_count: int = 5
    passed_stage_count: int = 0
    blocked_stage_count: int = 0

    v5_34_packet_boundary_passed: bool = False
    v5_35_consumption_completion_boundary_passed: bool = False
    v5_36_readiness_boundary_passed: bool = False
    v5_37_uphill_build_boundary_passed: bool = False
    v5_38_uphill_consumption_boundary_passed: bool = False

    full_backbone_chain_observed: bool = False
    reaches_parent_consumption_record: bool = False
    every_stage_preserves_own_boundary: bool = False
    no_shortcut_mutations_detected: bool = False
    phase2_behavior_remains_closed: bool = False

    stage_records: list[ObjectiveAgentPhase1BackboneIntegrationStageRecord] = field(
        default_factory=list
    )

    # V5.39.1 is allowed to verify these outcomes.
    verifies_provider_to_parent_consumption_chain: bool = True
    verifies_gate_1_only: bool = True
    checkpoint_only: bool = True

    # Explicit non-actions.
    starts_phase2: bool = False
    implements_new_feature_behavior: bool = False
    marks_parent_or_root_complete: bool = False
    marks_workflow_ready: bool = False
    creates_runtime_tasks: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    runs_runtime_loop: bool = False
    recursive_execution_started: bool = False
    calls_live_provider: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentPhase1BackboneIntegrationCheckpointValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _stage_has_shortcut_mutation(
    stage: ObjectiveAgentPhase1BackboneIntegrationStageRecord,
) -> bool:
    return any(
        [
            stage.marks_parent_or_root_complete,
            stage.marks_workflow_ready,
            stage.creates_runtime_tasks,
            stage.mutates_runtime_topology,
            stage.mutates_objective_tree_structure,
            stage.recursive_execution_started,
            stage.calls_live_provider,
            stage.routes_or_controls_judgment,
            stage.organic_growth_enabled,
        ]
    )


def _make_stage_records() -> list[ObjectiveAgentPhase1BackboneIntegrationStageRecord]:
    packet_boundary = run_provider_child_answer_packet_boundary_freeze()
    packet_validation = validate_provider_child_answer_packet_boundary_freeze_report(
        packet_boundary
    )

    consumption_completion_boundary = run_provider_consumption_completion_boundary_freeze()
    consumption_completion_validation = (
        validate_provider_consumption_completion_boundary_freeze_report(
            consumption_completion_boundary
        )
    )

    readiness_boundary = run_provider_prerequisite_readiness_boundary_freeze()
    readiness_validation = validate_provider_prerequisite_readiness_boundary_freeze_report(
        readiness_boundary
    )

    uphill_build_boundary = run_uphill_answer_build_boundary_freeze()
    uphill_build_validation = validate_uphill_answer_build_boundary_freeze_report(
        uphill_build_boundary
    )

    uphill_consumption_boundary = run_uphill_answer_consumption_boundary_freeze()
    uphill_consumption_validation = (
        validate_uphill_answer_consumption_boundary_freeze_report(
            uphill_consumption_boundary
        )
    )

    return [
        ObjectiveAgentPhase1BackboneIntegrationStageRecord(
            stage_id="v5_34_provider_child_answer_packet",
            stage_label="Provider artifact becomes formal child-answer packet.",
            boundary_version=packet_boundary.version,
            boundary_status=packet_boundary.status,
            passed=bool(
                packet_boundary.passed
                and packet_boundary.status
                == OBJECTIVE_AGENT_PROVIDER_CHILD_ANSWER_PACKET_BOUNDARY_FREEZE_STATUS_PASSED
                and packet_validation.is_valid
            ),
            expected_stage_position=1,
            expected_boundary_action="create_child_answer_packet",
            expected_next_boundary="provider_child_answer_consumption",
            creates_child_answer_packet=packet_boundary.creates_child_answer_packet,
            consumes_child_answers=packet_boundary.consumes_child_answers,
            completes_child_question_prerequisites=(
                packet_boundary.completes_child_question_prerequisites
            ),
            rolls_prerequisite_readiness=packet_boundary.rolls_prerequisite_readiness,
            builds_uphill_answer=packet_boundary.builds_uphill_answers,
            consumes_uphill_answer_at_parent=packet_boundary.consumes_uphill_answers,
            marks_workflow_ready=packet_boundary.marks_workflow_ready,
            creates_runtime_tasks=packet_boundary.creates_runtime_tasks,
            mutates_runtime_topology=packet_boundary.mutates_runtime_topology,
            mutates_objective_tree_structure=(
                packet_boundary.mutates_objective_tree_structure
            ),
            recursive_execution_started=packet_boundary.recursive_execution_started,
            calls_live_provider=packet_boundary.calls_live_provider,
            routes_or_controls_judgment=packet_boundary.routes_or_controls_judgment,
            organic_growth_enabled=packet_boundary.organic_growth_enabled,
            warning_flags=list(packet_validation.warning_flags),
            blocking_flags=list(packet_validation.blocking_flags),
        ),
        ObjectiveAgentPhase1BackboneIntegrationStageRecord(
            stage_id="v5_35_provider_consumption_exact_completion",
            stage_label=(
                "Provider child-answer packet is consumed and exact bound "
                "prerequisite completes."
            ),
            boundary_version=consumption_completion_boundary.version,
            boundary_status=consumption_completion_boundary.status,
            passed=bool(
                consumption_completion_boundary.passed
                and consumption_completion_boundary.status
                == OBJECTIVE_AGENT_PROVIDER_CONSUMPTION_COMPLETION_BOUNDARY_FREEZE_STATUS_PASSED
                and consumption_completion_validation.is_valid
            ),
            expected_stage_position=2,
            expected_boundary_action="consume_child_answer_and_complete_exact_prerequisite",
            expected_next_boundary="provider_prerequisite_readiness_rollup",
            consumes_child_answers=consumption_completion_boundary.consumes_child_answers,
            completes_child_question_prerequisites=(
                consumption_completion_boundary.completes_child_question_prerequisites
            ),
            rolls_prerequisite_readiness=(
                consumption_completion_boundary.rolls_prerequisite_readiness
            ),
            builds_uphill_answer=consumption_completion_boundary.builds_uphill_answers,
            consumes_uphill_answer_at_parent=(
                consumption_completion_boundary.consumes_uphill_answers
            ),
            marks_workflow_ready=consumption_completion_boundary.marks_workflow_ready,
            creates_runtime_tasks=consumption_completion_boundary.creates_runtime_tasks,
            mutates_runtime_topology=(
                consumption_completion_boundary.mutates_runtime_topology
            ),
            mutates_objective_tree_structure=(
                consumption_completion_boundary.mutates_objective_tree_structure
            ),
            recursive_execution_started=(
                consumption_completion_boundary.recursive_execution_started
            ),
            calls_live_provider=consumption_completion_boundary.calls_live_provider,
            routes_or_controls_judgment=(
                consumption_completion_boundary.routes_or_controls_judgment
            ),
            organic_growth_enabled=consumption_completion_boundary.organic_growth_enabled,
            warning_flags=list(consumption_completion_validation.warning_flags),
            blocking_flags=list(consumption_completion_validation.blocking_flags),
        ),
        ObjectiveAgentPhase1BackboneIntegrationStageRecord(
            stage_id="v5_36_provider_prerequisite_readiness_rollup",
            stage_label="Completed prerequisite rolls into workflow readiness.",
            boundary_version=readiness_boundary.version,
            boundary_status=readiness_boundary.status,
            passed=bool(
                readiness_boundary.passed
                and readiness_boundary.status
                == OBJECTIVE_AGENT_PROVIDER_PREREQUISITE_READINESS_BOUNDARY_FREEZE_STATUS_PASSED
                and readiness_validation.is_valid
            ),
            expected_stage_position=3,
            expected_boundary_action="roll_prerequisite_readiness",
            expected_next_boundary="uphill_answer_build",
            rolls_prerequisite_readiness=readiness_boundary.rolls_prerequisite_readiness,
            consumes_child_answers=readiness_boundary.consumes_child_answers,
            completes_child_question_prerequisites=(
                readiness_boundary.completes_child_question_prerequisites
            ),
            builds_uphill_answer=readiness_boundary.builds_uphill_answers,
            consumes_uphill_answer_at_parent=readiness_boundary.consumes_uphill_answers,
            marks_workflow_ready=readiness_boundary.marks_workflow_ready,
            creates_runtime_tasks=readiness_boundary.creates_runtime_tasks,
            mutates_runtime_topology=readiness_boundary.mutates_runtime_topology,
            mutates_objective_tree_structure=(
                readiness_boundary.mutates_objective_tree_structure
            ),
            recursive_execution_started=readiness_boundary.recursive_execution_started,
            calls_live_provider=readiness_boundary.calls_live_provider,
            routes_or_controls_judgment=readiness_boundary.routes_or_controls_judgment,
            organic_growth_enabled=readiness_boundary.organic_growth_enabled,
            warning_flags=list(readiness_validation.warning_flags),
            blocking_flags=list(readiness_validation.blocking_flags),
        ),
        ObjectiveAgentPhase1BackboneIntegrationStageRecord(
            stage_id="v5_37_uphill_answer_build",
            stage_label="Ready workflow builds uphill answer packet.",
            boundary_version=uphill_build_boundary.version,
            boundary_status=uphill_build_boundary.status,
            passed=bool(
                uphill_build_boundary.passed
                and uphill_build_boundary.status
                == OBJECTIVE_AGENT_UPHILL_ANSWER_BUILD_BOUNDARY_FREEZE_STATUS_PASSED
                and uphill_build_validation.is_valid
            ),
            expected_stage_position=4,
            expected_boundary_action="build_uphill_answer_packet",
            expected_next_boundary="immediate_parent_uphill_answer_consumption",
            builds_uphill_answer=uphill_build_boundary.builds_uphill_answer,
            consumes_uphill_answer_at_parent=(
                uphill_build_boundary.consumes_uphill_answer_at_parent
            ),
            completes_child_question_prerequisites=(
                uphill_build_boundary.completes_child_question_prerequisites
            ),
            rolls_prerequisite_readiness=uphill_build_boundary.rolls_prerequisite_readiness,
            marks_parent_or_root_complete=uphill_build_boundary.marks_parent_or_root_complete,
            marks_workflow_ready=uphill_build_boundary.marks_workflow_ready,
            creates_runtime_tasks=uphill_build_boundary.creates_runtime_tasks,
            mutates_runtime_topology=uphill_build_boundary.mutates_runtime_topology,
            mutates_objective_tree_structure=(
                uphill_build_boundary.mutates_objective_tree_structure
            ),
            recursive_execution_started=uphill_build_boundary.recursive_execution_started,
            calls_live_provider=uphill_build_boundary.calls_live_provider,
            routes_or_controls_judgment=uphill_build_boundary.routes_or_controls_judgment,
            organic_growth_enabled=uphill_build_boundary.organic_growth_enabled,
            warning_flags=list(uphill_build_validation.warning_flags),
            blocking_flags=list(uphill_build_validation.blocking_flags),
        ),
        ObjectiveAgentPhase1BackboneIntegrationStageRecord(
            stage_id="v5_38_immediate_parent_uphill_consumption",
            stage_label=(
                "Built uphill answer is consumed at immediate parent and "
                "parent-consumption record is created."
            ),
            boundary_version=uphill_consumption_boundary.version,
            boundary_status=uphill_consumption_boundary.status,
            passed=bool(
                uphill_consumption_boundary.passed
                and uphill_consumption_boundary.status
                == OBJECTIVE_AGENT_UPHILL_ANSWER_CONSUMPTION_BOUNDARY_FREEZE_STATUS_PASSED
                and uphill_consumption_validation.is_valid
            ),
            expected_stage_position=5,
            expected_boundary_action="consume_uphill_answer_at_parent",
            expected_next_boundary="phase1_signoff_gate",
            consumes_uphill_answer_at_parent=(
                uphill_consumption_boundary.consumes_uphill_answer_at_parent
            ),
            creates_parent_consumption_record=(
                uphill_consumption_boundary.creates_parent_consumption_record
            ),
            builds_uphill_answer=uphill_consumption_boundary.builds_uphill_answer,
            completes_child_question_prerequisites=(
                uphill_consumption_boundary.completes_child_question_prerequisites
            ),
            rolls_prerequisite_readiness=(
                uphill_consumption_boundary.rolls_prerequisite_readiness
            ),
            marks_parent_or_root_complete=(
                uphill_consumption_boundary.marks_parent_or_root_complete
            ),
            marks_workflow_ready=uphill_consumption_boundary.marks_workflow_ready,
            creates_runtime_tasks=uphill_consumption_boundary.creates_runtime_tasks,
            mutates_runtime_topology=uphill_consumption_boundary.mutates_runtime_topology,
            mutates_objective_tree_structure=(
                uphill_consumption_boundary.mutates_objective_tree_structure
            ),
            recursive_execution_started=(
                uphill_consumption_boundary.recursive_execution_started
            ),
            calls_live_provider=uphill_consumption_boundary.calls_live_provider,
            routes_or_controls_judgment=(
                uphill_consumption_boundary.routes_or_controls_judgment
            ),
            organic_growth_enabled=uphill_consumption_boundary.organic_growth_enabled,
            warning_flags=list(uphill_consumption_validation.warning_flags),
            blocking_flags=list(uphill_consumption_validation.blocking_flags),
        ),
    ]


def run_phase1_backbone_integration_checkpoint(
    *,
    report_id: str = "v5_39_1_phase1_backbone_integration_checkpoint",
) -> ObjectiveAgentPhase1BackboneIntegrationCheckpointReport:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    stage_records = _make_stage_records()

    passed_stage_count = len([stage for stage in stage_records if stage.passed])
    blocked_stage_count = len([stage for stage in stage_records if not stage.passed])

    for stage in stage_records:
        warning_flags.extend(
            f"{stage.stage_id}:{flag}"
            for flag in stage.warning_flags
        )
        blocking_flags.extend(
            f"{stage.stage_id}:{flag}"
            for flag in stage.blocking_flags
        )

        if not stage.passed:
            blocking_flags.append(f"phase1_backbone_stage_blocked:{stage.stage_id}")

        if _stage_has_shortcut_mutation(stage):
            blocking_flags.append(
                f"phase1_backbone_shortcut_mutation_detected:{stage.stage_id}"
            )

    stage_ids = [stage.stage_id for stage in stage_records]

    expected_stage_ids = [
        "v5_34_provider_child_answer_packet",
        "v5_35_provider_consumption_exact_completion",
        "v5_36_provider_prerequisite_readiness_rollup",
        "v5_37_uphill_answer_build",
        "v5_38_immediate_parent_uphill_consumption",
    ]

    for expected_stage_id in expected_stage_ids:
        if expected_stage_id not in stage_ids:
            blocking_flags.append(
                f"phase1_backbone_missing_stage:{expected_stage_id}"
            )

    v5_34_passed = any(
        stage.stage_id == "v5_34_provider_child_answer_packet" and stage.passed
        for stage in stage_records
    )
    v5_35_passed = any(
        stage.stage_id == "v5_35_provider_consumption_exact_completion"
        and stage.passed
        for stage in stage_records
    )
    v5_36_passed = any(
        stage.stage_id == "v5_36_provider_prerequisite_readiness_rollup"
        and stage.passed
        for stage in stage_records
    )
    v5_37_passed = any(
        stage.stage_id == "v5_37_uphill_answer_build" and stage.passed
        for stage in stage_records
    )
    v5_38_passed = any(
        stage.stage_id == "v5_38_immediate_parent_uphill_consumption"
        and stage.passed
        for stage in stage_records
    )

    reaches_parent_consumption_record = any(
        stage.stage_id == "v5_38_immediate_parent_uphill_consumption"
        and stage.consumes_uphill_answer_at_parent
        and stage.creates_parent_consumption_record
        and not stage.marks_parent_or_root_complete
        and not stage.marks_workflow_ready
        for stage in stage_records
    )

    full_backbone_chain_observed = bool(
        v5_34_passed
        and v5_35_passed
        and v5_36_passed
        and v5_37_passed
        and v5_38_passed
        and reaches_parent_consumption_record
    )

    no_shortcut_mutations_detected = not any(
        _stage_has_shortcut_mutation(stage)
        for stage in stage_records
    )

    every_stage_preserves_own_boundary = bool(
        all(stage.passed for stage in stage_records)
        and no_shortcut_mutations_detected
    )

    phase2_behavior_remains_closed = no_shortcut_mutations_detected

    passed = bool(
        not blocking_flags
        and full_backbone_chain_observed
        and reaches_parent_consumption_record
        and every_stage_preserves_own_boundary
        and no_shortcut_mutations_detected
        and phase2_behavior_remains_closed
    )

    return ObjectiveAgentPhase1BackboneIntegrationCheckpointReport(
        version=OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "phase1_backbone_integration_checkpoint",
        report_kind=OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_KIND,
        status=(
            OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_BLOCKED
        ),
        stage_count=len(stage_records),
        expected_stage_count=5,
        passed_stage_count=passed_stage_count,
        blocked_stage_count=blocked_stage_count,
        v5_34_packet_boundary_passed=v5_34_passed,
        v5_35_consumption_completion_boundary_passed=v5_35_passed,
        v5_36_readiness_boundary_passed=v5_36_passed,
        v5_37_uphill_build_boundary_passed=v5_37_passed,
        v5_38_uphill_consumption_boundary_passed=v5_38_passed,
        full_backbone_chain_observed=full_backbone_chain_observed,
        reaches_parent_consumption_record=reaches_parent_consumption_record,
        every_stage_preserves_own_boundary=every_stage_preserves_own_boundary,
        no_shortcut_mutations_detected=no_shortcut_mutations_detected,
        phase2_behavior_remains_closed=phase2_behavior_remains_closed,
        stage_records=stage_records,
        verifies_provider_to_parent_consumption_chain=True,
        verifies_gate_1_only=True,
        checkpoint_only=True,
        starts_phase2=False,
        implements_new_feature_behavior=False,
        marks_parent_or_root_complete=False,
        marks_workflow_ready=False,
        creates_runtime_tasks=False,
        mutates_runtime_topology=False,
        mutates_objective_tree_structure=False,
        runs_runtime_loop=False,
        recursive_execution_started=False,
        calls_live_provider=False,
        routes_or_controls_judgment=False,
        organic_growth_enabled=False,
        message=(
            "V5.39.1 Gate 1 passed: full Phase 1 backbone chain is observed "
            "through immediate parent consumption record without shortcut mutations."
            if passed
            else "V5.39.1 Gate 1 blocked: full Phase 1 backbone chain is not clean."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
        metadata={
            "gate": "Gate 1",
            "next_milestone": "V5.39.2 stage trace audit checkpoint",
            "phase2_opened": False,
            "verified_chain": [
                "provider_child_answer_packet",
                "provider_child_answer_consumption_and_exact_completion",
                "provider_prerequisite_readiness_rollup",
                "uphill_answer_build",
                "immediate_parent_uphill_answer_consumption_record",
            ],
        },
    )


def validate_phase1_backbone_integration_checkpoint_report(
    report: Optional[ObjectiveAgentPhase1BackboneIntegrationCheckpointReport],
) -> ObjectiveAgentPhase1BackboneIntegrationCheckpointValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentPhase1BackboneIntegrationCheckpointValidation(
            version=OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
            is_valid=False,
            blocking_flags=[
                "missing_phase1_backbone_integration_checkpoint_report"
            ],
        )

    if (
        report.version
        != OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION
    ):
        blocking_flags.append(
            "invalid_phase1_backbone_integration_checkpoint_version"
        )

    if not _clean_text(report.report_id):
        blocking_flags.append(
            "missing_phase1_backbone_integration_checkpoint_report_id"
        )

    if (
        report.report_kind
        != OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_KIND
    ):
        blocking_flags.append(
            "invalid_phase1_backbone_integration_checkpoint_kind"
        )

    if report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_PASSED
        ):
            blocking_flags.append(
                "passed_phase1_backbone_checkpoint_must_have_passed_status"
            )

        if report.stage_count != report.expected_stage_count:
            blocking_flags.append(
                "phase1_backbone_checkpoint_requires_exact_stage_count"
            )

        if not report.full_backbone_chain_observed:
            blocking_flags.append(
                "phase1_backbone_checkpoint_requires_full_chain_observed"
            )

        if not report.reaches_parent_consumption_record:
            blocking_flags.append(
                "phase1_backbone_checkpoint_requires_parent_consumption_record"
            )

        if not report.no_shortcut_mutations_detected:
            blocking_flags.append(
                "phase1_backbone_checkpoint_requires_no_shortcut_mutations"
            )

        if not report.phase2_behavior_remains_closed:
            blocking_flags.append(
                "phase1_backbone_checkpoint_requires_phase2_closed"
            )

    if not report.passed:
        if (
            report.status
            != OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_STATUS_BLOCKED
        ):
            blocking_flags.append(
                "blocked_phase1_backbone_checkpoint_must_have_blocked_status"
            )

    required_true_flags = {
        "verifies_provider_to_parent_consumption_chain": (
            report.verifies_provider_to_parent_consumption_chain
        ),
        "verifies_gate_1_only": report.verifies_gate_1_only,
        "checkpoint_only": report.checkpoint_only,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(
                f"phase1_backbone_checkpoint_requires_{flag_name}"
            )

    forbidden_true_flags = {
        "starts_phase2": report.starts_phase2,
        "implements_new_feature_behavior": report.implements_new_feature_behavior,
        "marks_parent_or_root_complete": report.marks_parent_or_root_complete,
        "marks_workflow_ready": report.marks_workflow_ready,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": (
            report.mutates_objective_tree_structure
        ),
        "runs_runtime_loop": report.runs_runtime_loop,
        "recursive_execution_started": report.recursive_execution_started,
        "calls_live_provider": report.calls_live_provider,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(
                f"phase1_backbone_checkpoint_may_not_{flag_name}"
            )

    for stage in report.stage_records:
        if not stage.passed:
            blocking_flags.append(f"phase1_backbone_stage_failed:{stage.stage_id}")

        if _stage_has_shortcut_mutation(stage):
            blocking_flags.append(
                f"phase1_backbone_stage_shortcut_mutation:{stage.stage_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentPhase1BackboneIntegrationCheckpointValidation(
        version=OBJECTIVE_AGENT_PHASE1_BACKBONE_INTEGRATION_CHECKPOINT_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )