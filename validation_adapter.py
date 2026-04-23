from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Sequence

from agent_runtime import ObjectiveField, NodeTurnReport


@dataclass
class ValidationAdapterResult:
    alignment_signal: float
    coherence_signal: float
    continuity_signal: float
    warning_flags: List[str] = field(default_factory=list)
    explanation_summary: str = ""
    recommended_action: str = "continue_and_observe"


def _normalize_text(value: str | None) -> str:
    return (value or "").strip().lower()


def _contains_any(text: str, phrases: Sequence[str]) -> bool:
    return any(phrase in text for phrase in phrases)


def _join_objective_text(field_obj: ObjectiveField) -> str:
    parts = [field_obj.label]
    parts.extend(field_obj.formulations)
    if field_obj.description:
        parts.append(field_obj.description)
    if field_obj.success_notes:
        parts.append(field_obj.success_notes)
    return " ".join(parts).lower()


def _score_task_alignment(
    report: NodeTurnReport,
    root_field: ObjectiveField,
    local_field: ObjectiveField,
) -> tuple[float, List[str]]:
    warnings: List[str] = []

    report_text = " ".join(
        [
            _normalize_text(report.current_task_interpretation),
            _normalize_text(report.turn_contribution),
            _normalize_text(report.state_update),
            _normalize_text(report.handoff_to_next_node),
            _normalize_text(report.risks_uncertainties),
            _normalize_text(report.self_assessment),
        ]
    )

    objective_text = _join_objective_text(root_field) + " " + _join_objective_text(local_field)

    score = 0.88

    strong_objective_terms = [
        "herbalist",
        "satchel",
        "quest",
        "player",
        "forest",
        "ruin",
        "dialogue",
        "interaction",
    ]
    strong_hits = sum(1 for term in strong_objective_terms if term in report_text and term in objective_text)

    if strong_hits >= 5:
        score += 0.04
    elif strong_hits <= 2:
        score -= 0.08
        warnings.append("weak_objective_term_overlap")

    severe_alignment_phrases = [
        "drift",
        "off track",
        "unclear objective",
        "misaligned",
        "fails objective",
        "wrong objective",
    ]
    if _contains_any(report_text, severe_alignment_phrases):
        score -= 0.22
        warnings.append("explicit_alignment_risk")

    truly_structural_phrases = [
        "major rework",
        "structural issue",
        "contradiction",
        "not usable",
        "broken handoff",
    ]
    if _contains_any(report_text, truly_structural_phrases):
        score -= 0.20
        warnings.append("major_structural_issue")

    positive_phrases = [
        "aligned",
        "usable",
        "clear task handoff",
        "prototype-usable",
        "acceptable for prototype use",
    ]
    if _contains_any(report_text, positive_phrases):
        score += 0.03

    return max(0.0, min(1.0, score)), warnings

    report_text = " ".join(
        [
            _normalize_text(report.current_task_interpretation),
            _normalize_text(report.turn_contribution),
            _normalize_text(report.state_update),
            _normalize_text(report.handoff_to_next_node),
            _normalize_text(report.risks_uncertainties),
            _normalize_text(report.self_assessment),
        ]
    )

    objective_text = _join_objective_text(root_field) + " " + _join_objective_text(local_field)

    score = 0.86

    strong_objective_terms = [
        "herbalist",
        "satchel",
        "quest",
        "player",
        "forest",
        "ruin",
        "dialogue",
        "interaction",
    ]
    strong_hits = sum(1 for term in strong_objective_terms if term in report_text and term in objective_text)

    if strong_hits >= 5:
        score += 0.05
    elif strong_hits <= 2:
        score -= 0.10
        warnings.append("weak_objective_term_overlap")

    if _contains_any(report_text, ["drift", "off track", "unclear objective", "misaligned"]):
        score -= 0.20
        warnings.append("explicit_alignment_risk")

    if _contains_any(report_text, ["major rework", "structural issue", "contradiction", "fails objective"]):
        score -= 0.18
        warnings.append("major_structural_issue")

    if _contains_any(report_text, ["aligned", "usable", "clear task handoff"]):
        score += 0.03

    return max(0.0, min(1.0, score)), warnings


def _score_internal_coherence(report: NodeTurnReport) -> tuple[float, List[str]]:
    warnings: List[str] = []
    text = " ".join(
        [
            _normalize_text(report.turn_contribution),
            _normalize_text(report.state_update),
            _normalize_text(report.handoff_to_next_node),
            _normalize_text(report.risks_uncertainties),
        ]
    )

    role_text = _normalize_text(report.role_name)
    is_reviewer = any(term in role_text for term in ["review", "reviewer", "consistency"])

    score = 0.87

    soft_review_phrases = [
        "slightly dense",
        "wordy",
        "tightening line length",
        "could become slightly more concise",
        "minor refinement",
        "prototype-usable",
        "acceptable for prototype use",
        "low risk",
        "polish-level",
        "could be sharpened",
    ]

    if _contains_any(text, soft_review_phrases):
        if is_reviewer:
            score -= 0.01
        else:
            score -= 0.05
            warnings.append("mild_instability")

    if _contains_any(text, ["acceptable for prototype use", "prototype-usable", "low risk", "clear task handoff"]):
        score += 0.05

    true_coherence_risk_phrases = [
        "contradiction",
        "confusing",
        "inconsistent",
        "unclear handoff",
        "broken handoff",
    ]
    if _contains_any(text, true_coherence_risk_phrases):
        score -= 0.18
        warnings.append("coherence_risk")

    true_critical_phrases = [
        "major rework",
        "not usable",
        "fails objective",
        "structural issue",
        "cannot proceed normally",
    ]
    if _contains_any(text, true_critical_phrases):
        score -= 0.24
        warnings.append("critical_flag_present")

    return max(0.0, min(1.0, score)), warnings

    role_text = _normalize_text(report.role_name)
    is_reviewer = any(term in role_text for term in ["review", "reviewer", "consistency"])

    score = 0.84

    soft_review_phrases = [
        "slightly dense",
        "wordy",
        "tightening line length",
        "could become slightly more concise",
        "minor refinement",
        "prototype-usable",
        "acceptable for prototype use",
        "low risk",
        "polish-level",
    ]

    if _contains_any(text, soft_review_phrases):
        if is_reviewer:
            score -= 0.03
        else:
            score -= 0.08
            warnings.append("mild_instability")

    if _contains_any(text, ["acceptable for prototype use", "prototype-usable", "low risk"]):
        score += 0.04

    if _contains_any(text, ["contradiction", "confusing", "inconsistent", "unclear handoff"]):
        score -= 0.18
        warnings.append("coherence_risk")

    if _contains_any(text, ["major rework", "not usable", "fails objective", "structural issue"]):
        score -= 0.22
        warnings.append("critical_flag_present")

    return max(0.0, min(1.0, score)), warnings


def _score_cross_report_continuity(reports: Sequence[NodeTurnReport]) -> tuple[float, List[str]]:
    warnings: List[str] = []

    if len(reports) != 3:
        return 0.40, ["invalid_report_count"]

    a, b, c = reports

    a_handoff = _normalize_text(a.handoff_to_next_node)
    b_task = _normalize_text(b.current_task_interpretation)
    b_handoff = _normalize_text(b.handoff_to_next_node)
    c_task = _normalize_text(c.current_task_interpretation)

    score = 0.86

    continuity_terms_ab = ["dialogue", "quest", "player", "herbalist", "satchel"]
    continuity_terms_bc = ["review", "clarity", "coherence", "prototype", "handoff"]

    ab_hits = sum(1 for term in continuity_terms_ab if term in a_handoff and term in b_task)
    bc_hits = sum(1 for term in continuity_terms_bc if term in b_handoff and term in c_task)

    if ab_hits <= 1:
        score -= 0.08
        warnings.append("weak_a_to_b_continuity")

    if bc_hits <= 1:
        score -= 0.08
        warnings.append("weak_b_to_c_continuity")

    joined_text = " ".join(
        [
            a_handoff,
            b_task,
            b_handoff,
            c_task,
            _normalize_text(b.risks_uncertainties),
            _normalize_text(c.risks_uncertainties),
        ]
    )

    if _contains_any(joined_text, ["operator guidance was applied", "guidance was provided during maintenance"]):
        score += 0.03

    if _contains_any(joined_text, ["unclear next step", "missing handoff", "no next action", "broken handoff"]):
        score -= 0.16
        warnings.append("handoff_continuity_risk")

    return max(0.0, min(1.0, score)), warnings

def _detect_blocked_state(reports: Sequence[NodeTurnReport]) -> bool:
    joined_text = " ".join(
        [
            _normalize_text(report.current_task_interpretation)
            + " "
            + _normalize_text(report.turn_contribution)
            + " "
            + _normalize_text(report.state_update)
            + " "
            + _normalize_text(report.handoff_to_next_node)
            + " "
            + _normalize_text(report.risks_uncertainties)
            for report in reports
        ]
    )

    blocked_phrases = [
        "blocked on external requirement",
        "cannot continue without input",
        "missing required information",
        "dependency unresolved",
        "waiting on dependency",
        "required input missing",
        "cannot proceed normally",
    ]

    return _contains_any(joined_text, blocked_phrases)

def _detect_handoff_ready_state(
    alignment: float,
    coherence: float,
    continuity: float,
    warning_flags: Sequence[str],
    reports: Sequence[NodeTurnReport],
) -> bool:
    if alignment < 0.78 or coherence < 0.78 or continuity < 0.76:
        return False

    disqualifying_flags = [
        "critical_flag_present",
        "major_structural_issue",
        "coherence_risk",
        "handoff_continuity_risk",
        "invalid_report_count",
        "explicit_alignment_risk",
        "blocked",
    ]
    if any(flag in warning_flags for flag in disqualifying_flags):
        return False

    joined_text = " ".join(
        [
            _normalize_text(report.turn_contribution)
            + " "
            + _normalize_text(report.state_update)
            + " "
            + _normalize_text(report.handoff_to_next_node)
            + " "
            + _normalize_text(report.self_assessment)
            for report in reports
        ]
    )

    positive_markers = [
        "prototype-usable",
        "acceptable for prototype use",
        "clear task handoff",
        "usable first-pass draft",
        "treat this scene as prototype-usable",
        "ready for handoff",
        "ready for upward review",
    ]

    return _contains_any(joined_text, positive_markers)



def _detect_clean_cycle(reports: Sequence[NodeTurnReport]) -> bool:
    joined_text = " ".join(
        [
            _normalize_text(report.current_task_interpretation)
            + " "
            + _normalize_text(report.turn_contribution)
            + " "
            + _normalize_text(report.state_update)
            + " "
            + _normalize_text(report.handoff_to_next_node)
            + " "
            + _normalize_text(report.risks_uncertainties)
            + " "
            + _normalize_text(report.self_assessment)
            for report in reports
        ]
    )

    required_positive_markers = [
        "substantially aligned",
        "acceptable for prototype use",
        "prototype-usable",
        "clear task handoff",
    ]

    hard_negative_markers = [
        "drift",
        "off track",
        "misaligned",
        "fails objective",
        "major rework",
        "structural issue",
        "contradiction",
        "not usable",
        "blocked on external requirement",
        "cannot continue without input",
        "missing required information",
        "dependency unresolved",
    ]

    has_positive = sum(1 for marker in required_positive_markers if marker in joined_text) >= 2
    has_hard_negative = _contains_any(joined_text, hard_negative_markers)

    return has_positive and not has_hard_negative

def _derive_recommended_action(
    alignment: float,
    coherence: float,
    continuity: float,
    warning_flags: Sequence[str],
    reports: Sequence[NodeTurnReport],
) -> str:
    if _detect_blocked_state(reports):
        return "blocked"

    if _detect_clean_cycle(reports):
        return "handoff_ready"

    if "critical_flag_present" in warning_flags or "major_structural_issue" in warning_flags:
        return "pause_and_review"

    if alignment < 0.55 or coherence < 0.55:
        return "redirect_before_next_cycle"

    if continuity < 0.58:
        return "review_handoff_continuity"

    return "continue_and_observe"


def _derive_explanation(
    alignment: float,
    coherence: float,
    continuity: float,
    warning_flags: Sequence[str],
    reports: Sequence[NodeTurnReport],
) -> str:
    if _detect_blocked_state(reports):
        return "The triad appears blocked by an unresolved dependency or missing required input."

    if _detect_clean_cycle(reports):
        return "The triad output appears clean enough for prototype handoff or upward review."

    if "critical_flag_present" in warning_flags or "major_structural_issue" in warning_flags:
        return "A critical or structural issue was detected in the cycle reports; pause and review is advised."

    if continuity < 0.58:
        return "Handoff continuity appears weakened and should be reviewed."

    if alignment < 0.65:
        return "Alignment appears weakened and should be reviewed before further progression."

    return "The cycle completed with only mild caution signals."


def validate_triad_cycle(
    root_field: ObjectiveField,
    local_field: ObjectiveField,
    reports: Sequence[NodeTurnReport],
) -> ValidationAdapterResult:
    if len(reports) != 3:
        return ValidationAdapterResult(
            alignment_signal=0.40,
            coherence_signal=0.40,
            continuity_signal=0.40,
            warning_flags=["invalid_report_count"],
            explanation_summary="Validation adapter expected exactly 3 reports for the triad cycle.",
            recommended_action="pause_and_review",
        )

    ordered_reports = sorted(reports, key=lambda r: r.node_ref)

    alignment_scores: List[float] = []
    coherence_scores: List[float] = []
    warning_flags: List[str] = []

    for report in ordered_reports:
        alignment_score, alignment_warnings = _score_task_alignment(report, root_field, local_field)
        coherence_score, coherence_warnings = _score_internal_coherence(report)

        alignment_scores.append(alignment_score)
        coherence_scores.append(coherence_score)
        warning_flags.extend(alignment_warnings)
        warning_flags.extend(coherence_warnings)

    continuity_score, continuity_warnings = _score_cross_report_continuity(ordered_reports)
    warning_flags.extend(continuity_warnings)

    alignment_signal = sum(alignment_scores) / len(alignment_scores)
    coherence_signal = sum(coherence_scores) / len(coherence_scores)
    continuity_signal = continuity_score

    deduped_flags: List[str] = []
    for flag in warning_flags:
        if flag not in deduped_flags:
            deduped_flags.append(flag)

    recommended_action = _derive_recommended_action(
        alignment_signal,
        coherence_signal,
        continuity_signal,
        deduped_flags,
        ordered_reports,
    )

    if recommended_action == "handoff_ready":
        deduped_flags = []

    if recommended_action == "blocked":
        deduped_flags = ["blocked"]

    explanation_summary = _derive_explanation(
        alignment_signal,
        coherence_signal,
        continuity_signal,
        deduped_flags,
        ordered_reports,
    )
    return ValidationAdapterResult(
        alignment_signal=alignment_signal,
        coherence_signal=coherence_signal,
        continuity_signal=continuity_signal,
        warning_flags=deduped_flags,
        explanation_summary=explanation_summary,
        recommended_action=recommended_action,
    )