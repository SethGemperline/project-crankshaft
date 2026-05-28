from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


# ============================================================
# PROJECT CRANKSHAFT V5.13.1
# SYNTHESIS QUESTION CALIBRATION PATH
# ============================================================
#
# Purpose:
# - Audit whether a parent synthesis artifact actually requires operator
#   attention.
# - Trace active review items back to the artifact and synthesis packet that
#   produced them.
# - Classify attention demand without expanding review-button machinery.
# - Permit a valid zero-question synthesis outcome when no meaningful blocker,
#   contradiction, clarification, or creative decision exists.
#
# Boundary:
# - Calibration/reporting only.
# - No AI call.
# - No artifact generation.
# - No review-item creation.
# - No question answering.
# - No regeneration.
# - No upward-source write.
# - No parent rebuild.
# - No ObjectiveTree mutation.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No autonomous production/cycle resume.


SYNTHESIS_QUESTION_CALIBRATION_VERSION = (
    "v5_13_1_synthesis_question_calibration_path"
)

SYNTHESIS_ATTENTION_STATUS_ZERO_VALID = "zero_question_valid_outcome"
SYNTHESIS_ATTENTION_STATUS_REVIEW_REQUIRED = "operator_attention_required"

SYNTHESIS_ISSUE_CATEGORY_BLOCKER = "blocker"
SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK = "contradiction_or_risk"
SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION = "creative_decision"
SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION = "clarification"
SYNTHESIS_ISSUE_CATEGORY_OPTIONAL_REFINEMENT = "optional_refinement"

SYNTHESIS_ATTENTION_LEVEL_BLOCKING = "blocking"
SYNTHESIS_ATTENTION_LEVEL_REQUIRED = "operator_required"
SYNTHESIS_ATTENTION_LEVEL_OPTIONAL = "optional"

ACTIVE_REVIEW_STATUSES = {"open", "revision_requested"}
INACTIVE_REVIEW_STATUSES = {"resolved", "deferred", "ignored"}


@dataclass(frozen=True)
class SynthesisQuestionTraceItem:
    review_item_id: str
    source_artifact_id: str
    source_field: str
    prompt: str
    item_type: str
    item_status: str
    issue_category: str
    attention_level: str
    reason: str
    is_active: bool
    classification_note: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class SynthesisQuestionCalibrationReport:
    calibration_version: str
    built: bool
    attention_status: str

    artifact_id: str
    owner_objective_node_id: str
    source_synthesis_packet_id: str
    artifact_title: str

    generated_review_item_count: int
    active_review_item_count: int
    inactive_review_item_count: int

    blocking_count: int
    operator_required_count: int
    optional_refinement_count: int

    category_counts: dict[str, int] = field(default_factory=dict)
    trace_items: list[SynthesisQuestionTraceItem] = field(default_factory=list)

    zero_question_valid_outcome: bool = False
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _text(value: Any) -> str:
    return str(value or "").strip()


def _metadata(value: Any) -> dict[str, Any]:
    raw = getattr(value, "metadata", {})

    if isinstance(raw, dict):
        return raw

    return {}


def _active_status(status: str) -> bool:
    cleaned = _text(status).lower()

    if cleaned in INACTIVE_REVIEW_STATUSES:
        return False

    return cleaned in ACTIVE_REVIEW_STATUSES or not cleaned


def _classify_review_item(item: Any) -> tuple[str, str, str]:
    """
    Return issue_category, attention_level, classification_note.

    V5.13.1 uses conservative deterministic classification. Later synthesis
    quality passes may allow provider-authored issue categories, but this pass
    does not guess optionality for unresolved operator-facing material.
    """

    metadata = _metadata(item)
    explicit_category = _text(metadata.get("v5_13_issue_category"))
    explicit_attention = _text(metadata.get("v5_13_attention_level"))

    valid_categories = {
        SYNTHESIS_ISSUE_CATEGORY_BLOCKER,
        SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK,
        SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION,
        SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION,
        SYNTHESIS_ISSUE_CATEGORY_OPTIONAL_REFINEMENT,
    }
    valid_attention = {
        SYNTHESIS_ATTENTION_LEVEL_BLOCKING,
        SYNTHESIS_ATTENTION_LEVEL_REQUIRED,
        SYNTHESIS_ATTENTION_LEVEL_OPTIONAL,
    }

    if (
        explicit_category in valid_categories
        and explicit_attention in valid_attention
    ):
        return (
            explicit_category,
            explicit_attention,
            "Explicit issue classification supplied in review-item metadata.",
        )

    item_type = _text(getattr(item, "item_type", "")).lower()
    prompt = _text(getattr(item, "prompt", "")).lower()

    if item_type == "conflict_or_risk":
        return (
            SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK,
            SYNTHESIS_ATTENTION_LEVEL_BLOCKING,
            "Conflict/risk review items block clean synthesis approval.",
        )

    if item_type == "revision_request" and (
        prompt.startswith("fill detected gap before final approval:")
        or "detected gap" in prompt
    ):
        return (
            SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION,
            SYNTHESIS_ATTENTION_LEVEL_REQUIRED,
            "Detected gaps require operator clarification before clean approval.",
        )

    if item_type == "revision_request":
        return (
            SYNTHESIS_ISSUE_CATEGORY_BLOCKER,
            SYNTHESIS_ATTENTION_LEVEL_REQUIRED,
            "Required revision remains active operator-attention work.",
        )

    if item_type == "open_question":
        return (
            SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION,
            SYNTHESIS_ATTENTION_LEVEL_REQUIRED,
            "Unresolved synthesis question requires an operator decision.",
        )

    return (
        SYNTHESIS_ISSUE_CATEGORY_OPTIONAL_REFINEMENT,
        SYNTHESIS_ATTENTION_LEVEL_OPTIONAL,
        "Unrecognized review item is treated as non-blocking refinement.",
    )


def build_synthesis_question_calibration_report(
    *,
    artifact: Any,
    review_items: Optional[list[Any]] = None,
) -> SynthesisQuestionCalibrationReport:
    """
    Build a read-only audit of attention demand created by one synthesis artifact.

    A clean artifact with no review items is valid. It represents synthesis
    that did not identify a meaningful reason to interrupt the operator.
    """

    items = list(review_items or [])
    artifact_id = _text(getattr(artifact, "artifact_id", ""))
    owner_node_id = _text(getattr(artifact, "owner_objective_node_id", ""))
    artifact_title = _text(getattr(artifact, "title", ""))
    artifact_metadata = _metadata(artifact)
    source_packet_id = _text(
        artifact_metadata.get("source_synthesis_packet_id", "")
    )

    warning_flags: list[str] = []
    blocking_flags: list[str] = []

    if artifact is None:
        blocking_flags.append("missing_parent_synthesis_artifact")

    if artifact is not None and not artifact_id:
        blocking_flags.append("missing_artifact_id")

    if artifact is not None and not owner_node_id:
        blocking_flags.append("missing_owner_objective_node_id")

    traces: list[SynthesisQuestionTraceItem] = []
    category_counts = {
        SYNTHESIS_ISSUE_CATEGORY_BLOCKER: 0,
        SYNTHESIS_ISSUE_CATEGORY_CONTRADICTION_RISK: 0,
        SYNTHESIS_ISSUE_CATEGORY_CREATIVE_DECISION: 0,
        SYNTHESIS_ISSUE_CATEGORY_CLARIFICATION: 0,
        SYNTHESIS_ISSUE_CATEGORY_OPTIONAL_REFINEMENT: 0,
    }

    active_count = 0
    inactive_count = 0
    blocking_count = 0
    operator_required_count = 0
    optional_count = 0

    for item in items:
        item_status = _text(getattr(item, "status", "open")) or "open"
        is_active = _active_status(item_status)
        issue_category, attention_level, note = _classify_review_item(item)

        trace = SynthesisQuestionTraceItem(
            review_item_id=_text(getattr(item, "review_item_id", "")),
            source_artifact_id=(
                _text(getattr(item, "source_artifact_id", "")) or artifact_id
            ),
            source_field=_text(getattr(item, "source_field", "")),
            prompt=_text(getattr(item, "prompt", "")),
            item_type=_text(getattr(item, "item_type", "")),
            item_status=item_status,
            issue_category=issue_category,
            attention_level=attention_level,
            reason=_text(getattr(item, "reason", "")),
            is_active=is_active,
            classification_note=note,
        )
        traces.append(trace)

        if is_active:
            active_count += 1
            category_counts[issue_category] += 1

            if attention_level == SYNTHESIS_ATTENTION_LEVEL_BLOCKING:
                blocking_count += 1
            elif attention_level == SYNTHESIS_ATTENTION_LEVEL_REQUIRED:
                operator_required_count += 1
            elif attention_level == SYNTHESIS_ATTENTION_LEVEL_OPTIONAL:
                optional_count += 1
        else:
            inactive_count += 1

    zero_question_valid = len(items) == 0 and not blocking_flags

    if zero_question_valid:
        attention_status = SYNTHESIS_ATTENTION_STATUS_ZERO_VALID
        message = (
            "Synthesis produced no meaningful operator-attention items; "
            "zero active questions is a valid outcome."
        )
    else:
        attention_status = SYNTHESIS_ATTENTION_STATUS_REVIEW_REQUIRED
        message = (
            f"Synthesis produced {active_count} active operator-attention "
            f"item(s), including {blocking_count} blocking item(s)."
        )

    if source_packet_id == "":
        warning_flags.append("missing_source_synthesis_packet_trace")

    return SynthesisQuestionCalibrationReport(
        calibration_version=SYNTHESIS_QUESTION_CALIBRATION_VERSION,
        built=not blocking_flags,
        attention_status=attention_status,
        artifact_id=artifact_id,
        owner_objective_node_id=owner_node_id,
        source_synthesis_packet_id=source_packet_id,
        artifact_title=artifact_title,
        generated_review_item_count=len(items),
        active_review_item_count=active_count,
        inactive_review_item_count=inactive_count,
        blocking_count=blocking_count,
        operator_required_count=operator_required_count,
        optional_refinement_count=optional_count,
        category_counts=category_counts,
        trace_items=traces,
        zero_question_valid_outcome=zero_question_valid,
        message=message,
        warning_flags=warning_flags,
        blocking_flags=blocking_flags,
    )


def format_synthesis_question_calibration_summary_line(
    report: Optional[SynthesisQuestionCalibrationReport],
) -> str:
    if report is None:
        return "Question calibration: no report built yet."

    if report.zero_question_valid_outcome:
        return "Question calibration: zero active questions; no material attention demand found."

    return (
        "Question calibration: "
        f"{report.active_review_item_count} active · "
        f"{report.blocking_count} blocking · "
        f"{report.operator_required_count} operator decision/clarification · "
        f"{report.optional_refinement_count} optional"
    )


def format_synthesis_question_calibration_report(
    report: Optional[SynthesisQuestionCalibrationReport],
) -> str:
    lines = [
        "V5.13.1 SYNTHESIS QUESTION CALIBRATION / ATTENTION SUMMARY",
        "==========================================================",
    ]

    if report is None:
        lines.extend(
            [
                "",
                "No synthesis question calibration report has been built yet.",
            ]
        )
        return "\n".join(lines)

    lines.extend(
        [
            "",
            f"Built: {report.built}",
            f"Status: {report.attention_status}",
            f"Message: {report.message}",
            "",
            "QUESTION SOURCE TRACE",
            "---------------------",
            f"Artifact: {report.artifact_title or report.artifact_id}",
            f"Artifact ID: {report.artifact_id}",
            f"Owner Objective Node ID: {report.owner_objective_node_id}",
            (
                f"Source Synthesis Packet ID: "
                f"{report.source_synthesis_packet_id or '(not available)'}"
            ),
            "",
            "ATTENTION COUNTS",
            "----------------",
            f"Generated Review Items: {report.generated_review_item_count}",
            f"Active Review Items: {report.active_review_item_count}",
            f"Inactive Review Items: {report.inactive_review_item_count}",
            f"Blocking: {report.blocking_count}",
            f"Operator Decision / Clarification: {report.operator_required_count}",
            f"Optional Refinement: {report.optional_refinement_count}",
            "",
            "CATEGORY COUNTS",
            "---------------",
        ]
    )

    for category, count in report.category_counts.items():
        lines.append(f"- {category}: {count}")

    lines.extend(["", "TRACE ITEMS", "-----------"])

    if not report.trace_items:
        lines.extend(
            [
                "- none",
                "",
                "ZERO-QUESTION VALID OUTCOME",
                "---------------------------",
                "No meaningful blocker, contradiction, clarification, or "
                "operator-level creative decision was raised by this synthesis pass.",
            ]
        )
    else:
        for trace in report.trace_items:
            lines.extend(
                [
                    f"- [{trace.item_status}] {trace.prompt}",
                    f"  Category: {trace.issue_category}",
                    f"  Attention: {trace.attention_level}",
                    f"  Source Field: {trace.source_field}",
                    f"  Source Artifact ID: {trace.source_artifact_id}",
                    f"  Classification: {trace.classification_note}",
                ]
            )

    lines.extend(
        [
            "",
            f"Warnings: {report.warning_flags or 'none'}",
            f"Blocking Flags: {report.blocking_flags or 'none'}",
            "",
            "BOUNDARY",
            "--------",
            "Calibration only. This report does not create questions, answer "
            "questions, regenerate output, rebuild synthesis, write upward, "
            "or resume Production / Cycle Mode.",
        ]
    )

    return "\n".join(lines)