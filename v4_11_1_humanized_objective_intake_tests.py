from __future__ import annotations

import inspect

from agent_runtime import build_job_from_input
from ui_shell import CrankshaftUIShell


# ============================================================
# PROJECT CRANKSHAFT V4.11.1
# HUMANIZED OBJECTIVE INTAKE TESTS
# ============================================================
#
# Purpose:
# - Prove operator-created jobs preserve humanized intake fields.
# - Prove unrelated objectives do not inherit the old Project Crankshaft default.
# - Prove the New Objective / Job UI no longer pre-fills old default job text.
# - Prove V4.11.1 does not decompose or mutate parent structure.
#
# Boundary:
# - No decomposition proposal generation.
# - No ParentOrchestrationUnit creation.
# - No RuntimeTask creation.
# - No ObjectiveTree mutation.
# - No Tk window construction.


FORBIDDEN_DEFAULT_LEAK_TERMS = [
    "project crankshaft one-page concept brief",
    "crankshaft concept brief draft",
    "crankshaft metaphor",
    "triadic ai runtime/orchestration framework",
    "investor-facing overview of project crankshaft",
]


def assert_no_default_leak(text: str, *, label: str) -> None:
    lowered = text.lower()

    found = [
        term
        for term in FORBIDDEN_DEFAULT_LEAK_TERMS
        if term in lowered
    ]

    assert not found, (
        f"{label}: found old default Project Crankshaft intake leakage: {found}\n\n{text}"
    )


def join_job_text(job) -> str:
    root = job.root_objective_field
    local = job.local_objective_field

    parts = [
        job.job_id,
        job.triad_ref,
        root.field_id,
        root.label,
        " ".join(root.formulations),
        root.description or "",
        root.success_notes or "",
        local.field_id,
        local.label,
        " ".join(local.formulations),
        local.description or "",
        local.success_notes or "",
        job.shared_context,
    ]

    return "\n".join(parts)


def test_operator_defined_non_crankshaft_job_has_no_default_leakage() -> None:
    job = build_job_from_input(
        objective_label="Build a Backyard Waterslide Concept",
        objective_description=(
            "Create a practical backyard waterslide concept for a family summer project. "
            "Include layout, safety, materials, setup steps, and review criteria."
        ),
        artifact_target="Backyard waterslide concept plan",
        constraints=(
            "Constraints / must-haves / scope limits:\n"
            "Keep it realistic for a small backyard and avoid permanent construction.\n\n"
            "Avoid / exclusions:\n"
            "Do not design a commercial waterpark or unsafe ramp.\n\n"
            "Operator notes / audience / intended use:\n"
            "This is for a parent comparing simple summer project options."
        ),
        triad_ref="triad_001",
    )

    text = join_job_text(job)

    assert "Build a Backyard Waterslide Concept" in text
    assert "Backyard waterslide concept plan" in text
    assert "small backyard" in text
    assert "Do not design a commercial waterpark" in text
    assert "parent comparing simple summer project options" in text

    assert_no_default_leak(
        text,
        label="operator_defined_non_crankshaft_job_has_no_default_leakage",
    )

    print("PASS: operator_defined_non_crankshaft_job_has_no_default_leakage")
    print(text)
    print()


def test_humanized_context_package_preserves_all_extra_fields() -> None:
    package = CrankshaftUIShell._build_humanized_objective_context_package(
        constraints="Keep it prototype-sized and under two pages.",
        avoid="Do not turn this into a whole business plan.",
        operator_notes="Audience is a tired but technical operator reviewing options.",
    )

    assert "Constraints / must-haves / scope limits:" in package
    assert "Keep it prototype-sized" in package

    assert "Avoid / exclusions:" in package
    assert "Do not turn this into a whole business plan." in package

    assert "Operator notes / audience / intended use:" in package
    assert "tired but technical operator" in package

    assert_no_default_leak(
        package,
        label="humanized_context_package_preserves_all_extra_fields",
    )

    print("PASS: humanized_context_package_preserves_all_extra_fields")
    print(package)
    print()


def test_new_objective_dialog_uses_humanized_labels_and_no_prefill() -> None:
    source = inspect.getsource(CrankshaftUIShell.open_new_objective_dialog)

    assert "Objective" in source
    assert "Description" in source
    assert "Output" in source
    assert "Audience" in source
    assert "Avoid" in source
    assert "Constraints" in source

    assert "current_job = self.cycle.job" not in source
    assert "root_objective_field.label" not in source
    assert "local_objective_field.label" not in source
    assert "root_objective_field.success_notes" not in source

    assert "build_objective_decomposition_proposal" not in source
    assert "create_parent_orchestration_unit" not in source
    assert "add_child_work_assignment" not in source

    print("PASS: new_objective_dialog_uses_humanized_labels_and_no_prefill")
    print()


def test_start_new_job_helper_accepts_avoid_and_operator_notes_without_decomposition() -> None:
    source = inspect.getsource(CrankshaftUIShell._start_new_job_from_values)

    assert "avoid: str = \"\"" in source
    assert "operator_notes: str = \"\"" in source
    assert "_build_humanized_objective_context_package" in source
    assert "self.cycle.start_new_job" in source

    assert "build_objective_decomposition_proposal" not in source
    assert "create_parent_orchestration_unit" not in source
    assert "add_child_work_assignment" not in source
    assert "create_runtime_task" not in source

    print("PASS: start_new_job_helper_accepts_avoid_and_operator_notes_without_decomposition")
    print()


def run_smoke_tests() -> None:
    print("=" * 80)
    print("V4.11.1 HUMANIZED OBJECTIVE INTAKE TESTS")
    print("=" * 80)
    print()

    test_operator_defined_non_crankshaft_job_has_no_default_leakage()
    test_humanized_context_package_preserves_all_extra_fields()
    test_new_objective_dialog_uses_humanized_labels_and_no_prefill()
    test_start_new_job_helper_accepts_avoid_and_operator_notes_without_decomposition()

    print("=" * 80)
    print("ALL V4.11.1 HUMANIZED OBJECTIVE INTAKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    run_smoke_tests()