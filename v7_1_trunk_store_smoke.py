from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3

from crankshaft_trunk_store import Commitment, TrunkStore


def _table_exists(db_path: Path, table_name: str) -> bool:
    connection = sqlite3.connect(str(db_path))
    try:
        cursor = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = ?
            """,
            (table_name,),
        )
        return cursor.fetchone() is not None
    finally:
        connection.close()


def run_smoke() -> None:
    with TemporaryDirectory() as temp_dir:
        db_path = Path(temp_dir) / "test_trunk.db"

        store = TrunkStore(db_path)
        assert _table_exists(db_path, "commitments")
        assert store.count() == 0

        first_commitment = Commitment(
            commitment_id="commitment_a",
            text="First reasoning commitment.",
            node_key="node_alpha",
            depth=2,
            cycle=1,
        )

        returned_id = store.write_commitment(first_commitment)
        assert returned_id == "commitment_a"

        alpha_records = store.read_by_node_key("node_alpha")
        assert len(alpha_records) == 1
        assert alpha_records[0] == first_commitment

        unknown_records = store.read_by_node_key("unknown_node")
        assert unknown_records == []

        second_commitment = Commitment(
            commitment_id="commitment_b",
            text="Second reasoning commitment.",
            node_key="node_beta",
            depth=3,
            cycle=2,
        )

        third_commitment = Commitment(
            commitment_id="commitment_c",
            text="Third reasoning commitment.",
            node_key="node_alpha",
            depth=2,
            cycle=3,
        )

        store.write_commitment(second_commitment)
        store.write_commitment(third_commitment)

        alpha_records = store.read_by_node_key("node_alpha")
        beta_records = store.read_by_node_key("node_beta")

        assert alpha_records == [first_commitment, third_commitment]
        assert beta_records == [second_commitment]

        assert store.count() == 3

        all_records = store.read_all()
        assert all_records == [
            first_commitment,
            second_commitment,
            third_commitment,
        ]

        store.close()

        reopened_store = TrunkStore(db_path)
        assert reopened_store.count() == 3
        assert reopened_store.read_by_node_key("node_alpha") == [
            first_commitment,
            third_commitment,
        ]
        reopened_store.close()


if __name__ == "__main__":
    run_smoke()
    print("PASS: v7_1_trunk_store_smoke")