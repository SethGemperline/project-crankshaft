from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any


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
    Safe fallback backend.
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


class OllamaBackend(AgentBackend):
    """
    Local Ollama backend using the local HTTP API.
    """

    def __init__(
        self,
        model: str = "qwen3",
        base_url: str = "http://127.0.0.1:11434",
        timeout_seconds: int = 120,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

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
        prompt = self._build_prompt(
            node_id=node_id,
            role_name=role_name,
            objective_label=objective_label,
            objective_description=objective_description,
            shared_context=shared_context,
            prior_report_summary=prior_report_summary,
            operator_guidance=operator_guidance,
        )

        schema = {
            "type": "object",
            "properties": {
                "current_task_interpretation": {"type": "string"},
                "turn_contribution": {"type": "string"},
                "state_update": {"type": "string"},
                "handoff_to_next_node": {"type": "string"},
                "risks_uncertainties": {"type": "string"},
                "self_assessment": {"type": "string"},
            },
            "required": [
                "current_task_interpretation",
                "turn_contribution",
                "state_update",
                "handoff_to_next_node",
                "risks_uncertainties",
                "self_assessment",
            ],
        }

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": schema,
        }

        request = urllib.request.Request(
            url=f"{self.base_url}/api/generate",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                response_body = response.read().decode("utf-8")
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Ollama backend request failed: {exc}") from exc

        try:
            outer = json.loads(response_body)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Ollama returned non-JSON response: {response_body}") from exc

        raw_model_response = outer.get("response", "").strip()
        if not raw_model_response:
            raise RuntimeError(f"Ollama response missing 'response' payload: {outer}")

        try:
            parsed = json.loads(raw_model_response)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Ollama returned invalid structured JSON: {raw_model_response}"
            ) from exc

        return BackendTurnResult(
            current_task_interpretation=self._coerce_field(parsed, "current_task_interpretation"),
            turn_contribution=self._coerce_field(parsed, "turn_contribution"),
            state_update=self._coerce_field(parsed, "state_update"),
            handoff_to_next_node=self._coerce_field(parsed, "handoff_to_next_node"),
            risks_uncertainties=self._coerce_field(parsed, "risks_uncertainties"),
            self_assessment=self._coerce_field(parsed, "self_assessment"),
        )

    def _coerce_field(self, payload: dict[str, Any], field_name: str) -> str:
        value = payload.get(field_name, "")
        if value is None:
            return ""
        return str(value).strip()

    def _build_prompt(
        self,
        *,
        node_id: str,
        role_name: str,
        objective_label: str,
        objective_description: str,
        shared_context: str,
        prior_report_summary: str,
        operator_guidance: str | None,
    ) -> str:
        role_instructions = self._get_role_instruction(node_id=node_id, role_name=role_name)
        operator_block = operator_guidance.strip() if operator_guidance else "None."

        return f"""You are one node inside Project Crankshaft, a triadic AI runtime/orchestration system.

You must produce exactly one structured JSON object with these fields:
- current_task_interpretation
- turn_contribution
- state_update
- handoff_to_next_node
- risks_uncertainties
- self_assessment

Do not include markdown.
Do not include commentary outside the JSON object.
Keep the writing concrete, grounded, and useful.

CRITICAL CONTINUITY RULES:
- If the shared context contains a CONTINUITY STATE, you are NOT starting from scratch.
- Continue from the latest artifact.
- Use the latest reviewer judgment.
- Follow the next-cycle focus.
- Apply operator guidance when present.
- Your turn should advance the existing work, not merely restate the original objective.

Node id: {node_id}
Role: {role_name}

Objective label:
{objective_label}

Objective description:
{objective_description}

Shared context:
{shared_context}

Current-cycle prior report summary:
{prior_report_summary}

Operator guidance:
{operator_block}

Role-specific instruction:
{role_instructions}
"""

    def _get_role_instruction(self, *, node_id: str, role_name: str) -> str:
        if node_id == "node_a":
            return (
                "You are the planning node. Do NOT write the final paper. "
                "Define the audience, structure, section order, core claims, and success criteria for the one-page concept brief. "
                "Your output should be a practical drafting plan and handoff for node_b."
            )

        if node_id == "node_b":
            return (
                "You are the production node. Write the ACTUAL one-page concept brief as the primary artifact. "
                "Do NOT merely describe what the brief should contain. "
                "Do NOT write a plan. "
                "Produce the document itself with a clear title, short sections, concrete language, and a complete readable draft. "
                "The turn_contribution field should contain the full draft artifact."
            )

        if node_id == "node_c":
            return (
                "You are the review node. Review the actual brief produced by node_b. "
                "Do NOT rewrite the whole paper unless specifically needed. "
                "Identify whether the artifact is usable, what is strong, what is weak, and what the next pass should improve. "
                "Your handoff_to_next_node should be a concrete next-cycle refinement instruction."
            )

        return f"Perform your assigned role carefully and remain aligned to the objective. Role name: {role_name}"


# ------------------------------------------------------------
# BACKEND SELECTION
# ------------------------------------------------------------

USE_OLLAMA_BACKEND = True

SCRIPTED_BACKEND = ScriptedCrankshaftBackend()
OLLAMA_BACKEND = OllamaBackend(model="qwen3")

DEFAULT_BACKEND: AgentBackend
if USE_OLLAMA_BACKEND:
    DEFAULT_BACKEND = OLLAMA_BACKEND
else:
    DEFAULT_BACKEND = SCRIPTED_BACKEND