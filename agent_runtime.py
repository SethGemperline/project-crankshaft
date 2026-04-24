from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid

from agent_backend import DEFAULT_BACKEND


def make_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


# ============================================================
# CORE DATA MODELS
# ============================================================

@dataclass
class ObjectiveField:
    field_id: str
    label: str
    formulations: List[str]
    description: Optional[str] = None
    success_notes: Optional[str] = None
    parent_field_id: Optional[str] = None


@dataclass
class NodeAssignment:
    node_id: str
    role_name: str
    responsibility_summary: str
    focus_points: List[str] = field(default_factory=list)
    deliverable_expectation: str = ""


@dataclass
class NodeTurnReport:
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
    timestamp: str


@dataclass
class TriadJob:
    job_id: str
    triad_ref: str
    root_objective_field: ObjectiveField
    local_objective_field: ObjectiveField
    node_assignments: List[NodeAssignment]
    cycle_index: int = 1
    shared_context: str = ""
    status: str = "active"
    last_operator_guidance: Optional[str] = None


# ============================================================
# SCENARIO BUILDERS
# ============================================================

def build_default_root_objective_field() -> ObjectiveField:
    return ObjectiveField(
        field_id="field_root_crankshaft_concept_brief",
        label="Project Crankshaft One-Page Concept Brief",
        formulations=[
            "Create a one-page concept brief that explains what Project Crankshaft is and why it matters.",
            "Produce a concise investor-facing overview of Project Crankshaft as an AI runtime orchestration system.",
            "Write a clear one-page brief describing Project Crankshaft's core idea, value, and future direction.",
            "Generate a practical concept brief for Project Crankshaft that is credible, understandable, and reusable.",
            "Produce a structured overview of Project Crankshaft focused on orchestration, controllability, and long-horizon AI task execution.",
            "Create a one-page summary that explains the Project Crankshaft vision, system logic, and potential value.",
            "Draft a compact concept brief for Project Crankshaft that could support future investor or partner conversations.",
        ],
        description=(
            "First V2 real-runtime scenario: create a useful one-page concept brief for Project Crankshaft "
            "that explains the system as a triadic AI runtime/orchestration framework."
        ),
        success_notes=(
            "The output should be clear, credible, easy to inspect, and useful as an early project-facing artifact."
        ),
    )


def build_default_local_objective_field(parent_field_id: str) -> ObjectiveField:
    return ObjectiveField(
        field_id="field_local_crankshaft_concept_brief_v1",
        label="Crankshaft Concept Brief Draft",
        formulations=[
            "Create the first-pass one-page concept brief for Project Crankshaft.",
            "Produce a concise, structured explanation of what Project Crankshaft does and why it is useful.",
            "Build a draft brief that explains the crankshaft metaphor, triadic runtime structure, and practical value.",
            "Generate a prototype-usable concept brief that is clear enough for outside readers and useful for future refinement.",
            "Produce a first-pass brief covering the system purpose, orchestration model, operator control, and long-horizon potential.",
            "Create a draft artifact that explains Project Crankshaft in a way that is credible, readable, and strategically useful.",
            "Deliver a triad-reviewed concept brief suitable for prototype-level review and later polishing.",
        ],
        description=(
            "The local triad objective focuses on producing one specific artifact: a one-page concept brief "
            "for Project Crankshaft."
        ),
        success_notes=(
            "A reader should understand the core system idea, why the crankshaft metaphor fits, what the triad runtime does, "
            "and why the system could matter for larger AI task execution."
        ),
        parent_field_id=parent_field_id,
    )


def build_default_node_assignments() -> List[NodeAssignment]:
    return [
        NodeAssignment(
            node_id="node_a",
            role_name="Planner / Interpreter",
            responsibility_summary=(
                "Frame the concept brief, define the audience and structure, and identify the minimum "
                "claims the artifact must communicate."
            ),
            focus_points=[
                "positioning",
                "audience clarity",
                "brief structure",
                "core claims",
            ],
            deliverable_expectation=(
                "A planning-oriented handoff that tells the drafter what sections and claims the brief must include."
            ),
        ),
        NodeAssignment(
            node_id="node_b",
            role_name="Producer / Builder",
            responsibility_summary=(
                "Write the first-pass Project Crankshaft concept brief using the planning handoff."
            ),
            focus_points=[
                "clarity",
                "credibility",
                "flow",
                "artifact usefulness",
            ],
            deliverable_expectation=(
                "A first-pass one-page concept brief that explains the system clearly and usefully."
            ),
        ),
        NodeAssignment(
            node_id="node_c",
            role_name="Reviewer / Verifier",
            responsibility_summary=(
                "Review the drafted concept brief for clarity, alignment, persuasiveness, and handoff readiness."
            ),
            focus_points=[
                "clarity",
                "coherence",
                "credibility",
                "review quality",
            ],
            deliverable_expectation=(
                "A review-oriented report that identifies strengths, weaknesses, and whether the brief is ready "
                "for prototype-level use or needs another pass."
            ),
        ),
    ]


def build_default_triad_job(triad_ref: str = "triad_001") -> TriadJob:
    root_field = build_default_root_objective_field()
    local_field = build_default_local_objective_field(root_field.field_id)
    assignments = build_default_node_assignments()

    shared_context = (
        "Shared scenario context:\n"
        "- Project name: Project Crankshaft.\n"
        "- Core metaphor: a crankshaft turns separate bursts of energy into coordinated motion.\n"
        "- System idea: a triadic AI runtime/orchestration shell that runs work in A -> B -> C sequence.\n"
        "- Immediate goal: produce a one-page concept brief explaining the system clearly.\n"
        "- Important themes: controllability, structured handoffs, operator intervention, runtime rhythm, "
        "and long-horizon task execution.\n"
        "- Audience: a smart outside reader who needs a concise but credible explanation of the project."
    )

    return TriadJob(
        job_id=make_id("job"),
        triad_ref=triad_ref,
        root_objective_field=root_field,
        local_objective_field=local_field,
        node_assignments=assignments,
        cycle_index=1,
        shared_context=shared_context,
        status="active",
        last_operator_guidance=None,
    )

def build_job_from_input(
    objective_label: str,
    objective_description: str,
    artifact_target: str,
    constraints: str | None = None,
    triad_ref: str = "triad_001",
) -> TriadJob:
    """
    Build a TriadJob from user-provided UI input instead of the default demo config.
    """
    constraints_text = constraints or "None specified."

    root_field = ObjectiveField(
        field_id=make_id("field_root"),
        label=objective_label.strip() or "Operator-Defined Objective",
        formulations=[
            objective_label.strip() or "Complete the operator-defined objective.",
            objective_description.strip() or "Follow the operator-provided objective description.",
            f"Produce artifact target: {artifact_target.strip() or 'usable text artifact'}",
        ],
        description=objective_description.strip() or "Operator-defined objective.",
        success_notes=(
            f"Artifact target: {artifact_target.strip() or 'usable artifact'}. "
            f"Constraints: {constraints_text}"
        ),
    )

    local_field = ObjectiveField(
        field_id=make_id("field_local"),
        label=artifact_target.strip() or objective_label.strip() or "Operator Artifact Target",
        formulations=[
            artifact_target.strip() or "Produce the requested artifact.",
            objective_label.strip() or "Stay aligned with the operator objective.",
            objective_description.strip() or "Use the operator description as the working context.",
        ],
        description=(
            f"Operator objective: {objective_description.strip() or objective_label.strip()}. "
            f"Artifact target: {artifact_target.strip() or 'usable artifact'}."
        ),
        success_notes=f"Constraints: {constraints_text}",
        parent_field_id=root_field.field_id,
    )

    shared_context = (
        "Operator-defined job context:\n"
        f"- Objective: {objective_label.strip() or 'Operator-defined objective'}\n"
        f"- Description: {objective_description.strip() or 'No description provided.'}\n"
        f"- Artifact target: {artifact_target.strip() or 'Usable artifact'}\n"
        f"- Constraints / notes: {constraints_text}"
    )

    return TriadJob(
        job_id=make_id("job"),
        triad_ref=triad_ref,
        root_objective_field=root_field,
        local_objective_field=local_field,
        node_assignments=build_default_node_assignments(),
        cycle_index=1,
        shared_context=shared_context,
        status="active",
        last_operator_guidance=None,
    )


# ============================================================
# LOOKUP / CONTEXT HELPERS
# ============================================================

def get_assignment_for_node(job: TriadJob, node_id: str) -> NodeAssignment:
    for assignment in job.node_assignments:
        if assignment.node_id == node_id:
            return assignment
    raise ValueError(f"No NodeAssignment found for node_id={node_id}")


def get_root_focus(job: TriadJob) -> str:
    return job.root_objective_field.formulations[0]


def get_local_focus(job: TriadJob) -> str:
    return job.local_objective_field.formulations[0]


def summarize_prior_reports(prior_reports: List[NodeTurnReport]) -> str:
    if not prior_reports:
        return "No prior node reports are available yet."

    parts: List[str] = []
    for report in prior_reports[-3:]:
        contribution_preview = report.turn_contribution.replace("\n", " ").strip()
        if len(contribution_preview) > 180:
            contribution_preview = contribution_preview[:177] + "..."
        parts.append(f"{report.node_ref} ({report.role_name}): {contribution_preview}")

    return " | ".join(parts)


def build_effective_context(job: TriadJob, prior_reports: List[NodeTurnReport]) -> str:
    pieces = [
        job.shared_context.strip(),
        "",
        f"Current cycle index target: {job.cycle_index}",
        f"Root objective focus: {get_root_focus(job)}",
        f"Local triad objective focus: {get_local_focus(job)}",
        "",
        f"Current-cycle prior report summary: {summarize_prior_reports(prior_reports)}",
    ]

    if job.last_operator_guidance:
        pieces.extend(
            [
                "",
                f"Operator guidance: {job.last_operator_guidance}",
            ]
        )

    return "\n".join(pieces).strip()


# ============================================================
# REPORT HELPERS
# ============================================================

def format_report_text(
    *,
    node_id: str,
    role_name: str,
    cycle_id: str,
    local_objective_ref: str,
    current_task_interpretation: str,
    turn_contribution: str,
    state_update: str,
    handoff_to_next_node: str,
    risks_uncertainties: str,
    self_assessment: str,
) -> str:
    return (
        "NODE REPORT\n"
        f"node_id: {node_id}\n"
        f"role: {role_name}\n"
        f"cycle_id: {cycle_id}\n"
        f"local_objective_ref: {local_objective_ref}\n\n"
        "CURRENT TASK INTERPRETATION\n"
        f"{current_task_interpretation}\n\n"
        "TURN CONTRIBUTION\n"
        f"{turn_contribution}\n\n"
        "STATE UPDATE\n"
        f"{state_update}\n\n"
        "HANDOFF TO NEXT NODE\n"
        f"{handoff_to_next_node}\n\n"
        "RISKS / UNCERTAINTIES\n"
        f"{risks_uncertainties}\n\n"
        "SELF-ASSESSMENT\n"
        f"{self_assessment}\n"
    )


def make_report(
    *,
    node_ref: str,
    triad_ref: str,
    cycle_id: str,
    role_name: str,
    local_objective_field_ref: str,
    current_task_interpretation: str,
    turn_contribution: str,
    state_update: str,
    handoff_to_next_node: str,
    risks_uncertainties: str,
    self_assessment: str,
) -> NodeTurnReport:
    raw_report_text = format_report_text(
        node_id=node_ref,
        role_name=role_name,
        cycle_id=cycle_id,
        local_objective_ref=local_objective_field_ref,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )

    return NodeTurnReport(
        report_id=make_id("report"),
        node_ref=node_ref,
        triad_ref=triad_ref,
        cycle_id=cycle_id,
        role_name=role_name,
        local_objective_field_ref=local_objective_field_ref,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
        raw_report_text=raw_report_text,
        timestamp=datetime.utcnow().isoformat(),
    )


def build_node_turn_report(
    *,
    node_id: str,
    triad_ref: str,
    cycle_id: str,
    role_name: str,
    local_objective_ref: str,
    current_task_interpretation: str,
    turn_contribution: str,
    state_update: str,
    handoff_to_next_node: str,
    risks_uncertainties: str,
    self_assessment: str,
) -> NodeTurnReport:
    return make_report(
        node_ref=node_id,
        triad_ref=triad_ref,
        cycle_id=cycle_id,
        role_name=role_name,
        local_objective_field_ref=local_objective_ref,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )


# ============================================================
# AGENT TURN EXECUTION
# ============================================================

def _run_backend_turn(
    *,
    job: TriadJob,
    assignment: NodeAssignment,
    cycle_id: str,
    prior_reports: List[NodeTurnReport],
) -> NodeTurnReport:
    backend_result = DEFAULT_BACKEND.run_turn(
        node_id=assignment.node_id,
        role_name=assignment.role_name,
        objective_label=job.local_objective_field.label,
        objective_description=job.local_objective_field.description or "",
        shared_context=build_effective_context(job, prior_reports),
        prior_report_summary=summarize_prior_reports(prior_reports),
        operator_guidance=job.last_operator_guidance,
    )

    return build_node_turn_report(
        node_id=assignment.node_id,
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_ref=job.local_objective_field.field_id,
        current_task_interpretation=backend_result.current_task_interpretation,
        turn_contribution=backend_result.turn_contribution,
        state_update=backend_result.state_update,
        handoff_to_next_node=backend_result.handoff_to_next_node,
        risks_uncertainties=backend_result.risks_uncertainties,
        self_assessment=backend_result.self_assessment,
    )


def run_agent_a_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    return _run_backend_turn(
        job=job,
        assignment=assignment,
        cycle_id=cycle_id,
        prior_reports=prior_reports,
    )


def run_agent_b_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    return _run_backend_turn(
        job=job,
        assignment=assignment,
        cycle_id=cycle_id,
        prior_reports=prior_reports,
    )


def run_agent_c_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    return _run_backend_turn(
        job=job,
        assignment=assignment,
        cycle_id=cycle_id,
        prior_reports=prior_reports,
    )


def run_node_turn(
    node_id: str,
    job: TriadJob,
    cycle_id: str,
    prior_reports: Optional[List[NodeTurnReport]] = None,
) -> NodeTurnReport:
    prior_reports = prior_reports or []
    assignment = get_assignment_for_node(job, node_id)

    if node_id == "node_a":
        return run_agent_a_turn(job, assignment, prior_reports, cycle_id)
    if node_id == "node_b":
        return run_agent_b_turn(job, assignment, prior_reports, cycle_id)
    if node_id == "node_c":
        return run_agent_c_turn(job, assignment, prior_reports, cycle_id)

    raise ValueError(f"Unsupported node_id={node_id}")


# ============================================================
# PACKET PAYLOAD BUILDER
# ============================================================

def build_packet_payload_from_report(
    report: NodeTurnReport,
    *,
    objective_ref: str,
    state_ref: str,
    next_ref: Optional[str],
) -> dict:
    contribution_preview = report.turn_contribution.replace("\n", " ").strip()
    if len(contribution_preview) > 140:
        contribution_preview = contribution_preview[:137] + "..."

    return {
        "node_ref": report.node_ref,
        "triad_ref": report.triad_ref,
        "cycle_id": report.cycle_id,
        "objective_ref": objective_ref,
        "state_ref": state_ref,
        "delta_summary": contribution_preview,
        "artifact_ref": report.report_id,
        "next_ref": next_ref,
        "status": "emitted",
        "timestamp": datetime.utcnow().isoformat(),
        "raw_report_text": report.raw_report_text,
        "task_interpretation": report.current_task_interpretation,
        "turn_contribution": report.turn_contribution,
        "state_update": report.state_update,
        "handoff_to_next": report.handoff_to_next_node,
        "risks_uncertainties": report.risks_uncertainties,
        "self_assessment": report.self_assessment,
    }


# ============================================================
# SHARED CONTEXT / CONTINUITY
# ============================================================

def update_job_context_from_report(job: TriadJob, report: NodeTurnReport) -> None:
    """
    Keep per-turn context updates lightweight during an active cycle.

    Intra-cycle continuity is already handled by `prior_reports`, so we avoid
    bloating `job.shared_context` with every report body. End-of-cycle continuity
    is handled separately by `finalize_cycle_continuity(...)`.
    """
    return


def apply_operator_guidance(job: TriadJob, guidance: str) -> None:
    guidance = guidance.strip()
    if not guidance:
        return
    job.last_operator_guidance = guidance


def summarize_cycle_reports(cycle_reports: List[NodeTurnReport]) -> str:
    if not cycle_reports:
        return "No completed-cycle summary is available."

    parts: List[str] = []
    for report in cycle_reports:
        contribution_preview = report.turn_contribution.replace("\n", " ").strip()
        if len(contribution_preview) > 140:
            contribution_preview = contribution_preview[:137] + "..."
        parts.append(f"{report.node_ref}: {contribution_preview}")

    return " | ".join(parts)


def derive_next_cycle_focus(cycle_reports: List[NodeTurnReport]) -> str:
    if not cycle_reports:
        return "Continue the objective with the next most useful pass."

    reviewer_report = next(
        (report for report in reversed(cycle_reports) if report.node_ref == "node_c"),
        cycle_reports[-1],
    )

    handoff = reviewer_report.handoff_to_next_node.strip()
    if handoff:
        return handoff

    state_update = reviewer_report.state_update.strip()
    if state_update:
        return state_update

    return "Continue refining the artifact using the latest review."


def finalize_cycle_continuity(job: TriadJob, cycle_reports: List[NodeTurnReport]) -> None:
    """
    Build a compact continuity package for the next cycle.
    """
    continuity_marker = "\n\n=== CONTINUITY STATE ===\n"
    base_context = job.shared_context.split(continuity_marker)[0].strip()

    completed_cycle_index = job.cycle_index
    cycle_summary = summarize_cycle_reports(cycle_reports)
    next_cycle_focus = derive_next_cycle_focus(cycle_reports)

    producer_report = next(
        (report for report in reversed(cycle_reports) if report.node_ref == "node_b"),
        cycle_reports[-1] if cycle_reports else None,
    )
    reviewer_report = next(
        (report for report in reversed(cycle_reports) if report.node_ref == "node_c"),
        cycle_reports[-1] if cycle_reports else None,
    )

    latest_artifact = (
        producer_report.turn_contribution.strip()
        if producer_report is not None
        else "No latest artifact is available."
    )

    latest_review = (
        reviewer_report.turn_contribution.strip()
        if reviewer_report is not None
        else "No latest review is available."
    )

    operator_guidance_block = (
        job.last_operator_guidance.strip()
        if job.last_operator_guidance
        else "None."
    )

    continuity_block = (
        "=== CONTINUITY STATE ===\n"
        f"Most recently completed cycle index: {completed_cycle_index}\n"
        f"Completed cycle summary: {cycle_summary}\n\n"
        "Latest artifact:\n"
        f"{latest_artifact}\n\n"
        "Latest reviewer judgment:\n"
        f"{latest_review}\n\n"
        "Next-cycle focus:\n"
        f"{next_cycle_focus}\n\n"
        "Persisting operator guidance:\n"
        f"{operator_guidance_block}"
    )

    job.shared_context = (base_context + continuity_marker + continuity_block).strip()
    job.cycle_index += 1


# ============================================================
# SIMPLE DEBUG / DEMO UTILITIES
# ============================================================

def run_full_demo_cycle(
    job: Optional[TriadJob] = None,
    cycle_id: Optional[str] = None,
) -> List[NodeTurnReport]:
    job = job or build_default_triad_job()
    cycle_id = cycle_id or make_id("cycle")

    reports: List[NodeTurnReport] = []

    report_a = run_node_turn("node_a", job, cycle_id, reports)
    reports.append(report_a)
    update_job_context_from_report(job, report_a)

    report_b = run_node_turn("node_b", job, cycle_id, reports)
    reports.append(report_b)
    update_job_context_from_report(job, report_b)

    report_c = run_node_turn("node_c", job, cycle_id, reports)
    reports.append(report_c)
    update_job_context_from_report(job, report_c)

    finalize_cycle_continuity(job, reports)

    return reports