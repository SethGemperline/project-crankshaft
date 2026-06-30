from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from crankshaft_trunk_store import Commitment, TrunkStore
from crankshaft_ui import (
    V7_5_RETRIEVAL_SNIPPET_CHARS,
    _build_v7_5_retrieval_packet_from_store,
)


@dataclass
class FakeNode:
    objective_node_id: str
    label: str
    description: str


class FakeEmbedder:
    def __init__(self) -> None:
        self.call_count = 0

    def __call__(self, text: str) -> list[float]:
        self.call_count += 1

        vector = [0.0 for _ in range(768)]

        lowered = str(text or "").lower()

        if "character" in lowered or "motivation" in lowered:
            vector[0] = 1.0
            return vector

        if "setting" in lowered:
            vector[1] = 1.0
            return vector

        vector[2] = 1.0
        return vector


def _basis_vector(index: int) -> list[float]:
    vector = [0.0 for _ in range(768)]
    vector[index] = 1.0
    return vector


def _commitment(
    commitment_id: str,
    node_key: str,
    text: str,
    embedding: list[float] | None,
) -> Commitment:
    return Commitment(
        commitment_id=commitment_id,
        text=text,
        node_key=node_key,
        depth=2,
        cycle=0,
        type_tag="reasoning",
        superseded_by=None,
        embedding=embedding,
    )


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "v7_5_retrieval_packet.db"
        store = TrunkStore(db_path)

        long_character_text = (
            "Character development reasoning about motivation, internal wounds, "
            "moral agency, and arc pressure. "
            * 20
        )

        store.write_commitment(
            _commitment(
                "commitment_character",
                "node_character",
                long_character_text,
                _basis_vector(0),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_self",
                "query_node",
                "The querying node's own prior reasoning should be excluded.",
                _basis_vector(0),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_setting",
                "node_setting",
                "Setting and worldbuilding reasoning.",
                _basis_vector(1),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_conflict",
                "node_conflict",
                "Conflict and tension reasoning.",
                _basis_vector(2),
            )
        )
        store.write_commitment(
            _commitment(
                "commitment_null_embedding",
                "node_null",
                "This commitment has no embedding and must never be returned.",
                None,
            )
        )

        embedder = FakeEmbedder()
        query_node = FakeNode(
            objective_node_id="query_node",
            label="Character Development",
            description="Motivation, moral agency, and arc pressure.",
        )

        packet = _build_v7_5_retrieval_packet_from_store(
            trunk_store=store,
            node=query_node,
            embed_callable=embedder,
        )

        assert packet["v7_5_retrieval_packet"] is True
        assert packet["query_node_key"] == "query_node"
        assert "Character Development" in packet["query_text"]
        assert packet["retrieved_count"] == 3
        assert packet["self_match_excluded"] is True
        assert packet["failure"] is False
        assert embedder.call_count == 1

        retrieved = packet["retrieved_commitments"]
        retrieved_node_keys = [
            item["node_key"]
            for item in retrieved
        ]

        assert retrieved_node_keys[0] == "node_character"
        assert "query_node" not in retrieved_node_keys
        assert "node_null" not in retrieved_node_keys

        for item in retrieved:
            assert isinstance(item["score"], float)
            assert len(item["text_snippet"]) <= V7_5_RETRIEVAL_SNIPPET_CHARS

        assert retrieved[0]["text_snippet"].endswith("...")

        empty_store_path = Path(temp_dir) / "v7_5_empty_trunk.db"
        empty_store = TrunkStore(empty_store_path)

        empty_packet = _build_v7_5_retrieval_packet_from_store(
            trunk_store=empty_store,
            node=query_node,
            embed_callable=embedder,
        )

        assert empty_packet["retrieved_count"] == 0
        assert empty_packet["retrieved_commitments"] == []
        assert empty_packet["failure"] is False

        empty_query_embedder = FakeEmbedder()
        empty_query_node = FakeNode(
            objective_node_id="empty_query_node",
            label="",
            description="",
        )

        empty_query_packet = _build_v7_5_retrieval_packet_from_store(
            trunk_store=store,
            node=empty_query_node,
            embed_callable=empty_query_embedder,
        )

        assert empty_query_packet["retrieved_count"] == 0
        assert empty_query_packet["retrieved_commitments"] == []
        assert empty_query_packet["skipped_reason"] == "empty_node_label_and_description"
        assert empty_query_packet["failure"] is False
        assert empty_query_embedder.call_count == 0

        store.close()
        empty_store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_5_retrieval_packet_smoke")