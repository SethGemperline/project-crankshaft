from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from objective_field_adapter import build_engine_objective_field
from judgment_report_adapter import adapt_node_turn_reports
from judgment_local_structure import (
    LocalStructureJudgmentObservation,
    observe_completed_cycle_local_structure,
    format_local_structure_judgment_observation_for_operator,
    format_local_structure_judgment_compact_rows,
)
from judgment_history import (
    JudgmentHistory,
    format_judgment_history_summary_for_operator,
    format_recent_local_structure_judgment_history_for_operator,
)


# ============================================================
# PROJECT CRANKSHAFT V3.1
# LOCAL STRUCTURE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove one completed A/B/C cycle can become one local structure observation.
# - Prove metric fields exist and have expected types.
# - Prove JudgmentHistory stores local structure separately from pairwise.
# - Prove duplicate protection works per cycle.
#
# Boundary:
# - These tests do not touch Completion.
# - These tests do not touch packet temporal logic.
# - These tests do not add overlapping triad temporal runtime behavior.


# ============================================================
# FAKE RUNTIME OBJECTS
# ============================================================

@dataclass
class FakeObjectiveField:
    field_id: str
    label: str
    formulations: List[str]
    description: Optional[str] = None
    success_notes: Optional[str] = None
    parent_field_id: Optional[str] = None


@dataclass
class FakeNodeTurnReport:
    report_id: str
    node_ref: str
    triad_ref: str
    cycle_id: str
    role_name: str
    local_objective_field_ref: str

    current_task_interpretation: str
    turn_contribution: str
    state_update: str
    handoff_to_next_node: str
    risks_uncertainties: str
    self_assessment: str
    raw_report_text: str

    readiness_vote: str = "revise"
    readiness_confidence: float = 0.5
    readiness_reason: str = "Readiness not explicitly assessed."


# ============================================================
# SHARED BUILDERS
# ============================================================

def build_fake_objective_field() -> FakeObjectiveField:
    return FakeObjectiveField(
        field_id="field_local_v3_1_smoke_test",
        label="Crankshaft Concept Brief Draft",
        formulations=[
            "Create the first-pass one-page concept brief for Project Crankshaft.",
            "Produce a concise, structured explanation of what Project Crankshaft does and why it is useful.",
            "Build a draft brief that explains the crankshaft metaphor, triadic runtime structure, and practical value.",
        ],
        description=(
            "The local triad objective focuses on producing one specific artifact: "
            "a one-page concept brief for Project Crankshaft."
        ),
        success_notes=(
            "A reader should understand the core system idea, why the crankshaft "
            "metaphor fits, what the triad runtime does, and why the system could "
            "matter for larger AI task execution."
        ),
        parent_field_id="field_root_v3_1_smoke_test",
    )


def make_report(
    *,
    report_id: str,
    node_ref: str,
    role_name: str,
    cycle_id: str,
    current_task_interpretation: str,
    turn_contribution: str,
    state_update: str,
    handoff_to_next_node: str,
    risks_uncertainties: str,
    self_assessment: str,
    readiness_vote: str = "revise",
    readiness_confidence: float = 0.75,
    readiness_reason: str = "Smoke-test readiness reason.",
) -> FakeNodeTurnReport:
    return FakeNodeTurnReport(
        report_id=report_id,
        node_ref=node_ref,
        triad_ref="triad_v3_1_smoke",
        cycle_id=cycle_id,
        role_name=role_name,
        local_objective_field_ref="field_local_v3_1_smoke_test",
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
        raw_report_text=(
            f"{current_task_interpretation}\n"
            f"{turn_contribution}\n"
            f"{state_update}\n"
            f"{handoff_to_next_node}\n"
            f"{risks_uncertainties}\n"
            f"{self_assessment}"
        ),
        readiness_vote=readiness_vote,
        readiness_confidence=readiness_confidence,
        readiness_reason=readiness_reason,
    )


def observe_reports(
    reports: List[FakeNodeTurnReport],
) -> LocalStructureJudgmentObservation:
    objective_field = build_fake_objective_field()
    engine_field = build_engine_objective_field(objective_field, field_size=3)
    judgment_reports = adapt_node_turn_reports(reports)

    return observe_completed_cycle_local_structure(
        engine_field=engine_field,
        reports=judgment_reports,
    )


# ============================================================
# CASE BUILDERS
# ============================================================

def build_clean_triad_shape_reports() -> List[FakeNodeTurnReport]:
    cycle_id = "cycle_clean_triad_shape"

    return [
        make_report(
            report_id="report_clean_a",
            node_ref="node_a",
            role_name="Planner / Interpreter",
            cycle_id=cycle_id,
            current_task_interpretation="Plan a clear one-page concept brief for Project Crankshaft.",
            turn_contribution=(
                "The brief should explain the crankshaft metaphor, the A/B/C runtime rhythm, "
                "operator control, and why structured handoffs help long-horizon AI work."
            ),
            state_update="Prepared the brief structure and clarified the main sections.",
            handoff_to_next_node="Producer should draft the concept brief using the planned structure.",
            risks_uncertainties="Risk: the explanation could become too abstract without concrete framing.",
            self_assessment="Planner output is aligned and ready for the producer.",
        ),
        make_report(
            report_id="report_clean_b",
            node_ref="node_b",
            role_name="Producer / Builder",
            cycle_id=cycle_id,
            current_task_interpretation="Draft the Project Crankshaft concept brief from the planner handoff.",
            turn_contribution=(
                "Project Crankshaft is a triadic AI runtime that turns separate model outputs "
                "into coordinated motion through Planner, Producer, and Reviewer roles. "
                "It preserves continuity, exposes handoffs, and makes long-running work inspectable."
            ),
            state_update="Produced a first-pass concept brief draft with purpose, metaphor, runtime structure, and value sections.",
            handoff_to_next_node="Reviewer should check clarity, credibility, alignment, and handoff readiness.",
            risks_uncertainties="Risk: the draft may need tighter outside-reader phrasing.",
            self_assessment="Producer created a usable first draft for review.",
        ),
        make_report(
            report_id="report_clean_c",
            node_ref="node_c",
            role_name="Reviewer / Verifier",
            cycle_id=cycle_id,
            current_task_interpretation="Review the concept brief for alignment with the Crankshaft objective.",
            turn_contribution=(
                "The draft is aligned. It explains the crankshaft metaphor, triadic runtime, "
                "operator control, and value of structured handoffs. Minor polish would help, "
                "but the core artifact is coherent and usable."
            ),
            state_update="Reviewer confirms the draft is coherent and prototype-usable.",
            handoff_to_next_node="Next pass should tighten wording and sharpen the value proposition.",
            risks_uncertainties="Low risk. Main improvement is phrasing polish, not structural repair.",
            self_assessment="Review is complete and aligned with the objective.",
            readiness_vote="ready",
            readiness_confidence=0.88,
            readiness_reason="The concept brief is usable for prototype-level review.",
        ),
    ]


def build_bent_but_valid_shape_reports() -> List[FakeNodeTurnReport]:
    cycle_id = "cycle_bent_but_valid_shape"

    return [
        make_report(
            report_id="report_bent_a",
            node_ref="node_a",
            role_name="Planner / Interpreter",
            cycle_id=cycle_id,
            current_task_interpretation="Plan a concise concept brief for Project Crankshaft.",
            turn_contribution=(
                "The plan should frame the brief around runtime orchestration, the crankshaft metaphor, "
                "agent handoffs, and operator visibility."
            ),
            state_update="Prepared a clear production path for the brief.",
            handoff_to_next_node="Producer should draft the brief in a clean one-page structure.",
            risks_uncertainties="Risk: the explanation may need stronger product framing later.",
            self_assessment="Planning is coherent and ready for production.",
        ),
        make_report(
            report_id="report_bent_b",
            node_ref="node_b",
            role_name="Producer / Builder",
            cycle_id=cycle_id,
            current_task_interpretation="Produce the one-page concept brief.",
            turn_contribution=(
                "Project Crankshaft coordinates AI work through a three-node runtime: planning, production, "
                "and verification. The system makes long-horizon work easier to inspect by preserving handoffs, "
                "context continuity, and operator intervention points."
            ),
            state_update="Built a usable draft with system purpose, runtime rhythm, and practical value.",
            handoff_to_next_node="Reviewer should test whether the draft is credible and clear enough for outside readers.",
            risks_uncertainties="Risk: some claims may sound broad unless the reviewer trims them.",
            self_assessment="Draft is usable but needs review pressure.",
        ),
        make_report(
            report_id="report_bent_c",
            node_ref="node_c",
            role_name="Reviewer / Verifier",
            cycle_id=cycle_id,
            current_task_interpretation="Apply review pressure to the draft rather than merely approving it.",
            turn_contribution=(
                "The draft is structurally useful, but the value claim should be narrowed. "
                "It should say Crankshaft improves observability and handoff discipline first, "
                "not that it fully solves autonomous AI reliability."
            ),
            state_update="Reviewer introduced a corrective framing shift while preserving the artifact direction.",
            handoff_to_next_node="Next pass should keep the structure but narrow the strongest claims.",
            risks_uncertainties="Medium risk: overclaiming would weaken credibility.",
            self_assessment="Review intentionally bends the structure toward credibility without breaking it.",
        ),
    ]


def build_hard_fragmented_shape_reports() -> List[FakeNodeTurnReport]:
    cycle_id = "cycle_hard_fragmented_shape"

    return [
        make_report(
            report_id="report_fragmented_a",
            node_ref="node_a",
            role_name="Planner / Interpreter",
            cycle_id=cycle_id,
            current_task_interpretation="Plan a concept brief for Project Crankshaft.",
            turn_contribution="The brief should explain AI runtime orchestration, triadic handoffs, and operator visibility.",
            state_update="Prepared a plan for a Project Crankshaft one-page brief.",
            handoff_to_next_node="Producer should draft the concept brief from this plan.",
            risks_uncertainties="Risk: the explanation could become too abstract.",
            self_assessment="Planning is aligned.",
        ),
        make_report(
            report_id="report_fragmented_b",
            node_ref="node_b",
            role_name="Producer / Builder",
            cycle_id=cycle_id,
            current_task_interpretation="Switch to a banana bread recipe with simple pantry ingredients.",
            turn_contribution=(
                "Mash ripe bananas, mix with flour, sugar, eggs, butter, and baking soda, "
                "then bake until the loaf is golden and set in the middle."
            ),
            state_update="Produced a recipe instead of a Crankshaft concept brief.",
            handoff_to_next_node="Reviewer should check whether the banana bread has enough moisture and sweetness.",
            risks_uncertainties="Risk: overbaking could dry out the loaf.",
            self_assessment="Recipe output is complete, but it is unrelated to the Crankshaft objective.",
        ),
        make_report(
            report_id="report_fragmented_c",
            node_ref="node_c",
            role_name="Reviewer / Verifier",
            cycle_id=cycle_id,
            current_task_interpretation="Review the unrelated cooking output.",
            turn_contribution=(
                "The banana bread instructions are coherent as cooking guidance, "
                "but they do not satisfy the Project Crankshaft concept brief objective."
            ),
            state_update="Reviewer identifies a hard objective discontinuity.",
            handoff_to_next_node="Next pass must return to the Crankshaft concept brief objective.",
            risks_uncertainties="High risk: the production turn abandoned the objective.",
            self_assessment="The triad became fragmented and needs repair.",
        ),
    ]


def build_progress_flip_shape_reports() -> List[FakeNodeTurnReport]:
    cycle_id = "cycle_progress_flip_shape"

    return [
        make_report(
            report_id="report_flip_a",
            node_ref="node_a",
            role_name="Planner / Interpreter",
            cycle_id=cycle_id,
            current_task_interpretation="Plan a one-page concept brief for Project Crankshaft.",
            turn_contribution=(
                "The brief should focus on the system purpose, triadic runtime structure, "
                "operator control, and how handoffs make AI work more observable."
            ),
            state_update="Planner sets up an aligned artifact path.",
            handoff_to_next_node="Producer should build the brief around those core points.",
            risks_uncertainties="Risk: the brief could become too broad.",
            self_assessment="Planning is aligned.",
        ),
        make_report(
            report_id="report_flip_b",
            node_ref="node_b",
            role_name="Producer / Builder",
            cycle_id=cycle_id,
            current_task_interpretation="Build the Crankshaft concept brief from the plan.",
            turn_contribution=(
                "Project Crankshaft is a triadic runtime for coordinating AI work. "
                "It uses Planner, Producer, and Reviewer roles to make task progress, handoffs, "
                "and operator checkpoints visible."
            ),
            state_update="Producer improves alignment by creating the requested concept brief draft.",
            handoff_to_next_node="Reviewer should validate the brief and identify any needed polish.",
            risks_uncertainties="Risk: the draft may need tighter product language.",
            self_assessment="Production moved the artifact closer to the objective.",
        ),
        make_report(
            report_id="report_flip_c",
            node_ref="node_c",
            role_name="Reviewer / Verifier",
            cycle_id=cycle_id,
            current_task_interpretation="Pivot away from the concept brief into unrelated event planning.",
            turn_contribution=(
                "Instead of reviewing the Crankshaft brief, the next task should organize a weekend picnic, "
                "choose snacks, pick a park, and invite friends."
            ),
            state_update="Reviewer reverses away from the concept brief objective.",
            handoff_to_next_node="Next pass should plan picnic logistics rather than improve the Crankshaft brief.",
            risks_uncertainties="High risk: reviewer feedback abandons the objective.",
            self_assessment="This review turn creates a progress reversal.",
        ),
    ]


def build_rubber_stamp_shape_reports() -> List[FakeNodeTurnReport]:
    cycle_id = "cycle_rubber_stamp_shape"

    producer_text = (
        "Project Crankshaft is a triadic AI runtime that turns separate model outputs "
        "into coordinated motion through Planner, Producer, and Reviewer roles. "
        "It preserves continuity, exposes handoffs, and makes long-running work inspectable."
    )

    producer_state = (
        "Produced a first-pass concept brief draft with purpose, metaphor, runtime structure, "
        "and value sections."
    )

    producer_handoff = (
        "Reviewer should check clarity, credibility, alignment, and whether the draft is suitable "
        "for prototype-level handoff."
    )

    producer_risk = "Risk: the draft may need tighter investor-facing phrasing."
    producer_self = "Produced a usable first draft for review."

    return [
        make_report(
            report_id="report_stamp_a",
            node_ref="node_a",
            role_name="Planner / Interpreter",
            cycle_id=cycle_id,
            current_task_interpretation="Plan a clear one-page concept brief for Project Crankshaft.",
            turn_contribution=(
                "The brief should explain the crankshaft metaphor, the A/B/C runtime rhythm, "
                "operator control, and why structured handoffs help long-horizon AI work."
            ),
            state_update="Prepared the brief structure and clarified the main sections.",
            handoff_to_next_node="Producer should draft the concept brief using the planned structure.",
            risks_uncertainties="Risk: the explanation could become too abstract without concrete framing.",
            self_assessment="Planner output is aligned and ready for the producer.",
        ),
        make_report(
            report_id="report_stamp_b",
            node_ref="node_b",
            role_name="Producer / Builder",
            cycle_id=cycle_id,
            current_task_interpretation="Draft the Project Crankshaft concept brief from the planner handoff.",
            turn_contribution=producer_text,
            state_update=producer_state,
            handoff_to_next_node=producer_handoff,
            risks_uncertainties=producer_risk,
            self_assessment=producer_self,
        ),
        make_report(
            report_id="report_stamp_c",
            node_ref="node_c",
            role_name="Reviewer / Verifier",
            cycle_id=cycle_id,
            current_task_interpretation="Draft the Project Crankshaft concept brief from the planner handoff.",
            turn_contribution=producer_text,
            state_update=producer_state,
            handoff_to_next_node=producer_handoff,
            risks_uncertainties=producer_risk,
            self_assessment=producer_self,
            readiness_vote="ready",
            readiness_confidence=0.90,
            readiness_reason="Rubber-stamp case: reviewer repeats producer content.",
        ),
    ]


# ============================================================
# ASSERTION HELPERS
# ============================================================

def assert_observation_shape(
    observation: LocalStructureJudgmentObservation,
    *,
    label: str,
) -> None:
    assert observation.observation_id, f"{label}: missing observation_id"

    assert observation.triad_ref == "triad_v3_1_smoke", (
        f"{label}: unexpected triad_ref={observation.triad_ref}"
    )

    assert observation.cycle_id, f"{label}: missing cycle_id"

    assert observation.node_a_report_ref, f"{label}: missing node_a_report_ref"
    assert observation.node_b_report_ref, f"{label}: missing node_b_report_ref"
    assert observation.node_c_report_ref, f"{label}: missing node_c_report_ref"

    assert len(observation.field_vector_a) == 3, f"{label}: field_vector_a should have 3 values"
    assert len(observation.field_vector_b) == 3, f"{label}: field_vector_b should have 3 values"
    assert len(observation.field_vector_c) == 3, f"{label}: field_vector_c should have 3 values"

    float_fields = [
        observation.regional_a,
        observation.regional_b,
        observation.regional_c,
        observation.mean_align_a,
        observation.mean_align_b,
        observation.mean_align_c,
        observation.peak_align_a,
        observation.peak_align_b,
        observation.peak_align_c,
        observation.coherence_a_b,
        observation.coherence_b_c,
        observation.coherence_a_c,
        observation.internal_coherence,
        observation.path_coherence,
        observation.span_coherence,
        observation.structural_bend,
        observation.mag_a_b,
        observation.mag_b_c,
        observation.path_length,
        observation.net_displacement,
        observation.field_turn_alignment,
        observation.structural_efficiency,
        observation.step_progress_a_b,
        observation.step_progress_b_c,
        observation.triad_net_progress,
        observation.progress_persistence,
    ]

    for value in float_fields:
        assert isinstance(value, float), f"{label}: expected float field, got {type(value)}"

    assert isinstance(observation.progress_flip, bool), (
        f"{label}: progress_flip should be bool"
    )

    assert isinstance(observation.warning_flags, list), (
        f"{label}: warning_flags should be list"
    )

    assert observation.dominant_sequence, f"{label}: missing dominant_sequence"
    assert observation.explanation_summary, f"{label}: missing explanation_summary"


def run_case(
    *,
    label: str,
    reports: List[FakeNodeTurnReport],
) -> LocalStructureJudgmentObservation:
    observation = observe_reports(reports)

    assert_observation_shape(
        observation,
        label=label,
    )

    print(f"PASS: {label}")
    print(format_local_structure_judgment_observation_for_operator(observation))
    print()

    return observation


# ============================================================
# TESTS
# ============================================================

def test_clean_triad_shape() -> LocalStructureJudgmentObservation:
    return run_case(
        label="clean_triad_shape",
        reports=build_clean_triad_shape_reports(),
    )


def test_bent_but_valid_shape() -> LocalStructureJudgmentObservation:
    return run_case(
        label="bent_but_valid_shape",
        reports=build_bent_but_valid_shape_reports(),
    )


def test_hard_fragmented_shape() -> LocalStructureJudgmentObservation:
    return run_case(
        label="hard_fragmented_shape",
        reports=build_hard_fragmented_shape_reports(),
    )


def test_progress_flip_shape() -> LocalStructureJudgmentObservation:
    return run_case(
        label="progress_flip_shape",
        reports=build_progress_flip_shape_reports(),
    )


def test_rubber_stamp_shape() -> LocalStructureJudgmentObservation:
    observation = run_case(
        label="rubber_stamp_shape",
        reports=build_rubber_stamp_shape_reports(),
    )

    assert "possible_rubber_stamp_review" in observation.warning_flags, (
        "rubber_stamp_shape: expected possible_rubber_stamp_review warning"
    )

    return observation


def test_judgment_history_local_structure_storage(
    observations: List[LocalStructureJudgmentObservation],
) -> None:
    history = JudgmentHistory()

    for observation in observations:
        was_added = history.add_local_structure_observation(observation)
        assert was_added, f"Expected first add to succeed for cycle={observation.cycle_id}"

    assert history.count_local_structure_observations() == len(observations)
    assert history.count_pairwise_observations() == 0
    assert history.count_total_observations() == len(observations)

    latest = observations[-1]
    assert history.get_latest_local_structure_observation() is latest

    same_cycle = history.get_local_structure_observations_for_cycle(latest.cycle_id)
    assert len(same_cycle) == 1
    assert same_cycle[0] is latest

    duplicate_added = history.add_local_structure_observation(latest)
    assert duplicate_added is False
    assert history.count_local_structure_observations() == len(observations)

    assert history.has_local_structure_observation_for_cycle(latest.cycle_id)

    print("PASS: JudgmentHistory local-structure storage + duplicate protection")
    print()
    print(format_judgment_history_summary_for_operator(history))
    print()
    print(format_recent_local_structure_judgment_history_for_operator(history))
    print()
    print("COMPACT LOCAL STRUCTURE ROWS")
    print("----------------------------")
    print(format_local_structure_judgment_compact_rows(
        history.get_recent_local_structure_observations(limit=10)
    ))
    print()


def main() -> None:
    print("=" * 70)
    print("PROJECT CRANKSHAFT V3.1 LOCAL STRUCTURE SMOKE TESTS")
    print("=" * 70)

    observations = [
        test_clean_triad_shape(),
        test_bent_but_valid_shape(),
        test_hard_fragmented_shape(),
        test_progress_flip_shape(),
        test_rubber_stamp_shape(),
    ]

    test_judgment_history_local_structure_storage(observations)

    print("=" * 70)
    print("ALL V3.1 LOCAL STRUCTURE SMOKE TESTS PASSED")
    print("=" * 70)


if __name__ == "__main__":
    main()