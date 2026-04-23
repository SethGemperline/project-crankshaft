from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass
class BackendTurnResult:
    current_task_interpretation: str
    turn_contribution: str
    state_update: str
    handoff_to_next_node: str
    risks_uncertainties: str
    self_assessment: str


class AgentBackend:
    """
    Base backend interface for Project Crankshaft V2.

    The runtime should be able to call one backend object regardless of whether
    the actual implementation is:
    - scripted/demo
    - API-backed
    - local-model-backed
    """

    def run_turn(
        self,
        *,
        node_id: str,
        role_name: str,
        objective_label: str,
        objective_description: str,
        shared_context: str,
        prior_report_summary: str,
        operator_guidance: str | None,
    ) -> BackendTurnResult:
        raise NotImplementedError


class ScriptedCrankshaftBackend(AgentBackend):
    """
    First V2 backend scaffold.

    This is still scripted, but it establishes the adapter seam so the runtime
    can later swap in a real API or local model backend without changing the
    rest of the orchestration flow.
    """

    def run_turn(
        self,
        *,
        node_id: str,
        role_name: str,
        objective_label: str,
        objective_description: str,
        shared_context: str,
        prior_report_summary: str,
        operator_guidance: str | None,
    ) -> BackendTurnResult:
        operator_note = ""
        if operator_guidance:
            operator_note = (
                f" Operator guidance is currently present and should be respected: {operator_guidance}"
            )

        if node_id == "node_a":
            return BackendTurnResult(
                current_task_interpretation=(
                    "I need to frame the Project Crankshaft concept brief so the next node can draft it clearly. "
                    "My role is to define audience, structure, and the minimum claims the artifact must communicate."
                    + operator_note
                ),
                turn_contribution=(
                    "The concept brief should explain that Project Crankshaft is a triadic AI runtime/orchestration "
                    "system designed to turn sequential agent outputs into coordinated useful progress. It should explain "
                    "the crankshaft metaphor, the A -> B -> C runtime rhythm, the role of structured handoffs, operator "
                    "intervention, and why this could matter for longer-horizon AI work."
                ),
                state_update=(
                    "I established the draft direction as a one-page concept brief for an outside reader. "
                    "The artifact should be concise, credible, and understandable without assuming deep prior technical context."
                ),
                handoff_to_next_node=(
                    "Draft a one-page concept brief with a strong opening explanation of what Project Crankshaft is, "
                    "a short description of how the triadic runtime works, an explanation of why structured handoffs and "
                    "operator control matter, and a closing statement on long-horizon potential."
                ),
                risks_uncertainties=(
                    "Risk: the draft could become too abstract or overclaim future capabilities. "
                    "Keep the writing grounded in what the system is trying to prove and why the architecture matters."
                ),
                self_assessment=(
                    "The planning handoff is clear and gives the next node enough structure to draft a useful first pass."
                ),
            )

        if node_id == "node_b":
            return BackendTurnResult(
                current_task_interpretation=(
                    "I need to draft the actual Project Crankshaft concept brief using the planner's structure. "
                    "The brief should read like a concise project-facing artifact, not like raw brainstorming notes."
                    + operator_note
                ),
                turn_contribution=(
                    "Project Crankshaft is an AI runtime orchestration system built around a triadic execution rhythm. "
                    "Instead of asking one agent to solve a large task all at once, the system breaks work into sequential "
                    "A, B, and C turns, where each node contributes under a shared objective field. The crankshaft metaphor "
                    "captures the core idea: individual bursts of agent effort are converted into coordinated forward motion. "
                    "The system is designed to make long-horizon AI work more legible, inspectable, and controllable by "
                    "preserving structured handoffs between nodes and keeping the human operator able to pause, inspect, and "
                    "guide the runtime. In near-term form, Project Crankshaft aims to prove that one real triad can perform "
                    "useful sequential work with clear runtime rhythm and reusable metadata. In longer-term form, the system "
                    "is intended to support more complex multi-node structures operating under layered objective fields for "
                    "larger AI tasks."
                ),
                state_update=(
                    "I produced a first-pass concept brief that explains the system idea, metaphor, runtime structure, "
                    "operator role, and larger long-horizon direction."
                ),
                handoff_to_next_node=(
                    "Review this draft for clarity, credibility, overclaim risk, and whether it works as a compact outside-facing "
                    "concept brief for Project Crankshaft."
                ),
                risks_uncertainties=(
                    "Risk: the brief may still sound ambitious in places and may need tightening to stay grounded in present proof. "
                    "Check for sections that sound too speculative or too dense."
                ),
                self_assessment=(
                    "This is a usable first-pass concept brief, but it likely needs reviewer tightening for maximum clarity and credibility."
                ),
            )

        if node_id == "node_c":
            return BackendTurnResult(
                current_task_interpretation=(
                    "I need to review the first-pass Project Crankshaft concept brief for alignment, clarity, credibility, "
                    "and prototype usefulness."
                    + operator_note
                ),
                turn_contribution=(
                    "The brief is directionally strong because it explains the crankshaft metaphor, the triadic runtime rhythm, "
                    "and the importance of structured handoffs and operator control. Its strongest quality is that it frames the "
                    "system as a control and orchestration architecture rather than as vague autonomous magic. The main improvement "
                    "area is density: some sentences are long and the long-horizon vision should stay clearly separated from what "
                    "the current runtime is proving now. The draft is usable for prototype purposes, but it would benefit from a "
                    "slightly tighter structure and slightly sharper language around immediate versus future capability."
                ),
                state_update=(
                    "I reviewed the brief and found it broadly aligned and prototype-usable, with refinement needed mainly in "
                    "clarity, concision, and boundary-setting between current and future scope."
                ),
                handoff_to_next_node=(
                    "If another cycle follows, tighten sentence length, separate current proof from future vision more explicitly, "
                    "and produce a cleaner polished concept-brief version."
                ),
                risks_uncertainties=(
                    "The biggest risk is overclaim or blur between present runtime proof and later hierarchy/health-engine ambitions. "
                    "That can be managed by keeping the language grounded and staged."
                ),
                self_assessment=(
                    "The review is useful and grounded. The artifact appears prototype-usable with moderate refinement recommended."
                ),
            )

        raise ValueError(f"Unsupported node_id={node_id}")


DEFAULT_BACKEND = ScriptedCrankshaftBackend()