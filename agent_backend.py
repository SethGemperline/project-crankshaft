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
    readiness_vote: str = "revise"
    readiness_confidence: float = 0.5
    readiness_reason: str = "Readiness not explicitly assessed."


class AgentBackend:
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
        return BackendTurnResult(
            current_task_interpretation=f"Scripted fallback for {role_name}.",
            turn_contribution="Scripted backend placeholder output.",
            state_update="Scripted backend completed a placeholder turn.",
            handoff_to_next_node="Continue to the next node.",
            risks_uncertainties="Scripted backend is not a real model response.",
            self_assessment="Placeholder response only.",
            readiness_vote="revise",
            readiness_confidence=0.3,
            readiness_reason="Scripted fallback should not be treated as final-ready.",
        )


class OllamaBackend(AgentBackend):
    def __init__(
        self,
        model: str = "qwen3",
        base_url: str = "http://127.0.0.1:11434",
        timeout_seconds: int = 180,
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
                "readiness_vote": {"type": "string"},
                "readiness_confidence": {"type": "number"},
                "readiness_reason": {"type": "string"},
            },
            "required": [
                "current_task_interpretation",
                "turn_contribution",
                "state_update",
                "handoff_to_next_node",
                "risks_uncertainties",
                "self_assessment",
                "readiness_vote",
                "readiness_confidence",
                "readiness_reason",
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
            readiness_vote=self._coerce_readiness_vote(parsed),
            readiness_confidence=self._coerce_confidence(parsed),
            readiness_reason=self._coerce_field(parsed, "readiness_reason"),
        )

    def _coerce_field(self, payload: dict[str, Any], field_name: str) -> str:
        value = payload.get(field_name, "")
        if value is None:
            return ""
        return str(value).strip()

    def _coerce_readiness_vote(self, payload: dict[str, Any]) -> str:
        value = str(payload.get("readiness_vote", "revise")).strip().lower()
        if value in {"ready", "revise", "blocked"}:
            return value
        return "revise"

    def _coerce_confidence(self, payload: dict[str, Any]) -> float:
        try:
            value = float(payload.get("readiness_confidence", 0.5))
        except (TypeError, ValueError):
            return 0.5
        return max(0.0, min(1.0, value))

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

        return f"""You are one node inside a triadic runtime/orchestration system.

You must produce exactly one structured JSON object with these fields:
- current_task_interpretation
- turn_contribution
- state_update
- handoff_to_next_node
- risks_uncertainties
- self_assessment
- readiness_vote
- readiness_confidence
- readiness_reason

Do not include markdown.
Do not include commentary outside the JSON object.
Keep the writing concrete, grounded, and useful.

CRITICAL CONTINUITY RULES:
- If the shared context contains a CONTINUITY STATE, you are NOT starting from scratch.
- Continue from the latest artifact unless a scoped task override is active.
- Use the latest reviewer judgment unless a scoped task override is active.
- Follow the next-cycle focus unless a scoped task override is active.
- Apply operator guidance when present.
- Your turn should advance the existing work, not merely restate the original objective.

SCOPED TASK OVERRIDE RULE:
- If shared context or operator guidance contains ACTIVE SCOPED RUNTIME TASK OVERRIDE, that scoped task is the controlling objective for this turn.
- In scoped task mode, do NOT continue an older artifact unless it is directly relevant to the scoped task.
- In scoped task mode, the Producer / Builder must produce the scoped task artifact, not the older project artifact.
- In scoped task mode, prior reports are context only; they do not override the active scoped task.

READINESS VOTE RULE:
- readiness_vote must be one of: ready, revise, blocked.
- Use ready only if another pass is unlikely to materially improve this local objective.
- Use revise if another pass would likely improve the artifact.
- Use blocked if operator input or missing information is needed.
- readiness_confidence must be a number from 0.0 to 1.0.
- readiness_reason must briefly explain the vote.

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
                "You are the planning node. Do NOT write the final artifact. "
                "Define the audience, structure, section order, core claims, success criteria, and best next move. "
                "Your output should be a practical drafting plan and handoff for node_b. "
                "Vote ready only if the planning layer is complete and another planning pass is unlikely to help."
            )

        if node_id == "node_b":
            return (
                "You are the production node. Write or improve the ACTUAL artifact as the primary output. "
                "Do NOT merely describe what the artifact should contain. "
                "If an artifact already exists, improve it instead of restarting. "
                "The turn_contribution field should contain the full produced artifact or improved artifact. "
                "Vote ready only if the produced artifact seems complete enough for review or handoff."
            )

        if node_id == "node_c":
            return (
                "You are the review / quality-control node. Review the actual artifact produced by node_b. "
                "Decide whether the local objective is ready, should be revised, or is blocked. "
                "Use readiness_vote carefully: ready means another pass is unlikely to materially improve the artifact; "
                "revise means another pass should improve it; blocked means operator input or missing information is needed. "
                "Your handoff_to_next_node should be a concrete next-cycle instruction if revision is needed."
            )

        return f"Perform your assigned role carefully and remain aligned to the objective. Role name: {role_name}"


USE_OLLAMA_BACKEND = True

SCRIPTED_BACKEND = ScriptedCrankshaftBackend()
OLLAMA_BACKEND = OllamaBackend(model="qwen3")

DEFAULT_BACKEND: AgentBackend
if USE_OLLAMA_BACKEND:
    DEFAULT_BACKEND = OLLAMA_BACKEND
else:
    DEFAULT_BACKEND = SCRIPTED_BACKEND