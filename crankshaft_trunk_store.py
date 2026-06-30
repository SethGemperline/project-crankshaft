from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional
import sqlite3
import struct


DEFAULT_TRUNK_STORE_DB_PATH = Path("trunk_store") / "crankshaft_trunk.db"


@dataclass(frozen=True)
class Commitment:
    commitment_id: str
    text: str
    node_key: str
    depth: int
    cycle: int
    type_tag: str = "reasoning"
    superseded_by: Optional[str] = None
    embedding: Optional[list[float]] = None

class TrunkStore:
    """
    V7.1 disk-backed trunk store.

    This module is intentionally boring:
    - no embeddings
    - no vector search
    - no runtime/UI imports
    - no deletion
    - append-only commitment records
    """

    def __init__(self, db_path: str | Path = DEFAULT_TRUNK_STORE_DB_PATH) -> None:
        self.db_path = Path(db_path)

        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._connection = sqlite3.connect(str(self.db_path))
        self._connection.row_factory = sqlite3.Row
        self._initialize_schema()

    def _initialize_schema(self) -> None:
        self._connection.execute(
            """
            CREATE TABLE IF NOT EXISTS commitments (
                commitment_id TEXT PRIMARY KEY,
                text TEXT NOT NULL,
                node_key TEXT NOT NULL,
                depth INTEGER NOT NULL,
                cycle INTEGER NOT NULL,
                type_tag TEXT NOT NULL DEFAULT 'reasoning',
                superseded_by TEXT,
                embedding BLOB
            )
            """
        )
        self._connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_node_key
            ON commitments(node_key)
            """
        )
        self._ensure_embedding_column()
        self._connection.commit()

    def _ensure_embedding_column(self) -> None:
        cursor = self._connection.execute(
            """
            PRAGMA table_info(commitments)
            """
        )
        existing_columns = {
            str(row["name"])
            for row in cursor.fetchall()
        }

        if "embedding" in existing_columns:
            return

        self._connection.execute(
            """
            ALTER TABLE commitments
            ADD COLUMN embedding BLOB
            """
        )

    def _encode_embedding(
        self,
        embedding: Optional[list[float]],
    ) -> Optional[bytes]:
        if embedding is None:
            return None

        if len(embedding) != 768:
            raise ValueError(
                f"Commitment embedding must contain 768 floats; got {len(embedding)}."
            )

        # V7.3 stores embeddings as little-endian float32 bytes.
        return struct.pack(
            "<768f",
            *[float(value) for value in embedding],
        )

    def _decode_embedding(
        self,
        embedding_blob: Any,
    ) -> Optional[list[float]]:
        if embedding_blob is None:
            return None

        embedding_bytes = bytes(embedding_blob)
        expected_byte_count = 768 * 4

        if len(embedding_bytes) != expected_byte_count:
            raise ValueError(
                "Stored commitment embedding blob has wrong byte length: "
                f"expected {expected_byte_count}, got {len(embedding_bytes)}."
            )

        # V7.3 reads embeddings as little-endian float32 bytes.
        return list(struct.unpack("<768f", embedding_bytes))


    def write_commitment(self, commitment: Commitment) -> str:
        self._connection.execute(
            """
            INSERT INTO commitments (
                commitment_id,
                text,
                node_key,
                depth,
                cycle,
                type_tag,
                superseded_by,
                embedding
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                commitment.commitment_id,
                commitment.text,
                commitment.node_key,
                int(commitment.depth),
                int(commitment.cycle),
                commitment.type_tag,
                commitment.superseded_by,
                self._encode_embedding(commitment.embedding),
            ),
        )
        self._connection.commit()
        return commitment.commitment_id

    def read_by_node_key(self, node_key: str) -> list[Commitment]:
        cursor = self._connection.execute(
            """
            SELECT
                commitment_id,
                text,
                node_key,
                depth,
                cycle,
                type_tag,
                superseded_by,
                embedding
            FROM commitments
            WHERE node_key = ?
            ORDER BY cycle ASC, commitment_id ASC
            """,
            (node_key,),
        )
        return [self._commitment_from_row(row) for row in cursor.fetchall()]

    def read_all(self) -> list[Commitment]:
        cursor = self._connection.execute(
            """
            SELECT
                commitment_id,
                text,
                node_key,
                depth,
                cycle,
                type_tag,
                superseded_by,
                embedding
            FROM commitments
            ORDER BY cycle ASC, commitment_id ASC
            """
        )
        return [self._commitment_from_row(row) for row in cursor.fetchall()]

    def count(self) -> int:
        cursor = self._connection.execute(
            """
            SELECT COUNT(*) AS commitment_count
            FROM commitments
            """
        )
        row = cursor.fetchone()
        return int(row["commitment_count"])

    def text_length_stats(self) -> dict[str, float | int]:
        cursor = self._connection.execute(
            """
            SELECT
                COUNT(*) AS commitment_count,
                MIN(LENGTH(text)) AS min_chars,
                MAX(LENGTH(text)) AS max_chars,
                AVG(LENGTH(text)) AS avg_chars
            FROM commitments
            """
        )
        row = cursor.fetchone()

        commitment_count = int(row["commitment_count"] or 0)

        if commitment_count <= 0:
            return {
                "commitment_count": 0,
                "min_chars": 0,
                "max_chars": 0,
                "avg_chars": 0.0,
            }

        return {
            "commitment_count": commitment_count,
            "min_chars": int(row["min_chars"] or 0),
            "max_chars": int(row["max_chars"] or 0),
            "avg_chars": float(row["avg_chars"] or 0.0),
        }

    def close(self) -> None:
        self._connection.close()

    def _commitment_from_row(self, row: sqlite3.Row) -> Commitment:
        return Commitment(
            commitment_id=str(row["commitment_id"]),
            text=str(row["text"]),
            node_key=str(row["node_key"]),
            depth=int(row["depth"]),
            cycle=int(row["cycle"]),
            type_tag=str(row["type_tag"]),
            superseded_by=row["superseded_by"],
            embedding=self._decode_embedding(row["embedding"]),
        )