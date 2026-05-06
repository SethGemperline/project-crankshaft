from __future__ import annotations

from types import SimpleNamespace

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    add_child_work_assignment,
    attach_output_artifact_path_to_child_assignment,
    attach_runtime_task_ref_to_child_assignment,
    create_parent_orchestration_unit,
    record_child_result_summary,
    transition_child_assignment_status,
)

from parent_canon import (
    build_parent_canon_context_block,
    get_parent_canon_state,
)

from parent_synthesis import (
    build_parent_synthesis_bundle,
    build_runtime_task_from_parent_synthesis,
)

from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.10.10
# NEUTRAL DEMO CANON SEED TESTS
# ============================================================
#
# Purpose:
# - Prove the UI demo canon seed no longer injects hardcoded fantasy/story motifs.
# - Prove neutral canon derives useful hints from the active objective/job.
# - Prove parent synthesis task construction can proceed without story leakage.
#
# Boundary:
# - No UI automation.
# - No Tk window construction.
# - No Microcycle execution.
# - No operator auto-approval.
# - No ObjectiveTree or RuntimeTopology mutation.


FORBIDDEN_STORY_TERMS = [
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


def make_fake_field(
    *,
    field_id: str,
    label: str,
    formulations=None,
    description: str = "",
    success_notes: str = "",
    parent_field_id=None,
):
    return SimpleNamespace(
        field_id=field_id,
        label=label,
        formulations=formulations or [],
        description=description,
        success_notes=success_notes,
        parent_field_id=parent_field_id,
    )


def make_shell_stub():
    root_field = make_fake_field(
        field_id="field_root_neutral_demo",
        label="Prototype Planning Package",
        formulations=[
            "Create a compact implementation planning package.",
            "Organize accepted child outputs into a useful parent artifact.",
        ],
        description=(
            "Coordinate child outputs for a neutral prototype planning objective."
        ),
        success_notes=(
            "The parent artifact should summarize accepted child work, preserve "
            "constraints, and identify unresolved decisions."
        ),
    )

    local_field = make_fake_field(
        field_id="field_local_neutral_demo",
        label="Implementation Planning Parent Artifact",
        formulations=[
            "Synthesize accepted child summaries into an implementation planning artifact.",
            "Keep the output bounded, inspectable, and useful for operator review.",
        ],
        description=(
            "The local objective is to produce a neutral parent synthesis artifact."
        ),
        success_notes=(
            "The result should include scope, accepted child contributions, open "
            "questions, and next-step recommendations."
        ),
        parent_field_id=root_field.field_id,
    )

    job = SimpleNamespace(
        root_objective_field=root_field,
        local_objective_field=local_field,
    )

    cycle = SimpleNamespace(job=job)

    return SimpleNamespace(
        cycle=cycle,
        parent_orchestration_unit=None,
        drawer_lines=[],
        _append_drawer_line=lambda message: None,
    )


def seed_neutral_canon(parent):
    shell_stub = make_shell_stub()

    CrankshaftUIShell.seed_demo_parent_canon_state(
        shell_stub,
        parent_unit=parent,
        quiet=True,
    )


def assert_no_forbidden_story_terms(text: str, *, label: str) -> None:
    lowered = text.lower()

    found = [
        term
        for term in FORBIDDEN_STORY_TERMS
        if term in lowered
    ]

    assert not found, (
        f"{label}: found forbidden story-specific terms: {found}\n\n{text}"
    )


def complete_child_with_summary(parent, assignment, *, summary_text: str):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready for neutral canon test completion.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for neutral canon test completion.",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for neutral canon test completion.",
    )

    attach_runtime_task_ref_to_child_assignment(
        parent,
        assignment.assignment_id,
        runtime_task_ref=f"runtime_task_{assignment.assignment_id[-8:]}",
    )

    attach_output_artifact_path_to_child_assignment(
        parent,
        assignment.assignment_id,
        accepted_output_artifact_path=f"runtime_task_outputs/{assignment.assignment_id}.md",
    )

    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_COMPLETE,
        reason="Complete for neutral canon test.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=assignment.accepted_output_artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def test_neutral_demo_canon_seed_has_no_hardcoded_story_motifs() -> None:
    parent = create_parent_orchestration_unit(
        label="Prototype Planning Parent Unit",
        parent_objective_ref="objective_prototype_planning_parent",
        notes="Coordinate neutral planning child assignments.",
    )

    seed_neutral_canon(parent)

    canon_state = get_parent_canon_state(parent)
    assert canon_state is not None

    context = build_parent_canon_context_block(parent_unit=parent)

    assert "project_domain" in context
    assert "artifact_goal" in context
    assert "coordination_scope" in context
    assert "context_policy" in context

    assert_no_forbidden_story_terms(
        context,
        label="neutral_demo_canon_seed_has_no_hardcoded_story_motifs",
    )

    print("PASS: neutral_demo_canon_seed_has_no_hardcoded_story_motifs")
    print(context)
    print()


def test_neutral_demo_canon_derives_from_active_objective_fields() -> None:
    parent = create_parent_orchestration_unit(
        label="Prototype Planning Parent Unit",
        parent_objective_ref="objective_prototype_planning_parent",
        notes="Coordinate neutral planning child assignments.",
    )

    seed_neutral_canon(parent)

    context = build_parent_canon_context_block(parent_unit=parent)

    assert "Implementation Planning Parent Artifact" in context
    assert (
        "accepted child contributions" in context
        or "accepted child work" in context
    )
    assert (
        "open questions" in context
        or "unresolved decisions" in context
    )

    assert_no_forbidden_story_terms(
        context,
        label="neutral_demo_canon_derives_from_active_objective_fields",
    )

    print("PASS: neutral_demo_canon_derives_from_active_objective_fields")
    print(context)
    print()


def test_parent_synthesis_task_after_neutral_seed_has_no_story_leakage() -> None:
    parent = create_parent_orchestration_unit(
        label="Prototype Planning Parent Unit",
        parent_objective_ref="objective_prototype_planning_parent",
        notes="Coordinate neutral planning child assignments.",
    )

    seed_neutral_canon(parent)

    scope_child = add_child_work_assignment(
        parent,
        label="Define implementation scope",
        objective_ref="objective_define_implementation_scope",
        runtime_target_ref="triad_001",
        instructions="Define the implementation scope for a neutral prototype planning pass.",
        scope_notes="Keep the scope bounded and operator-reviewable.",
    )

    risk_child = add_child_work_assignment(
        parent,
        label="Review implementation risks",
        objective_ref="objective_review_implementation_risks",
        runtime_target_ref="triad_001",
        instructions="Review implementation risks and unresolved decisions.",
        scope_notes="Keep risk notes compact and actionable.",
    )

    complete_child_with_summary(
        parent,
        scope_child,
        summary_text=(
            "Accepted scope summary: first pass should define the smallest useful "
            "implementation slice, required constraints, and handoff expectations."
        ),
    )

    complete_child_with_summary(
        parent,
        risk_child,
        summary_text=(
            "Accepted risk summary: unresolved decisions should be listed before "
            "operator approval of the final parent artifact."
        ),
    )

    bundle = build_parent_synthesis_bundle(
        parent_unit=parent,
        synthesis_goal="Create a neutral parent implementation planning artifact.",
    )

    task, result = build_runtime_task_from_parent_synthesis(
        parent_unit=parent,
        runtime_target_ref="triad_001",
        runtime_topology=None,
        synthesis_goal="Create a neutral parent implementation planning artifact.",
    )

    combined_text = "\n\n".join(
        [
            build_parent_canon_context_block(parent_unit=parent),
            bundle.synthesis_goal,
            task.label,
            task.instructions,
            str(task.metadata),
        ]
    )

    assert task.created_by == "parent_synthesis"
    assert task.metadata["parent_unit_ref"] == parent.parent_unit_id
    assert task.metadata["parent_synthesis_source_child_count"] == 2

    assert_no_forbidden_story_terms(
        combined_text,
        label="parent_synthesis_task_after_neutral_seed_has_no_story_leakage",
    )

    print("PASS: parent_synthesis_task_after_neutral_seed_has_no_story_leakage")
    print(task.instructions)
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.10 NEUTRAL DEMO CANON SEED TESTS")
    print("=" * 80)
    print()

    test_neutral_demo_canon_seed_has_no_hardcoded_story_motifs()
    test_neutral_demo_canon_derives_from_active_objective_fields()
    test_parent_synthesis_task_after_neutral_seed_has_no_story_leakage()

    print("=" * 80)
    print("ALL V4.10.10 NEUTRAL DEMO CANON SEED TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()