from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import List


# ============================================================
# PROJECT CRANKSHAFT V4.8.5
# PROJECT WORKSPACE PERSISTENCE PLANNING CHECKPOINT
# ============================================================
#
# Purpose:
# - Define what a future Project Crankshaft project folder should save.
# - Make the future persistence shape explicit before implementing save/load.
# - Preserve the V4.8 architecture distinction:
#     ObjectiveTree = what work exists
#     RuntimeTopology = what runtime structure exists to do the work
#
# Boundary:
# - This does NOT save files.
# - This does NOT load files.
# - This does NOT mutate runtime.
# - This does NOT create folders.
# - This does NOT serialize live objects yet.
# - This does NOT implement project open/save UI yet.


PROJECT_WORKSPACE_PLAN_VERSION = "v4_8_5_project_workspace_persistence_plan"


@dataclass
class WorkspacePathSpec:
    """
    One planned file or folder inside a future Project Crankshaft workspace.
    """

    path: str
    kind: str
    purpose: str
    planned_source: str
    required_for_first_persistence_pass: bool = True
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ProjectWorkspacePersistencePlan:
    """
    Planning contract for future project persistence.

    This is a design checkpoint, not a save/load implementation.
    """

    plan_version: str
    workspace_model_name: str
    folder_model: str
    summary: str
    path_specs: List[WorkspacePathSpec] = field(default_factory=list)
    protected_boundaries: List[str] = field(default_factory=list)
    future_work: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ProjectWorkspacePlanValidationCheck:
    check_name: str
    passed: bool
    notes: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ProjectWorkspacePlanValidationResult:
    is_valid: bool
    checks: List[ProjectWorkspacePlanValidationCheck] = field(default_factory=list)
    warning_flags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


REQUIRED_WORKSPACE_PATHS = [
    "project.json",
    "objective_tree.json",
    "runtime_topology.json",
    "triad_registry.json",
    "artifacts/",
    "history/",
    "settings.json",
]


def build_default_project_workspace_persistence_plan() -> ProjectWorkspacePersistencePlan:
    """
    Build the default future workspace persistence plan.

    This describes the folder shape Project Crankshaft should eventually use
    when opening/saving projects across sessions.
    """

    return ProjectWorkspacePersistencePlan(
        plan_version=PROJECT_WORKSPACE_PLAN_VERSION,
        workspace_model_name="Project Crankshaft Project Workspace",
        folder_model="VS-Code-like folder workspace",
        summary=(
            "A future Project Crankshaft workspace should allow the operator to "
            "open a project folder and resume objectives, runtime topology, "
            "assignments, artifacts, history, and settings."
        ),
        path_specs=[
            WorkspacePathSpec(
                path="project.json",
                kind="file",
                purpose=(
                    "Store project metadata, active objective references, project title, "
                    "created/updated timestamps, and compatibility/version information."
                ),
                planned_source="ProjectWorkspace metadata",
                notes="Future root manifest for opening a project folder.",
            ),
            WorkspacePathSpec(
                path="objective_tree.json",
                kind="file",
                purpose=(
                    "Store the ObjectiveTree: objective nodes, parent/child structure, "
                    "statuses, descriptions, notes, metadata, and assigned triad refs."
                ),
                planned_source="ObjectiveTree",
                notes="Answers what work exists.",
            ),
            WorkspacePathSpec(
                path="runtime_topology.json",
                kind="file",
                purpose=(
                    "Store RuntimeTopology: runtime agent nodes, runtime triad/work cells, "
                    "links, parent/child triad relationships, and topology-only assignments."
                ),
                planned_source="RuntimeTopology",
                notes="Answers what runtime structure exists to do the work.",
            ),
            WorkspacePathSpec(
                path="triad_registry.json",
                kind="file",
                purpose=(
                    "Store TriadRegistry: triad registrations, objective assignments, "
                    "triad statuses, parent triad refs, child triad refs, and purpose notes."
                ),
                planned_source="TriadRegistry",
                notes="Bridges objective structure and runtime triad assignment records.",
            ),
            WorkspacePathSpec(
                path="artifacts/",
                kind="folder",
                purpose=(
                    "Store generated project artifacts such as drafts, reports, outlines, "
                    "briefs, summaries, or other user-facing outputs."
                ),
                planned_source="Artifact outputs",
                notes="Folder only in this planning checkpoint; no artifact writer yet.",
            ),
            WorkspacePathSpec(
                path="history/",
                kind="folder",
                purpose=(
                    "Store optional event history, completion history, judgment snapshots, "
                    "runtime logs, and future audit records."
                ),
                planned_source="Runtime / Completion / Judgment history",
                required_for_first_persistence_pass=False,
                notes="May be partial or optional in the first implementation.",
            ),
            WorkspacePathSpec(
                path="settings.json",
                kind="file",
                purpose=(
                    "Store project-level settings, model/backend configuration placeholders, "
                    "UI preferences, and future persistence compatibility flags."
                ),
                planned_source="Project settings",
                notes="Does not store secrets or external credentials.",
            ),
        ],
        protected_boundaries=[
            "Do not implement save/load in V4.8.5.",
            "Do not mutate Microcycle while building the persistence plan.",
            "Do not let Judgment control runtime behavior.",
            "Do not replace Completion authority.",
            "Do not create autonomous routing or spawning.",
            "Keep ObjectiveTree and RuntimeTopology as separate saved concepts.",
            "Treat project persistence as operator-controlled.",
        ],
        future_work=[
            "Define ProjectWorkspace runtime container.",
            "Implement object-to-dict serialization for ObjectiveTree, RuntimeTopology, and TriadRegistry.",
            "Implement save_project_workspace(folder_path).",
            "Implement load_project_workspace(folder_path).",
            "Add File > Open Project and File > Save Project wiring.",
            "Add migration/version checks for old project folders.",
            "Add artifact/history persistence only after core structure persistence is stable.",
        ],
    )


def get_workspace_path_spec(
    plan: ProjectWorkspacePersistencePlan,
    path: str,
) -> WorkspacePathSpec:
    for spec in plan.path_specs:
        if spec.path == path:
            return spec

    raise KeyError(f"No workspace path spec found: {path}")


def validate_project_workspace_persistence_plan(
    plan: ProjectWorkspacePersistencePlan,
) -> ProjectWorkspacePlanValidationResult:
    checks: List[ProjectWorkspacePlanValidationCheck] = []
    warning_flags: List[str] = []

    def add_check(check_name: str, passed: bool, notes: str = "") -> None:
        checks.append(
            ProjectWorkspacePlanValidationCheck(
                check_name=check_name,
                passed=passed,
                notes=notes,
            )
        )

    add_check(
        "plan_has_version",
        bool(plan.plan_version),
        "Persistence plan should have a version.",
    )

    add_check(
        "plan_has_workspace_model_name",
        bool(plan.workspace_model_name),
        "Persistence plan should name the workspace model.",
    )

    paths = [spec.path for spec in plan.path_specs]
    duplicate_paths = sorted(
        {
            path
            for path in paths
            if paths.count(path) > 1
        }
    )

    add_check(
        "paths_are_unique",
        not duplicate_paths,
        f"duplicate_paths={duplicate_paths if duplicate_paths else 'none'}",
    )

    if duplicate_paths:
        warning_flags.append("duplicate_workspace_paths")

    for required_path in REQUIRED_WORKSPACE_PATHS:
        exists = required_path in paths
        add_check(
            f"required_path_exists:{required_path}",
            exists,
            "Required future workspace path should be represented.",
        )
        if not exists:
            warning_flags.append("missing_required_workspace_path")

    for spec in plan.path_specs:
        path_ok = bool(spec.path)
        kind_ok = spec.kind in {"file", "folder"}
        purpose_ok = bool(spec.purpose)
        source_ok = bool(spec.planned_source)

        add_check(
            f"path_has_value:{spec.path or 'missing'}",
            path_ok,
            "Every path spec should have a path.",
        )
        add_check(
            f"path_kind_supported:{spec.path or 'missing'}",
            kind_ok,
            f"kind={spec.kind}",
        )
        add_check(
            f"path_has_purpose:{spec.path or 'missing'}",
            purpose_ok,
            "Every path spec should explain its purpose.",
        )
        add_check(
            f"path_has_planned_source:{spec.path or 'missing'}",
            source_ok,
            "Every path spec should identify the future source object/layer.",
        )

        if not kind_ok:
            warning_flags.append("unsupported_workspace_path_kind")

    add_check(
        "protected_boundaries_present",
        bool(plan.protected_boundaries),
        "Persistence plan should include protected boundaries.",
    )

    add_check(
        "future_work_present",
        bool(plan.future_work),
        "Persistence plan should include future implementation work.",
    )

    failed = [
        check
        for check in checks
        if not check.passed
    ]

    return ProjectWorkspacePlanValidationResult(
        is_valid=not failed,
        checks=checks,
        warning_flags=_unique_strings(warning_flags),
    )


def format_project_workspace_persistence_plan(
    plan: ProjectWorkspacePersistencePlan,
) -> str:
    lines = [
        "PROJECT WORKSPACE PERSISTENCE PLAN",
        "==================================",
        f"Plan Version: {plan.plan_version}",
        f"Workspace Model: {plan.workspace_model_name}",
        f"Folder Model: {plan.folder_model}",
        "",
        "SUMMARY",
        "-------",
        plan.summary,
        "",
        "PLANNED WORKSPACE SHAPE",
        "-----------------------",
    ]

    for spec in plan.path_specs:
        required_text = (
            "required"
            if spec.required_for_first_persistence_pass
            else "optional/later"
        )

        lines.extend(
            [
                f"- {spec.path} [{spec.kind}, {required_text}]",
                f"  Purpose: {spec.purpose}",
                f"  Planned Source: {spec.planned_source}",
            ]
        )

        if spec.notes:
            lines.append(f"  Notes: {spec.notes}")

    lines.extend(
        [
            "",
            "PROTECTED BOUNDARIES",
            "--------------------",
        ]
    )

    if plan.protected_boundaries:
        for boundary in plan.protected_boundaries:
            lines.append(f"- {boundary}")
    else:
        lines.append("none")

    lines.extend(
        [
            "",
            "FUTURE WORK",
            "-----------",
        ]
    )

    if plan.future_work:
        for item in plan.future_work:
            lines.append(f"- {item}")
    else:
        lines.append("none")

    return "\n".join(lines)


def format_project_workspace_plan_validation_result(
    result: ProjectWorkspacePlanValidationResult,
) -> str:
    failed_checks = [
        check
        for check in result.checks
        if not check.passed
    ]

    lines = [
        "PROJECT WORKSPACE PLAN VALIDATION",
        "=================================",
        f"Valid: {result.is_valid}",
        f"Warnings: {', '.join(result.warning_flags) if result.warning_flags else 'none'}",
        f"Checks Passed: {len(result.checks) - len(failed_checks)}",
        f"Checks Failed: {len(failed_checks)}",
    ]

    if failed_checks:
        lines.extend(
            [
                "",
                "FAILED CHECKS",
                "-------------",
            ]
        )

        for check in failed_checks:
            lines.append(f"- {check.check_name}")
            if check.notes:
                lines.append(f"  notes={check.notes}")

    return "\n".join(lines)


def _unique_strings(values: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for value in values:
        if value in seen:
            continue

        seen.add(value)
        result.append(value)

    return result