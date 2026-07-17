from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional

from crankshaft_live_agent_handler import (
    CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID,
    CRANKSHAFT_CONSUME_COHERENCE_REVIEW_RESULT_REF,
    CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID,
    CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_RESULT_REF,
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
    CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
    CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
    CRANKSHAFT_LIVE_COHERENCE_REVIEW_RESULT_REF,
    CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
    CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_RESULT_REF,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
    CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
    CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF,
    make_deterministic_consume_coherence_review_handler,
    make_deterministic_consume_compound_artifact_handler,
    make_live_answer_synthesis_handler,
    make_live_child_proposal_handler,
    make_live_coherence_review_handler,
    make_live_compound_artifact_handler,
    make_live_leaf_execution_handler,
    make_live_objective_interpretation_handler,
)
from crankshaft_ollama_config import CrankshaftOllamaConfig, make_default_ollama_config
from crankshaft_provider_bridge import (
    ProviderGenerateTransport,
    ProviderModelCheckTransport,
)
from objective_agent_runtime_executor import make_runtime_step_handler_result
from objective_agent_runtime_handler_registry import (
    ObjectiveAgentRuntimeHandlerRegistry,
    register_runtime_step_handler_direct,
    validate_runtime_handler_registry,
)
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
)
from objective_agent_v540_handler_registry import make_v540_stub_handler_registry
from objective_agent_v540_stub_handlers import get_v540_stub_handler_for_step_type


# ============================================================
# PROJECT CRANKSHAFT V5.45.9
# LIVE HANDLER RUNTIME REGISTRY WIRING
# ============================================================
#
# What this module does:
# - Builds a live-over-stub runtime handler registry.
# - Keeps the V5.40 deterministic stub registry as the base.
# - Replaces selected decision-point handlers with V5.45 live wrappers.
# - Each live wrapper still delegates to the deterministic stub if provider
#   config is disabled.
#
# Boundary:
# - Registry construction only.
# - Does not execute runtime steps.
# - Does not call the runtime bridge.
# - Does not call Ollama during registry construction.
# - Does not mutate ObjectiveTree structure.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not route/control Judgment.
# - Does not enable organic growth.


CRANKSHAFT_LIVE_HANDLER_REGISTRY_VERSION = "v5_45_9_live_handler_runtime_wiring"
CRANKSHAFT_LIVE_HANDLER_REGISTRY_ID = "v5_45_9_live_over_stub_handler_registry"

CRANKSHAFT_SEED_CHECK_HANDLER_ID = "v6_18_seed_check_stub_handler"
CRANKSHAFT_SEED_CHECK_RESULT_REF = "seed_check_stub_result"

@dataclass(frozen=True)
class CrankshaftLiveHandlerRegistryReport:
    version: str
    built: bool

    registry_id: str
    registry_valid: bool
    live_provider_enabled: bool

    wraps_execute_leaf: bool
    wraps_route_child_question: bool
    wraps_answer_uphill: bool
    wraps_compound_artifact: bool = False
    wraps_consume_compound_artifact: bool = False
    wraps_coherence_review: bool = False
    wraps_consume_coherence_review: bool = False

    base_stub_registry_preserved: bool = True
    fallback_to_stub_when_disabled: bool = True
    provider_calls_deferred_to_handlers: bool = True

    # Protected boundaries.
    executes_runtime_step: bool = False
    calls_runtime_bridge: bool = False
    calls_live_provider: bool = False
    mutates_runtime_topology: bool = False
    mutates_objective_tree_structure: bool = False
    creates_runtime_tasks: bool = False
    routes_or_controls_judgment: bool = False
    organic_growth_enabled: bool = False

    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _step_has_objective_interpretation_candidate(step: Any) -> bool:
    metadata = getattr(step, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return False

    if _clean_text(metadata.get("objective_interpretation")):
        return True

    if _clean_text(metadata.get("interpretation")):
        return True

    live_metadata = metadata.get("live_objective_interpretation") or {}

    if isinstance(live_metadata, dict):
        return bool(
            _clean_text(live_metadata.get("objective_interpretation"))
            or _clean_text(live_metadata.get("parsed_text"))
            or _clean_text(live_metadata.get("result_summary"))
        )

    return False


def make_live_route_child_question_handler(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
):
    """
    Build the route_child_question live wrapper.

    V5.45 currently has two candidate live decisions on the same runtime step
    seam:
    - objective interpretation
    - child proposal

    If the step already carries an interpretation candidate, use proposal.
    Otherwise, produce the interpretation candidate first.
    """

    fallback_handler = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
    )

    interpretation_handler = make_live_objective_interpretation_handler(
        config=config,
        fallback_handler=fallback_handler,
        transport=transport,
        model_check_transport=model_check_transport,
    )
    proposal_handler = make_live_child_proposal_handler(
        config=config,
        fallback_handler=fallback_handler,
        transport=transport,
        model_check_transport=model_check_transport,
    )

    def handler(step: Any):
        metadata = dict(getattr(step, "metadata", {}) or {})

        if metadata.get("v5_48_auto_accepted_proposal"):
            return fallback_handler(step)

        if _step_has_objective_interpretation_candidate(step):
            return proposal_handler(step)

        return interpretation_handler(step)

    return handler

def _first_ref_id(refs: Any) -> str:
    for ref in list(refs or []):
        if isinstance(ref, dict):
            ref_id = _clean_text(ref.get("ref_id", ""))
        else:
            ref_id = _clean_text(getattr(ref, "ref_id", ""))

        if ref_id:
            return ref_id

    return ""


def make_v6_18_seed_check_handler():
    """
    V6.18: Deterministic Seed conductor bootstrap handler.

    This is intentionally a stub. It does not call the provider, does not grow
    nodes, and does not mutate ObjectiveTree structure. The UI observes the
    result and records Seed metadata for visibility.
    """

    def handler(step: Any):
        step_type = _clean_text(getattr(step, "step_type", ""))

        if step_type != OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK:
            return make_runtime_step_handler_result(
                handler_id=CRANKSHAFT_SEED_CHECK_HANDLER_ID,
                succeeded=False,
                result_ref="seed_check_wrong_step_type",
                result_summary="Seed check handler received the wrong step type.",
                mutated_agent_registry=False,
                mutated_leaf_registry=False,
                mutated_workflow=False,
                mutated_node_metadata=False,
                created_runtime_tasks=False,
                mutated_runtime_topology=False,
                mutated_objective_tree_structure=False,
                started_recursive_execution=False,
                called_live_provider=False,
                routed_or_controlled_judgment=False,
                blocking_flags=["seed_check_handler_wrong_step_type"],
                metadata={
                    "v6_18_seed_check_handler": True,
                    "received_step_type": step_type,
                },
            )

        metadata = dict(getattr(step, "metadata", {}) or {})
        ready_answer_id = (
            _clean_text(metadata.get("v6_18_ready_answer_id", ""))
            or _first_ref_id(getattr(step, "source_refs", []))
        )

        root_child_node_id = _clean_text(
            metadata.get("v6_18_root_child_node_id", "")
        )
        root_child_node_label = _clean_text(
            metadata.get("v6_18_root_child_node_label", "")
        )
        seed_node_id = _clean_text(metadata.get("v6_18_seed_node_id", ""))
        seed_node_label = _clean_text(
            metadata.get("v6_18_seed_node_label", "")
        ) or "Seed"

        return make_runtime_step_handler_result(
            handler_id=CRANKSHAFT_SEED_CHECK_HANDLER_ID,
            succeeded=True,
            result_ref=CRANKSHAFT_SEED_CHECK_RESULT_REF,
            result_summary=(
                "Seed conductor bootstrap check complete — conductor inactive; "
                "returning control to current root child."
            ),
            mutated_agent_registry=False,
            mutated_leaf_registry=False,
            mutated_workflow=False,
            mutated_node_metadata=False,
            created_runtime_tasks=False,
            mutated_runtime_topology=False,
            mutated_objective_tree_structure=False,
            started_recursive_execution=False,
            called_live_provider=False,
            routed_or_controlled_judgment=False,
            metadata={
                "v6_18_seed_check_handler": True,
                "v6_18_seed_check_stub_result": True,
                "seed_check_complete": True,
                "seed_conducted": False,
                "seed_conductor_active": bool(
                    metadata.get("seed_conductor_active", False)
                ),
                "reason": (
                    metadata.get("reason")
                    or "conductor_not_yet_active"
                ),
                "ready_answer_id": ready_answer_id,
                "seed_node_id": seed_node_id,
                "seed_node_label": seed_node_label,
                "root_child_node_id": root_child_node_id,
                "root_child_node_label": root_child_node_label,
                "returns_control_to_node_id": root_child_node_id,
                "returns_control_to_node_label": root_child_node_label,
                "calls_live_provider": False,
                "mutates_objective_tree_structure": False,
                "creates_runtime_tasks": False,
            },
        )

    return handler


def register_v6_18_seed_check_handler(
    *,
    registry: ObjectiveAgentRuntimeHandlerRegistry,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    return register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_SEED_CHECK,
        handler_id=CRANKSHAFT_SEED_CHECK_HANDLER_ID,
        handler=make_v6_18_seed_check_handler(),
        description=(
            "V6.18 deterministic seed_check handler. Wakes Seed at the root "
            "synthesis seam, logs a stub result, and performs no growth."
        ),
        expected_result_ref=CRANKSHAFT_SEED_CHECK_RESULT_REF,
        enabled=True,
        may_mutate_agent_registry=False,
        may_mutate_leaf_registry=False,
        may_mutate_workflow=False,
        may_mutate_node_metadata=False,
        metadata={
            "v6_18_seed_check_handler_registered": True,
            "live_provider_enabled": False,
            "provider_call_deferred_until_step_execution": False,
            "deterministic_seed_stub_handler": True,
            "seed_conducted": False,
            "mutates_objective_tree_structure": False,
            "calls_live_provider": False,
            "creates_runtime_tasks": False,
        },
    )

def make_crankshaft_live_handler_registry(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    registry_id: str = CRANKSHAFT_LIVE_HANDLER_REGISTRY_ID,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
    leaf_retrieval_packet_builder: Optional[Any] = None,
    synthesis_retrieval_packet_builder: Optional[Any] = None,
    canon_fact_origin_writer: Optional[Any] = None,
    canon_fact_packet_builder: Optional[Any] = None,
    canon_fact_reconciliation_writer: Optional[Any] = None,
) -> ObjectiveAgentRuntimeHandlerRegistry:
    active_config = config or make_default_ollama_config()

    registry = make_v540_stub_handler_registry(registry_id=registry_id)

    leaf_fallback = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
    )
    answer_fallback = get_v540_stub_handler_for_step_type(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
        handler_id=CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID,
        handler=make_live_leaf_execution_handler(
            config=active_config,
            fallback_handler=leaf_fallback,
            transport=transport,
            model_check_transport=model_check_transport,
            retrieval_packet_builder=leaf_retrieval_packet_builder,
            canon_fact_origin_writer=canon_fact_origin_writer,
        ),
        description=(
            "V5.45.9 live-over-stub execute_leaf handler. Calls provider only "
            "when live provider config is enabled; otherwise delegates to stub."
        ),
        expected_result_ref=CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
        enabled=True,
        may_mutate_leaf_registry=True,
        metadata={
            "v5_45_slice": "V5.45.9",
            "v5_45_live_handler_registry": True,
            "live_provider_enabled": bool(active_config.enabled),
            "fallback_to_stub_when_disabled": True,
            "provider_call_deferred_until_step_execution": True,
            "v7_5_leaf_retrieval_packet_builder_present": (
                leaf_retrieval_packet_builder is not None
            ),
            "v8_13_canon_fact_origin_writer_present": (
                canon_fact_origin_writer is not None
            ),
            "v8_13_canon_fact_origin_write_deferred_until_leaf_parse": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION,
        handler_id=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
        handler=make_live_route_child_question_handler(
            config=active_config,
            transport=transport,
            model_check_transport=model_check_transport,
        ),
        description=(
            "V5.45.9 live-over-stub route_child_question wrapper. Produces "
            "objective interpretation first, or child proposal when interpretation "
            "candidate is already present."
        ),
        expected_result_ref=CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_RESULT_REF,
        enabled=True,
        may_mutate_workflow=True,
        metadata={
            "v5_45_slice": "V5.45.9",
            "v5_45_live_handler_registry": True,
            "live_provider_enabled": bool(active_config.enabled),
            "fallback_to_stub_when_disabled": True,
            "primary_live_handler_id": CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID,
            "secondary_live_handler_id": CRANKSHAFT_LIVE_CHILD_PROPOSAL_HANDLER_ID,
            "secondary_result_ref": CRANKSHAFT_LIVE_CHILD_PROPOSAL_RESULT_REF,
            "provider_call_deferred_until_step_execution": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
        handler_id=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID,
        handler=make_live_answer_synthesis_handler(
            config=active_config,
            fallback_handler=answer_fallback,
            transport=transport,
            model_check_transport=model_check_transport,
            synthesis_retrieval_packet_builder=(
                synthesis_retrieval_packet_builder
            ),
            canon_fact_packet_builder=(
                canon_fact_packet_builder
            ),
            canon_fact_reconciliation_writer=(
                canon_fact_reconciliation_writer
            ),
        ),
        description=(
            "V5.45.9 live-over-stub answer_uphill handler. Calls provider only "
            "when live provider config is enabled; otherwise delegates to stub."
        ),
        expected_result_ref=CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
        enabled=True,
        may_mutate_workflow=True,
        metadata={
            "v5_45_slice": "V5.45.9",
            "v5_45_live_handler_registry": True,
            "live_provider_enabled": bool(active_config.enabled),
            "fallback_to_stub_when_disabled": True,
            "provider_call_deferred_until_step_execution": True,
            "v7_8_synthesis_retrieval_packet_builder_present": (
                synthesis_retrieval_packet_builder is not None
            ),
            "v8_13_canon_fact_packet_builder_present": (
                canon_fact_packet_builder is not None
            ),
            "v8_13_canon_fact_reconciliation_writer_present": (
                canon_fact_reconciliation_writer is not None
            ),
            "v8_13_canon_fact_packet_build_deferred_until_synthesis": True,
            "v8_13_canon_fact_reconciliation_write_deferred_until_parse": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT,
        handler_id=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID,
        handler=make_live_compound_artifact_handler(
            config=active_config,
            fallback_handler=None,
            transport=transport,
            model_check_transport=model_check_transport,
        ),
        description=(
            "V5.68 live compound_artifact handler. Distills returned child "
            "results into the current sequential spread compound artifact."
        ),
        expected_result_ref=CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_RESULT_REF,
        enabled=True,
        may_mutate_workflow=True,
        metadata={
            "v5_68_slice": "V5.68",
            "v5_45_live_handler_registry": True,
            "v5_68_compound_artifact_handler_registered": True,
            "live_provider_enabled": bool(active_config.enabled),
            "fallback_to_stub_when_disabled": False,
            "provider_call_deferred_until_step_execution": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT,
        handler_id=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID,
        handler=make_deterministic_consume_compound_artifact_handler(),
        description=(
            "V5.68 deterministic consume_compound_artifact handler. Marks "
            "compound artifact consumption complete after carryforward updates "
            "sequential spread state."
        ),
        expected_result_ref=CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_RESULT_REF,
        enabled=True,
        may_mutate_workflow=False,
        metadata={
            "v5_68_slice": "V5.68.7",
            "v5_68_consume_compound_artifact_handler_registered": True,
            "live_provider_enabled": False,
            "provider_call_deferred_until_step_execution": False,
            "deterministic_consume_handler": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW,
        handler_id=CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID,
        handler=make_live_coherence_review_handler(
            config=active_config,
            fallback_handler=None,
            transport=transport,
            model_check_transport=model_check_transport,
        ),
        description=(
            "V5.71 live coherence_review handler. Reviews returned parallel "
            "child results before parent synthesis."
        ),
        expected_result_ref=CRANKSHAFT_LIVE_COHERENCE_REVIEW_RESULT_REF,
        enabled=True,
        may_mutate_workflow=False,
        metadata={
            "v5_71_slice": "V5.71",
            "v5_45_live_handler_registry": True,
            "v5_71_coherence_review_handler_registered": True,
            "live_provider_enabled": bool(active_config.enabled),
            "fallback_to_stub_when_disabled": False,
            "provider_call_deferred_until_step_execution": True,
        },
    )

    registry = register_runtime_step_handler_direct(
        registry=registry,
        step_type=OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW,
        handler_id=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID,
        handler=make_deterministic_consume_coherence_review_handler(),
        description=(
            "V5.71 deterministic consume_coherence_review handler. Marks "
            "coherence review consumption complete after carryforward updates "
            "parallel spread state."
        ),
        expected_result_ref=CRANKSHAFT_CONSUME_COHERENCE_REVIEW_RESULT_REF,
        enabled=True,
        may_mutate_workflow=False,
        metadata={
            "v5_71_slice": "V5.71",
            "v5_71_consume_coherence_review_handler_registered": True,
            "live_provider_enabled": False,
            "provider_call_deferred_until_step_execution": False,
            "deterministic_consume_handler": True,
        },
    )

    registry = register_v6_18_seed_check_handler(registry=registry)

    return registry


def build_live_handler_registry_report(
    *,
    config: Optional[CrankshaftOllamaConfig] = None,
    transport: Optional[ProviderGenerateTransport] = None,
    model_check_transport: Optional[ProviderModelCheckTransport] = None,
) -> CrankshaftLiveHandlerRegistryReport:
    active_config = config or make_default_ollama_config()

    registry = make_crankshaft_live_handler_registry(
        config=active_config,
        transport=transport,
        model_check_transport=model_check_transport,
    )
    blockers = validate_runtime_handler_registry(registry)

    registrations = registry.registrations_by_step_type

    return CrankshaftLiveHandlerRegistryReport(
        version=CRANKSHAFT_LIVE_HANDLER_REGISTRY_VERSION,
        built=not blockers,
        registry_id=registry.registry_id,
        registry_valid=not blockers,
        live_provider_enabled=bool(active_config.enabled),
        wraps_execute_leaf=(
            registrations.get(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF) is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
            ].handler_id
            == CRANKSHAFT_LIVE_LEAF_EXECUTION_HANDLER_ID
        ),
        wraps_route_child_question=(
            registrations.get(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION)
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ROUTE_CHILD_QUESTION
            ].handler_id
            == CRANKSHAFT_LIVE_OBJECTIVE_INTERPRETATION_HANDLER_ID
        ),
        wraps_answer_uphill=(
            registrations.get(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL)
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
            ].handler_id
            == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_HANDLER_ID
        ),
        wraps_compound_artifact=(
            registrations.get(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT)
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COMPOUND_ARTIFACT
            ].handler_id
            == CRANKSHAFT_LIVE_COMPOUND_ARTIFACT_HANDLER_ID
        ),
        wraps_consume_compound_artifact=(
            registrations.get(
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT
            )
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COMPOUND_ARTIFACT
            ].handler_id
            == CRANKSHAFT_CONSUME_COMPOUND_ARTIFACT_HANDLER_ID
        ),
        wraps_coherence_review=(
            registrations.get(OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW)
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_COHERENCE_REVIEW
            ].handler_id
            == CRANKSHAFT_LIVE_COHERENCE_REVIEW_HANDLER_ID
        ),
        wraps_consume_coherence_review=(
            registrations.get(
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW
            )
            is not None
            and registrations[
                OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_CONSUME_COHERENCE_REVIEW
            ].handler_id
            == CRANKSHAFT_CONSUME_COHERENCE_REVIEW_HANDLER_ID
        ),
        blocking_flags=blockers,
        metadata={
            "v5_45_slice": "V5.45.9",
            "v5_68_compound_artifact_registered": True,
            "v5_68_consume_compound_artifact_registered": True,
            "v5_71_coherence_review_registered": True,
            "v5_71_consume_coherence_review_registered": True,
            "provider_call_deferred_until_step_execution": True,
            "registry_construction_calls_live_provider": False,
        },
    )


def validate_live_handler_registry_report(
    report: Optional[CrankshaftLiveHandlerRegistryReport],
) -> list[str]:
    blockers: list[str] = []

    if report is None:
        return ["missing_live_handler_registry_report"]

    if report.version != CRANKSHAFT_LIVE_HANDLER_REGISTRY_VERSION:
        blockers.append("invalid_live_handler_registry_version")

    if not report.built:
        blockers.append("live_handler_registry_report_not_built")

    required_true_flags = {
        "registry_valid": report.registry_valid,
        "wraps_execute_leaf": report.wraps_execute_leaf,
        "wraps_route_child_question": report.wraps_route_child_question,
        "wraps_answer_uphill": report.wraps_answer_uphill,
        "wraps_compound_artifact": report.wraps_compound_artifact,
        "wraps_consume_compound_artifact": (
            report.wraps_consume_compound_artifact
        ),
        "wraps_coherence_review": report.wraps_coherence_review,
        "wraps_consume_coherence_review": (
            report.wraps_consume_coherence_review
        ),
        "base_stub_registry_preserved": report.base_stub_registry_preserved,
        "fallback_to_stub_when_disabled": report.fallback_to_stub_when_disabled,
        "provider_calls_deferred_to_handlers": report.provider_calls_deferred_to_handlers,
    }

    for flag_name, flag_value in required_true_flags.items():
        if flag_value is not True:
            blockers.append(f"live_handler_registry_requires_{flag_name}")

    forbidden_true_flags = {
        "executes_runtime_step": report.executes_runtime_step,
        "calls_runtime_bridge": report.calls_runtime_bridge,
        "calls_live_provider": report.calls_live_provider,
        "mutates_runtime_topology": report.mutates_runtime_topology,
        "mutates_objective_tree_structure": report.mutates_objective_tree_structure,
        "creates_runtime_tasks": report.creates_runtime_tasks,
        "routes_or_controls_judgment": report.routes_or_controls_judgment,
        "organic_growth_enabled": report.organic_growth_enabled,
    }

    for flag_name, flag_value in forbidden_true_flags.items():
        if flag_value is True:
            blockers.append(f"live_handler_registry_may_not_{flag_name}")

    blockers.extend(report.blocking_flags)

    return blockers