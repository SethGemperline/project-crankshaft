from __future__ import annotations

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

from parent_dependency import (
    build_parent_dependency_plan,
    ensure_child_assignment_dependencies_satisfied,
    format_parent_dependency_plan,
    promote_dependency_ready_child_assignments,
    select_next_dependency_ready_child_assignment,
    set_child_assignment_dependencies,
)

from parent_orchestration_bridge import (
    build_runtime_task_from_child_assignment,
)


# ============================================================
# PROJECT CRANKSHAFT V4.10.8
# DEPENDENCY-AWARE CHILD EXECUTION SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove child assignments can depend on completed sibling assignments.
# - Prove dependency-ready children can be selected/promoted.
# - Prove incomplete dependencies block RuntimeTask construction.
# - Prove dependency scope stays inside one parent family.
# - Prove cycles are detected.
#
# Boundary:
# - No Microcycle execution.
# - No UI wiring.
# - No map redraw.
# - No autonomous execution.


def build_parent():
    return create_parent_orchestration_unit(
        label="Fantasy Novel Concept Package",
        parent_objective_ref="objective_fantasy_novel_concept_package",
        notes="Dependency-aware child execution test parent.",
    )


def add_child(parent, label: str, objective_ref: str):
    return add_child_work_assignment(
        parent,
        label=label,
        objective_ref=objective_ref,
        runtime_target_ref="triad_001",
        instructions=f"Produce child artifact for: {label}.",
        scope_notes="V4.10.8 dependency-aware child execution test.",
    )


def complete_child_with_summary(parent, assignment, *, summary_text: str):
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_READY,
        reason="Ready for dependency test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_ACTIVE,
        reason="Active for dependency test completion.",
    )
    transition_child_assignment_status(
        parent,
        assignment.assignment_id,
        CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
        reason="Review pending for dependency test completion.",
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
        reason="Complete for dependency test.",
    )

    return record_child_result_summary(
        parent,
        assignment.assignment_id,
        summary_text=summary_text,
        artifact_path=assignment.accepted_output_artifact_path,
        runtime_task_ref=assignment.runtime_task_ref,
        operator_decision_ref=f"operator_review_{assignment.assignment_id[-8:]}",
    )


def build_story_parent_with_dependencies():
    parent = build_parent()

    premise = add_child(parent, "Create premise and genre definition", "objective_premise")
    protagonist = add_child(parent, "Create protagonist profile", "objective_protagonist")
    antagonist = add_child(parent, "Create antagonist profile", "objective_antagonist")
    setting = add_child(parent, "Create setting seed", "objective_setting")
    act_structure = add_child(parent, "Create act structure", "objective_act_structure")
    first_scene = add_child(parent, "Draft first scene outline", "objective_first_scene")
    continuity = add_child(parent, "Review continuity across accepted outputs", "objective_continuity")

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=protagonist.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id],
        dependency_notes="Protagonist should use accepted premise.",
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=antagonist.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id, protagonist.assignment_id],
        dependency_notes="Antagonist should know premise and protagonist.",
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=setting.assignment_id,
        depends_on_assignment_refs=[premise.assignment_id],
        dependency_notes="Setting should use accepted premise.",
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=act_structure.assignment_id,
        depends_on_assignment_refs=[
            premise.assignment_id,
            protagonist.assignment_id,
            antagonist.assignment_id,
            setting.assignment_id,
        ],
        dependency_notes="Act structure needs story foundation and character system.",
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=first_scene.assignment_id,
        depends_on_assignment_refs=[
            act_structure.assignment_id,
            protagonist.assignment_id,
            setting.assignment_id,
        ],
        dependency_notes="First scene needs act structure, protagonist, and setting.",
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=continuity.assignment_id,
        depends_on_assignment_refs=[
            premise.assignment_id,
            protagonist.assignment_id,
            antagonist.assignment_id,
            setting.assignment_id,
            act_structure.assignment_id,
            first_scene.assignment_id,
        ],
        dependency_notes="Continuity review needs all accepted child outputs.",
    )

    return parent, {
        "premise": premise,
        "protagonist": protagonist,
        "antagonist": antagonist,
        "setting": setting,
        "act_structure": act_structure,
        "first_scene": first_scene,
        "continuity": continuity,
    }


def test_initial_dependency_plan_only_premise_ready() -> None:
    parent, children = build_story_parent_with_dependencies()

    plan = build_parent_dependency_plan(parent)

    assert plan.next_assignment_ref == children["premise"].assignment_id
    assert plan.ready_assignment_refs == [children["premise"].assignment_id]
    assert children["protagonist"].assignment_id in plan.blocked_assignment_refs
    assert children["antagonist"].assignment_id in plan.blocked_assignment_refs

    print("PASS: initial_dependency_plan_only_premise_ready")
    print(format_parent_dependency_plan(plan))
    print()


def test_after_premise_complete_protagonist_and_setting_ready() -> None:
    parent, children = build_story_parent_with_dependencies()

    complete_child_with_summary(
        parent,
        children["premise"],
        summary_text="Premise accepted: Kaelen seeks the Lost Memory Key in Vareth.",
    )

    plan = build_parent_dependency_plan(parent)

    assert children["protagonist"].assignment_id in plan.ready_assignment_refs
    assert children["setting"].assignment_id in plan.ready_assignment_refs
    assert children["antagonist"].assignment_id not in plan.ready_assignment_refs

    promoted = promote_dependency_ready_child_assignments(parent_unit=parent)

    promoted_refs = [assignment.assignment_id for assignment in promoted]

    assert children["protagonist"].assignment_id in promoted_refs
    assert children["setting"].assignment_id in promoted_refs
    assert children["protagonist"].status == CHILD_ASSIGNMENT_STATUS_READY
    assert children["setting"].status == CHILD_ASSIGNMENT_STATUS_READY

    print("PASS: after_premise_complete_protagonist_and_setting_ready")
    print(format_parent_dependency_plan(build_parent_dependency_plan(parent)))
    print()


def test_bridge_rejects_child_with_unmet_dependencies() -> None:
    parent, children = build_story_parent_with_dependencies()

    try:
        build_runtime_task_from_child_assignment(
            parent_unit=parent,
            assignment_id=children["antagonist"].assignment_id,
            runtime_topology=None,
        )
    except ValueError as exc:
        assert "dependencies are not complete" in str(exc)
        print("PASS: bridge_rejects_child_with_unmet_dependencies")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected unmet dependencies to block RuntimeTask construction.")


def test_bridge_allows_child_after_dependencies_complete() -> None:
    parent, children = build_story_parent_with_dependencies()

    complete_child_with_summary(
        parent,
        children["premise"],
        summary_text="Premise accepted.",
    )

    complete_child_with_summary(
        parent,
        children["protagonist"],
        summary_text="Protagonist accepted.",
    )

    state = ensure_child_assignment_dependencies_satisfied(
        parent_unit=parent,
        assignment_id=children["antagonist"].assignment_id,
    )

    assert state.dependencies_satisfied

    task, result = build_runtime_task_from_child_assignment(
        parent_unit=parent,
        assignment_id=children["antagonist"].assignment_id,
        runtime_topology=None,
    )

    assert task.task_id
    assert task.label == "Create antagonist profile"
    assert children["antagonist"].runtime_task_ref == task.task_id
    assert children["antagonist"].status == CHILD_ASSIGNMENT_STATUS_READY

    print("PASS: bridge_allows_child_after_dependencies_complete")
    print(task.instructions)
    print()


def test_select_next_dependency_ready_child_assignment() -> None:
    parent, children = build_story_parent_with_dependencies()

    selected = select_next_dependency_ready_child_assignment(parent_unit=parent)

    assert selected is not None
    assert selected.assignment_id == children["premise"].assignment_id

    complete_child_with_summary(
        parent,
        children["premise"],
        summary_text="Premise accepted.",
    )

    selected_after = select_next_dependency_ready_child_assignment(parent_unit=parent)

    assert selected_after is not None
    assert selected_after.assignment_id in {
        children["protagonist"].assignment_id,
        children["setting"].assignment_id,
    }

    print("PASS: select_next_dependency_ready_child_assignment")
    print(f"Initial selected: {selected.assignment_id}")
    print(f"After premise selected: {selected_after.assignment_id}")
    print()


def test_dependencies_do_not_cross_parent_boundaries() -> None:
    character_parent = build_parent()
    world_parent = create_parent_orchestration_unit(
        label="World Building",
        parent_objective_ref="objective_world_building",
    )

    protagonist = add_child(
        character_parent,
        "Create protagonist profile",
        "objective_protagonist",
    )

    forbidden_city = add_child_work_assignment(
        world_parent,
        label="Create forbidden city",
        objective_ref="objective_forbidden_city",
        runtime_target_ref="triad_001",
        instructions="Create the city.",
    )

    try:
        set_child_assignment_dependencies(
            parent_unit=character_parent,
            assignment_id=protagonist.assignment_id,
            depends_on_assignment_refs=[forbidden_city.assignment_id],
        )
    except ValueError as exc:
        assert "not a child of this parent" in str(exc)
        print("PASS: dependencies_do_not_cross_parent_boundaries")
        print(str(exc))
        print()
        return

    raise AssertionError("Expected cross-parent dependency to fail.")


def test_dependency_cycle_is_detected_and_blocks_ready_state() -> None:
    parent = build_parent()

    child_a = add_child(parent, "Child A", "objective_a")
    child_b = add_child(parent, "Child B", "objective_b")

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=child_a.assignment_id,
        depends_on_assignment_refs=[child_b.assignment_id],
    )

    set_child_assignment_dependencies(
        parent_unit=parent,
        assignment_id=child_b.assignment_id,
        depends_on_assignment_refs=[child_a.assignment_id],
    )

    plan = build_parent_dependency_plan(parent)

    assert plan.dependency_cycles
    assert child_a.assignment_id not in plan.ready_assignment_refs
    assert child_b.assignment_id not in plan.ready_assignment_refs

    try:
        ensure_child_assignment_dependencies_satisfied(
            parent_unit=parent,
            assignment_id=child_a.assignment_id,
        )
    except ValueError as exc:
        assert "cycle" in str(exc)
        print("PASS: dependency_cycle_is_detected_and_blocks_ready_state")
        print(format_parent_dependency_plan(plan))
        print(str(exc))
        print()
        return

    raise AssertionError("Expected dependency cycle to block child assignment.")


def test_continuity_review_only_ready_after_all_children_complete() -> None:
    parent, children = build_story_parent_with_dependencies()

    for key in [
        "premise",
        "protagonist",
        "antagonist",
        "setting",
        "act_structure",
    ]:
        complete_child_with_summary(
            parent,
            children[key],
            summary_text=f"{key} accepted.",
        )

    plan_before = build_parent_dependency_plan(parent)

    assert children["continuity"].assignment_id not in plan_before.ready_assignment_refs

    complete_child_with_summary(
        parent,
        children["first_scene"],
        summary_text="first_scene accepted.",
    )

    plan_after = build_parent_dependency_plan(parent)

    assert children["continuity"].assignment_id in plan_after.ready_assignment_refs

    print("PASS: continuity_review_only_ready_after_all_children_complete")
    print(format_parent_dependency_plan(plan_after))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.10.8 DEPENDENCY-AWARE CHILD EXECUTION SMOKE TESTS")
    print("=" * 80)
    print()

    test_initial_dependency_plan_only_premise_ready()
    test_after_premise_complete_protagonist_and_setting_ready()
    test_bridge_rejects_child_with_unmet_dependencies()
    test_bridge_allows_child_after_dependencies_complete()
    test_select_next_dependency_ready_child_assignment()
    test_dependencies_do_not_cross_parent_boundaries()
    test_dependency_cycle_is_detected_and_blocks_ready_state()
    test_continuity_review_only_ready_after_all_children_complete()

    print("=" * 80)
    print("ALL V4.10.8 DEPENDENCY-AWARE CHILD EXECUTION TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()