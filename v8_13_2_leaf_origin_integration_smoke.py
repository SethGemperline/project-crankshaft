from __future__ import annotations

from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

import crankshaft_live_agent_handler as live_handler_module

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_ORIGIN,
    get_active_canon_facts,
    require_canon_fact_lineage,
    write_origin_canon_fact,
)
from crankshaft_live_agent_handler import (
    CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF,
    CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF,
    make_live_leaf_execution_handler,
)
from crankshaft_ollama_config import (
    make_default_ollama_config,
)
from crankshaft_provider_bridge import (
    CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
)
from crankshaft_trunk_store import TrunkStore
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF,
)


LEAF_NODE_KEY = "objective_node_v8_13_leaf"
PARENT_NODE_KEY = "objective_node_v8_13_parent"

REASONING_TEXT = (
    "LEAF: Jack arrives in a blue service van and "
    "unloads his installation equipment."
)

FACT_ONE = "Jack arrives in a blue service van."
FACT_TWO = (
    "Jack brings installation equipment into the castle."
)


def _make_step() -> Any:
    parent_ref = SimpleNamespace(
        ref_id=PARENT_NODE_KEY,
        label="Opening Sequence",
        metadata={
            "description": (
                "Establish the opening situation."
            ),
        },
    )
    leaf_ref = SimpleNamespace(
        ref_id=LEAF_NODE_KEY,
        label="Technician Arrival",
        metadata={
            "description": (
                "Determine the technician's arrival."
            ),
            "task_description": (
                "Reason about how Jack reaches the castle."
            ),
            "parent_node_id": PARENT_NODE_KEY,
            "parent_node_label": "Opening Sequence",
        },
    )

    return SimpleNamespace(
        step_id="v8_13_leaf_origin_smoke_step",
        step_type=(
            OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_EXECUTE_LEAF
        ),
        title="Execute technician-arrival leaf",
        rationale=(
            "Produce the arrival reasoning and any genuine "
            "canon facts."
        ),
        source_refs=[parent_ref],
        target_refs=[leaf_ref],
        workflow_refs=[],
        metadata={
            "task_description": (
                "Reason about how Jack reaches the castle."
            ),
            "parent_context": (
                "The story opens outside the castle."
            ),
            "parent_node_id": PARENT_NODE_KEY,
            "parent_node_label": "Opening Sequence",
            "runtime_cycle_count": 7,
        },
    )


def _response_with_facts() -> str:
    return (
        REASONING_TEXT
        + "\n\n"
        + "CANON_FACTS:\n"
        + f"FACT: {FACT_ONE}\n"
        + f"FACT: {FACT_TWO}"
    )


def _bridge_result(response_text: str) -> Any:
    return SimpleNamespace(
        status=CRANKSHAFT_PROVIDER_BRIDGE_STATUS_SUCCESS,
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
        "text": _response_with_facts(),
    }

    original_call_provider_bridge = (
        live_handler_module.call_provider_bridge
    )
    original_validate_provider_bridge_result = (
        live_handler_module.validate_provider_bridge_result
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
                f"{temp_dir}/v8_13_leaf_origin.sqlite3"
            )

            try:
                def origin_writer(
                    *,
                    node_key: str,
                    fact_text: str,
                    depth: int,
                    cycle: int,
                ) -> Any:
                    return write_origin_canon_fact(
                        trunk_store,
                        node_key=node_key,
                        fact_text=fact_text,
                        depth=depth,
                        cycle=cycle,
                    )

                # --------------------------------------
                # Candidate facts reach durable storage
                # --------------------------------------

                handler = make_live_leaf_execution_handler(
                    config=active_config,
                    canon_fact_origin_writer=origin_writer,
                )
                result = handler(step)

                assert result.succeeded
                assert not result.blocking_flags
                assert (
                    result.result_ref
                    == CRANKSHAFT_LIVE_LEAF_EXECUTION_RESULT_REF
                )
                assert result.result_summary == REASONING_TEXT
                assert "CANON_FACTS:" not in result.result_summary

                metadata = dict(result.metadata or {})

                assert (
                    metadata[
                        "v8_13_candidate_canon_facts"
                    ]
                    == [FACT_ONE, FACT_TWO]
                )
                assert (
                    metadata[
                        "v8_13_candidate_canon_fact_count"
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
                        "v8_13_canon_fact_origin_writer_present"
                    ]
                    is True
                )

                stored_facts = get_active_canon_facts(
                    trunk_store,
                    LEAF_NODE_KEY,
                )

                assert len(stored_facts) == 2
                assert {
                    fact.text
                    for fact in stored_facts
                } == {FACT_ONE, FACT_TWO}

                for stored_fact in stored_facts:
                    assert stored_fact.embedding is None
                    assert stored_fact.depth == 3
                    assert stored_fact.cycle == 7

                    lineage = require_canon_fact_lineage(
                        trunk_store,
                        stored_fact.commitment_id,
                    )

                    assert (
                        lineage.resolution_form
                        == CANON_RESOLUTION_FORM_ORIGIN
                    )
                    assert lineage.node_key == LEAF_NODE_KEY
                    assert lineage.cycle == 7
                    assert lineage.source_commitment_ids == []
                    assert (
                        lineage.superseded_commitment_ids
                        == []
                    )

                # --------------------------------------
                # Repeated leaf proposal skips forever
                # --------------------------------------

                duplicate_result = handler(step)

                assert duplicate_result.succeeded
                assert not duplicate_result.blocking_flags

                duplicate_metadata = dict(
                    duplicate_result.metadata or {}
                )
                duplicate_writes = list(
                    duplicate_metadata[
                        "v8_13_canon_fact_write_results"
                    ]
                )

                assert len(duplicate_writes) == 2
                assert all(
                    write_result.get(
                        "succeeded"
                    )
                    is True
                    for write_result in duplicate_writes
                )
                assert all(
                    write_result.get(
                        "written"
                    )
                    is False
                    for write_result in duplicate_writes
                )
                assert all(
                    write_result.get(
                        "skipped_duplicate"
                    )
                    is True
                    for write_result in duplicate_writes
                )

                stored_after_duplicate = (
                    get_active_canon_facts(
                        trunk_store,
                        LEAF_NODE_KEY,
                    )
                )
                assert len(stored_after_duplicate) == 2

                # --------------------------------------
                # No facts does not require a writer
                # --------------------------------------

                response_holder["text"] = (
                    "LEAF: Jack studies the castle entrance "
                    "before beginning work."
                )

                no_writer_handler = (
                    make_live_leaf_execution_handler(
                        config=active_config,
                        canon_fact_origin_writer=None,
                    )
                )
                no_fact_result = no_writer_handler(step)

                assert no_fact_result.succeeded
                assert not no_fact_result.blocking_flags
                assert (
                    no_fact_result.metadata[
                        "v8_13_candidate_canon_fact_count"
                    ]
                    == 0
                )
                assert (
                    no_fact_result.metadata[
                        "v8_13_canon_fact_write_count"
                    ]
                    == 0
                )

                # --------------------------------------
                # Facts without writer fail loudly
                # --------------------------------------

                response_holder["text"] = (
                    _response_with_facts()
                )
                missing_writer_result = (
                    no_writer_handler(step)
                )

                assert not missing_writer_result.succeeded
                assert (
                    missing_writer_result.result_ref
                    == CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF
                )
                assert (
                    "v8_13_missing_canon_fact_origin_writer"
                    in missing_writer_result.blocking_flags
                )

                stored_after_missing_writer = (
                    get_active_canon_facts(
                        trunk_store,
                        LEAF_NODE_KEY,
                    )
                )
                assert len(stored_after_missing_writer) == 2

                # --------------------------------------
                # Writer failure blocks the leaf result
                # --------------------------------------

                def failing_writer(
                    **_: Any,
                ) -> dict[str, Any]:
                    return {
                        "succeeded": False,
                        "written": False,
                        "skipped_duplicate": False,
                        "blocking_flags": [
                            "v8_13_synthetic_origin_failure"
                        ],
                        "warning_flags": [],
                    }

                failing_handler = (
                    make_live_leaf_execution_handler(
                        config=active_config,
                        canon_fact_origin_writer=(
                            failing_writer
                        ),
                    )
                )
                failed_write_result = failing_handler(
                    step
                )

                assert not failed_write_result.succeeded
                assert (
                    failed_write_result.result_ref
                    == CRANKSHAFT_LIVE_LEAF_EXECUTION_BLOCKED_REF
                )
                assert (
                    "v8_13_synthetic_origin_failure"
                    in failed_write_result.blocking_flags
                )
                assert (
                    failed_write_result.metadata[
                        "v8_13_canon_fact_write_failed_text"
                    ]
                    == FACT_ONE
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
        "PASS: V8.13.2 leaf origin integration smoke"
    )


if __name__ == "__main__":
    run_smoke()