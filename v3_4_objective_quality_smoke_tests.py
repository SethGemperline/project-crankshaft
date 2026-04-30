from __future__ import annotations

from microcycle import build_demo_microcycle
from objective_quality import (
    OBJECTIVE_QUALITY_CLEAR,
    OBJECTIVE_QUALITY_MISSING_CONSTRAINTS,
    OBJECTIVE_QUALITY_TOO_GENERIC,
    build_objective_quality_assessment,
    format_objective_quality_assessment,
)


def test_detailed_objective_is_clear() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create a Prototype RPG Potion Shop NPC Interaction",
        objective_description=(
            "Write a compact implementation-oriented interaction design for one potion shop NPC. "
            "The output should include the NPC greeting, player options, shop behavior, optional rumor, "
            "and one failure or edge case."
        ),
        artifact_target="Potion shop NPC interaction brief",
        constraints=(
            "Keep it short. Include greeting, shop options, rumor option, implementation notes, "
            "and one risk or edge case."
        ),
    )

    assessment = build_objective_quality_assessment(cycle)

    assert assessment.quality_state == OBJECTIVE_QUALITY_CLEAR, (
        f"Expected CLEAR, got {assessment.quality_state}: {assessment.issue_flags}"
    )

    print("PASS: detailed_objective_is_clear")
    print(format_objective_quality_assessment(assessment))
    print()


def test_broad_generic_objective_is_too_generic() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="design an MMORPG",
        objective_description="Make a large online RPG game from scratch.",
        artifact_target="Usable text artifact",
        constraints=None,
    )

    assessment = build_objective_quality_assessment(cycle)

    assert assessment.quality_state == OBJECTIVE_QUALITY_TOO_GENERIC, (
        f"Expected TOO_GENERIC, got {assessment.quality_state}: {assessment.issue_flags}"
    )

    assert "broad_scope_objective" in assessment.issue_flags
    assert "generic_local_objective_label" in assessment.issue_flags
    assert "missing_or_unspecified_constraints" in assessment.issue_flags

    print("PASS: broad_generic_objective_is_too_generic")
    print(format_objective_quality_assessment(assessment))
    print()


def test_missing_constraints_is_detected() -> None:
    cycle = build_demo_microcycle()

    cycle.start_new_job(
        objective_label="Create a village blacksmith NPC interaction",
        objective_description=(
            "Write a compact RPG interaction design for a village blacksmith NPC, "
            "including greeting, shop behavior, and one optional rumor."
        ),
        artifact_target="Village blacksmith NPC interaction brief",
        constraints=None,
    )

    assessment = build_objective_quality_assessment(cycle)

    assert assessment.quality_state == OBJECTIVE_QUALITY_MISSING_CONSTRAINTS, (
        f"Expected MISSING_CONSTRAINTS, got {assessment.quality_state}: "
        f"{assessment.issue_flags}"
    )

    assert "missing_or_unspecified_constraints" in assessment.issue_flags

    print("PASS: missing_constraints_is_detected")
    print(format_objective_quality_assessment(assessment))
    print()


def main() -> None:
    print("=" * 72)
    print("PROJECT CRANKSHAFT V3.4 OBJECTIVE QUALITY SMOKE TESTS")
    print("=" * 72)

    test_detailed_objective_is_clear()
    test_broad_generic_objective_is_too_generic()
    test_missing_constraints_is_detected()

    print("=" * 72)
    print("ALL V3.4 OBJECTIVE QUALITY SMOKE TESTS PASSED")
    print("=" * 72)


if __name__ == "__main__":
    main()