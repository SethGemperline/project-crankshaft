from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import uuid

from config import DEMO_CONFIG
from events import EventLog
from health import (
    HealthAssessment,
    HealthSignals,
    HealthState,
    assess_health,
)
from maintenance import MaintenanceController
from models import Stage
from step_logic import (
    get_next_stage,
    get_node_slot_for_stage,
    is_packet_stage,
    is_safe_checkpoint,
    is_validation_stage,
    is_work_stage,
)
from validation_adapter import validate_triad_cycle
from completion_layer import CompletionDecision, build_completion_decision

from objective_field_adapter import build_engine_objective_field
from judgment_report_adapter import adapt_node_turn_reports
from judgment_observer import observe_report_sequence_pairwise
from judgment_local_structure import observe_completed_cycle_local_structure
from judgment_discrete_packet_temporal import observe_discrete_packet_temporal_pair
from judgment_history import JudgmentHistory

from agent_runtime import (
    build_job_from_input,
    finalize_cycle_continuity,
    TriadJob,
    NodeTurnReport,
    apply_operator_guidance,
    build_default_triad_job,
    build_packet_payload_from_report,
    run_node_turn,
    update_job_context_from_report,
)


def make_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


# ============================================================
# CORE RUNTIME DATA MODELS
# ============================================================

@dataclass
class Node:
    node_id: str
    label: str
    role_type: str
    status: str = "idle"
    objective_ref: str = ""
    parent_ref: Optional[str] = None
    sibling_refs: List[str] = field(default_factory=list)
    current_cycle_state: Optional[str] = None
    last_packet_ref: Optional[str] = None
    artifact_ref: Optional[str] = None
    warning_flags: List[str] = field(default_factory=list)
    latest_health: Optional[str] = None


@dataclass
class Packet:
    packet_id: str
    node_ref: str
    triad_ref: str
    cycle_id: str
    objective_ref: str
    state_ref: str
    delta_summary: str
    artifact_ref: Optional[str]
    next_ref: Optional[str]
    status: str
    timestamp: str
    raw_report_text: str = ""
    task_interpretation: str = ""
    turn_contribution: str = ""
    state_update: str = ""
    handoff_to_next: str = ""
    risks_uncertainties: str = ""
    self_assessment: str = ""


@dataclass
class ValidationResult:
    validation_id: str
    target_ref: str
    cycle_id: str
    health_state: HealthState
    alignment_signal: float
    coherence_signal: float
    continuity_signal: float
    warning_flags: List[str]
    explanation_summary: str
    recommended_action: str
    timestamp: str


@dataclass
class Triad:
    triad_id: str
    label: str
    node_refs: List[str]
    status: str = "idle"
    objective_ref: str = ""
    current_microcycle: Optional[str] = None
    current_turn: Optional[str] = None
    last_validation_ref: Optional[str] = None
    summary_packet_ref: Optional[str] = None
    parent_ref: Optional[str] = None
    warning_flags: List[str] = field(default_factory=list)
    latest_health: Optional[str] = None


@dataclass
class CycleState:
    cycle_id: str
    triad_ref: str
    stage: Stage
    active_node_ref: Optional[str]
    maintenance_mode_requested: bool = False
    pause_at_checkpoint: bool = False
    start_time: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    expected_end_time: Optional[str] = None
    status: str = "running"


# ============================================================
# MICROCYCLE RUNTIME
# ============================================================

class Microcycle:
    def __init__(
        self,
        triad: Triad,
        nodes: List[Node],
        job: Optional[TriadJob] = None,
    ) -> None:
        if len(nodes) != 3:
            raise ValueError("V2.1 microcycle requires exactly 3 nodes.")

        self.triad = triad
        self.nodes = nodes
        self.node_map = {node.node_id: node for node in nodes}

        self.packets: List[Packet] = []
        self.validations: List[ValidationResult] = []
        self.reports: List[NodeTurnReport] = []
        self.completion_decisions: List[CompletionDecision] = []
        self.judgment_history = JudgmentHistory()

        self.event_log = EventLog()
        self.maintenance = MaintenanceController()
        self.job = job or build_default_triad_job(triad_ref=triad.triad_id)

        self.cycle_state = CycleState(
            cycle_id=make_id("cycle"),
            triad_ref=triad.triad_id,
            stage=Stage.A_WORK,
            active_node_ref=nodes[0].node_id,
            status="running",
        )

        self.triad.current_microcycle = self.cycle_state.cycle_id
        self.triad.current_turn = nodes[0].node_id
        self.triad.status = "running"
        self.triad.objective_ref = self.job.local_objective_field.field_id

        for node in self.nodes:
            node.objective_ref = self.job.local_objective_field.field_id

    # ============================================================
    # JOB / OPERATOR CONTROL
    # ============================================================

    def start_new_job(
        self,
        *,
        objective_label: str,
        objective_description: str,
        artifact_target: str,
        constraints: str | None = None,
    ) -> str:
        self.job = build_job_from_input(
            objective_label=objective_label,
            objective_description=objective_description,
            artifact_target=artifact_target,
            constraints=constraints,
            triad_ref=self.triad.triad_id,
        )

        self.packets.clear()
        self.validations.clear()
        self.reports.clear()
        self.completion_decisions.clear()
        self.judgment_history.clear()

        self.event_log = EventLog()
        self.maintenance = MaintenanceController()

        self.cycle_state = CycleState(
            cycle_id=make_id("cycle"),
            triad_ref=self.triad.triad_id,
            stage=Stage.A_WORK,
            active_node_ref=self.nodes[0].node_id,
            status="running",
        )

        self.triad.current_microcycle = self.cycle_state.cycle_id
        self.triad.current_turn = self.nodes[0].node_id
        self.triad.status = "running"
        self.triad.latest_health = None
        self.triad.last_validation_ref = None
        self.triad.summary_packet_ref = None
        self.triad.warning_flags = []
        self.triad.objective_ref = self.job.local_objective_field.field_id

        for node in self.nodes:
            node.objective_ref = self.job.local_objective_field.field_id
            node.status = "idle"
            node.latest_health = None
            node.last_packet_ref = None
            node.artifact_ref = None
            node.warning_flags = []
            node.current_cycle_state = None

        return self.cycle_state.cycle_id

    def request_maintenance_mode(
        self,
        reason: str = "manual_request",
        selected_target_ref: Optional[str] = None,
    ) -> None:
        self.maintenance.request_maintenance(
            reason=reason,
            selected_target_ref=selected_target_ref,
        )

        self.cycle_state.maintenance_mode_requested = True
        self.cycle_state.pause_at_checkpoint = True

        self.event_log.add_event(
            event_type="maintenance_requested",
            source_ref=self.triad.triad_id,
            cycle_id=self.cycle_state.cycle_id,
            triad_ref=self.triad.triad_id,
            node_ref=selected_target_ref,
            message=f"Maintenance requested: reason={reason}",
            metadata={
                "reason": reason,
                "selected_target_ref": selected_target_ref,
            },
        )

    def add_operator_guidance(self, guidance: str) -> None:
        guidance = guidance.strip()

        if not guidance:
            return

        apply_operator_guidance(self.job, guidance)

    def get_active_node(self) -> Optional[Node]:
        node_id = self.cycle_state.active_node_ref

        if node_id is None:
            return None

        return self.node_map[node_id]

    # ============================================================
    # RUNTIME LOOP
    # ============================================================

    def step(self) -> str:
        if self.cycle_state.stage == Stage.PAUSED:
            return "System is paused."

        current_stage = self.cycle_state.stage

        if is_work_stage(current_stage):
            message = self._handle_work_stage(current_stage)
        elif is_packet_stage(current_stage):
            message = self._handle_packet_stage(current_stage)
        elif is_validation_stage(current_stage):
            message = self._handle_validate_stage()
        else:
            return f"Unhandled stage: {current_stage.value}"

        if self._should_pause_now():
            self.cycle_state.stage = Stage.PAUSED
            self.cycle_state.status = "paused"
            self.triad.status = "paused"
            self.maintenance.activate_maintenance()

            self.event_log.add_event(
                event_type="maintenance_activated",
                source_ref=self.triad.triad_id,
                cycle_id=self.cycle_state.cycle_id,
                triad_ref=self.triad.triad_id,
                message="Maintenance activated at safe checkpoint.",
                metadata={"stage": current_stage.value},
            )

            self.maintenance.clear_request()
            self.cycle_state.maintenance_mode_requested = False
            self.cycle_state.pause_at_checkpoint = False

            return message + " | Maintenance pause reached safe checkpoint."

        self._advance_stage()
        return message

    def resume(self) -> str:
        if self.cycle_state.stage != Stage.PAUSED:
            return "System is not paused."

        self.cycle_state.status = "running"
        self.triad.status = "running"
        self.cycle_state.maintenance_mode_requested = False
        self.cycle_state.pause_at_checkpoint = False
        self.maintenance.resume_runtime()

        self.cycle_state.stage = self._get_resume_stage()
        self._update_active_node_for_stage()

        self.event_log.add_event(
            event_type="runtime_resumed",
            source_ref=self.triad.triad_id,
            cycle_id=self.cycle_state.cycle_id,
            triad_ref=self.triad.triad_id,
            message="Runtime resumed from paused state.",
            metadata={"resume_stage": self.cycle_state.stage.value},
        )

        return f"Resumed at {self.cycle_state.stage.value}."

    def run_until_pause_or_complete(self) -> List[str]:
        logs: List[str] = []
        starting_cycle_id = self.cycle_state.cycle_id

        while True:
            if self.cycle_state.stage == Stage.PAUSED:
                break

            logs.append(self.step())

            if self.cycle_state.stage == Stage.PAUSED:
                break

            if self.cycle_state.cycle_id != starting_cycle_id:
                break

        return logs

    # ============================================================
    # STAGE HANDLERS
    # ============================================================

    def _get_resume_stage(self) -> Stage:
        if (
            self.nodes[0].current_cycle_state == Stage.A_PACKET.value
            and self.nodes[0].last_packet_ref
        ):
            return Stage.B_WORK

        if (
            self.nodes[1].current_cycle_state == Stage.B_PACKET.value
            and self.nodes[1].last_packet_ref
        ):
            return Stage.C_WORK

        if (
            self.nodes[2].current_cycle_state == Stage.C_PACKET.value
            and self.nodes[2].last_packet_ref
        ):
            return Stage.VALIDATE

        return Stage.A_WORK

    def _handle_work_stage(self, stage: Stage) -> str:
        node = self.get_active_node()

        if node is None:
            raise RuntimeError("Work stage has no active node.")

        node.status = "working"
        node.current_cycle_state = stage.value
        self.triad.current_turn = node.node_id

        cycle_reports = [
            report
            for report in self.reports
            if report.cycle_id == self.cycle_state.cycle_id
        ]

        report = run_node_turn(
            node_id=node.node_id,
            job=self.job,
            cycle_id=self.cycle_state.cycle_id,
            prior_reports=cycle_reports,
        )

        self.reports.append(report)
        update_job_context_from_report(self.job, report)

        cross_cycle_judgment_count = 0
        cross_cycle_judgment_error = None

        try:
            cross_cycle_judgment_count = (
                self._run_cross_cycle_c_to_a_judgment_observation(report)
            )
        except Exception as exc:
            cross_cycle_judgment_error = str(exc)

            self.event_log.add_event(
                event_type="cross_cycle_judgment_failed",
                source_ref=self.triad.triad_id,
                cycle_id=self.cycle_state.cycle_id,
                triad_ref=self.triad.triad_id,
                node_ref=node.node_id,
                message=(
                    "Cross-cycle node_c -> node_a judgment observation failed: "
                    f"{cross_cycle_judgment_error}"
                ),
                metadata={
                    "error": cross_cycle_judgment_error,
                    "judgment_layer": "pairwise_v3_0",
                    "report_id": report.report_id,
                },
            )

        node.artifact_ref = report.report_id

        self.event_log.add_event(
            event_type="node_report_created",
            source_ref=node.node_id,
            cycle_id=self.cycle_state.cycle_id,
            triad_ref=self.triad.triad_id,
            node_ref=node.node_id,
            message=f"{node.label} generated report {report.report_id}.",
            metadata={
                "stage": stage.value,
                "report_id": report.report_id,
                "role_name": report.role_name,
                "readiness_vote": report.readiness_vote,
                "readiness_confidence": report.readiness_confidence,
                "cross_cycle_judgment_count": cross_cycle_judgment_count,
                "cross_cycle_judgment_error": cross_cycle_judgment_error,
            },
        )

        return (
            f"{stage.value}: {node.label} generated report {report.report_id} "
            f"as {report.role_name}."
        )

    def _handle_packet_stage(self, stage: Stage) -> str:
        node = self.get_active_node()

        if node is None:
            raise RuntimeError("Packet stage has no active node.")

        next_node_ref = self._get_next_node_ref(node.node_id)

        report = None
        for candidate in reversed(self.reports):
            if (
                candidate.node_ref == node.node_id
                and candidate.cycle_id == self.cycle_state.cycle_id
            ):
                report = candidate
                break

        if report is None:
            raise RuntimeError(
                f"No NodeTurnReport found for node_id={node.node_id} "
                f"and cycle_id={self.cycle_state.cycle_id}"
            )

        payload = build_packet_payload_from_report(
            report,
            objective_ref=node.objective_ref,
            state_ref=stage.value,
            next_ref=next_node_ref,
        )

        packet = Packet(
            packet_id=make_id("packet"),
            node_ref=payload["node_ref"],
            triad_ref=payload["triad_ref"],
            cycle_id=payload["cycle_id"],
            objective_ref=payload["objective_ref"],
            state_ref=payload["state_ref"],
            delta_summary=payload["delta_summary"],
            artifact_ref=payload["artifact_ref"],
            next_ref=payload["next_ref"],
            status=payload["status"],
            timestamp=payload["timestamp"],
            raw_report_text=payload["raw_report_text"],
            task_interpretation=payload["task_interpretation"],
            turn_contribution=payload["turn_contribution"],
            state_update=payload["state_update"],
            handoff_to_next=payload["handoff_to_next"],
            risks_uncertainties=payload["risks_uncertainties"],
            self_assessment=payload["self_assessment"],
        )

        self.packets.append(packet)

        node.last_packet_ref = packet.packet_id
        node.status = "packet_emitted"
        node.current_cycle_state = stage.value

        self.triad.summary_packet_ref = packet.packet_id

        self.event_log.add_event(
            event_type="packet_emitted",
            source_ref=node.node_id,
            cycle_id=self.cycle_state.cycle_id,
            triad_ref=self.triad.triad_id,
            node_ref=node.node_id,
            message=f"{node.label} emitted packet {packet.packet_id}.",
            related_packet_ref=packet.packet_id,
            metadata={
                "stage": stage.value,
                "next_node_ref": next_node_ref,
                "report_id": report.report_id,
                "readiness_vote": report.readiness_vote,
                "readiness_confidence": report.readiness_confidence,
            },
        )

        return f"{stage.value}: {node.label} emitted packet {packet.packet_id}."

    def _handle_validate_stage(self) -> str:
        cycle_reports = [
            report
            for report in self.reports
            if report.cycle_id == self.cycle_state.cycle_id
        ]

        if len(cycle_reports) != 3:
            raise RuntimeError(
                f"Expected 3 reports for cycle {self.cycle_state.cycle_id}, "
                f"found {len(cycle_reports)}."
            )

        adapter_result = validate_triad_cycle(
            root_field=self.job.root_objective_field,
            local_field=self.job.local_objective_field,
            reports=cycle_reports,
        )

        completion_decision = build_completion_decision(
            reports=cycle_reports,
            triad_ref=self.triad.triad_id,
            cycle_id=self.cycle_state.cycle_id,
        )
        self.completion_decisions.append(completion_decision)

        judgment_observation_count = 0
        judgment_observation_error = None

        try:
            judgment_observation_count = self._run_pairwise_judgment_observation(
                cycle_reports
            )
        except Exception as exc:
            judgment_observation_error = str(exc)

            self.event_log.add_event(
                event_type="judgment_observation_failed",
                source_ref=self.triad.triad_id,
                cycle_id=self.cycle_state.cycle_id,
                triad_ref=self.triad.triad_id,
                message=f"Pairwise judgment observation failed: {judgment_observation_error}",
                metadata={
                    "error": judgment_observation_error,
                    "judgment_layer": "pairwise_v3_0",
                },
            )

        local_structure_observation_count = 0
        local_structure_observation_error = None

        try:
            local_structure_observation_count = (
                self._run_local_structure_judgment_observation(cycle_reports)
            )
        except Exception as exc:
            local_structure_observation_error = str(exc)

            self.event_log.add_event(
                event_type="local_structure_judgment_failed",
                source_ref=self.triad.triad_id,
                cycle_id=self.cycle_state.cycle_id,
                triad_ref=self.triad.triad_id,
                message=(
                    "Local structure judgment observation failed: "
                    f"{local_structure_observation_error}"
                ),
                metadata={
                    "error": local_structure_observation_error,
                    "judgment_layer": "local_structure_v3_1",
                },
            )

        packet_temporal_observation_count = 0
        packet_temporal_observation_error = None

        try:
            packet_temporal_observation_count = (
                self._run_discrete_packet_temporal_judgment_observation()
            )
        except Exception as exc:
            packet_temporal_observation_error = str(exc)

            self.event_log.add_event(
                event_type="discrete_packet_temporal_judgment_failed",
                source_ref=self.triad.triad_id,
                cycle_id=self.cycle_state.cycle_id,
                triad_ref=self.triad.triad_id,
                message=(
                    "Discrete packet temporal judgment observation failed: "
                    f"{packet_temporal_observation_error}"
                ),
                metadata={
                    "error": packet_temporal_observation_error,
                    "judgment_layer": "discrete_packet_temporal_v3_2",
                },
            )

        for node in self.nodes:
            node_report = next(
                report for report in cycle_reports if report.node_ref == node.node_id
            )

            node_signals = self._build_health_signals_from_report(node_report)
            assessment = assess_health(node_signals)

            node.latest_health = assessment.state.value
            node.warning_flags = assessment.warning_flags
            node.status = "validated"
            node.current_cycle_state = Stage.VALIDATE.value

        triad_assessment = HealthAssessment(
            state=HealthState(completion_decision.health_state),
            warning_flags=completion_decision.warning_flags,
            explanation_summary=completion_decision.explanation_summary,
            recommended_action=completion_decision.recommended_action,
        )

        validation = ValidationResult(
            validation_id=make_id("validation"),
            target_ref=self.triad.triad_id,
            cycle_id=self.cycle_state.cycle_id,
            health_state=triad_assessment.state,
            alignment_signal=adapter_result.alignment_signal,
            coherence_signal=adapter_result.coherence_signal,
            continuity_signal=adapter_result.continuity_signal,
            warning_flags=triad_assessment.warning_flags,
            explanation_summary=triad_assessment.explanation_summary,
            recommended_action=triad_assessment.recommended_action,
            timestamp=datetime.utcnow().isoformat(),
        )

        self.validations.append(validation)

        self.triad.last_validation_ref = validation.validation_id
        self.triad.latest_health = validation.health_state.value
        self.triad.warning_flags = validation.warning_flags

        if validation.recommended_action == "handoff_ready":
            for node in self.nodes:
                if node.latest_health in [
                    HealthState.GREEN.value,
                    HealthState.YELLOW.value,
                ]:
                    node.status = "handoff_ready"

            self.triad.status = "handoff_ready"

        elif validation.recommended_action == "blocked":
            blocked_node_refs = {
                vote.node_ref
                for vote in completion_decision.votes
                if vote.readiness_vote == "blocked"
            }

            for node in self.nodes:
                if node.node_id in blocked_node_refs:
                    node.status = "blocked"
                else:
                    node.status = "validated"

            self.triad.status = "blocked"

        elif validation.recommended_action == "revise_needed":
            for node in self.nodes:
                node.status = "revise_needed"

            self.triad.status = "revise_needed"

        else:
            self.triad.status = validation.health_state.value.lower()

        self.event_log.add_event(
            event_type="validation_completed",
            source_ref=self.triad.triad_id,
            cycle_id=self.cycle_state.cycle_id,
            triad_ref=self.triad.triad_id,
            message=(
                f"Triad validation completed with health "
                f"{validation.health_state.value}."
            ),
            related_validation_ref=validation.validation_id,
            metadata={
                "health_state": validation.health_state.value,
                "recommended_action": validation.recommended_action,
                "report_count": len(cycle_reports),
                "completion_decision_id": completion_decision.decision_id,
                "completion_state": completion_decision.completion_state,
                "completion_is_complete": completion_decision.is_complete,
                "completion_is_blocked": completion_decision.is_blocked,
                "completion_should_continue": completion_decision.should_continue,
                "judgment_observation_count": judgment_observation_count,
                "judgment_observation_error": judgment_observation_error,
                "local_structure_observation_count": local_structure_observation_count,
                "local_structure_observation_error": local_structure_observation_error,
                "packet_temporal_observation_count": packet_temporal_observation_count,
                "packet_temporal_observation_error": packet_temporal_observation_error,
                "readiness_votes": [
                    vote.readiness_vote for vote in completion_decision.votes
                ],
                "readiness_votes_by_node": {
                    vote.node_ref: vote.readiness_vote
                    for vote in completion_decision.votes
                },
                "primary_authority_node_ref": (
                    completion_decision.primary_authority_node_ref
                ),
                "primary_authority_vote": completion_decision.primary_authority_vote,
            },
        )

        finalize_cycle_continuity(self.job, cycle_reports)

        return (
            f"VALIDATE: triad validated with {validation.health_state.value} health. "
            f"Action: {validation.recommended_action} | "
            f"Completion: {completion_decision.completion_state} | "
            f"Judgment: pairwise={judgment_observation_count}, "
            f"local_structure={local_structure_observation_count}, "
            f"packet_temporal={packet_temporal_observation_count}"
        )

    def _run_pairwise_judgment_observation(
        self,
        cycle_reports: List[NodeTurnReport],
    ) -> int:
        """
        V3.0 Artificial Judgment read-only observation pass.

        Observes report flow:
        - node_a -> node_b
        - node_b -> node_c

        This does not control completion, routing, objective rewriting,
        or runtime behavior.
        """

        engine_field = build_engine_objective_field(
            self.job.local_objective_field,
            field_size=3,
        )

        judgment_reports = adapt_node_turn_reports(cycle_reports)

        observations = observe_report_sequence_pairwise(
            engine_field=engine_field,
            reports=judgment_reports,
        )

        self.judgment_history.add_pairwise_observations(observations)

        return len(observations)
    
    def _run_local_structure_judgment_observation(
        self,
        cycle_reports: List[NodeTurnReport],
    ) -> int:
        """
        V3.1 Artificial Judgment read-only local-structure pass.

        Observes the completed A/B/C cycle as one three-point local structure:

        - node_a / node_b / node_c

        This does not control completion, routing, objective rewriting,
        packet temporal comparison, or runtime behavior.
        """

        if len(cycle_reports) != 3:
            return 0

        if self.judgment_history.has_local_structure_observation_for_cycle(
            self.cycle_state.cycle_id
        ):
            return 0

        engine_field = build_engine_objective_field(
            self.job.local_objective_field,
            field_size=3,
        )

        judgment_reports = adapt_node_turn_reports(cycle_reports)

        observation = observe_completed_cycle_local_structure(
            engine_field=engine_field,
            reports=judgment_reports,
        )

        was_added = self.judgment_history.add_local_structure_observation(
            observation
        )

        if not was_added:
            return 0

        self.event_log.add_event(
            event_type="local_structure_judgment_observed",
            source_ref=self.triad.triad_id,
            cycle_id=observation.cycle_id,
            triad_ref=self.triad.triad_id,
            message="Local A/B/C structure judgment observation created.",
            metadata={
                "judgment_layer": "local_structure_v3_1",
                "observation_id": observation.observation_id,
                "node_a_report_ref": observation.node_a_report_ref,
                "node_b_report_ref": observation.node_b_report_ref,
                "node_c_report_ref": observation.node_c_report_ref,
                "internal_coherence": observation.internal_coherence,
                "path_coherence": observation.path_coherence,
                "span_coherence": observation.span_coherence,
                "structural_bend": observation.structural_bend,
                "field_turn_alignment": observation.field_turn_alignment,
                "structural_efficiency": observation.structural_efficiency,
                "triad_net_progress": observation.triad_net_progress,
                "progress_flip": observation.progress_flip,
                "dominant_sequence": observation.dominant_sequence,
                "warning_flags": list(observation.warning_flags),
            },
        )

        return 1
    
    def _run_discrete_packet_temporal_judgment_observation(self) -> int:
        """
        V3.2 Artificial Judgment read-only discrete packet temporal pass.

        Compares completed local-structure observations:

            previous completed A/B/C shape -> latest completed A/B/C shape

        This does not re-measure raw node reports.
        This does not create overlapping triad temporal runtime behavior.
        This does not control completion, routing, objective writing, or context.
        """

        recent_local_structures = (
            self.judgment_history.get_recent_local_structure_observations(limit=2)
        )

        if len(recent_local_structures) < 2:
            return 0

        packet_a = recent_local_structures[-2]
        packet_b = recent_local_structures[-1]

        if self.judgment_history.has_discrete_packet_temporal_observation_between(
            packet_a_cycle_id=packet_a.cycle_id,
            packet_b_cycle_id=packet_b.cycle_id,
        ):
            return 0

        next_temporal_index = (
            self.judgment_history.count_discrete_packet_temporal_observations()
            + 1
        )

        observation = observe_discrete_packet_temporal_pair(
            packet_a=packet_a,
            packet_b=packet_b,
            temporal_index=next_temporal_index,
        )

        was_added = self.judgment_history.add_discrete_packet_temporal_observation(
            observation
        )

        if not was_added:
            return 0

        self.event_log.add_event(
            event_type="discrete_packet_temporal_judgment_observed",
            source_ref=self.triad.triad_id,
            cycle_id=observation.packet_b_cycle_id,
            triad_ref=self.triad.triad_id,
            message="Discrete packet temporal judgment observation created.",
            metadata={
                "judgment_layer": "discrete_packet_temporal_v3_2",
                "observation_id": observation.observation_id,
                "temporal_index": observation.temporal_index,
                "packet_a_cycle_id": observation.packet_a_cycle_id,
                "packet_b_cycle_id": observation.packet_b_cycle_id,
                "packet_a_observation_ref": observation.packet_a_observation_ref,
                "packet_b_observation_ref": observation.packet_b_observation_ref,
                "delta_triad_net_progress": observation.delta_triad_net_progress,
                "delta_internal_coherence": observation.delta_internal_coherence,
                "delta_path_coherence": observation.delta_path_coherence,
                "delta_span_coherence": observation.delta_span_coherence,
                "delta_structural_bend": observation.delta_structural_bend,
                "delta_field_turn_alignment": observation.delta_field_turn_alignment,
                "delta_structural_efficiency": observation.delta_structural_efficiency,
                "directional_consistency": observation.directional_consistency,
                "directional_flip": observation.directional_flip,
                "dominant_sequence_changed": observation.dominant_sequence_changed,
                "warning_flags": list(observation.warning_flags),
            },
        )

        return 1
    
    def _run_cross_cycle_c_to_a_judgment_observation(
        self,
        current_report: NodeTurnReport,
    ) -> int:
        """
        V3.0 cross-cycle Artificial Judgment pass.

        Observes:
        - previous cycle node_c -> current cycle node_a

        Purpose:
        - measure whether reviewer output carries into the next planner turn

        This does not control completion, routing, objective rewriting,
        or runtime behavior.
        """

        if current_report.node_ref != "node_a":
            return 0

        previous_reviewer_report = None

        for prior_report in reversed(self.reports):
            if prior_report.report_id == current_report.report_id:
                continue

            if prior_report.node_ref != "node_c":
                continue

            if prior_report.cycle_id == current_report.cycle_id:
                continue

            previous_reviewer_report = prior_report
            break

        if previous_reviewer_report is None:
            return 0

        if self.judgment_history.has_pairwise_observation_between(
            source_report_ref=previous_reviewer_report.report_id,
            target_report_ref=current_report.report_id,
        ):
            return 0

        engine_field = build_engine_objective_field(
            self.job.local_objective_field,
            field_size=3,
        )

        judgment_reports = adapt_node_turn_reports(
            [
                previous_reviewer_report,
                current_report,
            ]
        )

        observations = observe_report_sequence_pairwise(
            engine_field=engine_field,
            reports=judgment_reports,
        )

        self.judgment_history.add_pairwise_observations(observations)

        if observations:
            self.event_log.add_event(
                event_type="cross_cycle_judgment_observed",
                source_ref=self.triad.triad_id,
                cycle_id=current_report.cycle_id,
                triad_ref=self.triad.triad_id,
                node_ref=current_report.node_ref,
                message=(
                    "Cross-cycle judgment observed previous node_c -> current node_a."
                ),
                metadata={
                    "judgment_layer": "pairwise_v3_0",
                    "source_report_ref": previous_reviewer_report.report_id,
                    "target_report_ref": current_report.report_id,
                    "source_cycle_id": previous_reviewer_report.cycle_id,
                    "target_cycle_id": current_report.cycle_id,
                    "observation_count": len(observations),
                },
            )

        return len(observations)

    # ============================================================
    # STAGE / GRAPH HELPERS
    # ============================================================

    def _should_pause_now(self) -> bool:
        return self.maintenance.should_pause_at_checkpoint(
            self.cycle_state.stage,
            is_safe_checkpoint(self.cycle_state.stage),
        )

    def _advance_stage(self) -> None:
        current_stage = self.cycle_state.stage

        if current_stage == Stage.VALIDATE:
            self.cycle_state.cycle_id = make_id("cycle")

        next_stage = get_next_stage(current_stage)
        self.cycle_state.stage = next_stage
        self._update_active_node_for_stage()

    def _update_active_node_for_stage(self) -> None:
        slot = get_node_slot_for_stage(self.cycle_state.stage)

        if slot is None:
            self.cycle_state.active_node_ref = None
            return

        self.cycle_state.active_node_ref = self.nodes[slot].node_id

    def _get_next_node_ref(self, node_id: str) -> Optional[str]:
        node_ids = [node.node_id for node in self.nodes]

        try:
            idx = node_ids.index(node_id)
        except ValueError:
            return None

        if idx == len(node_ids) - 1:
            return None

        return node_ids[idx + 1]

    # ============================================================
    # PROVISIONAL NODE HEALTH SIGNALS
    # ============================================================

    def _build_health_signals_from_report(self, report: NodeTurnReport) -> HealthSignals:
        text = " ".join(
            [
                report.current_task_interpretation,
                report.turn_contribution,
                report.state_update,
                report.handoff_to_next_node,
                report.risks_uncertainties,
                report.self_assessment,
            ]
        ).lower()

        role_text = (report.role_name or "").lower()
        is_reviewer = any(
            term in role_text for term in ["review", "reviewer", "consistency"]
        )

        alignment = 0.88
        coherence = 0.87
        continuity = 0.86
        repeated_yellow_count = 0
        critical_flags_count = 0
        notes: List[str] = []

        soft_phrases = [
            "slightly dense",
            "could become slightly more concise",
            "tightening line length",
            "minor refinement",
            "low risk",
            "prototype-usable",
            "acceptable for prototype use",
            "polish-level",
            "could be sharpened",
        ]

        moderate_warning_phrases = [
            "wordy",
            "under-explain",
            "moderate uncertainty",
            "functional than emotionally memorable",
            "downstream review should confirm",
        ]

        hard_alignment_phrases = [
            "drift",
            "off track",
            "unclear objective",
            "misaligned",
            "wrong objective",
            "fails objective",
        ]

        hard_critical_phrases = [
            "major rework",
            "structural issue",
            "contradiction",
            "not usable",
            "broken handoff",
            "cannot proceed normally",
            "dependency unresolved",
            "missing required information",
            "blocked on external requirement",
        ]

        positive_phrases = [
            "substantially aligned",
            "clear task handoff",
            "usable first-pass draft",
            "acceptable for prototype use",
            "prototype-usable",
            "low risk",
            "remained aligned",
        ]

        if any(phrase in text for phrase in positive_phrases):
            alignment += 0.03
            coherence += 0.03
            continuity += 0.02
            notes.append("positive_alignment_language")

        if any(phrase in text for phrase in soft_phrases):
            if is_reviewer:
                alignment -= 0.01
                coherence -= 0.01
                continuity -= 0.01
            else:
                alignment -= 0.03
                coherence -= 0.03
                continuity -= 0.03
                repeated_yellow_count += 1
                notes.append("mild_instability")

        if any(phrase in text for phrase in moderate_warning_phrases):
            if is_reviewer:
                alignment -= 0.02
                coherence -= 0.03
                continuity -= 0.02
            else:
                alignment -= 0.05
                coherence -= 0.05
                continuity -= 0.04
                repeated_yellow_count += 1
                notes.append("moderate_warning_language")

        if any(phrase in text for phrase in hard_alignment_phrases):
            alignment -= 0.22
            repeated_yellow_count += 1
            notes.append("explicit_alignment_risk")

        if any(phrase in text for phrase in hard_critical_phrases):
            alignment -= 0.18
            coherence -= 0.22
            continuity -= 0.18
            critical_flags_count += 1
            notes.append("critical_flag_present")

        return HealthSignals(
            alignment=max(0.0, min(1.0, alignment)),
            coherence=max(0.0, min(1.0, coherence)),
            continuity=max(0.0, min(1.0, continuity)),
            repeated_yellow_count=repeated_yellow_count,
            critical_flags_count=critical_flags_count,
            notes=notes,
        )


# ============================================================
# DEMO BUILDER
# ============================================================

def build_demo_microcycle() -> Microcycle:
    job = build_default_triad_job(triad_ref=DEMO_CONFIG.triad_id)
    objective = job.local_objective_field.field_id

    node_a = Node(
        node_id="node_a",
        label=DEMO_CONFIG.node_a.label,
        role_type=DEMO_CONFIG.node_a.role_type,
        objective_ref=objective,
        sibling_refs=["node_b", "node_c"],
    )

    node_b = Node(
        node_id="node_b",
        label=DEMO_CONFIG.node_b.label,
        role_type=DEMO_CONFIG.node_b.role_type,
        objective_ref=objective,
        sibling_refs=["node_a", "node_c"],
    )

    node_c = Node(
        node_id="node_c",
        label=DEMO_CONFIG.node_c.label,
        role_type=DEMO_CONFIG.node_c.role_type,
        objective_ref=objective,
        sibling_refs=["node_a", "node_b"],
    )

    triad = Triad(
        triad_id=DEMO_CONFIG.triad_id,
        label=DEMO_CONFIG.triad_label,
        node_refs=[node_a.node_id, node_b.node_id, node_c.node_id],
        objective_ref=objective,
    )

    return Microcycle(
        triad=triad,
        nodes=[node_a, node_b, node_c],
        job=job,
    )