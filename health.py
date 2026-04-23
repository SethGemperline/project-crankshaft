from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, List, Optional


class HealthState(str, Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    PINK = "PINK"
    RED = "RED"
    PAUSED = "PAUSED"
    BLOCKED = "BLOCKED"
    HANDOFF_READY = "HANDOFF_READY"


@dataclass
class HealthSignals:
    """
    V1 simulated health inputs.

    These are placeholder orchestration-side signals, not final engine truth.
    Each value should be between 0.0 and 1.0 where higher is healthier,
    except repeated_yellow_count and critical_flags_count.
    """
    alignment: float
    coherence: float
    continuity: float
    repeated_yellow_count: int = 0
    critical_flags_count: int = 0
    blocked: bool = False
    paused: bool = False
    handoff_ready: bool = False
    notes: List[str] = field(default_factory=list)


@dataclass
class HealthAssessment:
    state: HealthState
    explanation_summary: str
    recommended_action: str
    warning_flags: List[str] = field(default_factory=list)
    score: Optional[float] = None


def clamp_01(value: float) -> float:
    return max(0.0, min(1.0, value))


def average_signal(alignment: float, coherence: float, continuity: float) -> float:
    alignment = clamp_01(alignment)
    coherence = clamp_01(coherence)
    continuity = clamp_01(continuity)
    return (alignment + coherence + continuity) / 3.0


def assess_health(signals: HealthSignals) -> HealthAssessment:
    """
    V1 provisional health mapping.

    Important:
    - This is a starter mapping for simulation.
    - It is not a final engine-derived truth model.
    - It exists so the UI/runtime can surface meaningful state behavior now.
    """

    if signals.paused:
        return HealthAssessment(
            state=HealthState.PAUSED,
            explanation_summary="System is paused at a safe checkpoint.",
            recommended_action="inspect_or_resume",
            warning_flags=[],
            score=None,
        )

    if signals.blocked:
        return HealthAssessment(
            state=HealthState.BLOCKED,
            explanation_summary="Progress is blocked by a missing dependency, instruction, or required input.",
            recommended_action="diagnose_blocker",
            warning_flags=["blocked_dependency"],
            score=None,
        )

    if signals.handoff_ready:
        return HealthAssessment(
            state=HealthState.HANDOFF_READY,
            explanation_summary="Output appears ready for review or turnover.",
            recommended_action="review_for_acceptance",
            warning_flags=[],
            score=None,
        )

    score = average_signal(
        signals.alignment,
        signals.coherence,
        signals.continuity,
    )

    warning_flags: List[str] = []
    if signals.alignment < 0.50:
        warning_flags.append("low_alignment")
    if signals.coherence < 0.50:
        warning_flags.append("low_coherence")
    if signals.continuity < 0.50:
        warning_flags.append("low_continuity")
    if signals.repeated_yellow_count >= 3:
        warning_flags.append("repeated_warning_pattern")
    if signals.critical_flags_count >= 2:
        warning_flags.append("critical_flag_present")

    # RED
    if (
        signals.critical_flags_count >= 2
        or score < 0.35
        or sum(v < 0.35 for v in [signals.alignment, signals.coherence, signals.continuity]) >= 2
    ):
        return HealthAssessment(
            state=HealthState.RED,
            explanation_summary="Critical degradation detected. This branch is not trustworthy enough to ignore.",
            recommended_action="immediate_inspection",
            warning_flags=warning_flags or ["critical_degradation"],
            score=score,
        )

    # PINK
    if (
        signals.critical_flags_count >= 2
        or score < 0.48
        or signals.repeated_yellow_count >= 4
        or sum(v < 0.45 for v in [signals.alignment, signals.coherence, signals.continuity]) >= 2
    ):
        return HealthAssessment(
            state=HealthState.PINK,
            explanation_summary="Meaningful degradation detected. Human review is recommended.",
            recommended_action="recommend_maintenance_mode",
            warning_flags=warning_flags or ["meaningful_degradation"],
            score=score,
        )
    
    # YELLOW
    if (
        score < 0.80
        or signals.repeated_yellow_count >= 1
        or any(v < 0.72 for v in [signals.alignment, signals.coherence, signals.continuity])
    ):
        return HealthAssessment(
            state=HealthState.YELLOW,
            explanation_summary="Non-critical warning or mild instability detected. Watch for accumulation or spread.",
            recommended_action="continue_and_observe",
            warning_flags=warning_flags or ["mild_instability"],
            score=score,
        )

    # GREEN
    return HealthAssessment(
        state=HealthState.GREEN,
        explanation_summary="Alignment and local progression appear healthy enough to continue.",
        recommended_action="continue_runtime",
        warning_flags=[],
        score=score,
    )


def aggregate_triad_health(node_assessments: Iterable[HealthAssessment]) -> HealthAssessment:
    """
    V1 triad health aggregation.

    Important:
    - Does NOT simply return the worst node by default.
    - We still let repeated degradation or a critical cluster drag the triad down.
    """

    assessments = list(node_assessments)
    if not assessments:
        return HealthAssessment(
            state=HealthState.YELLOW,
            explanation_summary="No node assessments were available; triad health is uncertain.",
            recommended_action="inspect_triad",
            warning_flags=["missing_node_assessments"],
            score=None,
        )

    operational_priority = [
        HealthState.RED,
        HealthState.PINK,
        HealthState.YELLOW,
        HealthState.GREEN,
    ]

    state_counts = {state: 0 for state in HealthState}
    scores = []

    for assessment in assessments:
        state_counts[assessment.state] += 1
        if assessment.score is not None:
            scores.append(assessment.score)

    avg_score = sum(scores) / len(scores) if scores else None

    # Operational states win immediately if all are the same operational state.
    if all(a.state == HealthState.PAUSED for a in assessments):
        return HealthAssessment(
            state=HealthState.PAUSED,
            explanation_summary="All nodes are paused at a safe checkpoint.",
            recommended_action="inspect_or_resume",
            warning_flags=[],
            score=avg_score,
        )

    if all(a.state == HealthState.BLOCKED for a in assessments):
        return HealthAssessment(
            state=HealthState.BLOCKED,
            explanation_summary="The triad is blocked by unresolved dependencies or inputs.",
            recommended_action="diagnose_blocker",
            warning_flags=["triad_blocked"],
            score=avg_score,
        )

    if all(a.state == HealthState.HANDOFF_READY for a in assessments):
        return HealthAssessment(
            state=HealthState.HANDOFF_READY,
            explanation_summary="The triad appears ready for review or turnover.",
            recommended_action="review_for_acceptance",
            warning_flags=[],
            score=avg_score,
        )

    # Critical cluster
    if state_counts[HealthState.RED] >= 2:
        return HealthAssessment(
            state=HealthState.RED,
            explanation_summary="Multiple nodes are critically degraded; triad intervention is needed.",
            recommended_action="immediate_inspection",
            warning_flags=["critical_cluster"],
            score=avg_score,
        )

    # One red + another unstable node still matters
    if state_counts[HealthState.RED] >= 1 and (
        state_counts[HealthState.PINK] >= 1 or state_counts[HealthState.YELLOW] >= 2
    ):
        return HealthAssessment(
            state=HealthState.RED,
            explanation_summary="Critical instability is spreading across the triad.",
            recommended_action="immediate_inspection",
            warning_flags=["spreading_critical_instability"],
            score=avg_score,
        )

    # Meaningful degradation pattern
    if state_counts[HealthState.PINK] >= 2:
        return HealthAssessment(
            state=HealthState.PINK,
            explanation_summary="Multiple nodes show meaningful degradation; human review is recommended.",
            recommended_action="recommend_maintenance_mode",
            warning_flags=["multi_node_degradation"],
            score=avg_score,
        )

    # Repeated warning spread
    if state_counts[HealthState.YELLOW] >= 2:
        return HealthAssessment(
            state=HealthState.YELLOW,
            explanation_summary="Warnings are spreading across the triad; continue with observation.",
            recommended_action="continue_and_observe",
            warning_flags=["warning_spread"],
            score=avg_score,
        )

    # Otherwise, choose the strongest present warning, but don't overreact.
    for state in operational_priority:
        if state_counts[state] > 0:
            if state == HealthState.RED:
                return HealthAssessment(
                    state=HealthState.PINK,
                    explanation_summary="One node is critically degraded, but the triad may still be functioning overall.",
                    recommended_action="recommend_maintenance_mode",
                    warning_flags=["isolated_critical_node"],
                    score=avg_score,
                )
            if state == HealthState.PINK:
                return HealthAssessment(
                    state=HealthState.YELLOW,
                    explanation_summary="One node shows possible degradation, but the triad may still be functioning overall.",
                    recommended_action="continue_and_observe",
                    warning_flags=["isolated_degraded_node"],
                    score=avg_score,
                )
            if state == HealthState.YELLOW:
                return HealthAssessment(
                    state=HealthState.YELLOW,
                    explanation_summary="One node shows mild instability; continue and observe.",
                    recommended_action="continue_and_observe",
                    warning_flags=["isolated_warning"],
                    score=avg_score,
                )

    return HealthAssessment(
        state=HealthState.GREEN,
        explanation_summary="The triad appears healthy enough to continue.",
        recommended_action="continue_runtime",
        warning_flags=[],
        score=avg_score,
    )


def build_demo_health_assessments() -> List[HealthAssessment]:
    """
    Small helper for early testing.
    """
    demo_inputs = [
        HealthSignals(alignment=0.90, coherence=0.88, continuity=0.87),
        HealthSignals(alignment=0.68, coherence=0.64, continuity=0.70, repeated_yellow_count=1),
        HealthSignals(alignment=0.44, coherence=0.48, continuity=0.50, critical_flags_count=1),
    ]
    return [assess_health(item) for item in demo_inputs]