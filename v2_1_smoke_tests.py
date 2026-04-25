from __future__ import annotations

from dataclasses import dataclass
from typing import List

from completion_layer import (
    build_completion_decision,
    format_completion_decision_for_operator,
)
from agent_runtime import (
    apply_operator_guidance,
    build_default_triad_job,
    build_operator_context_view,
)


@dataclass
class FakeReport:
    report_id: str
    node_ref: str
    role_name: str
    readiness_vote: str
    readiness_confidence: float
    readiness_reason: str
    cycle_id: str = "cycle_smoke_test"
    turn_contribution: str = "Fake contribution."
    current_task_interpretation: str = "Fake task interpretation."
    state_update: str = "Fake state update."
    handoff_to_next_node: str = "Fake handoff."
    risks_uncertainties: str = "Fake risks."
    self_assessment: str = "Fake self assessment."


def make_reports(votes: List[str]) -> List[FakeReport]:
    roles = [
        ("node_a", "Planner / Interpreter"),
        ("node_b", "Producer / Builder"),
        ("node_c", "Reviewer / Verifier"),
    ]

    reports: List[FakeReport] = []

    for index, (node_ref, role_name) in enumerate(roles):
        vote = votes[index]
        reports.append(
            FakeReport(
                report_id=f"report_{node_ref}_{vote}",
                node_ref=node_ref,
                role_name=role_name,
                readiness_vote=vote,
                readiness_confidence=0.95,
                readiness_reason=f"{node_ref} reports {vote}.",
            )
        )

    return reports


def assert_completion_case(
    *,
    label: str,
    votes: List[str],
    expected_state: str,
    expected_action: str,
    expected_health: str,
) -> None:
    decision = build_completion_decision(
        reports=make_reports(votes),
        triad_ref="triad_smoke_test",
        cycle_id="cycle_smoke_test",
    )

    assert decision.completion_state == expected_state, (
        f"{label}: expected completion_state={expected_state}, "
        f"got {decision.completion_state}"
    )

    assert decision.recommended_action == expected_action, (
        f"{label}: expected recommended_action={expected_action}, "
        f"got {decision.recommended_action}"
    )

    assert decision.health_state == expected_health, (
        f"{label}: expected health_state={expected_health}, "
        f"got {decision.health_state}"
    )

    print(f"PASS: {label}")
    print(format_completion_decision_for_operator(decision))
    print()


def run_completion_smoke_tests() -> None:
    print("=" * 60)
    print("V2.1 COMPLETION LAYER SMOKE TESTS")
    print("=" * 60)

    assert_completion_case(
        label="all ready -> complete / handoff_ready / GREEN",
        votes=["ready", "ready", "ready"],
        expected_state="complete",
        expected_action="handoff_ready",
        expected_health="GREEN",
    )

    assert_completion_case(
        label="one revise -> continue / revise_needed / YELLOW",
        votes=["ready", "revise", "ready"],
        expected_state="continue",
        expected_action="revise_needed",
        expected_health="YELLOW",
    )

    assert_completion_case(
        label="one blocked -> blocked / blocked / RED",
        votes=["ready", "blocked", "ready"],
        expected_state="blocked",
        expected_action="blocked",
        expected_health="RED",
    )

    assert_completion_case(
        label="one unknown -> uncertain / revise_needed / YELLOW",
        votes=["ready", "banana", "ready"],
        expected_state="uncertain",
        expected_action="revise_needed",
        expected_health="YELLOW",
    )


def run_operator_guidance_smoke_test() -> None:
    print("=" * 60)
    print("V2.1 OPERATOR GUIDANCE CONTEXT SMOKE TEST")
    print("=" * 60)

    job = build_default_triad_job(triad_ref="triad_smoke_test")

    guidance = (
        "Operator guidance smoke test: make the next pass more technical, "
        "less investor-facing, and preserve the core crankshaft metaphor."
    )

    apply_operator_guidance(job, guidance)

    context_view = build_operator_context_view(
        job,
        prior_reports=[],
        active_node_id="node_a",
        active_role_name="Planner / Interpreter",
    )

    assert guidance in context_view, (
        "Operator guidance was not found in the context view."
    )

    print("PASS: operator guidance appears in context view")
    print(context_view)
    print()


def main() -> None:
    run_completion_smoke_tests()
    run_operator_guidance_smoke_test()

    print("=" * 60)
    print("ALL V2.1 SMOKE TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    main()