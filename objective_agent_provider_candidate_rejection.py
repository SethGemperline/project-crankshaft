from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from objective_agent_answer_shaped_artifact import (
    OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED,
    ObjectiveAgentAnswerShapedArtifact,
    validate_answer_shaped_artifact,
)
from objective_agent_provider_candidate_consumption import (
    DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY,
    DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY,
)
from objective_agent_runtime_executor import (
    ObjectiveAgentRuntimeStepHandler,
    make_runtime_step_handler_result,
)


# ============================================================
# PROJECT CRANKSHAFT V5.33.6b
# NORMALIZATION REJECTION RECORD HANDLER
# ============================================================
#
# What this module does:
# - Defines a traceable provider-candidate normalization rejection record.
# - Converts failed/blocked answer-shaped artifact normalization into a
#   rejection record with reason, source refs, and failure class.
# - Stores the rejection record in a safe holder key.
#
# Boundary:
# - Rejection record only.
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


OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION = (
    "v5_33_6b_provider_candidate_normalization_rejection_record"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_KIND = (
    "objective_agent_provider_candidate_normalization_rejection_record"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED = (
    "provider_candidate_normalization_rejected"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_BLOCKED = (
    "provider_candidate_rejection_record_blocked"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_NORMALIZATION = (
    "normalization_failure"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MISSING_ARTIFACT = (
    "missing_answer_shaped_artifact"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_UNSAFE_SOURCE = (
    "unsafe_visible_material_source"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MALFORMED_SHAPE = (
    "malformed_answer_shape"
)

OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_VERSION = (
    "v5_33_6b_provider_candidate_rejection_record_handler"
)
OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_ID = (
    "v5_33_6b_provider_candidate_rejection_record_handler"
)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateRejectionRecord:
    version: str
    built: bool

    rejection_id: str
    rejection_kind: str
    status: str

    failure_class: str = ""
    rejection_reason: str = ""

    source_artifact_id: str = ""
    source_artifact_version: str = ""
    source_artifact_status: str = ""

    source_visible_material_id: str = ""
    source_candidate_material_id: str = ""
    source_review_id: str = ""
    intake_id: str = ""

    provider_result_id: str = ""
    provider_safety_reason: str = ""
    budget_trace_id: str = ""

    artifact_blocking_flags: list[str] = field(default_factory=list)
    artifact_warning_flags: list[str] = field(default_factory=list)

    readiness_visible_blocked_state: bool = True
    normalization_failure_recorded: bool = True
    failed_normalization_not_silent: bool = True
    source_candidate_ref_preserved: bool = True

    # Explicit non-actions.
    creates_answer_shaped_artifact: bool = False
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

    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class ObjectiveAgentProviderCandidateRejectionRecordValidation:
    version: str
    is_valid: bool

    rejection_id: str = ""
    failure_class: str = ""

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _failure_class_from_artifact(
    artifact: Optional[ObjectiveAgentAnswerShapedArtifact],
) -> str:
    if artifact is None:
        return OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MISSING_ARTIFACT

    flags = list(getattr(artifact, "blocking_flags", []) or [])

    unsafe_markers = [
        "may_not_be_trusted_state",
        "may_not_consume_child_answers",
        "may_not_complete_prerequisites",
        "may_not_roll_readiness",
        "may_not_mark_workflow_ready",
    ]

    if any(any(marker in flag for marker in unsafe_markers) for flag in flags):
        return OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_UNSAFE_SOURCE

    malformed_markers = [
        "missing_normalized_answer_text",
        "missing_normalized_answer_summary",
        "requires_visible_material_status",
        "requires_visible_material_flag",
        "requires_v5_32_visible_material",
    ]

    if any(any(marker in flag for marker in malformed_markers) for flag in flags):
        return OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_MALFORMED_SHAPE

    return OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_FAILURE_CLASS_NORMALIZATION


def build_provider_candidate_rejection_record(
    *,
    rejection_id: str,
    artifact: Optional[ObjectiveAgentAnswerShapedArtifact],
    rejection_reason: str = "",
    failure_class: str = "",
    metadata: Optional[dict[str, Any]] = None,
    warning_flags: Optional[list[str]] = None,
    blocking_flags: Optional[list[str]] = None,
) -> ObjectiveAgentProviderCandidateRejectionRecord:
    merged_warning_flags = list(warning_flags or [])
    merged_blocking_flags = list(blocking_flags or [])

    cleaned_rejection_id = _clean_text(rejection_id)

    if not cleaned_rejection_id:
        merged_blocking_flags.append("missing_provider_candidate_rejection_id")

    artifact_validation = validate_answer_shaped_artifact(artifact)

    if artifact is None:
        artifact_blocking_flags = ["missing_answer_shaped_artifact"]
        artifact_warning_flags: list[str] = []
    else:
        artifact_blocking_flags = list(getattr(artifact, "blocking_flags", []) or [])
        artifact_warning_flags = list(getattr(artifact, "warning_flags", []) or [])

    if artifact is not None and artifact.status != OBJECTIVE_AGENT_ANSWER_SHAPED_ARTIFACT_STATUS_BLOCKED:
        merged_blocking_flags.append("rejection_record_requires_blocked_answer_shaped_artifact")

    if artifact is not None and artifact_validation.is_valid:
        merged_blocking_flags.append("rejection_record_may_not_reject_valid_artifact")

    if not artifact_blocking_flags:
        merged_blocking_flags.append("rejection_record_requires_artifact_blocking_flags")

    actual_failure_class = _clean_text(failure_class) or _failure_class_from_artifact(
        artifact
    )

    actual_rejection_reason = (
        _clean_text(rejection_reason)
        or "; ".join(artifact_blocking_flags)
        or "Provider candidate normalization failed."
    )

    built = not merged_blocking_flags

    return ObjectiveAgentProviderCandidateRejectionRecord(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION,
        built=built,
        rejection_id=cleaned_rejection_id or "provider_candidate_rejection_record",
        rejection_kind=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_KIND,
        status=(
            OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED
            if built
            else OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_BLOCKED
        ),
        failure_class=actual_failure_class,
        rejection_reason=actual_rejection_reason,
        source_artifact_id=(
            _clean_text(getattr(artifact, "artifact_id", ""))
            if artifact is not None
            else ""
        ),
        source_artifact_version=(
            _clean_text(getattr(artifact, "version", ""))
            if artifact is not None
            else ""
        ),
        source_artifact_status=(
            _clean_text(getattr(artifact, "status", ""))
            if artifact is not None
            else ""
        ),
        source_visible_material_id=(
            _clean_text(getattr(artifact, "source_visible_material_id", ""))
            if artifact is not None
            else ""
        ),
        source_candidate_material_id=(
            _clean_text(getattr(artifact, "source_candidate_material_id", ""))
            if artifact is not None
            else ""
        ),
        source_review_id=(
            _clean_text(getattr(artifact, "source_review_id", ""))
            if artifact is not None
            else ""
        ),
        intake_id=(
            _clean_text(getattr(artifact, "intake_id", ""))
            if artifact is not None
            else ""
        ),
        provider_result_id=(
            _clean_text(getattr(artifact, "provider_result_id", ""))
            if artifact is not None
            else ""
        ),
        provider_safety_reason=(
            _clean_text(getattr(artifact, "provider_safety_reason", ""))
            if artifact is not None
            else ""
        ),
        budget_trace_id=(
            _clean_text(getattr(artifact, "budget_trace_id", ""))
            if artifact is not None
            else ""
        ),
        artifact_blocking_flags=artifact_blocking_flags,
        artifact_warning_flags=artifact_warning_flags,
        readiness_visible_blocked_state=True,
        normalization_failure_recorded=True,
        failed_normalization_not_silent=True,
        source_candidate_ref_preserved=True,
        message=(
            "Provider candidate normalization rejection record was built."
            if built
            else "Provider candidate normalization rejection record was blocked."
        ),
        warning_flags=[
            *merged_warning_flags,
            *[
                f"answer_shaped_artifact:{flag}"
                for flag in artifact_validation.warning_flags
            ],
        ],
        blocking_flags=merged_blocking_flags,
        metadata=dict(metadata or {}),
    )


def validate_provider_candidate_rejection_record(
    record: Optional[ObjectiveAgentProviderCandidateRejectionRecord],
) -> ObjectiveAgentProviderCandidateRejectionRecordValidation:
    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if record is None:
        return ObjectiveAgentProviderCandidateRejectionRecordValidation(
            version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION,
            is_valid=False,
            blocking_flags=["missing_provider_candidate_rejection_record"],
        )

    if record.version != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION:
        blocking_flags.append("invalid_provider_candidate_rejection_record_version")

    if not _clean_text(record.rejection_id):
        blocking_flags.append("missing_provider_candidate_rejection_id")

    if record.rejection_kind != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_KIND:
        blocking_flags.append("invalid_provider_candidate_rejection_record_kind")

    if record.built:
        if record.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_REJECTED:
            blocking_flags.append("built_rejection_record_must_have_rejected_status")

        if not _clean_text(record.failure_class):
            blocking_flags.append("built_rejection_record_missing_failure_class")

        if not _clean_text(record.rejection_reason):
            blocking_flags.append("built_rejection_record_missing_rejection_reason")

        if not _clean_text(record.source_artifact_id):
            blocking_flags.append("built_rejection_record_missing_source_artifact_id")

        if not record.artifact_blocking_flags:
            blocking_flags.append("built_rejection_record_missing_artifact_blocking_flags")

    if not record.built:
        if record.status != OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_STATUS_BLOCKED:
            blocking_flags.append("blocked_rejection_record_must_have_blocked_status")

    required_true_flags = {
        "readiness_visible_blocked_state": record.readiness_visible_blocked_state,
        "normalization_failure_recorded": record.normalization_failure_recorded,
        "failed_normalization_not_silent": record.failed_normalization_not_silent,
        "source_candidate_ref_preserved": record.source_candidate_ref_preserved,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blocking_flags.append(f"rejection_record_requires_{flag_name}")

    forbidden_true_flags = {
        "creates_answer_shaped_artifact": record.creates_answer_shaped_artifact,
        "creates_child_answer_packet": record.creates_child_answer_packet,
        "consumes_child_answers": record.consumes_child_answers,
        "completes_child_question_prerequisites": record.completes_child_question_prerequisites,
        "rolls_prerequisite_readiness": record.rolls_prerequisite_readiness,
        "builds_uphill_answers": record.builds_uphill_answers,
        "consumes_uphill_answers": record.consumes_uphill_answers,
        "marks_workflow_ready": record.marks_workflow_ready,
        "accepts_provider_output_as_trusted_state": (
            record.accepts_provider_output_as_trusted_state
        ),
        "mutates_trusted_state": record.mutates_trusted_state,
        "mutates_agent_registry": record.mutates_agent_registry,
        "mutates_workflow": record.mutates_workflow,
        "mutates_node_metadata": record.mutates_node_metadata,
        "creates_runtime_tasks": record.creates_runtime_tasks,
        "mutates_runtime_topology": record.mutates_runtime_topology,
        "mutates_objective_tree_structure": record.mutates_objective_tree_structure,
        "recursive_execution_started": record.recursive_execution_started,
        "calls_live_provider": record.calls_live_provider,
        "routes_or_controls_judgment": record.routes_or_controls_judgment,
        "organic_growth_enabled": record.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blocking_flags.append(f"rejection_record_may_not_{flag_name}")

    blocking_flags.extend(record.blocking_flags)
    warning_flags.extend(record.warning_flags)

    return ObjectiveAgentProviderCandidateRejectionRecordValidation(
        version=OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_VERSION,
        is_valid=not blocking_flags,
        rejection_id=record.rejection_id,
        failure_class=record.failure_class,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def make_provider_candidate_rejection_record_handler(
    *,
    holder: dict[str, Any],
    handler_id: str = OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_ID,
    answer_shaped_artifact_holder_key: str = (
        DEFAULT_PROVIDER_CANDIDATE_ANSWER_SHAPED_ARTIFACT_HOLDER_KEY
    ),
    rejection_record_holder_key: str = DEFAULT_PROVIDER_CANDIDATE_REJECTION_RECORD_HOLDER_KEY,
) -> ObjectiveAgentRuntimeStepHandler:
    def _handler(step):
        artifact = holder.get(answer_shaped_artifact_holder_key)

        rejection = build_provider_candidate_rejection_record(
            rejection_id=(
                "provider_candidate_rejection_"
                f"{getattr(artifact, 'artifact_id', 'missing_artifact')}"
            ),
            artifact=artifact,
            metadata={
                "runtime_step_id": getattr(step, "step_id", ""),
                "runtime_step_type": getattr(step, "step_type", ""),
                "handler_id": handler_id,
                "handler_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_VERSION,
                "answer_shaped_artifact_holder_key": answer_shaped_artifact_holder_key,
                "rejection_record_holder_key": rejection_record_holder_key,
            },
        )

        holder[rejection_record_holder_key] = rejection

        validation = validate_provider_candidate_rejection_record(rejection)

        return make_runtime_step_handler_result(
            handler_id=handler_id,
            succeeded=validation.is_valid,
            result_ref=rejection.rejection_id,
            result_summary=rejection.message,
            mutated_agent_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            warning_flags=validation.warning_flags,
            blocking_flags=validation.blocking_flags,
            metadata={
                "handler_version": OBJECTIVE_AGENT_PROVIDER_CANDIDATE_REJECTION_HANDLER_VERSION,
                "answer_shaped_artifact_holder_key": answer_shaped_artifact_holder_key,
                "rejection_record_holder_key": rejection_record_holder_key,
                "rejection_status": rejection.status,
                "failure_class": rejection.failure_class,
                "readiness_visible_blocked_state": (
                    rejection.readiness_visible_blocked_state
                ),
                "normalization_failure_recorded": (
                    rejection.normalization_failure_recorded
                ),
                "failed_normalization_not_silent": (
                    rejection.failed_normalization_not_silent
                ),
                "creates_child_answer_packet": rejection.creates_child_answer_packet,
                "consumes_child_answers": rejection.consumes_child_answers,
                "completes_child_question_prerequisites": (
                    rejection.completes_child_question_prerequisites
                ),
                "rolls_prerequisite_readiness": (
                    rejection.rolls_prerequisite_readiness
                ),
                "marks_workflow_ready": rejection.marks_workflow_ready,
            },
        )

    return _handler