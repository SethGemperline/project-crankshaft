from __future__ import annotations

from tempfile import TemporaryDirectory
from types import SimpleNamespace
from typing import Any

import crankshaft_live_handler_registry as registry_module
import crankshaft_runtime_bridge as runtime_bridge_module
import crankshaft_ui as ui_module

from crankshaft_canon_facts import (
    CANON_RESOLUTION_FORM_CARRY,
    get_active_canon_facts,
    require_canon_fact_lineage,
    write_origin_canon_fact,
)
from crankshaft_ollama_config import (
    make_default_ollama_config,
)
from crankshaft_trunk_store import TrunkStore
from objective_agent_runtime_step import (
    OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL,
)


PARENT_NODE_KEY = "v8_13_ui_parent"
CHILD_NODE_KEY = "v8_13_ui_child"
SOURCE_FACT_TEXT = (
    "Jack arrives at the castle in a blue service van."
)


def _leaf_packet_builder(
    node: Any,
) -> dict[str, Any]:
    return {
        "test_leaf_packet": True,
        "node": node,
    }


def _synthesis_packet_builder(
    node: Any,
    tree: Any,
) -> dict[str, Any]:
    return {
        "test_synthesis_packet": True,
        "node": node,
        "tree": tree,
    }


def _origin_writer(
    **kwargs: Any,
) -> dict[str, Any]:
    return {
        "test_origin_writer": True,
        "kwargs": dict(kwargs),
    }


def _canon_packet_builder(
    node: Any,
    tree: Any,
) -> dict[str, Any]:
    return {
        "test_canon_packet": True,
        "node": node,
        "tree": tree,
    }


def _reconciliation_writer(
    **kwargs: Any,
) -> dict[str, Any]:
    return {
        "test_reconciliation_writer": True,
        "kwargs": dict(kwargs),
    }


def _answer_registration_metadata(
    registry: Any,
) -> dict[str, Any]:
    registrations = getattr(
        registry,
        "registrations_by_step_type",
        {},
    ) or {}

    registration = registrations.get(
        OBJECTIVE_AGENT_RUNTIME_STEP_TYPE_ANSWER_UPHILL
    )

    assert registration is not None

    return dict(
        getattr(
            registration,
            "metadata",
            {},
        )
        or {}
    )


def test_live_registry_forwards_callbacks(
    active_config: Any,
) -> None:
    captured_kwargs: dict[str, Any] = {}

    original_factory = (
        registry_module.make_live_answer_synthesis_handler
    )

    def capturing_factory(
        **kwargs: Any,
    ) -> Any:
        captured_kwargs.update(kwargs)

        return original_factory(**kwargs)

    registry_module.make_live_answer_synthesis_handler = (
        capturing_factory
    )

    try:
        registry = (
            registry_module
            .make_crankshaft_live_handler_registry(
                config=active_config,
                leaf_retrieval_packet_builder=(
                    _leaf_packet_builder
                ),
                synthesis_retrieval_packet_builder=(
                    _synthesis_packet_builder
                ),
                canon_fact_origin_writer=(
                    _origin_writer
                ),
                canon_fact_packet_builder=(
                    _canon_packet_builder
                ),
                canon_fact_reconciliation_writer=(
                    _reconciliation_writer
                ),
            )
        )
    finally:
        registry_module.make_live_answer_synthesis_handler = (
            original_factory
        )

    assert (
        captured_kwargs[
            "synthesis_retrieval_packet_builder"
        ]
        is _synthesis_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_packet_builder"
        ]
        is _canon_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_reconciliation_writer"
        ]
        is _reconciliation_writer
    )

    metadata = _answer_registration_metadata(
        registry
    )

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
            "v8_13_canon_fact_packet_build_deferred_until_synthesis"
        ]
        is True
    )
    assert (
        metadata[
            "v8_13_canon_fact_reconciliation_write_deferred_until_parse"
        ]
        is True
    )


def test_runtime_bridge_forwards_callbacks(
    active_config: Any,
) -> None:
    captured_kwargs: dict[str, Any] = {}

    original_registry_factory = (
        runtime_bridge_module
        .make_crankshaft_live_handler_registry
    )

    def capturing_registry_factory(
        **kwargs: Any,
    ) -> Any:
        captured_kwargs.update(kwargs)

        return original_registry_factory(
            **kwargs
        )

    runtime_bridge_module.make_crankshaft_live_handler_registry = (
        capturing_registry_factory
    )

    try:
        registry, blockers = (
            runtime_bridge_module
            .build_crankshaft_handler_registry(
                ollama_config=active_config,
                leaf_retrieval_packet_builder=(
                    _leaf_packet_builder
                ),
                synthesis_retrieval_packet_builder=(
                    _synthesis_packet_builder
                ),
                canon_fact_origin_writer=(
                    _origin_writer
                ),
                canon_fact_packet_builder=(
                    _canon_packet_builder
                ),
                canon_fact_reconciliation_writer=(
                    _reconciliation_writer
                ),
            )
        )
    finally:
        runtime_bridge_module.make_crankshaft_live_handler_registry = (
            original_registry_factory
        )

    assert not blockers
    assert registry is not None

    assert (
        captured_kwargs[
            "leaf_retrieval_packet_builder"
        ]
        is _leaf_packet_builder
    )
    assert (
        captured_kwargs[
            "synthesis_retrieval_packet_builder"
        ]
        is _synthesis_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_origin_writer"
        ]
        is _origin_writer
    )
    assert (
        captured_kwargs[
            "canon_fact_packet_builder"
        ]
        is _canon_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_reconciliation_writer"
        ]
        is _reconciliation_writer
    )

    metadata = _answer_registration_metadata(
        registry
    )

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


def test_ui_rebuild_forwards_callbacks(
    active_config: Any,
) -> None:
    captured_kwargs: dict[str, Any] = {}
    sentinel_registry = object()

    original_builder = (
        ui_module.build_crankshaft_handler_registry
    )

    def capturing_builder(
        **kwargs: Any,
    ) -> tuple[Any, list[str]]:
        captured_kwargs.update(kwargs)

        return sentinel_registry, []

    fake_window = SimpleNamespace(
        ollama_config=active_config,
        _build_v7_5_retrieval_packet=(
            _leaf_packet_builder
        ),
        _build_v7_8_synthesis_packet=(
            _synthesis_packet_builder
        ),
        _write_v8_13_origin_canon_fact=(
            _origin_writer
        ),
        _build_v8_13_canon_fact_packet=(
            _canon_packet_builder
        ),
        _write_v8_13_reconciled_canon_fact=(
            _reconciliation_writer
        ),
        handler_registry=None,
        handler_registry_blocking_flags=[],
    )

    ui_module.build_crankshaft_handler_registry = (
        capturing_builder
    )

    try:
        ui_module.CrankshaftMainWindow.rebuild_handler_registry(
            fake_window
        )
    finally:
        ui_module.build_crankshaft_handler_registry = (
            original_builder
        )

    assert (
        fake_window.handler_registry
        is sentinel_registry
    )
    assert (
        fake_window.handler_registry_blocking_flags
        == []
    )

    assert (
        captured_kwargs[
            "leaf_retrieval_packet_builder"
        ]
        is _leaf_packet_builder
    )
    assert (
        captured_kwargs[
            "synthesis_retrieval_packet_builder"
        ]
        is _synthesis_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_origin_writer"
        ]
        is _origin_writer
    )
    assert (
        captured_kwargs[
            "canon_fact_packet_builder"
        ]
        is _canon_packet_builder
    )
    assert (
        captured_kwargs[
            "canon_fact_reconciliation_writer"
        ]
        is _reconciliation_writer
    )


def test_ui_callbacks_use_shared_store_path() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = (
            f"{temp_dir}/"
            "v8_13_3_ui_callback_wiring.sqlite3"
        )
        trunk_store = TrunkStore(db_path)

        parent_node = SimpleNamespace(
            objective_node_id=PARENT_NODE_KEY,
            label="Installation Plan",
            description=(
                "Combine the direct child reasoning."
            ),
            depth=2,
            parent_objective_node_id="root",
            child_objective_node_ids=[
                CHILD_NODE_KEY
            ],
            metadata={},
        )
        child_node = SimpleNamespace(
            objective_node_id=CHILD_NODE_KEY,
            label="Technician Arrival",
            description=(
                "Establish Jack's arrival."
            ),
            depth=3,
            parent_objective_node_id=(
                PARENT_NODE_KEY
            ),
            child_objective_node_ids=[],
            metadata={},
        )
        tree = SimpleNamespace(
            nodes_by_id={
                PARENT_NODE_KEY: parent_node,
                CHILD_NODE_KEY: child_node,
            }
        )
        fake_window = SimpleNamespace(
            trunk_store=trunk_store,
            map_panel=SimpleNamespace(
                tree=tree
            ),
        )

        try:
            origin_result = write_origin_canon_fact(
                trunk_store,
                node_key=CHILD_NODE_KEY,
                fact_text=SOURCE_FACT_TEXT,
                depth=3,
                cycle=1,
                commitment_id_factory=lambda: (
                    "v8_13_ui_source_fact"
                ),
            )

            assert origin_result.succeeded
            assert origin_result.written
            assert origin_result.commitment is not None

            packet = (
                ui_module.CrankshaftMainWindow
                ._build_v8_13_canon_fact_packet(
                    fake_window,
                    parent_node,
                    tree,
                )
            )

            assert packet.built
            assert (
                packet.parent_node_key
                == PARENT_NODE_KEY
            )
            assert packet.parent_depth == 2
            assert (
                packet.direct_child_node_keys
                == [CHILD_NODE_KEY]
            )
            assert packet.candidate_count == 1
            assert len(packet.candidates) == 1

            candidate = packet.candidates[0]

            assert candidate.alias == "F1"
            assert (
                candidate.commitment_id
                == origin_result.commitment.commitment_id
            )
            assert (
                candidate.child_node_key
                == CHILD_NODE_KEY
            )
            assert (
                candidate.child_label
                == "Technician Arrival"
            )
            assert (
                candidate.fact_text
                == SOURCE_FACT_TEXT
            )
            assert (
                packet.alias_to_commitment_id
                == {
                    "F1": (
                        origin_result
                        .commitment
                        .commitment_id
                    )
                }
            )
            assert (
                packet.scope_node_keys
                == [
                    PARENT_NODE_KEY,
                    CHILD_NODE_KEY,
                ]
            )

            write_result = (
                ui_module.CrankshaftMainWindow
                ._write_v8_13_reconciled_canon_fact(
                    fake_window,
                    parent_node_key=(
                        PARENT_NODE_KEY
                    ),
                    parent_depth=2,
                    cycle=5,
                    reconciliation_record={
                        "record_index": 1,
                        "resolution_form": "CARRY",
                        "fact_text": (
                            "MODEL TEXT MUST BE IGNORED."
                        ),
                        "winning_alias": "F1",
                        "source_aliases": ["F1"],
                        "superseded_aliases": [
                            "F1"
                        ],
                        "accounted_aliases": [
                            "F1"
                        ],
                    },
                    alias_to_commitment_id=dict(
                        packet.alias_to_commitment_id
                    ),
                    scope_node_keys=list(
                        packet.scope_node_keys
                    ),
                    commitment_id_factory=lambda: (
                        "v8_13_ui_parent_fact"
                    ),
                )
            )

            assert write_result.succeeded
            assert write_result.written
            assert not (
                write_result.skipped_idempotent
            )
            assert (
                write_result.resolution_form
                == CANON_RESOLUTION_FORM_CARRY
            )
            assert write_result.commitment is not None
            assert (
                write_result.commitment.text
                == SOURCE_FACT_TEXT
            )
            assert (
                write_result.commitment.node_key
                == PARENT_NODE_KEY
            )
            assert (
                write_result.commitment.embedding
                is None
            )

            parent_facts = get_active_canon_facts(
                trunk_store,
                PARENT_NODE_KEY,
            )

            assert len(parent_facts) == 1
            assert (
                parent_facts[0].commitment_id
                == "v8_13_ui_parent_fact"
            )
            assert (
                parent_facts[0].text
                == SOURCE_FACT_TEXT
            )

            assert (
                get_active_canon_facts(
                    trunk_store,
                    CHILD_NODE_KEY,
                )
                == []
            )

            lineage = require_canon_fact_lineage(
                trunk_store,
                "v8_13_ui_parent_fact",
            )

            assert (
                lineage.resolution_form
                == CANON_RESOLUTION_FORM_CARRY
            )
            assert (
                lineage.source_commitment_ids
                == ["v8_13_ui_source_fact"]
            )
            assert (
                lineage.superseded_commitment_ids
                == ["v8_13_ui_source_fact"]
            )

        finally:
            trunk_store.close()


def run_smoke() -> None:
    active_config = make_default_ollama_config(
        enabled=True,
        inter_call_gap_enabled=False,
        max_retries=0,
    )

    test_live_registry_forwards_callbacks(
        active_config
    )
    test_runtime_bridge_forwards_callbacks(
        active_config
    )
    test_ui_rebuild_forwards_callbacks(
        active_config
    )
    test_ui_callbacks_use_shared_store_path()

    print(
        "PASS: V8.13.3 production callback wiring smoke"
    )


if __name__ == "__main__":
    run_smoke()