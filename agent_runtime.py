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


# ============================================================
# NODE TURN RUNTIME
# ============================================================

def run_agent_a_turn(
    job: TriadJob,
    cycle_id: str,
    prior_reports: Optional[List[NodeTurnReport]] = None,
) -> NodeTurnReport:
    prior_reports = prior_reports or []
    assignment = get_assignment_for_node(job, "node_a")
    _context = build_effective_context(job, prior_reports)

    current_task_interpretation = (
        "My task is to frame the quest-start interaction so the scene stays focused on a low-stakes "
        "fantasy retrieval quest, clearly establishes the herbalist's need, and gives the next node "
        "a usable structure for drafting."
    )

    turn_contribution = (
        "I defined the interaction as a short quest-giver exchange with four essential elements: "
        "who the herbalist is, what was lost, where it may be found, and why the player should care. "
        "I also set the tone as grounded and practical rather than overly dramatic."
    )

    state_update = (
        "The working state now includes a clear interaction plan: the herbalist should explain that "
        "the missing satchel contains important herbs and notes, mention the forest ruin path as the "
        "likely location, and give the player a straightforward reason to help."
    )

    handoff_to_next_node = (
        "Draft the actual herbalist-to-player interaction. Preserve the low-stakes village tone, "
        "include the missing satchel, the forest ruin lead, and a clear task handoff the player can follow."
    )

    risks_uncertainties = (
        "Risk is low. The main uncertainty is whether the draft may become too wordy or under-explain "
        "why the satchel matters."
    )

    self_assessment = (
        "I believe I remained aligned to the local objective field and produced a usable planning handoff."
    )

    return make_report(
        node_ref="node_a",
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_field_ref=job.local_objective_field.field_id,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )


def run_agent_b_turn(
    job: TriadJob,
    cycle_id: str,
    prior_reports: Optional[List[NodeTurnReport]] = None,
) -> NodeTurnReport:
    prior_reports = prior_reports or []
    assignment = get_assignment_for_node(job, "node_b")
    _context = build_effective_context(job, prior_reports)

    guidance_text = ""
    guidance_handoff = ""
    guidance_risk = ""
    if job.last_operator_guidance:
        cleaned_guidance = job.last_operator_guidance.strip()
        guidance_text = (
            f" I incorporated the latest operator guidance: {cleaned_guidance}."
        )
        guidance_handoff = (
            f" Operator guidance was applied during this turn: {cleaned_guidance}."
        )
        guidance_risk = (
            " Guidance was provided during maintenance, so downstream review should confirm "
            "that the revised draft still remains coherent."
        )

    force_blocked = False
    if job.last_operator_guidance:
        lowered_guidance = job.last_operator_guidance.strip().lower()
        blocked_markers = [
            "blocked",
            "missing required information",
            "cannot continue without input",
            "dependency unresolved",
        ]
        force_blocked = any(marker in lowered_guidance for marker in blocked_markers)

    current_task_interpretation = (
        "My task is to turn the planned quest structure into a short, usable quest-giver interaction "
        "that introduces the herbalist, the missing satchel, the likely location, and the player's immediate objective."
    )

    drafted_dialogue = (
        'Herbalist: "You look capable, traveler. I have a favor to ask, if you are willing."\n'
        'Player: "What happened?"\n'
        'Herbalist: "I was gathering herbs along the old forest path this morning. Somewhere near the ruined watchstones, '
        'I lost my satchel. It holds my cutting knife, my notes, and dried roots I cannot easily replace."\n'
        'Player: "So you need me to search the ruins?"\n'
        'Herbalist: "Yes. The satchel is small, brown leather with a green cord tied to the flap. '
        'If beasts or weather have not ruined it, it should still be there. Bring it back, and I will see you paid for your trouble."\n'
        'Player: "I will take a look."'
    )

    turn_contribution = (
        "I produced a first-pass dialogue draft for the herbalist quest introduction. "
        f"The draft is:\n{drafted_dialogue}{guidance_text}"
    )

    state_update = (
        "The working state now includes a concrete draft interaction with named quest object, likely location, "
        "reward motivation, and clear player handoff."
    )
    if guidance_text:
        state_update += (
            " The draft was also adjusted under active operator guidance during maintenance."
        )

    handoff_to_next_node = (
        "Review the dialogue for clarity, internal consistency, tone, and whether the player would clearly "
        "understand the task after this exchange."
    )
    if guidance_handoff:
        handoff_to_next_node += guidance_handoff

    risks_uncertainties = (
        "Moderate uncertainty: the draft may still be slightly dense for a first interaction, and the quest "
        "motivation may be more functional than emotionally memorable."
    )
    if guidance_risk:
        risks_uncertainties += guidance_risk

    self_assessment = (
        "I believe I stayed aligned and produced a usable first-pass draft, though it may need tightening."
    )

    if force_blocked:
        current_task_interpretation = (
            "My task is currently blocked because required quest details are missing from the active context."
        )
        turn_contribution = (
            "I could not produce a reliable draft because a required dependency is unresolved. "
            "The current interaction cannot proceed normally without the missing input."
        )
        state_update = (
            "The working state is blocked pending missing required information."
        )
        handoff_to_next_node = (
            "Do not proceed with normal downstream review until the missing input is resolved."
        )
        risks_uncertainties = (
            "Blocked on external requirement: missing required information for safe continuation."
        )
        self_assessment = (
            "I am not handoff-ready. I am blocked until the missing input is resolved."
        )

    return make_report(
        node_ref="node_b",
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_field_ref=job.local_objective_field.field_id,
        current_task_interpretation=current_task_interpretation,
        turn_contribution=turn_contribution,
        state_update=state_update,
        handoff_to_next_node=handoff_to_next_node,
        risks_uncertainties=risks_uncertainties,
        self_assessment=self_assessment,
    )


def run_agent_c_turn(
    job: TriadJob,
    cycle_id: str,
    prior_reports: Optional[List[NodeTurnReport]] = None,
) -> NodeTurnReport:
    prior_reports = prior_reports or []
    assignment = get_assignment_for_node(job, "node_c")
    _context = build_effective_context(job, prior_reports)

    guidance_review_note = ""
    if job.last_operator_guidance:
        cleaned_guidance = job.last_operator_guidance.strip()
        guidance_review_note = (
            f" Operator guidance was present in the active context: {cleaned_guidance}."
        )

    current_task_interpretation = (
        "My task is to review the current quest-giver interaction for alignment, coherence, gameplay clarity, "
        "and readiness for prototype-level handoff."
    )

    turn_contribution = (
        "I reviewed the drafted interaction and found it substantially aligned. Strengths: the herbalist's need is clear, "
        "the missing satchel is concrete, the likely search area is named, and the player receives a direct task handoff. "
        "Weaknesses: the draft could become slightly more concise, and the herbalist's emotional stake could be sharpened "
        "if we want stronger player motivation in a later pass."
    )
    if guidance_review_note:
        turn_contribution += guidance_review_note

    state_update = (
        "The working state now includes a review judgment: the interaction is acceptable for prototype use, "
        "with minor refinement opportunities rather than major rework requirements."
    )

    handoff_to_next_node = (
        "Treat this scene as prototype-usable. If a next cycle occurs, focus on tightening line length and optionally "
        "strengthening the herbalist's personal motivation."
    )
    if guidance_review_note:
        handoff_to_next_node += " Confirm whether the operator-guided revision should persist into the next cycle."

    risks_uncertainties = (
        "Low risk. The scene appears coherent and usable. Remaining uncertainty is mostly polish-level, not structural."
    )

    self_assessment = (
        "I believe I remained aligned and produced a review that preserves objective clarity without introducing unnecessary drift."
    )

    return make_report(
        node_ref="node_c",
        triad_ref=job.triad_ref,
        cycle_id=cycle_id,
        role_name=assignment.role_name,
        local_objective_field_ref=job.local_objective_field.field_id,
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
    if node_id == "node_a":
        return run_agent_a_turn(job, cycle_id, prior_reports)
    if node_id == "node_b":
        return run_agent_b_turn(job, cycle_id, prior_reports)
    if node_id == "node_c":
        return run_agent_c_turn(job, cycle_id, prior_reports)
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