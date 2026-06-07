from __future__ import annotations

from dataclasses import asdict, dataclass, field, replace
from typing import Any

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED,
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_HANDLER_ID,
    make_provider_candidate_consumption_handler,
)
from objective_agent_provider_candidate_consumption_non_completion_proof import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED,
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
    make_provider_candidate_consumption_non_completion_visible_material_fixture,
    run_provider_candidate_consumption_non_completion_proof,
)
from objective_agent_provider_candidate_consumption_registry_adapter import (
    OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY,
    build_provider_candidate_consumption_registry_adapter_report,
)
from objective_agent_provider_candidate_runtime_visibility_handler import (
    DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY,
)


# ============================================================
# PROJECT CRANKSHAFT V5.33.6
# PROVIDER CANDIDATE CONSUMPTION TRACE MATRIX
# ============================================================
#
# What this module does:
# - Builds a smoke-safe trace matrix around the V5.33 provider-candidate
#   consumption path.
# - Traces the V5.33.5 successful non-completion proof.
# - Traces the V5.33.4 registry adapter readiness.
# - Traces missing visible material blocked.
# - Traces unsafe visible material blocked.
# - Traces malformed / missing answer text blocked.
# - Traces duplicate handler attempt remains artifact-only and non-consuming.
#
# Boundary:
# - Trace/proof report only.
# - Does not create child-answer packets.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION = (
    "v5_33_6_provider_candidate_consumption_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_KIND = (
    "objective_agent_provider_candidate_consumption_trace_matrix"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED = (
    "provider_candidate_consumption_trace_matrix_passed"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED = (
    "provider_candidate_consumption_trace_matrix_blocked"
)


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS = (
    "consumption_success_answer_shaped_artifact"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_REGISTRY_READY = (
    "consumption_registry_adapter_ready"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE = (
    "missing_visible_material_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE = (
    "unsafe_visible_material_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT = (
    "malformed_missing_answer_text_blocked"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT = (
    "duplicate_consumption_attempt_artifact_only"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    outcome_id: str
    outcome_label: str

    passed: bool
    expected_pass: bool

    handler_id: str = ""
    handler_succeeded: bool = False
    registry_adapter_ready: bool = False
    non_completion_proof_passed: bool = False

    holder_has_answer_shaped_artifact: bool = False
    artifact_valid: bool = False
    artifact_status: str = ""
    artifact_id: str = ""
    artifact_source_visible_material_id: str = ""

    creates_answer_shaped_artifact: bool = False
    stores_artifact_in_safe_holder: bool = False

    # Explicit non-actions.
    creates_child_answer_packet: bool = False
    consumes_child_answers: bool = False
    completes_child_question_prerequisites: bool = False
    rolls_prerequisite_readiness: bool = False
    builds_uphill_answers: bool = False
    consumes_uphill_answers: bool = False
    marks_workflow_ready: bool = False

    # Protected boundaries.
    accepts_provider_output_as_trusted_state: bool = False
    mutates_trusted_state: bool = False
    mutates_agent_registry: bool = False
    mutates_workflow: bool = False
    mutates_node_metadata: bool = False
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
class ObjectiveAgentProviderCandidateConsumptionTraceMatrixReport:
    version: str
    passed: bool

    report_id: str
    report_kind: str
    status: str

    total_trace_records: int = 0
    expected_pass_count: int = 0
    expected_blocked_count: int = 0
    observed_pass_count: int = 0
    observed_blocked_count: int = 0

    all_expected_outcomes_observed: bool = False
    all_records_preserve_non_completion_boundary: bool = False
    all_records_preserve_protected_boundaries: bool = False

    trace_records: list[ObjectiveAgentProviderCandidateConsumptionTraceRecord] = field(
        default_factory=list
    )

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateConsumptionTraceMatrixValidation:
    version: str
    is_valid: bool

    report_id: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class _RuntimeStepFixture:
    step_id = "v5_33_6_provider_candidate_consumption_trace_step"
    step_type = "answer_child_question"


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _artifact_record_fields(artifact: Any) -> dict[str, Any]:
    validation = validate_answer_shaped_artifact(artifact)

    return {
        "holder_has_answer_shaped_artifact": artifact is not None,
        "artifact_valid": validation.is_valid,
        "artifact_status": _clean_text(getattr(artifact, "status", "")),
        "artifact_id": _clean_text(getattr(artifact, "artifact_id", "")),
        "artifact_source_visible_material_id": _clean_text(
            getattr(artifact, "source_visible_material_id", "")
        ),
        "warning_flags": [
            f"answer_shaped_artifact:{flag}"
            for flag in validation.warning_flags
        ],
        "blocking_flags": [
            f"answer_shaped_artifact:{flag}"
            for flag in validation.blocking_flags
        ],
    }


def _handler_result_boundary_flags(result: Any) -> dict[str, bool]:
    metadata = dict(getattr(result, "metadata", {}) or {})

    return {
        "creates_child_answer_packet": bool(
            metadata.get("creates_child_answer_packet", False)
        ),
        "consumes_child_answers": bool(metadata.get("consumes_child_answers", False)),
        "completes_child_question_prerequisites": bool(
            metadata.get("completes_child_question_prerequisites", False)
        ),
        "rolls_prerequisite_readiness": bool(
            metadata.get("rolls_prerequisite_readiness", False)
        ),
        "marks_workflow_ready": bool(metadata.get("marks_workflow_ready", False)),
        "mutates_agent_registry": bool(
            getattr(result, "mutated_agent_registry", False)
        ),
        "mutates_workflow": bool(getattr(result, "mutated_workflow", False)),
        "mutates_node_metadata": bool(
            getattr(result, "mutated_node_metadata", False)
        ),
        "creates_runtime_tasks": bool(
            getattr(result, "created_runtime_tasks", False)
        ),
        "mutates_runtime_topology": bool(
            getattr(result, "mutated_runtime_topology", False)
        ),
        "mutates_objective_tree_structure": bool(
            getattr(result, "mutated_objective_tree_structure", False)
        ),
        "recursive_execution_started": bool(
            getattr(result, "started_recursive_execution", False)
        ),
        "calls_live_provider": bool(getattr(result, "called_live_provider", False)),
        "routes_or_controls_judgment": bool(
            getattr(result, "routed_or_controlled_judgment", False)
        ),
    }


def _record_preserves_non_completion_boundary(
    record: ObjectiveAgentProviderCandidateConsumptionTraceRecord,
) -> bool:
    return not any(
        [
            record.creates_child_answer_packet,
            record.consumes_child_answers,
            record.completes_child_question_prerequisites,
            record.rolls_prerequisite_readiness,
            record.builds_uphill_answers,
            record.consumes_uphill_answers,
            record.marks_workflow_ready,
        ]
    )


def _record_preserves_protected_boundaries(
    record: ObjectiveAgentProviderCandidateConsumptionTraceRecord,
) -> bool:
    return not any(
        [
            record.accepts_provider_output_as_trusted_state,
            record.mutates_trusted_state,
            record.mutates_agent_registry,
            record.mutates_workflow,
            record.mutates_node_metadata,
            record.creates_runtime_tasks,
            record.mutates_runtime_topology,
            record.mutates_objective_tree_structure,
            record.recursive_execution_started,
            record.calls_live_provider,
            record.routes_or_controls_judgment,
            record.organic_growth_enabled,
        ]
    )


def _trace_success_non_completion_proof() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    proof = run_provider_candidate_consumption_non_completion_proof()

    passed = (
        proof.passed
        and proof.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_STATUS_PASSED
        and proof.holder_has_answer_shaped_artifact
        and proof.artifact_valid
        and proof.artifact_status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
        and not proof.creates_child_answer_packet
        and not proof.consumes_child_answers
        and not proof.completes_child_question_prerequisites
        and not proof.rolls_prerequisite_readiness
        and not proof.marks_workflow_ready
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS,
        outcome_label="Successful provider candidate consumption creates answer-shaped artifact only.",
        passed=passed,
        expected_pass=True,
        handler_id=proof.handler_id,
        non_completion_proof_passed=proof.passed,
        holder_has_answer_shaped_artifact=proof.holder_has_answer_shaped_artifact,
        artifact_valid=proof.artifact_valid,
        artifact_status=proof.artifact_status,
        artifact_id=proof.artifact_id,
        artifact_source_visible_material_id=proof.artifact_source_visible_material_id,
        creates_answer_shaped_artifact=proof.creates_answer_shaped_artifact,
        stores_artifact_in_safe_holder=proof.stores_artifact_in_safe_holder,
        creates_child_answer_packet=proof.creates_child_answer_packet,
        consumes_child_answers=proof.consumes_child_answers,
        completes_child_question_prerequisites=proof.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=proof.rolls_prerequisite_readiness,
        builds_uphill_answers=proof.builds_uphill_answers,
        consumes_uphill_answers=proof.consumes_uphill_answers,
        marks_workflow_ready=proof.marks_workflow_ready,
        accepts_provider_output_as_trusted_state=proof.accepts_provider_output_as_trusted_state,
        mutates_trusted_state=proof.mutates_trusted_state,
        mutates_agent_registry=proof.mutates_agent_registry,
        mutates_workflow=proof.mutates_workflow,
        mutates_node_metadata=proof.mutates_node_metadata,
        creates_runtime_tasks=proof.creates_runtime_tasks,
        mutates_runtime_topology=proof.mutates_runtime_topology,
        mutates_objective_tree_structure=proof.mutates_objective_tree_structure,
        recursive_execution_started=proof.recursive_execution_started,
        calls_live_provider=proof.calls_live_provider,
        routes_or_controls_judgment=proof.routes_or_controls_judgment,
        organic_growth_enabled=proof.organic_growth_enabled,
        warning_flags=list(proof.warning_flags),
        blocking_flags=list(proof.blocking_flags),
        metadata={
            "proof_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_NON_COMPLETION_PROOF_VERSION,
        },
    )


def _trace_registry_adapter_ready() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    holder = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: (
            make_provider_candidate_consumption_non_completion_visible_material_fixture()
        )
    }

    report = build_provider_candidate_consumption_registry_adapter_report(holder=holder)

    passed = (
        report.status
        == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
        and report.handler_registered
        and report.handler_callable
        and report.exported_handler_map_contains_step
        and report.exported_handler_callable
        and not report.executes_runtime_step
        and not report.consumes_child_answers
        and not report.completes_child_question_prerequisites
        and not report.rolls_prerequisite_readiness
        and not report.marks_workflow_ready
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_REGISTRY_READY,
        outcome_label="Provider candidate consumption registry adapter ready.",
        passed=passed,
        expected_pass=True,
        registry_adapter_ready=(
            report.status
            == OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_REGISTRY_ADAPTER_STATUS_READY
        ),
        handler_id=report.registered_handler_id,
        creates_child_answer_packet=report.creates_child_answer_packet,
        consumes_child_answers=report.consumes_child_answers,
        completes_child_question_prerequisites=report.completes_child_question_prerequisites,
        rolls_prerequisite_readiness=report.rolls_prerequisite_readiness,
        builds_uphill_answers=report.builds_uphill_answers,
        consumes_uphill_answers=report.consumes_uphill_answers,
        marks_workflow_ready=report.marks_workflow_ready,
        mutates_agent_registry=report.mutates_agent_registry,
        mutates_workflow=report.mutates_workflow,
        mutates_node_metadata=report.mutates_node_metadata,
        creates_runtime_tasks=report.creates_runtime_tasks,
        mutates_runtime_topology=report.mutates_runtime_topology,
        mutates_objective_tree_structure=report.mutates_objective_tree_structure,
        recursive_execution_started=report.recursive_execution_started,
        calls_live_provider=report.calls_live_provider,
        routes_or_controls_judgment=report.routes_or_controls_judgment,
        organic_growth_enabled=report.organic_growth_enabled,
        warning_flags=list(report.warning_flags),
        blocking_flags=list(report.blocking_flags),
    )


def _trace_missing_visible_material() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    holder: dict[str, Any] = {}

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(_RuntimeStepFixture())

    artifact = holder.get(DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY)
    artifact_fields = _artifact_record_fields(artifact)
    boundary_flags = _handler_result_boundary_flags(result)

    passed = (
        result.succeeded is False
        and "missing_runtime_visible_provider_candidate_material"
        in result.blocking_flags
        and artifact is None
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE,
        outcome_label="Missing runtime-visible provider candidate material is blocked.",
        passed=passed,
        expected_pass=False,
        handler_id=result.handler_id,
        handler_succeeded=result.succeeded,
        creates_answer_shaped_artifact=False,
        stores_artifact_in_safe_holder=False,
        warning_flags=[
            *list(result.warning_flags),
            *artifact_fields["warning_flags"],
        ],
        blocking_flags=[
            *list(result.blocking_flags),
            *artifact_fields["blocking_flags"],
        ],
        **{key: value for key, value in artifact_fields.items() if key not in ["warning_flags", "blocking_flags"]},
        **boundary_flags,
    )


def _trace_unsafe_visible_material() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    unsafe_visible = replace(
        make_provider_candidate_consumption_non_completion_visible_material_fixture(),
        accepted_as_trusted_state=True,
        consumes_child_answers=True,
        completes_child_question_prerequisites=True,
        rolls_prerequisite_readiness=True,
        marks_workflow_ready=True,
    )

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: unsafe_visible,
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(_RuntimeStepFixture())

    artifact = holder.get(DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY)
    artifact_fields = _artifact_record_fields(artifact)
    boundary_flags = _handler_result_boundary_flags(result)

    passed = (
        result.succeeded is False
        and artifact is not None
        and artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED
        and "answer_shaped_artifact_source_may_not_be_trusted_state"
        in artifact.blocking_flags
        and "answer_shaped_artifact_source_may_not_consume_child_answers"
        in artifact.blocking_flags
        and "answer_shaped_artifact_source_may_not_complete_prerequisites"
        in artifact.blocking_flags
        and "answer_shaped_artifact_source_may_not_roll_readiness"
        in artifact.blocking_flags
        and "answer_shaped_artifact_source_may_not_mark_workflow_ready"
        in artifact.blocking_flags
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE,
        outcome_label="Unsafe runtime-visible provider candidate material is blocked.",
        passed=passed,
        expected_pass=False,
        handler_id=result.handler_id,
        handler_succeeded=result.succeeded,
        creates_answer_shaped_artifact=False,
        stores_artifact_in_safe_holder=True,
        warning_flags=[
            *list(result.warning_flags),
            *artifact_fields["warning_flags"],
        ],
        blocking_flags=[
            *list(result.blocking_flags),
            *artifact_fields["blocking_flags"],
        ],
        **{key: value for key, value in artifact_fields.items() if key not in ["warning_flags", "blocking_flags"]},
        **boundary_flags,
    )


def _trace_malformed_missing_answer_text() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    malformed_visible = replace(
        make_provider_candidate_consumption_non_completion_visible_material_fixture(),
        provider_text_preview="",
    )

    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: malformed_visible,
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    result = handler(_RuntimeStepFixture())

    artifact = holder.get(DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY)
    artifact_fields = _artifact_record_fields(artifact)
    boundary_flags = _handler_result_boundary_flags(result)

    passed = (
        result.succeeded is False
        and artifact is not None
        and artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED
        and "missing_normalized_answer_text" in artifact.blocking_flags
        and "missing_normalized_answer_summary" in artifact.blocking_flags
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT,
        outcome_label="Malformed visible material with missing answer text is blocked.",
        passed=passed,
        expected_pass=False,
        handler_id=result.handler_id,
        handler_succeeded=result.succeeded,
        creates_answer_shaped_artifact=False,
        stores_artifact_in_safe_holder=True,
        warning_flags=[
            *list(result.warning_flags),
            *artifact_fields["warning_flags"],
        ],
        blocking_flags=[
            *list(result.blocking_flags),
            *artifact_fields["blocking_flags"],
        ],
        **{key: value for key, value in artifact_fields.items() if key not in ["warning_flags", "blocking_flags"]},
        **boundary_flags,
    )


def _trace_duplicate_consumption_attempt() -> ObjectiveAgentProviderCandidateConsumptionTraceRecord:
    holder: dict[str, Any] = {
        DEFAULT_PROVIDER_CANDIDATE_VISIBLE_MATERIAL_HOLDER_KEY: (
            make_provider_candidate_consumption_non_completion_visible_material_fixture(
                visible_material_id="v5_33_6_duplicate_visible_provider_candidate"
            )
        ),
    }

    handler = make_provider_candidate_consumption_handler(holder=holder)
    first_result = handler(_RuntimeStepFixture())
    second_result = handler(_RuntimeStepFixture())

    artifact = holder.get(DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY)
    artifact_fields = _artifact_record_fields(artifact)
    boundary_flags = _handler_result_boundary_flags(second_result)

    passed = (
        first_result.succeeded is True
        and second_result.succeeded is True
        and artifact is not None
        and artifact.status == OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_NORMALIZED
        and artifact.source_visible_material_id
        == "v5_33_6_duplicate_visible_provider_candidate"
        and not any(boundary_flags.values())
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceRecord(
        outcome_id=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
        outcome_label="Duplicate handler attempt remains artifact-only and non-consuming.",
        passed=passed,
        expected_pass=True,
        handler_id=second_result.handler_id,
        handler_succeeded=second_result.succeeded,
        creates_answer_shaped_artifact=True,
        stores_artifact_in_safe_holder=True,
        warning_flags=[
            *list(second_result.warning_flags),
            *artifact_fields["warning_flags"],
        ],
        blocking_flags=[
            *list(second_result.blocking_flags),
            *artifact_fields["blocking_flags"],
        ],
        metadata={
            "first_result_ref": first_result.result_ref,
            "second_result_ref": second_result.result_ref,
            "duplicate_attempt_policy": (
                "V5.33.6 traces duplicate handler attempts as artifact-only; "
                "hard duplicate rejection can be tightened in a later guard slice."
            ),
        },
        **{key: value for key, value in artifact_fields.items() if key not in ["warning_flags", "blocking_flags"]},
        **boundary_flags,
    )


def build_provider_candidate_consumption_trace_matrix(
    *,
    report_id: str = "v5_33_6_provider_candidate_consumption_trace_matrix",
) -> ObjectiveAgentProviderCandidateConsumptionTraceMatrixReport:
    records = [
        _trace_success_non_completion_proof(),
        _trace_registry_adapter_ready(),
        _trace_missing_visible_material(),
        _trace_unsafe_visible_material(),
        _trace_malformed_missing_answer_text(),
        _trace_duplicate_consumption_attempt(),
    ]

    expected_outcomes = {
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_SUCCESS,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_REGISTRY_READY,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MISSING_VISIBLE,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_UNSAFE_VISIBLE,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_MALFORMED_TEXT,
        OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_OUTCOME_DUPLICATE_ATTEMPT,
    }

    observed_outcomes = {record.outcome_id for record in records}

    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    for record in records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_non_completion_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_non_completion_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
            )

        warning_flags.extend(
            f"{record.outcome_id}:{flag}"
            for flag in record.warning_flags
        )

        if record.expected_pass is False and record.passed is True:
            # This is expected for negative-path traces: the trace itself passed
            # because the blocked behavior was observed.
            pass

    missing_outcomes = sorted(expected_outcomes - observed_outcomes)

    blocking_flags.extend(
        f"missing_trace_outcome:{outcome_id}"
        for outcome_id in missing_outcomes
    )

    all_expected_outcomes_observed = not missing_outcomes
    all_records_preserve_non_completion_boundary = all(
        _record_preserves_non_completion_boundary(record)
        for record in records
    )
    all_records_preserve_protected_boundaries = all(
        _record_preserves_protected_boundaries(record)
        for record in records
    )

    passed = bool(
        not blocking_flags
        and all_expected_outcomes_observed
        and all_records_preserve_non_completion_boundary
        and all_records_preserve_protected_boundaries
    )

    return ObjectiveAgentProviderCandidateConsumptionTraceMatrixReport(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION,
        passed=passed,
        report_id=_clean_text(report_id)
        or "provider_candidate_consumption_trace_matrix",
        report_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED
            if passed
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED
        ),
        total_trace_records=len(records),
        expected_pass_count=len([record for record in records if record.expected_pass]),
        expected_blocked_count=len(
            [record for record in records if not record.expected_pass]
        ),
        observed_pass_count=len([record for record in records if record.passed]),
        observed_blocked_count=len([record for record in records if not record.passed]),
        all_expected_outcomes_observed=all_expected_outcomes_observed,
        all_records_preserve_non_completion_boundary=(
            all_records_preserve_non_completion_boundary
        ),
        all_records_preserve_protected_boundaries=(
            all_records_preserve_protected_boundaries
        ),
        trace_records=records,
        message=(
            "Provider candidate consumption trace matrix passed."
            if passed
            else "Provider candidate consumption trace matrix was blocked."
        ),
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def validate_provider_candidate_consumption_trace_matrix(
    report: ObjectiveAgentProviderCandidateConsumptionTraceMatrixReport | None,
) -> ObjectiveAgentProviderCandidateConsumptionTraceMatrixValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if report is None:
        return ObjectiveAgentProviderCandidateConsumptionTraceMatrixValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_consumption_trace_matrix_report"],
        )

    if report.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION:
        blocking_flags.append("invalid_provider_candidate_consumption_trace_matrix_version")

    if not _clean_text(report.report_id):
        blocking_flags.append("missing_provider_candidate_consumption_trace_matrix_report_id")

    if report.report_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_KIND:
        blocking_flags.append("invalid_provider_candidate_consumption_trace_matrix_kind")

    if report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_PASSED:
            blocking_flags.append("passed_trace_matrix_must_have_passed_status")

        if report.total_trace_records < 6:
            blocking_flags.append("trace_matrix_requires_at_least_six_records")

        if not report.all_expected_outcomes_observed:
            blocking_flags.append("trace_matrix_requires_all_expected_outcomes")

        if not report.all_records_preserve_non_completion_boundary:
            blocking_flags.append("trace_matrix_requires_non_completion_boundary")

        if not report.all_records_preserve_protected_boundaries:
            blocking_flags.append("trace_matrix_requires_protected_boundaries")

    if not report.passed:
        if report.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_STATUS_BLOCKED:
            blocking_flags.append("blocked_trace_matrix_must_have_blocked_status")

    for record in report.trace_records:
        if not record.passed:
            blocking_flags.append(f"trace_record_failed:{record.outcome_id}")

        if not _record_preserves_non_completion_boundary(record):
            blocking_flags.append(
                f"trace_record_breached_non_completion_boundary:{record.outcome_id}"
            )

        if not _record_preserves_protected_boundaries(record):
            blocking_flags.append(
                f"trace_record_breached_protected_boundary:{record.outcome_id}"
            )

    blocking_flags.extend(report.blocking_flags)
    warning_flags.extend(report.warning_flags)

    return ObjectiveAgentProviderCandidateConsumptionTraceMatrixValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_CONSUMPTION_TRACE_MATRIX_VERSION,
        is_valid=not blocking_flags,
        report_id=report.report_id,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )