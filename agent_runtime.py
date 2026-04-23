from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid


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
    for report in prior_reports:
        parts.append(
            f"{report.node_ref} ({report.role_name}) contributed: {report.turn_contribution}"
        )
    return " | ".join(parts)


def build_effective_context(job: TriadJob, prior_reports: List[NodeTurnReport]) -> str:
    pieces = [
        job.shared_context.strip(),
        "",
        f"Root objective focus: {get_root_focus(job)}",
        f"Local triad objective focus: {get_local_focus(job)}",
        "",
        f"Prior report summary: {summarize_prior_reports(prior_reports)}",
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
# REPORT TEXT FORMATTER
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
        "CURRENT TASK INTERPRETATION:\n"
        f"{current_task_interpretation}\n\n"
        "TURN CONTRIBUTION:\n"
        f"{turn_contribution}\n\n"
        "STATE UPDATE:\n"
        f"{state_update}\n\n"
        "HANDOFF TO NEXT NODE:\n"
        f"{handoff_to_next_node}\n\n"
        "RISKS / UNCERTAINTIES:\n"
        f"{risks_uncertainties}\n\n"
        "SELF-ASSESSMENT:\n"
        f"{self_assessment}"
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
        triad_ref=job_ref_safe(triad_ref),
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


def job_ref_safe(triad_ref: str) -> str:
    return triad_ref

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
# NODE TURN RUNTIME
# ============================================================

def run_agent_a_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    current_task_interpretation = (
        "I need to frame the Project Crankshaft concept brief so the next node can draft it clearly. "
        "My job is to define audience, structure, core claims, and the minimum ideas that must be communicated."
    )

    turn_contribution = (
        "The concept brief should explain that Project Crankshaft is a triadic AI runtime/orchestration system "
        "designed to turn sequential agent outputs into coordinated useful progress. The brief should explain the "
        "crankshaft metaphor, the A -> B -> C runtime rhythm, the role of structured handoffs, operator intervention, "
        "and why this could matter for longer-horizon AI work."
    )

    state_update = (
        "I established the draft direction as a one-page concept brief for an outside reader. "
        "The artifact should be concise, credible, and understandable without assuming deep prior technical context."
    )

    handoff_to_next_node = (
        "Draft a one-page concept brief with a strong opening explanation of what Project Crankshaft is, "
        "a short description of how the triadic runtime works, an explanation of why structured handoffs and "
        "operator control matter, and a closing statement on long-horizon potential."
    )

    risks_uncertainties = (
        "Risk: the draft could become too abstract or overclaim future capabilities. "
        "Keep the writing grounded in what the system is trying to prove and why the architecture matters."
    )

    self_assessment = (
        "The planning handoff is clear and gives the next node enough structure to draft a useful first pass."
    )

    return build_node_turn_report(
        node_id=assignment.node_id,
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_ref=job.local_objective_field.field_id,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )


def run_agent_b_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    current_task_interpretation = (
        "I need to draft the actual Project Crankshaft concept brief using the planner's structure. "
        "The brief should read like a concise project-facing artifact, not like raw brainstorming notes."
    )

    turn_contribution = (
        "Project Crankshaft is an AI runtime orchestration system built around a triadic execution rhythm. "
        "Instead of asking one agent to solve a large task all at once, the system breaks work into sequential "
        "A, B, and C turns, where each node contributes under a shared objective field. The crankshaft metaphor "
        "captures the core idea: individual bursts of agent effort are converted into coordinated forward motion. "
        "The system is designed to make long-horizon AI work more legible, inspectable, and controllable by preserving "
        "structured handoffs between nodes and keeping the human operator able to pause, inspect, and guide the runtime. "
        "In near-term form, Project Crankshaft aims to prove that one real triad can perform useful sequential work with "
        "clear runtime rhythm and reusable metadata. In longer-term form, the system is intended to support more complex "
        "multi-node structures operating under layered objective fields for larger AI tasks."
    )

    state_update = (
        "I produced a first-pass concept brief that explains the system idea, metaphor, runtime structure, "
        "operator role, and larger long-horizon direction."
    )

    handoff_to_next_node = (
        "Review this draft for clarity, credibility, overclaim risk, and whether it works as a compact outside-facing "
        "concept brief for Project Crankshaft."
    )

    risks_uncertainties = (
        "Risk: the brief may still sound ambitious in places and may need tightening to stay grounded in present proof. "
        "Check for sections that sound too speculative or too dense."
    )

    self_assessment = (
        "This is a usable first-pass concept brief, but it likely needs reviewer tightening for maximum clarity and credibility."
    )

    return build_node_turn_report(
        node_id=assignment.node_id,
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_ref=job.local_objective_field.field_id,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )


def run_agent_c_turn(
    job: TriadJob,
    assignment: NodeAssignment,
    prior_reports: List[NodeTurnReport],
    cycle_id: str,
) -> NodeTurnReport:
    current_task_interpretation = (
        "I need to review the first-pass Project Crankshaft concept brief for alignment, clarity, credibility, "
        "and prototype usefulness."
    )

    turn_contribution = (
        "The brief is directionally strong because it explains the crankshaft metaphor, the triadic runtime rhythm, "
        "and the importance of structured handoffs and operator control. Its strongest quality is that it frames the "
        "system as a control and orchestration architecture rather than as vague autonomous magic. The main improvement "
        "area is density: some sentences are long and the long-horizon vision should stay clearly separated from what "
        "the current runtime is proving now. The draft is usable for prototype purposes, but it would benefit from a "
        "slightly tighter structure and slightly sharper language around immediate versus future capability."
    )

    state_update = (
        "I reviewed the brief and found it broadly aligned and prototype-usable, with refinement needed mainly in "
        "clarity, concision, and boundary-setting between current and future scope."
    )

    handoff_to_next_node = (
        "If another cycle follows, tighten sentence length, separate current proof from future vision more explicitly, "
        "and produce a cleaner polished concept-brief version."
    )

    risks_uncertainties = (
        "The biggest risk is overclaim or blur between present runtime proof and later hierarchy/health-engine ambitions. "
        "That can be managed by keeping the language grounded and staged."
    )

    self_assessment = (
        "The review is useful and grounded. The artifact appears prototype-usable with moderate refinement recommended."
    )

    return build_node_turn_report(
        node_id=assignment.node_id,
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_ref=job.local_objective_field.field_id,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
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
        "artifact_ref": None,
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
# SHARED CONTEXT UPDATES
# ============================================================

def update_job_context_from_report(job: TriadJob, report: NodeTurnReport) -> None:
    appended = (
        f"\n\nLatest node update ({report.node_ref} / {report.role_name}):\n"
        f"- Interpretation: {report.current_task_interpretation}\n"
        f"- Contribution: {report.turn_contribution}\n"
        f"- State Update: {report.state_update}\n"
        f"- Handoff: {report.handoff_to_next_node}\n"
        f"- Risks: {report.risks_uncertainties}\n"
    )

    job.shared_context = (job.shared_context + appended).strip()


def apply_operator_guidance(job: TriadJob, guidance: str) -> None:
    guidance = guidance.strip()
    if not guidance:
        return
    job.last_operator_guidance = guidance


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

    report_a = run_agent_a_turn(job, cycle_id, reports)
    reports.append(report_a)
    update_job_context_from_report(job, report_a)

    report_b = run_agent_b_turn(job, cycle_id, reports)
    reports.append(report_b)
    update_job_context_from_report(job, report_b)

    report_c = run_agent_c_turn(job, cycle_id, reports)
    reports.append(report_c)
    update_job_context_from_report(job, report_c)

    return reports