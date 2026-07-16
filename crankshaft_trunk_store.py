from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional
import math
import sqlite3
import struct


DEFAULT_TRUNK_STORE_DB_PATH = Path("trunk_store") / "crankshaft_trunk.db"


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    if len(vec_a) != len(vec_b):
        raise ValueError(
            "Cosine similarity requires vectors with equal length; "
            f"got {len(vec_a)} and {len(vec_b)}."
        )

    if len(vec_a) <= 0:
        raise ValueError("Cosine similarity requires non-empty vectors.")

    dot_product = 0.0
    norm_a_squared = 0.0
    norm_b_squared = 0.0

    for value_a, value_b in zip(vec_a, vec_b):
        float_a = float(value_a)
        float_b = float(value_b)

        dot_product += float_a * float_b
        norm_a_squared += float_a * float_a
        norm_b_squared += float_b * float_b

    if norm_a_squared <= 0.0:
        raise ValueError("Cosine similarity cannot rank a zero-magnitude first vector.")

    if norm_b_squared <= 0.0:
        raise ValueError("Cosine similarity cannot rank a zero-magnitude second vector.")

    return dot_product / (
        math.sqrt(norm_a_squared) * math.sqrt(norm_b_squared)
    )


@dataclass(frozen=True)
class Commitment:
    commitment_id: str
    text: str
    node_key: str
    depth: int
    cycle: int
    type_tag: str = "reasoning"
    global_sequence_index: Optional[int] = None
    superseded_by: Optional[str] = None
    embedding: Optional[list[float]] = None

class TrunkStore:
    """
    V7.1 disk-backed trunk store.

    This module is intentionally boring:
    - stores full-fidelity commitment text
    - stores optional embeddings
    - supports read-only vector search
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
                global_sequence_index INTEGER,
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
        self._ensure_global_sequence_index_column()
        self._ensure_embedding_column()
        self._connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_global_sequence_index
            ON commitments(global_sequence_index)
            """
        )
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
    def _ensure_global_sequence_index_column(self) -> None:
        cursor = self._connection.execute(
            """
            PRAGMA table_info(commitments)
            """
        )
        existing_columns = {
            str(row["name"])
            for row in cursor.fetchall()
        }

        if "global_sequence_index" in existing_columns:
            return

        self._connection.execute(
            """
            ALTER TABLE commitments
            ADD COLUMN global_sequence_index INTEGER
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
                global_sequence_index,
                superseded_by,
                embedding
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                commitment.commitment_id,
                commitment.text,
                commitment.node_key,
                int(commitment.depth),
                int(commitment.cycle),
                commitment.type_tag,
                (
                    int(commitment.global_sequence_index)
                    if commitment.global_sequence_index is not None
                    else None
                ),
                commitment.superseded_by,
                self._encode_embedding(commitment.embedding),
            ),
        )
        self._connection.commit()
        return commitment.commitment_id

    def write_commitment_superseding_active(
        self,
        *,
        commitment: Commitment,
        active_node_key: str,
        active_type_tag: str,
    ) -> list[str]:
        """
        Atomically write one replacement commitment and supersede every
        previously active commitment at the same exact node key and type tag.

        V8.6 uses this for the single standing core_facts record.
        """
        node_key = str(active_node_key or "").strip()
        type_tag = str(active_type_tag or "").strip()
        new_commitment_id = str(
            commitment.commitment_id or ""
        ).strip()

        if not node_key:
            raise ValueError(
                "Supersession requires a non-empty active_node_key."
            )

        if not type_tag:
            raise ValueError(
                "Supersession requires a non-empty active_type_tag."
            )

        if not new_commitment_id:
            raise ValueError(
                "Supersession requires a non-empty commitment_id."
            )

        if str(commitment.node_key or "").strip() != node_key:
            raise ValueError(
                "Replacement commitment node_key does not match "
                "active_node_key."
            )

        if str(commitment.type_tag or "").strip() != type_tag:
            raise ValueError(
                "Replacement commitment type_tag does not match "
                "active_type_tag."
            )

        if commitment.superseded_by is not None:
            raise ValueError(
                "Replacement commitment must be active when written."
            )

        cursor = self._connection.execute(
            """
            SELECT commitment_id
            FROM commitments
            WHERE node_key = ?
              AND type_tag = ?
              AND superseded_by IS NULL
            ORDER BY cycle ASC, commitment_id ASC
            """,
            (
                node_key,
                type_tag,
            ),
        )
        superseded_commitment_ids = [
            str(row["commitment_id"])
            for row in cursor.fetchall()
        ]

        with self._connection:
            self._connection.execute(
                """
                INSERT INTO commitments (
                    commitment_id,
                    text,
                    node_key,
                    depth,
                    cycle,
                    type_tag,
                    global_sequence_index,
                    superseded_by,
                    embedding
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    new_commitment_id,
                    commitment.text,
                    node_key,
                    int(commitment.depth),
                    int(commitment.cycle),
                    type_tag,
                    (
                        int(commitment.global_sequence_index)
                        if commitment.global_sequence_index is not None
                        else None
                    ),
                    None,
                    self._encode_embedding(commitment.embedding),
                ),
            )

            self._connection.execute(
                """
                UPDATE commitments
                SET superseded_by = ?
                WHERE node_key = ?
                  AND type_tag = ?
                  AND superseded_by IS NULL
                  AND commitment_id <> ?
                """,
                (
                    new_commitment_id,
                    node_key,
                    type_tag,
                    new_commitment_id,
                ),
            )

        return superseded_commitment_ids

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
                global_sequence_index,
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
                global_sequence_index,
                superseded_by,
                embedding
            FROM commitments
            ORDER BY cycle ASC, commitment_id ASC
            """
        )
        return [self._commitment_from_row(row) for row in cursor.fetchall()]

    def read_active_sequence_indexes(
        self,
        type_tag: str,
    ) -> list[int]:
        cleaned_type_tag = str(
            type_tag or ""
        ).strip()

        cursor = self._connection.execute(
            """
            SELECT DISTINCT global_sequence_index
            FROM commitments
            WHERE type_tag = ?
              AND superseded_by IS NULL
              AND global_sequence_index IS NOT NULL
            ORDER BY global_sequence_index ASC
            """,
            (
                cleaned_type_tag,
            ),
        )

        return [
            int(row["global_sequence_index"])
            for row in cursor.fetchall()
        ]


    def search_by_vector(
        self,
        query_vector: list[float],
        *,
        top_k: int = 5,
        include_superseded: bool = False,
        type_tag: Optional[str] = None,
    ) -> list[tuple[Commitment, float]]:
        if len(query_vector) != 768:
            raise ValueError(
                "Trunk vector search requires a 768-float query vector; "
                f"got {len(query_vector)}."
            )

        if top_k <= 0:
            return []

        cleaned_type_tag = str(
            type_tag or ""
        ).strip()

        if include_superseded:
            if cleaned_type_tag:
                cursor = self._connection.execute(
                    """
                    SELECT
                        commitment_id,
                        text,
                        node_key,
                        depth,
                        cycle,
                        type_tag,
                        global_sequence_index,
                        superseded_by,
                        embedding
                    FROM commitments
                    WHERE embedding IS NOT NULL
                      AND type_tag = ?
                    ORDER BY cycle ASC, commitment_id ASC
                    """,
                    (
                        cleaned_type_tag,
                    ),
                )
            else:
                cursor = self._connection.execute(
                    """
                    SELECT
                        commitment_id,
                        text,
                        node_key,
                        depth,
                        cycle,
                        type_tag,
                        global_sequence_index,
                        superseded_by,
                        embedding
                    FROM commitments
                    WHERE embedding IS NOT NULL
                    ORDER BY cycle ASC, commitment_id ASC
                    """
                )
        else:
            if cleaned_type_tag:
                cursor = self._connection.execute(
                    """
                    SELECT
                        commitment_id,
                        text,
                        node_key,
                        depth,
                        cycle,
                        type_tag,
                        global_sequence_index,
                        superseded_by,
                        embedding
                    FROM commitments
                    WHERE embedding IS NOT NULL
                      AND superseded_by IS NULL
                      AND type_tag = ?
                    ORDER BY cycle ASC, commitment_id ASC
                    """,
                    (
                        cleaned_type_tag,
                    ),
                )
            else:
                cursor = self._connection.execute(
                    """
                    SELECT
                        commitment_id,
                        text,
                        node_key,
                        depth,
                        cycle,
                        type_tag,
                        global_sequence_index,
                        superseded_by,
                        embedding
                    FROM commitments
                    WHERE embedding IS NOT NULL
                      AND superseded_by IS NULL
                    ORDER BY cycle ASC, commitment_id ASC
                    """
                )

        scored_commitments: list[
            tuple[Commitment, float]
        ] = []

        for row in cursor.fetchall():
            commitment = self._commitment_from_row(
                row
            )

            if commitment.embedding is None:
                continue

            similarity_score = cosine_similarity(
                query_vector,
                commitment.embedding,
            )
            scored_commitments.append(
                (
                    commitment,
                    similarity_score,
                )
            )

        scored_commitments.sort(
            key=lambda scored_commitment: (
                -scored_commitment[1],
                scored_commitment[0].cycle,
                scored_commitment[0].commitment_id,
            )
        )

        return scored_commitments[:top_k]

    def get_immediate_prior_commitment(
        self,
        global_sequence_index: int,
        *,
        type_tag: str = "canopy_prose",
    ) -> Optional[Commitment]:
        """
        V8.2 deterministic immediate-prior lookup.

        Returns the active commitment of the requested type whose sequence
        position is exactly one less than the requested position. This is an
        exact keyed lookup: no ranking and no similarity fallback.
        """
        target_sequence_index = (
            int(global_sequence_index) - 1
        )
        cleaned_type_tag = str(
            type_tag or ""
        ).strip()

        if target_sequence_index < 0:
            return None

        cursor = self._connection.execute(
            """
            SELECT
                commitment_id,
                text,
                node_key,
                depth,
                cycle,
                type_tag,
                global_sequence_index,
                superseded_by
            FROM commitments
            WHERE global_sequence_index = ?
              AND type_tag = ?
              AND superseded_by IS NULL
            ORDER BY cycle DESC, commitment_id DESC
            LIMIT 1
            """,
            (
                target_sequence_index,
                cleaned_type_tag,
            ),
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return Commitment(
            commitment_id=str(
                row["commitment_id"]
            ),
            text=str(row["text"]),
            node_key=str(row["node_key"]),
            depth=int(row["depth"]),
            cycle=int(row["cycle"]),
            type_tag=str(row["type_tag"]),
            global_sequence_index=(
                int(row["global_sequence_index"])
                if row["global_sequence_index"]
                is not None
                else None
            ),
            superseded_by=row["superseded_by"],
        )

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

    def _row_value(
        self,
        row: sqlite3.Row,
        column_name: str,
        default: Any = None,
    ) -> Any:
        try:
            return row[column_name]
        except (IndexError, KeyError):
            return default

    def _commitment_from_row(self, row: sqlite3.Row) -> Commitment:
        global_sequence_index = self._row_value(
            row,
            "global_sequence_index",
            None,
        )

        return Commitment(
            commitment_id=str(row["commitment_id"]),
            text=str(row["text"]),
            node_key=str(row["node_key"]),
            depth=int(row["depth"]),
            cycle=int(row["cycle"]),
            type_tag=str(row["type_tag"]),
            global_sequence_index=(
                int(global_sequence_index)
                if global_sequence_index is not None
                else None
            ),
            superseded_by=row["superseded_by"],
            embedding=self._decode_embedding(row["embedding"]),
        )