from __future__ import annotations

from project_workspace_plan import (
    REQUIRED_WORKSPACE_PATHS,
    WorkspacePathSpec,
    build_default_project_workspace_persistence_plan,
    format_project_workspace_persistence_plan,
    format_project_workspace_plan_validation_result,
    get_workspace_path_spec,
    validate_project_workspace_persistence_plan,
)


# ============================================================
# PROJECT CRANKSHAFT V4.8.5
# PROJECT WORKSPACE PERSISTENCE PLAN SMOKE TESTS
# ============================================================
#
# Purpose:
# - Prove the future project workspace shape is explicit.
# - Prove required files/folders are represented.
# - Prove ObjectiveTree and RuntimeTopology remain separate persistence targets.
# - Prove V4.8.5 does not implement save/load behavior.
#
# Boundary:
# - No actual file creation.
# - No save/load implementation.
# - No runtime mutation.
# - No Completion/Judgment changes.


def test_default_workspace_plan_is_valid() -> None:
    plan = build_default_project_workspace_persistence_plan()
    result = validate_project_workspace_persistence_plan(plan)

    assert result.is_valid, (
        f"Expected default workspace plan to be valid, warnings={result.warning_flags}"
    )

    print("PASS: default_workspace_plan_is_valid")
    print(format_project_workspace_persistence_plan(plan))
    print()
    print(format_project_workspace_plan_validation_result(result))
    print()


def test_required_workspace_paths_exist() -> None:
    plan = build_default_project_workspace_persistence_plan()

    plan_paths = {
        spec.path
        for spec in plan.path_specs
    }

    for required_path in REQUIRED_WORKSPACE_PATHS:
        assert required_path in plan_paths, (
            f"Missing required workspace path: {required_path}"
        )

    print("PASS: required_workspace_paths_exist")
    print(f"Required paths: {', '.join(REQUIRED_WORKSPACE_PATHS)}")
    print()


def test_objective_tree_and_runtime_topology_are_separate_targets() -> None:
    plan = build_default_project_workspace_persistence_plan()

    objective_tree_spec = get_workspace_path_spec(
        plan,
        "objective_tree.json",
    )
    runtime_topology_spec = get_workspace_path_spec(
        plan,
        "runtime_topology.json",
    )

    assert objective_tree_spec.path != runtime_topology_spec.path
    assert objective_tree_spec.planned_source == "ObjectiveTree"
    assert runtime_topology_spec.planned_source == "RuntimeTopology"

    assert "what work exists" in objective_tree_spec.notes.lower()
    assert "runtime structure" in runtime_topology_spec.notes.lower()

    print("PASS: objective_tree_and_runtime_topology_are_separate_targets")
    print(f"ObjectiveTree path: {objective_tree_spec.path}")
    print(f"RuntimeTopology path: {runtime_topology_spec.path}")
    print()


def test_workspace_plan_keeps_history_optional_for_first_pass() -> None:
    plan = build_default_project_workspace_persistence_plan()

    history_spec = get_workspace_path_spec(
        plan,
        "history/",
    )

    assert history_spec.kind == "folder"
    assert not history_spec.required_for_first_persistence_pass

    print("PASS: workspace_plan_keeps_history_optional_for_first_pass")
    print(f"History required first pass: {history_spec.required_for_first_persistence_pass}")
    print()


def test_workspace_plan_has_no_save_load_functions() -> None:
    import project_workspace_plan

    forbidden_names = [
        "save_project_workspace",
        "load_project_workspace",
        "write_project_workspace",
        "read_project_workspace",
    ]

    for name in forbidden_names:
        assert not hasattr(project_workspace_plan, name), (
            f"V4.8.5 should not implement {name}"
        )

    print("PASS: workspace_plan_has_no_save_load_functions")
    print("No save/load implementation exists in project_workspace_plan.py")
    print()


def test_validation_catches_duplicate_paths() -> None:
    plan = build_default_project_workspace_persistence_plan()

    plan.path_specs.append(
        WorkspacePathSpec(
            path="project.json",
            kind="file",
            purpose="Duplicate test path.",
            planned_source="Test",
        )
    )

    result = validate_project_workspace_persistence_plan(plan)

    assert not result.is_valid
    assert "duplicate_workspace_paths" in result.warning_flags

    print("PASS: validation_catches_duplicate_paths")
    print(format_project_workspace_plan_validation_result(result))
    print()


def test_validation_catches_missing_required_path() -> None:
    plan = build_default_project_workspace_persistence_plan()

    plan.path_specs = [
        spec
        for spec in plan.path_specs
        if spec.path != "runtime_topology.json"
    ]

    result = validate_project_workspace_persistence_plan(plan)

    assert not result.is_valid
    assert "missing_required_workspace_path" in result.warning_flags

    print("PASS: validation_catches_missing_required_path")
    print(format_project_workspace_plan_validation_result(result))
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.8.5 PROJECT WORKSPACE PERSISTENCE PLAN SMOKE TESTS")
    print("=" * 80)

    test_default_workspace_plan_is_valid()
    test_required_workspace_paths_exist()
    test_objective_tree_and_runtime_topology_are_separate_targets()
    test_workspace_plan_keeps_history_optional_for_first_pass()
    test_workspace_plan_has_no_save_load_functions()
    test_validation_catches_duplicate_paths()
    test_validation_catches_missing_required_path()

    print("=" * 80)
    print("ALL V4.8.5 PROJECT WORKSPACE PERSISTENCE PLAN SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()