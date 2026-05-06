from __future__ import annotations

from parent_orchestration import (
    add_child_work_assignment,
    create_parent_orchestration_unit,
)

from parent_canon import (
    ParentCanonFact,
    add_or_update_parent_canon_fact,
    add_parent_canon_open_question,
    build_parent_canon_context_block,
    create_parent_canon_state,
    format_parent_canon_state,
    get_parent_canon_state,
    validate_parent_canon_state,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
)

from parent_synthesis import (
    build_parent_synthesis_bundle,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.7
# PARENT CANON STATE SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove a parent can maintain normalized canon facts.
# - Prove canon facts are family-scoped to the parent unit.
# - Prove child RuntimeTask instructions receive parent canon context.
# - Prove parent synthesis bundle receives parent canon context.
# - Prove parent canon validation catches obvious scope violations.
#
# Boundary:
# - No automatic canon extraction yet.
# - No Microcycle execution.
# - No UI wiring.
# - No map redraw.
# - No global memory flooding.


def build_parent(label: str):
    return create_parent_orchestration_unit(
        label=label,
        parent_objective_ref=f"objective_{label.lower().replace(' ', '_')}",
        notes=(
            f"{label} parent canon should remain family-scoped and should not "
            "be treated as global backend memory."
        ),
    )


def add_child(parent, label: str, objective_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref="triad_001",
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.7 parent canon state test.",
    )


def test_create_and_attach_parent_canon_state() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    canon = create_parent_canon_state(
        parent_unit=parent,
        synthesis_notes="Normalize names and story facts across child outputs.",
        open_questions=[
            "Should the protagonist's father be alive or preserved as an Echo?",
        ],
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
        source_assignment_refs=[],
        notes="Normalized from child outputs.",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="primary_city",
        value="Vareth",
        category="setting",
        notes="Use Vareth as the archive-city.",
    )

    loaded = get_parent_canon_state(parent)

    assert loaded is not None
    assert loaded.parent_unit_ref == parent.parent_unit_id
    assert len(loaded.facts) == 2
    assert parent.metadata["latest_parent_canon_state_ref"] == loaded.canon_state_id
    assert parent.metadata["latest_parent_canon_fact_count"] == 2

    warnings = validate_parent_canon_state(
        parent_unit=parent,
        canon_state=loaded,
    )

    assert warnings == []

    print("PASS: create_and_attach_parent_canon_state")
    print(format_parent_canon_state(loaded))
    print()


def test_update_parent_canon_fact_preserves_old_value_as_alias() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Elyndor Vale",
        category="character",
        notes="Initial child output candidate.",
    )

    fact = add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
        aliases=["Kaelen", "Elyndor"],
        notes="Normalized parent canon name.",
    )

    loaded = get_parent_canon_state(parent)

    assert loaded is not None
    assert len(loaded.facts) == 1
    assert fact.value == "Kaelen Vale"
    assert "Elyndor Vale" in fact.aliases
    assert "Elyndor" in fact.aliases
    assert "Kaelen" in fact.aliases

    text = build_parent_canon_context_block(parent_unit=parent)

    assert "protagonist_name: Kaelen Vale" in text
    assert "Elyndor Vale" in text

    print("PASS: update_parent_canon_fact_preserves_old_value_as_alias")
    print(text)
    print()


def test_parent_canon_is_family_scoped_not_global() -> None:
    character_parent = build_parent("Character Creation")
    world_parent = build_parent("World Building")

    antagonist = add_child(
        character_parent,
        "Create antagonist profile",
        "objective_antagonist_profile",
    )

    add_or_update_parent_canon_fact(
        parent_unit=character_parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
    )

    add_or_update_parent_canon_fact(
        parent_unit=world_parent,
        key="secret_city",
        value="SHOULD_NOT_LEAK_TO_CHARACTER_PARENT",
        category="setting",
    )

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=character_parent,
        assignment_id=antagonist.assignment_id,
        runtime_topology=None,
    )

    assert "Kaelen Vale" in task.instructions
    assert "SHOULD_NOT_LEAK_TO_CHARACTER_PARENT" not in task.instructions

    print("PASS: parent_canon_is_family_scoped_not_global")
    print(task.instructions)
    print()


def test_child_runtime_task_includes_parent_canon_context() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    antagonist = add_child(
        parent,
        "Create antagonist profile",
        "objective_antagonist_profile",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="primary_relic",
        value="Lost Memory Key",
        category="artifact",
    )

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=antagonist.assignment_id,
        runtime_topology=None,
    )

    assert "FAMILY-SCOPED PARENT CANON CONTEXT" in task.instructions
    assert "PARENT CANON STATE" in task.instructions
    assert "protagonist_name: Kaelen Vale" in task.instructions
    assert "primary_relic: Lost Memory Key" in task.instructions

    print("PASS: child_runtime_task_includes_parent_canon_context")
    print(task.instructions)
    print()


def test_parent_synthesis_bundle_includes_parent_canon_context() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="primary_city",
        value="Vareth",
        category="setting",
    )

    bundle = build_parent_synthesis_bundle(
        parent_unit=parent,
        synthesis_goal="Synthesize the parent artifact using canon facts.",
    )

    assert "PARENT CANON STATE" in bundle.parent_canon_context
    assert "protagonist_name: Kaelen Vale" in bundle.parent_canon_context
    assert "primary_city: Vareth" in bundle.parent_canon_context

    print("PASS: parent_synthesis_bundle_includes_parent_canon_context")
    print(bundle.parent_canon_context)
    print()


def test_open_questions_appear_in_canon_context() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
    )

    add_parent_canon_open_question(
        parent_unit=parent,
        question="Should Master Veyra be alive, dead, or preserved as an Echo?",
    )

    context = build_parent_canon_context_block(parent_unit=parent)

    assert "OPEN QUESTIONS" in context
    assert "Master Veyra" in context

    print("PASS: open_questions_appear_in_canon_context")
    print(context)
    print()


def test_validate_parent_canon_state_catches_scope_violations() -> None:
    parent = build_parent("Fantasy Novel Concept Package")

    child = add_child(
        parent,
        "Create protagonist profile",
        "objective_protagonist_profile",
    )

    add_or_update_parent_canon_fact(
        parent_unit=parent,
        key="protagonist_name",
        value="Kaelen Vale",
        category="character",
        source_assignment_refs=[child.assignment_id],
    )

    loaded = get_parent_canon_state(parent)

    assert loaded is not None

    loaded.facts.append(
        ParentCanonFact(
            fact_id="bad_fact_wrong_parent",
            parent_unit_ref="wrong_parent",
            key="protagonist_name",
            value="Duplicate Bad Value",
            category="character",
            source_assignment_refs=["missing_assignment"],
            metadata={
                "raw_artifact_body_loaded": True,
            },
        )
    )

    warnings = validate_parent_canon_state(
        parent_unit=parent,
        canon_state=loaded,
    )

    assert "canon_fact_parent_ref_mismatch" in warnings
    assert "canon_fact_source_assignment_not_in_parent" in warnings
    assert "canon_fact_loaded_raw_artifact_body" in warnings
    assert "duplicate_accepted_canon_fact_keys" in warnings

    print("PASS: validate_parent_canon_state_catches_scope_violations")
    print(warnings)
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.7 PARENT CANON STATE SMOKE TESTS")
    print("=" * 80)
    print()

    test_create_and_attach_parent_canon_state()
    test_update_parent_canon_fact_preserves_old_value_as_alias()
    test_parent_canon_is_family_scoped_not_global()
    test_child_runtime_task_includes_parent_canon_context()
    test_parent_synthesis_bundle_includes_parent_canon_context()
    test_open_questions_appear_in_canon_context()
    test_validate_parent_canon_state_catches_scope_violations()

    print("=" * 80)
    print("ALL V4.10.7 PARENT CANON STATE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()