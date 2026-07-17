from __future__ import annotations

from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

import crankshaft_live_agent_handler as live_handler_module

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_RESOLVE,
    build_child_canon_fact_packet,
    get_active_canon_facts,
    require_canon_fact_lineage,
    write_origin_canon_fact,
    write_reconciled_canon_fact,
)
from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF,
    CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF,
    make_live_answer_synthesis_handler,
)
from crankshaft_ollama_config import (
    make_default_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
)
from crankshaft_trunk_store import TrunkStore
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
)


ROOT_NODE_KEY = "objective_node_root"
PARENT_NODE_KEY = "objective_node_installation"
CHILD_A_NODE_KEY = "objective_node_arrival"
CHILD_B_NODE_KEY = "objective_node_infrastructure"

FACT_F1 = "Jack arrives in a blue service van."
FACT_F2 = (
    "The castle has no existing internet connection."
)
FACT_F3 = (
    "The castle already has a working internet connection."
)

SYNTHESIS_TEXT = (
    "Jack arrives at the castle and begins by inspecting "
    "its network infrastructure."
)


def _write_origin(
    trunk_store: TrunkStore,
    *,
    node_key: str,
    fact_text: str,
    commitment_id: str,
    cycle: int,
) -> Any:
    result = write_origin_canon_fact(
        trunk_store,
        node_key=node_key,
        fact_text=fact_text,
        depth=3,
        cycle=cycle,
        commitment_id_factory=lambda: commitment_id,
    )

    assert result.succeeded
    assert result.written
    assert result.commitment is not None
    assert result.lineage is not None

    return result.commitment


def _make_step() -> Any:
    parent_ref = SimpleNamespace(
        ref_id=ROOT_NODE_KEY,
        label="Cable Technician Castle Story",
        metadata={
            "description": (
                "Produce the complete story reasoning."
            ),
        },
    )
    objective_ref = SimpleNamespace(
        ref_id=PARENT_NODE_KEY,
        label="Castle Installation Plan",
        metadata={
            "description": (
                "Integrate arrival and infrastructure "
                "reasoning into one plan."
            ),
            "depth": 2,
            "parent_node_id": ROOT_NODE_KEY,
        },
    )

    return SimpleNamespace(
        step_id="v8_13_3_synthesis_handler_step",
        step_type=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
        ),
        title="Synthesize castle installation plan",
        rationale=(
            "Combine the direct child reasoning into a "
            "coherent installation plan."
        ),
        source_refs=[parent_ref],
        target_refs=[objective_ref],
        workflow_refs=[],
        metadata={
            "node_id": PARENT_NODE_KEY,
            "node_label": "Castle Installation Plan",
            "node_description": (
                "Integrate arrival and infrastructure "
                "reasoning into one plan."
            ),
            "node_depth": 2,
            "parent_node_id": ROOT_NODE_KEY,
            "parent_node_label": (
                "Cable Technician Castle Story"
            ),
            "objective_interpretation": (
                "Combine the direct child reasoning into "
                "a coherent installation plan."
            ),
            "child_results": [
                {
                    "node_label": "Technician Arrival",
                    "summary": (
                        "Jack arrives in his service van "
                        "with his equipment."
                    ),
                },
                {
                    "node_label": "Castle Infrastructure",
                    "summary": (
                        "The castle network state must be "
                        "established before installation."
                    ),
                },
            ],
            "child_nodes": [
                {
                    "objective_node_id": CHILD_A_NODE_KEY,
                    "label": "Technician Arrival",
                    "description": (
                        "Establish Jack's arrival."
                    ),
                    "parent_objective_node_id": (
                        PARENT_NODE_KEY
                    ),
                },
                {
                    "objective_node_id": CHILD_B_NODE_KEY,
                    "label": "Castle Infrastructure",
                    "description": (
                        "Establish the castle's current "
                        "network condition."
                    ),
                    "parent_objective_node_id": (
                        PARENT_NODE_KEY
                    ),
                },
            ],
            "runtime_cycle_count": 12,
            "v6_9_1_organic_growth_active": False,
        },
    )


def _response_with_reconciliation() -> str:
    return "\n".join(
        [
            (
                "JUDGMENT: The arrival fact is compatible, "
                "while the infrastructure facts conflict."
            ),
            f"SYNTHESIS: {SYNTHESIS_TEXT}",
            "",
            "RECONCILED_FACTS:",
            "CARRY: F1",
            "RESOLVE: F2",
            "SUPERSEDES: F2, F3",
        ]
    )


def _plain_response() -> str:
    return (
        "SYNTHESIS: Ordinary synthesis remains valid "
        "when no child canon candidates exist."
    )


def _bridge_result(
    response_text: str,
) -> Any:
    return SimpleNamespace(
        status=(
            CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS
        ),
        provider_result={
            "status": "success",
            "response": response_text,
        },
        response_text=response_text,
        live_provider_used=True,
        warning_flags=[],
        blocking_flags=[],
        metadata={
            "v8_13_provider_free_smoke": True,
        },
    )


def run_smoke() -> None:
    active_config = make_default_ollama_config(
        enabled=True,
        inter_call_gap_enabled=False,
        max_retries=0,
    )
    step = _make_step()
    response_holder = {
        "text": _response_with_reconciliation(),
    }

    original_call_provider_bridge = (
        live_handler_module.call_provider_bridge
    )
    original_validate_provider_bridge_result = (
        live_handler_module
        .validate_provider_bridge_result
    )

    def fake_call_provider_bridge(
        **_: Any,
    ) -> Any:
        return _bridge_result(
            response_holder["text"]
        )

    try:
        live_handler_module.call_provider_bridge = (
            fake_call_provider_bridge
        )
        live_handler_module.validate_provider_bridge_result = (
            lambda _: []
        )

        with TemporaryDirectory() as temp_dir:
            trunk_store = TrunkStore(
                f"{temp_dir}/"
                "v8_13_3_synthesis_handler.sqlite3"
            )

            try:
                source_f1 = _write_origin(
                    trunk_store,
                    node_key=CHILD_A_NODE_KEY,
                    fact_text=FACT_F1,
                    commitment_id="handler_source_f1",
                    cycle=1,
                )
                source_f2 = _write_origin(
                    trunk_store,
                    node_key=CHILD_B_NODE_KEY,
                    fact_text=FACT_F2,
                    commitment_id="handler_source_f2",
                    cycle=2,
                )
                source_f3 = _write_origin(
                    trunk_store,
                    node_key=CHILD_B_NODE_KEY,
                    fact_text=FACT_F3,
                    commitment_id="handler_source_f3",
                    cycle=2,
                )

                # Freeze the call packet so replaying the same
                # provider result exercises storage idempotence,
                # even after its child sources are superseded.
                fixed_packet = (
                    build_child_canon_fact_packet(
                        trunk_store,
                        parent_node_key=PARENT_NODE_KEY,
                        parent_depth=2,
                        direct_child_node_keys=[
                            CHILD_A_NODE_KEY,
                            CHILD_B_NODE_KEY,
                        ],
                        child_labels_by_node_key={
                            CHILD_A_NODE_KEY: (
                                "Technician Arrival"
                            ),
                            CHILD_B_NODE_KEY: (
                                "Castle Infrastructure"
                            ),
                        },
                    )
                )

                assert fixed_packet.candidate_count == 3
                assert (
                    fixed_packet.alias_to_commitment_id
                    == {
                        "F1": source_f1.commitment_id,
                        "F2": source_f2.commitment_id,
                        "F3": source_f3.commitment_id,
                    }
                )

                def packet_builder(
                    _: Any,
                    __: Any,
                ) -> Any:
                    return fixed_packet

                def reconciliation_writer(
                    **kwargs: Any,
                ) -> Any:
                    return write_reconciled_canon_fact(
                        trunk_store,
                        **kwargs,
                    )

                handler = make_live_answer_synthesis_handler(
                    config=active_config,
                    canon_fact_packet_builder=(
                        packet_builder
                    ),
                    canon_fact_reconciliation_writer=(
                        reconciliation_writer
                    ),
                )

                # --------------------------------------
                # Real handler-to-storage success path
                # --------------------------------------

                result = handler(step)

                assert result.succeeded
                assert not result.blocking_flags
                assert (
                    result.result_ref
                    == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF
                )
                assert result.result_summary == SYNTHESIS_TEXT

                metadata = dict(result.metadata or {})

                assert (
                    metadata[
                        "v8_13_canon_fact_packet_builder_present"
                    ]
                    is True
                )
                assert (
                    metadata[
                        "v8_13_canon_fact_reconciliation_writer_present"
                    ]
                    is True
                )
                assert (
                    metadata[
                        "v8_13_canon_candidate_count"
                    ]
                    == 3
                )
                assert (
                    metadata[
                        "v8_13_reconciled_canon_record_count"
                    ]
                    == 2
                )
                assert (
                    metadata[
                        "v8_13_canon_fact_write_count"
                    ]
                    == 2
                )
                assert (
                    metadata[
                        "v8_13_canon_fact_write_succeeded"
                    ]
                    is True
                )
                assert (
                    metadata[
                        "v8_13_canon_direct_children_only"
                    ]
                    is True
                )
                assert (
                    metadata[
                        "v8_13_canon_sibling_fact_channel_used"
                    ]
                    is False
                )
                assert (
                    metadata[
                        "v8_13_real_commitment_ids_model_visible"
                    ]
                    is False
                )

                write_results = list(
                    metadata[
                        "v8_13_canon_fact_write_results"
                    ]
                )

                assert len(write_results) == 2
                assert all(
                    write_result["succeeded"]
                    for write_result in write_results
                )
                assert all(
                    write_result["written"]
                    for write_result in write_results
                )
                assert not any(
                    write_result["skipped_idempotent"]
                    for write_result in write_results
                )

                parent_facts = get_active_canon_facts(
                    trunk_store,
                    PARENT_NODE_KEY,
                )

                assert len(parent_facts) == 2
                assert {
                    fact.text
                    for fact in parent_facts
                } == {
                    FACT_F1,
                    FACT_F2,
                }

                lineage_by_form = {}

                for parent_fact in parent_facts:
                    assert parent_fact.embedding is None
                    assert parent_fact.depth == 2
                    assert parent_fact.cycle == 12

                    lineage = require_canon_fact_lineage(
                        trunk_store,
                        parent_fact.commitment_id,
                    )
                    lineage_by_form[
                        lineage.resolution_form
                    ] = lineage

                carry_lineage = lineage_by_form[
                    CANON_RESOLUTION_FORM_CARRY
                ]
                resolve_lineage = lineage_by_form[
                    CANON_RESOLUTION_FORM_RESOLVE
                ]

                assert (
                    carry_lineage.source_commitment_ids
                    == [source_f1.commitment_id]
                )
                assert (
                    carry_lineage.superseded_commitment_ids
                    == [source_f1.commitment_id]
                )
                assert (
                    resolve_lineage.source_commitment_ids
                    == [source_f2.commitment_id]
                )
                assert (
                    resolve_lineage.superseded_commitment_ids
                    == [
                        source_f2.commitment_id,
                        source_f3.commitment_id,
                    ]
                )

                assert (
                    get_active_canon_facts(
                        trunk_store,
                        CHILD_A_NODE_KEY,
                    )
                    == []
                )
                assert (
                    get_active_canon_facts(
                        trunk_store,
                        CHILD_B_NODE_KEY,
                    )
                    == []
                )

                # --------------------------------------
                # Replay is idempotent
                # --------------------------------------

                repeated_result = handler(step)

                assert repeated_result.succeeded
                assert not repeated_result.blocking_flags

                repeated_metadata = dict(
                    repeated_result.metadata or {}
                )
                repeated_writes = list(
                    repeated_metadata[
                        "v8_13_canon_fact_write_results"
                    ]
                )

                assert len(repeated_writes) == 2
                assert all(
                    write_result["succeeded"]
                    for write_result in repeated_writes
                )
                assert not any(
                    write_result["written"]
                    for write_result in repeated_writes
                )
                assert all(
                    write_result["skipped_idempotent"]
                    for write_result in repeated_writes
                )
                assert (
                    "v8_13_reconciliation_idempotent_skip"
                    in repeated_result.warning_flags
                )
                assert len(
                    get_active_canon_facts(
                        trunk_store,
                        PARENT_NODE_KEY,
                    )
                ) == 2

                # --------------------------------------
                # Candidate-bearing synthesis requires
                # an authorized persistence writer
                # --------------------------------------

                missing_writer_handler = (
                    make_live_answer_synthesis_handler(
                        config=active_config,
                        canon_fact_packet_builder=(
                            packet_builder
                        ),
                        canon_fact_reconciliation_writer=None,
                    )
                )
                missing_writer_result = (
                    missing_writer_handler(step)
                )

                assert not missing_writer_result.succeeded
                assert (
                    missing_writer_result.result_ref
                    == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                )
                assert (
                    "v8_13_missing_canon_fact_"
                    "reconciliation_writer"
                    in missing_writer_result.blocking_flags
                )
                assert len(
                    get_active_canon_facts(
                        trunk_store,
                        PARENT_NODE_KEY,
                    )
                ) == 2

                # --------------------------------------
                # Writer failure blocks synthesis
                # --------------------------------------

                def failing_writer(
                    **_: Any,
                ) -> dict[str, Any]:
                    return {
                        "succeeded": False,
                        "written": False,
                        "skipped_idempotent": False,
                        "blocking_flags": [
                            "v8_13_synthetic_"
                            "reconciliation_failure"
                        ],
                        "warning_flags": [],
                    }

                failing_handler = (
                    make_live_answer_synthesis_handler(
                        config=active_config,
                        canon_fact_packet_builder=(
                            packet_builder
                        ),
                        canon_fact_reconciliation_writer=(
                            failing_writer
                        ),
                    )
                )
                failed_result = failing_handler(step)

                assert not failed_result.succeeded
                assert (
                    failed_result.result_ref
                    == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_BLOCKED_REF
                )
                assert (
                    "v8_13_synthetic_"
                    "reconciliation_failure"
                    in failed_result.blocking_flags
                )
                assert (
                    failed_result.metadata[
                        "v8_13_canon_fact_write_failed_record"
                    ][
                        "resolution_form"
                    ]
                    == "CARRY"
                )

                # --------------------------------------
                # No-candidate synthesis remains valid
                # without a reconciliation writer
                # --------------------------------------

                empty_packet = (
                    build_child_canon_fact_packet(
                        trunk_store,
                        parent_node_key=(
                            "objective_node_empty_parent"
                        ),
                        parent_depth=2,
                        direct_child_node_keys=[
                            "objective_node_empty_child"
                        ],
                        child_labels_by_node_key={
                            "objective_node_empty_child": (
                                "Empty Child"
                            ),
                        },
                    )
                )

                def empty_packet_builder(
                    _: Any,
                    __: Any,
                ) -> Any:
                    return empty_packet

                response_holder["text"] = _plain_response()

                no_candidate_handler = (
                    make_live_answer_synthesis_handler(
                        config=active_config,
                        canon_fact_packet_builder=(
                            empty_packet_builder
                        ),
                        canon_fact_reconciliation_writer=None,
                    )
                )
                no_candidate_result = (
                    no_candidate_handler(step)
                )

                assert no_candidate_result.succeeded
                assert not no_candidate_result.blocking_flags
                assert (
                    no_candidate_result.result_ref
                    == CRANKSHAFT_LIVE_ANSWER_SYNTHESIS_RESULT_REF
                )
                assert (
                    no_candidate_result.metadata[
                        "v8_13_canon_candidate_count"
                    ]
                    == 0
                )
                assert (
                    no_candidate_result.metadata[
                        "v8_13_reconciled_canon_record_count"
                    ]
                    == 0
                )
                assert (
                    no_candidate_result.metadata[
                        "v8_13_canon_fact_write_count"
                    ]
                    == 0
                )
                assert (
                    no_candidate_result.metadata[
                        "v8_13_canon_fact_write_succeeded"
                    ]
                    is True
                )

            finally:
                trunk_store.close()

    finally:
        live_handler_module.call_provider_bridge = (
            original_call_provider_bridge
        )
        live_handler_module.validate_provider_bridge_result = (
            original_validate_provider_bridge_result
        )

    print(
        "PASS: V8.13.3 synthesis handler integration smoke"
    )


if __name__ == "__main__":
    run_smoke()