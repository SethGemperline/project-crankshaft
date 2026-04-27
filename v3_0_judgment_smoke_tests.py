from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from objective_field_adapter import (
    build_engine_objective_field,
    build_open_field_points_from_objective,
)
from judgment_report_adapter import (
    adapt_node_turn_reports,
    build_open_field_messages_from_reports,
)
from judgment_observer import (
    observe_report_sequence_pairwise,
    format_pairwise_judgment_observations_for_operator,
)
from judgment_history import (
    JudgmentHistory,
    format_judgment_history_summary_for_operator,
)


# ============================================================
# PROJECT CRANKSHAFT V3.0
# ARTIFICIAL JUDGMENT SMOKE TESTS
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


def build_fake_objective_field() -> FakeObjectiveField:
    return FakeObjectiveField(
        field_id="field_local_smoke_test",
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
        parent_field_id="field_root_smoke_test",
    )


def build_fake_reports() -> List[FakeNodeTurnReport]:
    return [
        FakeNodeTurnReport(
            report_id="report_a_smoke",
            node_ref="node_a",
            triad_ref="triad_smoke",
            cycle_id="cycle_smoke",
            role_name="Planner / Interpreter",
            local_objective_field_ref="field_local_smoke_test",
            current_task_interpretation="Plan a clear one-page concept brief for Project Crankshaft.",
            turn_contribution=(
                "The brief should explain the crankshaft metaphor, the A/B/C "
                "runtime rhythm, and why structured handoffs improve long-horizon work."
            ),
            state_update="Prepared the artifact structure and clarified the main sections.",
            handoff_to_next_node="Producer should draft the concept brief using the planned structure.",
            risks_uncertainties="Risk: the explanation may become too abstract if the metaphor is not grounded.",
            self_assessment="Planning output is aligned and ready for production.",
            raw_report_text="Agent A planned the concept brief.",
            readiness_vote="revise",
            readiness_confidence=0.70,
            readiness_reason="The artifact still needs to be produced.",
        ),
        FakeNodeTurnReport(
            report_id="report_b_smoke",
            node_ref="node_b",
            triad_ref="triad_smoke",
            cycle_id="cycle_smoke",
            role_name="Producer / Builder",
            local_objective_field_ref="field_local_smoke_test",
            current_task_interpretation="Draft the Project Crankshaft concept brief from the planner handoff.",
            turn_contribution=(
                "Project Crankshaft is a triadic AI runtime that turns separate "
                "model outputs into coordinated motion through Planner, Producer, "
                "and Reviewer roles. It helps preserve continuity, expose handoffs, "
                "and make long-running work more inspectable."
            ),
            state_update=(
                "Produced a first-pass concept brief draft with purpose, metaphor, "
                "runtime structure, and value sections."
            ),
            handoff_to_next_node=(
                "Reviewer should check clarity, credibility, alignment, and whether "
                "the draft is suitable for prototype-level handoff."
            ),
            risks_uncertainties="Risk: the draft may need tighter investor-facing phrasing.",
            self_assessment="Produced a usable first draft for review.",
            raw_report_text="Agent B produced the concept brief draft.",
            readiness_vote="revise",
            readiness_confidence=0.75,
            readiness_reason="The artifact needs reviewer validation.",
        ),
        FakeNodeTurnReport(
            report_id="report_c_smoke",
            node_ref="node_c",
            triad_ref="triad_smoke",
            cycle_id="cycle_smoke",
            role_name="Reviewer / Verifier",
            local_objective_field_ref="field_local_smoke_test",
            current_task_interpretation="Review the concept brief for alignment with the Crankshaft objective.",
            turn_contribution=(
                "The draft is substantially aligned. It explains the crankshaft "
                "metaphor, the triadic runtime structure, and the value of controlled "
                "handoffs. It could be tightened, but the core artifact is usable."
            ),
            state_update=(
                "Reviewer confirms the draft is coherent and prototype-usable with "
                "minor polish needed."
            ),
            handoff_to_next_node="Next pass should tighten wording and make the value proposition sharper.",
            risks_uncertainties="Low risk. Main improvement is phrasing polish, not structural repair.",
            self_assessment="Review is complete and aligned with the objective.",
            raw_report_text="Agent C reviewed the concept brief draft.",
            readiness_vote="ready",
            readiness_confidence=0.88,
            readiness_reason="The concept brief is usable for prototype-level review.",
        ),
    ]


def build_fake_next_cycle_a_report() -> FakeNodeTurnReport:
    return FakeNodeTurnReport(
        report_id="report_a2_smoke",
        node_ref="node_a",
        triad_ref="triad_smoke",
        cycle_id="cycle_smoke_2",
        role_name="Planner / Interpreter",
        local_objective_field_ref="field_local_smoke_test",
        current_task_interpretation=(
            "Plan the next refinement pass using the reviewer feedback from the prior cycle."
        ),
        turn_contribution=(
            "The reviewer confirmed the brief is usable but recommended sharper value "
            "proposition wording. The next pass should preserve the artifact structure "
            "while tightening the explanation for outside readers."
        ),
        state_update="Prior review feedback was carried into the next planning turn.",
        handoff_to_next_node=(
            "Producer should revise the value proposition language without rebuilding "
            "the whole brief."
        ),
        risks_uncertainties="Risk: over-editing could disturb a mostly usable artifact.",
        self_assessment="The next plan reflects the previous reviewer handoff.",
        raw_report_text="Agent A planned the next cycle from reviewer feedback.",
        readiness_vote="revise",
        readiness_confidence=0.76,
        readiness_reason="A revision pass is planned from reviewer feedback.",
    )


# ============================================================
# TESTS
# ============================================================

def test_objective_field_adapter() -> None:
    objective_field = build_fake_objective_field()

    engine_field = build_engine_objective_field(objective_field, field_size=3)

    assert engine_field.source_objective_ref == objective_field.field_id
    assert engine_field.field_size == 3
    assert len(engine_field.points) == 3
    assert engine_field.points[0].name == "Primary Objective"
    assert engine_field.points[1].name == "Operational Interpretation"
    assert engine_field.points[2].name == "Success-Oriented Framing"

    open_field_points = build_open_field_points_from_objective(
        objective_field,
        field_size=3,
    )

    assert len(open_field_points) == 3
    assert "name" in open_field_points[0]
    assert "text" in open_field_points[0]

    print("PASS: objective_field_adapter")


def test_judgment_report_adapter() -> None:
    reports = build_fake_reports()

    judgment_reports = adapt_node_turn_reports(reports)

    assert len(judgment_reports) == 3
    assert judgment_reports[0].node_ref == "node_a"
    assert judgment_reports[1].node_ref == "node_b"
    assert judgment_reports[2].node_ref == "node_c"

    for report in judgment_reports:
        assert report.combined_text
        assert "Objective interpretation:" in report.combined_text
        assert "Work summary:" in report.combined_text
        assert "Handoff summary:" in report.combined_text

    open_field_messages = build_open_field_messages_from_reports(reports)

    assert len(open_field_messages) == 3
    assert open_field_messages[0]["role"] == "node_a"
    assert open_field_messages[1]["role"] == "node_b"
    assert open_field_messages[2]["role"] == "node_c"
    assert "text" in open_field_messages[0]

    print("PASS: judgment_report_adapter")


def test_pairwise_judgment_observer_and_history() -> None:
    objective_field = build_fake_objective_field()
    reports = build_fake_reports()

    engine_field = build_engine_objective_field(objective_field, field_size=3)
    judgment_reports = adapt_node_turn_reports(reports)

    observations = observe_report_sequence_pairwise(
        engine_field=engine_field,
        reports=judgment_reports,
    )

    assert len(observations) == 2

    first = observations[0]
    second = observations[1]

    assert first.source_node_ref == "node_a"
    assert first.target_node_ref == "node_b"
    assert second.source_node_ref == "node_b"
    assert second.target_node_ref == "node_c"

    for observation in observations:
        assert observation.observation_id
        assert len(observation.field_vector_t) == 3
        assert len(observation.field_vector_t1) == 3
        assert isinstance(observation.regional_progress, float)
        assert isinstance(observation.local_coherence, float)
        assert isinstance(observation.field_motion_mag, float)
        assert observation.explanation_summary

    history = JudgmentHistory()
    history.add_pairwise_observations(observations)

    assert history.count_pairwise_observations() == 2
    assert history.get_latest_pairwise_observation() is second
    assert len(history.get_pairwise_observations_for_cycle("cycle_smoke")) == 2

    print("PASS: judgment_observer + judgment_history")
    print()
    print(format_pairwise_judgment_observations_for_operator(observations))
    print()
    print(format_judgment_history_summary_for_operator(history))


def test_cross_cycle_c_to_next_a_observation() -> None:
    objective_field = build_fake_objective_field()
    reports = build_fake_reports()
    next_a_report = build_fake_next_cycle_a_report()

    engine_field = build_engine_objective_field(objective_field, field_size=3)

    judgment_reports = adapt_node_turn_reports(
        [
            reports[2],
            next_a_report,
        ]
    )

    observations = observe_report_sequence_pairwise(
        engine_field=engine_field,
        reports=judgment_reports,
    )

    assert len(observations) == 1

    observation = observations[0]

    assert observation.source_node_ref == "node_c"
    assert observation.target_node_ref == "node_a"
    assert observation.source_report_ref == "report_c_smoke"
    assert observation.target_report_ref == "report_a2_smoke"
    assert observation.cycle_id == "cycle_smoke_2"
    assert observation.explanation_summary

    history = JudgmentHistory()
    history.add_pairwise_observations(observations)

    assert history.count_pairwise_observations() == 1
    assert history.has_pairwise_observation_between(
        source_report_ref="report_c_smoke",
        target_report_ref="report_a2_smoke",
    )

    print("PASS: cross-cycle node_c -> next node_a observation")


def main() -> None:
    print("=" * 70)
    print("PROJECT CRANKSHAFT V3.0 JUDGMENT SMOKE TESTS")
    print("=" * 70)

    test_objective_field_adapter()
    test_judgment_report_adapter()
    test_pairwise_judgment_observer_and_history()
    test_cross_cycle_c_to_next_a_observation()

    print()
    print("=" * 70)
    print("ALL V3.0 JUDGMENT SMOKE TESTS PASSED")
    print("=" * 70)


if __name__ == "__main__":
    main()