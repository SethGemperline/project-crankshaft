from __future__ import annotations

from objective_decomposer import (
    build_objective_decomposition_proposal,
    format_objective_decomposition_proposal,
    validate_decomposition_proposal_model,
)


# ============================================================
# PROJECT CRANKSHAFT V4.11.3
# FIRST OBJECTIVE-SENSITIVE PROPOSAL GENERATOR TESTS
# ============================================================
#
# Purpose:
# - Prove the first proposal generator is objective-sensitive.
# - Prove novel objectives still receive the novel scaffold.
# - Prove non-novel objectives do not receive protagonist/antagonist/setting
#   novel children.
# - Prove proposals include dependency, context, and revision policy.
# - Prove old hardcoded story-canon leakage remains absent.
#
# Boundary:
# - No proposal approval.
# - No ParentOrchestrationUnit creation.
# - No ChildWorkAssignment creation.
# - No RuntimeTask creation.
# - No ObjectiveTree or RuntimeTopology mutation.
# - No UI wiring.


NOVEL_CHILD_LABELS = {
    "Premise and Genre Definition",
    "Protagonist Profile",
    "Antagonist / Central Opposition",
    "Setting Seed",
    "Plot Spine / Act Structure",
    "Opening Scene or First Chapter Outline",
    "Continuity Review",
}

NON_NOVEL_FORBIDDEN_LABELS = {
    "Premise and Genre Definition",
    "Protagonist Profile",
    "Antagonist / Central Opposition",
    "Setting Seed",
    "Plot Spine / Act Structure",
    "Opening Scene or First Chapter Outline",
    "Continuity Review",
}

FORBIDDEN_OLD_STORY_TERMS = [
    "lost key",
    "memory key",
    "hidden histories",
    "rival houses",
    "archive-city",
    "grand archive",
    "house mourn",
    "mournshroud",
    "kaelen",
    "vareth",
    "veyra",
    "echo-memory",
]


def child_labels(proposal) -> set[str]:
    return {
        child.label
        for child in proposal.proposed_children
    }


def assert_valid_proposal(proposal, *, label: str) -> None:
    validation = validate_decomposition_proposal_model(proposal)

    assert validation.is_valid, (
        f"{label}: expected valid proposal, warnings={validation.warning_flags}"
    )

    assert proposal.dependency_plan.records
    assert proposal.context_policy is not None
    assert proposal.revision_policy is not None

    text = format_objective_decomposition_proposal(proposal)
    lowered = text.lower()

    found = [
        term
        for term in FORBIDDEN_OLD_STORY_TERMS
        if term in lowered
    ]

    assert not found, (
        f"{label}: old story/canon leakage found: {found}\n\n{text}"
    )


def assert_no_novel_labels_for_non_novel(proposal, *, label: str) -> None:
    labels = child_labels(proposal)
    leaked = sorted(labels.intersection(NON_NOVEL_FORBIDDEN_LABELS))

    assert not leaked, (
        f"{label}: non-novel proposal received novel-shaped children: {leaked}"
    )


def assert_dependency_targets_known_children(proposal, *, label: str) -> None:
    refs = {
        child.proposed_child_id
        for child in proposal.proposed_children
    }

    for record in proposal.dependency_plan.records:
        assert record.dependent_child_ref in refs, (
            f"{label}: dependency record targets unknown child {record.dependent_child_ref}"
        )

        assert record.dependent_child_ref not in record.depends_on_child_refs, (
            f"{label}: self-dependency detected for {record.dependent_child_ref}"
        )

        for dependency_ref in record.depends_on_child_refs:
            assert dependency_ref in refs, (
                f"{label}: dependency source unknown child {dependency_ref}"
            )


def test_novel_objective_gets_novel_scaffold() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Write a fantasy novel",
        objective_description=(
            "Create a fantasy novel concept with a premise, protagonist, opposition, "
            "setting, plot spine, opening scene outline, and continuity review."
        ),
        artifact_target="Fantasy novel concept package",
        constraints="Keep this as a planning package, not a full manuscript.",
    )

    labels = child_labels(proposal)

    assert NOVEL_CHILD_LABELS.issubset(labels)

    assert_valid_proposal(
        proposal,
        label="novel_objective_gets_novel_scaffold",
    )
    assert_dependency_targets_known_children(
        proposal,
        label="novel_objective_gets_novel_scaffold",
    )

    text = format_objective_decomposition_proposal(proposal)
    assert "Continuity review may recommend revisions" in text

    print("PASS: novel_objective_gets_novel_scaffold")
    print(text)
    print()


def test_waterslide_objective_gets_physical_design_children_not_novel_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Build a Backyard Waterslide Concept",
        objective_description=(
            "Create a practical backyard waterslide concept for a family summer project. "
            "Include layout, safety, materials, setup steps, and review criteria."
        ),
        artifact_target="Backyard waterslide concept plan",
        constraints=(
            "Keep it realistic, temporary, low-cost, and safe. Do not design a "
            "commercial waterpark or unsafe ramp."
        ),
    )

    labels = child_labels(proposal)

    assert "Requirements and Success Criteria" in labels
    assert "Site and Space Constraints" in labels
    assert "Safety Constraints and Risk Controls" in labels
    assert "Materials and Setup Plan" in labels
    assert "Concept Design" in labels
    assert "Review and Next Steps" in labels

    assert_no_novel_labels_for_non_novel(
        proposal,
        label="waterslide_objective_gets_physical_design_children_not_novel_children",
    )
    assert_valid_proposal(
        proposal,
        label="waterslide_objective_gets_physical_design_children_not_novel_children",
    )
    assert_dependency_targets_known_children(
        proposal,
        label="waterslide_objective_gets_physical_design_children_not_novel_children",
    )

    print("PASS: waterslide_objective_gets_physical_design_children_not_novel_children")
    print(format_objective_decomposition_proposal(proposal))
    print()


def test_game_objective_gets_game_children_not_novel_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Design a small RPG prototype",
        objective_description=(
            "Create a compact RPG prototype plan with a playable loop, starter area, "
            "combat encounter, and review criteria."
        ),
        artifact_target="RPG prototype design plan",
        constraints="Keep it prototype-sized and avoid full-game production scope.",
    )

    labels = child_labels(proposal)

    assert "Core Gameplay Loop" in labels
    assert "World and Content Scope" in labels
    assert "Systems and Mechanics" in labels
    assert "Prototype Review Criteria" in labels

    assert_no_novel_labels_for_non_novel(
        proposal,
        label="game_objective_gets_game_children_not_novel_children",
    )
    assert_valid_proposal(
        proposal,
        label="game_objective_gets_game_children_not_novel_children",
    )

    print("PASS: game_objective_gets_game_children_not_novel_children")
    print()


def test_technical_concept_brief_gets_brief_children_not_novel_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Create a technical concept brief",
        objective_description=(
            "Create a technical concept brief for an outside reader explaining a "
            "runtime orchestration prototype, its architecture, value, risks, and use cases."
        ),
        artifact_target="Technical concept brief",
        constraints="Keep it credible, readable, and honest about limitations.",
    )

    labels = child_labels(proposal)

    assert "Audience and Purpose Framing" in labels
    assert "Core Thesis and Claims" in labels
    assert "Architecture / System Summary" in labels
    assert "Value Proposition and Use Cases" in labels
    assert "Risks, Open Questions, and Limits" in labels
    assert "Review and Tightening Pass" in labels

    assert_no_novel_labels_for_non_novel(
        proposal,
        label="technical_concept_brief_gets_brief_children_not_novel_children",
    )
    assert_valid_proposal(
        proposal,
        label="technical_concept_brief_gets_brief_children_not_novel_children",
    )

    print("PASS: technical_concept_brief_gets_brief_children_not_novel_children")
    print()


def test_cooking_objective_gets_cooking_children_not_novel_children() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Plan a barbecue rib dinner",
        objective_description=(
            "Create a practical rib dinner plan with ingredients, cooking method, "
            "timing, serving notes, and review checks."
        ),
        artifact_target="Barbecue rib dinner plan",
        constraints="Keep it realistic for a home kitchen and backyard grill.",
    )

    labels = child_labels(proposal)

    assert "Meal Goal and Serving Context" in labels
    assert "Ingredients and Equipment" in labels
    assert "Cooking Method" in labels
    assert "Timing and Workflow" in labels
    assert "Review and Adjustments" in labels

    assert_no_novel_labels_for_non_novel(
        proposal,
        label="cooking_objective_gets_cooking_children_not_novel_children",
    )
    assert_valid_proposal(
        proposal,
        label="cooking_objective_gets_cooking_children_not_novel_children",
    )

    print("PASS: cooking_objective_gets_cooking_children_not_novel_children")
    print()


def test_generic_prototype_word_does_not_force_game_template() -> None:
    proposal = build_objective_decomposition_proposal(
        objective_label="Create a prototype planning package",
        objective_description=(
            "Create a prototype planning package for an unspecified technical workflow."
        ),
        artifact_target="Prototype planning package",
        constraints="Keep it small and reviewable.",
    )

    labels = child_labels(proposal)

    assert "Core Gameplay Loop" not in labels
    assert "Systems and Mechanics" not in labels
    assert "Prototype Review Criteria" not in labels

    assert_no_novel_labels_for_non_novel(
        proposal,
        label="generic_prototype_word_does_not_force_game_template",
    )
    assert_valid_proposal(
        proposal,
        label="generic_prototype_word_does_not_force_game_template",
    )

    print("PASS: generic_prototype_word_does_not_force_game_template")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.3 FIRST OBJECTIVE-SENSITIVE PROPOSAL GENERATOR TESTS")
    print("=" * 80)
    print()

    test_novel_objective_gets_novel_scaffold()
    test_waterslide_objective_gets_physical_design_children_not_novel_children()
    test_game_objective_gets_game_children_not_novel_children()
    test_technical_concept_brief_gets_brief_children_not_novel_children()
    test_cooking_objective_gets_cooking_children_not_novel_children()
    test_generic_prototype_word_does_not_force_game_template()

    print("=" * 80)
    print("ALL V4.11.3 FIRST OBJECTIVE-SENSITIVE PROPOSAL GENERATOR TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()