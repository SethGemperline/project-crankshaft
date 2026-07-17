from __future__ import annotations

import json
import sqlite3
import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from crankshaft_trunk_store import Commitment


CANON_FACT_TYPE_TAG = "canon_fact"

CANON_RESOLUTION_FORM_ORIGIN = "ORIGIN"
CANON_RESOLUTION_FORM_CARRY = "CARRY"
CANON_RESOLUTION_FORM_RESOLVE = "RESOLVE"
CANON_RESOLUTION_FORM_FACT = "FACT"

CANON_RESOLUTION_FORMS = {
    CANON_RESOLUTION_FORM_ORIGIN,
    CANON_RESOLUTION_FORM_CARRY,
    CANON_RESOLUTION_FORM_RESOLVE,
    CANON_RESOLUTION_FORM_FACT,
}


@dataclass(frozen=True)
class CanonFactLineage:
    commitment_id: str
    source_commitment_ids: list[str]
    superseded_commitment_ids: list[str]
    resolution_form: str
    node_key: str
    cycle: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanonFactOriginWriteResult:
    succeeded: bool
    written: bool
    skipped_duplicate: bool
    commitment_id: str = ""
    existing_commitment_id: str = ""
    commitment: Optional[Commitment] = None
    lineage: Optional[CanonFactLineage] = None
    blocking_flags: list[str] = field(
        default_factory=list
    )
    warning_flags: list[str] = field(
        default_factory=list
    )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["commitment"] = (
            asdict(self.commitment)
            if self.commitment is not None
            else None
        )
        payload["lineage"] = (
            self.lineage.to_dict()
            if self.lineage is not None
            else None
        )
        return payload


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _clean_id_list(
    values: list[str] | tuple[str, ...] | None,
    *,
    field_name: str,
) -> list[str]:
    cleaned_values: list[str] = []
    seen_values: set[str] = set()

    for raw_value in list(values or []):
        cleaned_value = _clean_text(raw_value)

        if not cleaned_value:
            raise ValueError(
                f"{field_name} may not contain empty ids."
            )

        if cleaned_value in seen_values:
            raise ValueError(
                f"{field_name} may not contain duplicate ids: "
                f"{cleaned_value}"
            )

        seen_values.add(cleaned_value)
        cleaned_values.append(cleaned_value)

    return cleaned_values


def normalize_canon_fact_text(value: Any) -> str:
    """
    V8.13 Addendum A textual normalization.

    - lowercase
    - collapse internal whitespace
    - strip leading/trailing whitespace
    - strip one trailing period

    This is deliberately textual only. Canon facts never use
    embeddings or semantic similarity for identity checks.
    """
    normalized = " ".join(
        _clean_text(value).casefold().split()
    )

    if normalized.endswith("."):
        normalized = normalized[:-1].rstrip()

    return normalized


def _connection_for_store(
    trunk_store: Any,
) -> sqlite3.Connection:
    if trunk_store is None:
        raise ValueError(
            "Canon fact operation requires a trunk store."
        )

    connection = getattr(
        trunk_store,
        "_connection",
        None,
    )

    if not isinstance(connection, sqlite3.Connection):
        raise TypeError(
            "Canon fact operation requires a SQLite-backed "
            "TrunkStore connection."
        )

    return connection


def ensure_canon_fact_lineage_schema(
    trunk_store: Any,
) -> None:
    """
    Additive V8.13 lineage migration.

    The table is canon-specific and therefore remains separate
    from the universal commitments table.
    """
    connection = _connection_for_store(trunk_store)

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS canon_fact_lineage (
            commitment_id TEXT PRIMARY KEY,
            source_commitment_ids TEXT NOT NULL,
            superseded_commitment_ids TEXT NOT NULL,
            resolution_form TEXT NOT NULL,
            node_key TEXT NOT NULL,
            cycle INTEGER NOT NULL
        )
        """
    )
    connection.execute(
        """
        CREATE INDEX IF NOT EXISTS
        idx_canon_fact_lineage_node_key
        ON canon_fact_lineage(node_key)
        """
    )
    connection.commit()


def _decode_lineage_id_list(
    raw_value: Any,
    *,
    field_name: str,
    commitment_id: str,
) -> list[str]:
    try:
        decoded = json.loads(str(raw_value))
    except (TypeError, ValueError, json.JSONDecodeError) as exc:
        raise RuntimeError(
            "v8_13_canon_lineage_invalid_json:"
            f"{commitment_id}:{field_name}:{exc}"
        ) from exc

    if not isinstance(decoded, list):
        raise RuntimeError(
            "v8_13_canon_lineage_ids_not_list:"
            f"{commitment_id}:{field_name}"
        )

    cleaned: list[str] = []
    seen: set[str] = set()

    for raw_id in decoded:
        commitment_ref = _clean_text(raw_id)

        if not commitment_ref:
            raise RuntimeError(
                "v8_13_canon_lineage_empty_id:"
                f"{commitment_id}:{field_name}"
            )

        if commitment_ref in seen:
            raise RuntimeError(
                "v8_13_canon_lineage_duplicate_id:"
                f"{commitment_id}:{field_name}:"
                f"{commitment_ref}"
            )

        seen.add(commitment_ref)
        cleaned.append(commitment_ref)

    return cleaned


def _lineage_from_row(
    row: sqlite3.Row,
) -> CanonFactLineage:
    commitment_id = _clean_text(
        row["commitment_id"]
    )
    resolution_form = _clean_text(
        row["resolution_form"]
    ).upper()

    if resolution_form not in CANON_RESOLUTION_FORMS:
        raise RuntimeError(
            "v8_13_canon_lineage_invalid_form:"
            f"{commitment_id}:{resolution_form}"
        )

    return CanonFactLineage(
        commitment_id=commitment_id,
        source_commitment_ids=(
            _decode_lineage_id_list(
                row["source_commitment_ids"],
                field_name="source_commitment_ids",
                commitment_id=commitment_id,
            )
        ),
        superseded_commitment_ids=(
            _decode_lineage_id_list(
                row["superseded_commitment_ids"],
                field_name=(
                    "superseded_commitment_ids"
                ),
                commitment_id=commitment_id,
            )
        ),
        resolution_form=resolution_form,
        node_key=_clean_text(row["node_key"]),
        cycle=int(row["cycle"]),
    )


def get_canon_fact_lineage(
    trunk_store: Any,
    commitment_id: str,
) -> Optional[CanonFactLineage]:
    ensure_canon_fact_lineage_schema(trunk_store)
    cleaned_commitment_id = _clean_text(commitment_id)

    if not cleaned_commitment_id:
        return None

    connection = _connection_for_store(trunk_store)
    cursor = connection.execute(
        """
        SELECT
            commitment_id,
            source_commitment_ids,
            superseded_commitment_ids,
            resolution_form,
            node_key,
            cycle
        FROM canon_fact_lineage
        WHERE commitment_id = ?
        """,
        (cleaned_commitment_id,),
    )
    row = cursor.fetchone()

    if row is None:
        return None

    return _lineage_from_row(row)


def require_canon_fact_lineage(
    trunk_store: Any,
    commitment_id: str,
) -> CanonFactLineage:
    lineage = get_canon_fact_lineage(
        trunk_store,
        commitment_id,
    )

    if lineage is None:
        raise RuntimeError(
            "v8_13_canon_fact_missing_lineage:"
            f"{_clean_text(commitment_id)}"
        )

    return lineage


def _canon_facts_owned_by_node(
    trunk_store: Any,
    node_key: str,
) -> list[Commitment]:
    cleaned_node_key = _clean_text(node_key)

    if not cleaned_node_key:
        return []

    commitments = trunk_store.read_by_node_key(
        cleaned_node_key
    )
    canon_facts = [
        commitment
        for commitment in commitments
        if (
            _clean_text(
                getattr(
                    commitment,
                    "type_tag",
                    "",
                )
            )
            == CANON_FACT_TYPE_TAG
        )
    ]

    for commitment in canon_facts:
        if getattr(commitment, "embedding", None) is not None:
            raise RuntimeError(
                "v8_13_canon_fact_has_embedding:"
                f"{commitment.commitment_id}"
            )

        require_canon_fact_lineage(
            trunk_store,
            commitment.commitment_id,
        )

    return canon_facts


def get_active_canon_facts(
    trunk_store: Any,
    root_node_key: str,
) -> list[Commitment]:
    """
    Exact-key root canon retrieval.

    No similarity search, no embedding, and no fallback to
    broader trunk contents.
    """
    active_facts = [
        commitment
        for commitment in _canon_facts_owned_by_node(
            trunk_store,
            root_node_key,
        )
        if not _clean_text(
            getattr(
                commitment,
                "superseded_by",
                "",
            )
        )
    ]

    active_facts.sort(
        key=lambda commitment: (
            int(
                getattr(
                    commitment,
                    "cycle",
                    0,
                )
                or 0
            ),
            _clean_text(
                getattr(
                    commitment,
                    "commitment_id",
                    "",
                )
            ),
        )
    )

    return active_facts


def find_leaf_fact_by_normalized_text(
    trunk_store: Any,
    *,
    leaf_node_key: str,
    fact_text: str,
) -> Optional[Commitment]:
    """
    Once-ever leaf proposal lookup.

    Checks active AND superseded facts owned by the leaf.
    A promoted duplicate and an adjudicated losing fact are
    both permanent reasons to skip re-proposal.
    """
    normalized_target = normalize_canon_fact_text(
        fact_text
    )

    if not normalized_target:
        return None

    for commitment in _canon_facts_owned_by_node(
        trunk_store,
        leaf_node_key,
    ):
        if (
            normalize_canon_fact_text(
                getattr(
                    commitment,
                    "text",
                    "",
                )
            )
            == normalized_target
        ):
            return commitment

    return None


def find_active_canon_fact_by_signature(
    trunk_store: Any,
    *,
    node_key: str,
    fact_text: str,
    source_commitment_ids: list[str],
    superseded_commitment_ids: list[str],
) -> Optional[Commitment]:
    """
    V8.13 repeated-synthesis idempotence lookup.

    Text comparison is textual only. Source and supersession
    comparisons are exact sets read from durable lineage.
    """
    normalized_target = normalize_canon_fact_text(
        fact_text
    )
    source_set = set(
        _clean_id_list(
            source_commitment_ids,
            field_name="source_commitment_ids",
        )
    )
    superseded_set = set(
        _clean_id_list(
            superseded_commitment_ids,
            field_name=(
                "superseded_commitment_ids"
            ),
        )
    )

    for commitment in get_active_canon_facts(
        trunk_store,
        node_key,
    ):
        if (
            normalize_canon_fact_text(
                commitment.text
            )
            != normalized_target
        ):
            continue

        lineage = require_canon_fact_lineage(
            trunk_store,
            commitment.commitment_id,
        )

        if (
            set(lineage.source_commitment_ids)
            == source_set
            and set(
                lineage.superseded_commitment_ids
            )
            == superseded_set
        ):
            return commitment

    return None


def _load_commitments_by_ids(
    trunk_store: Any,
    commitment_ids: list[str],
) -> dict[str, Commitment]:
    if not commitment_ids:
        return {}

    connection = _connection_for_store(trunk_store)
    placeholders = ",".join(
        "?"
        for _ in commitment_ids
    )
    cursor = connection.execute(
        f"""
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
        WHERE commitment_id IN ({placeholders})
        """,
        tuple(commitment_ids),
    )

    commitments_by_id: dict[str, Commitment] = {}

    for row in cursor.fetchall():
        commitment_id = _clean_text(
            row["commitment_id"]
        )

        if row["embedding"] is not None:
            embedding_marker: Optional[list[float]] = [
                float("nan")
            ]
        else:
            embedding_marker = None

        commitments_by_id[commitment_id] = Commitment(
            commitment_id=commitment_id,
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
            embedding=embedding_marker,
        )

    return commitments_by_id


def _commitment_exists(
    connection: sqlite3.Connection,
    commitment_id: str,
) -> bool:
    cursor = connection.execute(
        """
        SELECT 1
        FROM commitments
        WHERE commitment_id = ?
        LIMIT 1
        """,
        (commitment_id,),
    )

    return cursor.fetchone() is not None


def _lineage_exists(
    connection: sqlite3.Connection,
    commitment_id: str,
) -> bool:
    cursor = connection.execute(
        """
        SELECT 1
        FROM canon_fact_lineage
        WHERE commitment_id = ?
        LIMIT 1
        """,
        (commitment_id,),
    )

    return cursor.fetchone() is not None


def _validate_resolution_form_contract(
    *,
    resolution_form: str,
    source_commitment_ids: list[str],
    superseded_commitment_ids: list[str],
) -> None:
    source_set = set(source_commitment_ids)
    superseded_set = set(
        superseded_commitment_ids
    )

    if not source_set.issubset(superseded_set):
        raise ValueError(
            "Canon source ids must be a subset of "
            "superseded ids."
        )

    if resolution_form == CANON_RESOLUTION_FORM_ORIGIN:
        if source_commitment_ids:
            raise ValueError(
                "ORIGIN may not have source commitment ids."
            )

        if superseded_commitment_ids:
            raise ValueError(
                "ORIGIN may not supersede commitments."
            )

        return

    if not source_commitment_ids:
        raise ValueError(
            f"{resolution_form} requires at least one "
            "source commitment id."
        )

    if resolution_form == CANON_RESOLUTION_FORM_CARRY:
        if len(source_commitment_ids) != 1:
            raise ValueError(
                "CARRY requires exactly one source."
            )

        if superseded_commitment_ids != (
            source_commitment_ids
        ):
            raise ValueError(
                "CARRY must supersede exactly its one "
                "source commitment."
            )

        return

    if resolution_form == (
        CANON_RESOLUTION_FORM_RESOLVE
    ):
        if len(source_commitment_ids) != 1:
            raise ValueError(
                "RESOLVE requires exactly one winning "
                "source."
            )

        if superseded_set == source_set:
            raise ValueError(
                "RESOLVE must reject at least one "
                "additional commitment."
            )

        return

    if resolution_form == CANON_RESOLUTION_FORM_FACT:
        return

    raise ValueError(
        f"Unsupported canon resolution form: "
        f"{resolution_form}"
    )


def write_canon_fact_superseding(
    trunk_store: Any,
    *,
    commitment: Commitment,
    source_commitment_ids: list[str],
    superseded_commitment_ids: list[str],
    resolution_form: str,
    scope_node_keys: list[str],
) -> list[str]:
    """
    Targeted atomic canon write.

    Validates every precondition before opening the write
    transaction. The transaction then:

    1. writes the new canon_fact commitment;
    2. writes its append-only lineage row;
    3. marks only the explicitly named commitments superseded.

    Any failure rolls back all three operations.
    """
    ensure_canon_fact_lineage_schema(trunk_store)
    connection = _connection_for_store(trunk_store)

    cleaned_commitment_id = _clean_text(
        getattr(
            commitment,
            "commitment_id",
            "",
        )
    )
    cleaned_node_key = _clean_text(
        getattr(
            commitment,
            "node_key",
            "",
        )
    )
    cleaned_type_tag = _clean_text(
        getattr(
            commitment,
            "type_tag",
            "",
        )
    )
    cleaned_resolution_form = _clean_text(
        resolution_form
    ).upper()
    cleaned_source_ids = _clean_id_list(
        source_commitment_ids,
        field_name="source_commitment_ids",
    )
    cleaned_superseded_ids = _clean_id_list(
        superseded_commitment_ids,
        field_name="superseded_commitment_ids",
    )
    cleaned_scope_node_keys = _clean_id_list(
        scope_node_keys,
        field_name="scope_node_keys",
    )
    scope_node_key_set = set(
        cleaned_scope_node_keys
    )

    if not cleaned_commitment_id:
        raise ValueError(
            "Canon commitment_id may not be empty."
        )

    if not cleaned_node_key:
        raise ValueError(
            "Canon node_key may not be empty."
        )

    if cleaned_type_tag != CANON_FACT_TYPE_TAG:
        raise ValueError(
            "Canon commitment must use type_tag "
            "'canon_fact'."
        )

    if not _clean_text(
        getattr(
            commitment,
            "text",
            "",
        )
    ):
        raise ValueError(
            "Canon fact text may not be empty."
        )

    if getattr(commitment, "embedding", None) is not None:
        raise ValueError(
            "Canon facts may not carry embeddings."
        )

    if getattr(
        commitment,
        "superseded_by",
        None,
    ) is not None:
        raise ValueError(
            "New canon commitment must be active."
        )

    if getattr(
        commitment,
        "global_sequence_index",
        None,
    ) is not None:
        raise ValueError(
            "Canon facts may not carry a global "
            "sequence index."
        )

    if (
        cleaned_resolution_form
        not in CANON_RESOLUTION_FORMS
    ):
        raise ValueError(
            "Canon resolution_form must be one of: "
            + ", ".join(
                sorted(CANON_RESOLUTION_FORMS)
            )
        )

    if not cleaned_scope_node_keys:
        raise ValueError(
            "Canon write requires at least one scope "
            "node key."
        )

    if cleaned_node_key not in scope_node_key_set:
        raise ValueError(
            "Resulting canon fact node_key is outside "
            "the permitted scope."
        )

    _validate_resolution_form_contract(
        resolution_form=cleaned_resolution_form,
        source_commitment_ids=(
            cleaned_source_ids
        ),
        superseded_commitment_ids=(
            cleaned_superseded_ids
        ),
    )

    if _commitment_exists(
        connection,
        cleaned_commitment_id,
    ):
        raise ValueError(
            "Canon commitment_id already exists: "
            f"{cleaned_commitment_id}"
        )

    if _lineage_exists(
        connection,
        cleaned_commitment_id,
    ):
        raise ValueError(
            "Canon lineage already exists: "
            f"{cleaned_commitment_id}"
        )

    referenced_commitments = (
        _load_commitments_by_ids(
            trunk_store,
            cleaned_superseded_ids,
        )
    )

    missing_ids = [
        commitment_id
        for commitment_id
        in cleaned_superseded_ids
        if commitment_id
        not in referenced_commitments
    ]

    if missing_ids:
        raise ValueError(
            "Canon supersession references missing "
            "commitment ids: "
            + ", ".join(missing_ids)
        )

    for referenced_id in cleaned_superseded_ids:
        referenced = referenced_commitments[
            referenced_id
        ]

        if referenced.type_tag != CANON_FACT_TYPE_TAG:
            raise ValueError(
                "Canon supersession target has wrong "
                f"type_tag: {referenced_id}"
            )

        if referenced.embedding is not None:
            raise ValueError(
                "Canon supersession target carries an "
                f"embedding: {referenced_id}"
            )

        if _clean_text(referenced.superseded_by):
            raise ValueError(
                "Canon supersession target is already "
                f"superseded: {referenced_id}"
            )

        if referenced.node_key not in scope_node_key_set:
            raise ValueError(
                "Canon supersession target is outside "
                f"scope: {referenced_id}"
            )

        require_canon_fact_lineage(
            trunk_store,
            referenced_id,
        )

    if cleaned_resolution_form in {
        CANON_RESOLUTION_FORM_CARRY,
        CANON_RESOLUTION_FORM_RESOLVE,
    }:
        source_commitment = (
            referenced_commitments[
                cleaned_source_ids[0]
            ]
        )

        if commitment.text != source_commitment.text:
            raise ValueError(
                f"{cleaned_resolution_form} must copy "
                "the winning source text byte-for-byte."
            )

    lineage = CanonFactLineage(
        commitment_id=cleaned_commitment_id,
        source_commitment_ids=list(
            cleaned_source_ids
        ),
        superseded_commitment_ids=list(
            cleaned_superseded_ids
        ),
        resolution_form=cleaned_resolution_form,
        node_key=cleaned_node_key,
        cycle=int(
            getattr(
                commitment,
                "cycle",
                0,
            )
            or 0
        ),
    )

    with connection:
        connection.execute(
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
                cleaned_commitment_id,
                commitment.text,
                cleaned_node_key,
                int(commitment.depth),
                int(commitment.cycle),
                CANON_FACT_TYPE_TAG,
                None,
                None,
                None,
            ),
        )

        connection.execute(
            """
            INSERT INTO canon_fact_lineage (
                commitment_id,
                source_commitment_ids,
                superseded_commitment_ids,
                resolution_form,
                node_key,
                cycle
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                lineage.commitment_id,
                json.dumps(
                    lineage.source_commitment_ids,
                    separators=(",", ":"),
                ),
                json.dumps(
                    lineage.superseded_commitment_ids,
                    separators=(",", ":"),
                ),
                lineage.resolution_form,
                lineage.node_key,
                lineage.cycle,
            ),
        )

        for superseded_id in (
            cleaned_superseded_ids
        ):
            cursor = connection.execute(
                """
                UPDATE commitments
                SET superseded_by = ?
                WHERE commitment_id = ?
                  AND superseded_by IS NULL
                """,
                (
                    cleaned_commitment_id,
                    superseded_id,
                ),
            )

            if cursor.rowcount != 1:
                raise RuntimeError(
                    "v8_13_atomic_supersession_update_failed:"
                    f"{superseded_id}"
                )

    return list(cleaned_superseded_ids)


def write_origin_canon_fact(
    trunk_store: Any,
    *,
    node_key: str,
    fact_text: str,
    depth: int,
    cycle: int,
    commitment_id_factory: (
        Callable[[], str] | None
    ) = None,
) -> CanonFactOriginWriteResult:
    """
    Write one leaf-created ORIGIN fact.

    A leaf may propose the same normalized fact only once,
    ever. Existing active and superseded leaf-owned facts both
    cause a logged duplicate skip.
    """
    cleaned_node_key = _clean_text(node_key)
    cleaned_fact_text = _clean_text(fact_text)

    if not cleaned_node_key:
        return CanonFactOriginWriteResult(
            succeeded=False,
            written=False,
            skipped_duplicate=False,
            blocking_flags=[
                "v8_13_origin_missing_node_key"
            ],
        )

    if not normalize_canon_fact_text(
        cleaned_fact_text
    ):
        return CanonFactOriginWriteResult(
            succeeded=False,
            written=False,
            skipped_duplicate=False,
            blocking_flags=[
                "v8_13_origin_empty_fact_text"
            ],
        )

    try:
        existing = (
            find_leaf_fact_by_normalized_text(
                trunk_store,
                leaf_node_key=cleaned_node_key,
                fact_text=cleaned_fact_text,
            )
        )
    except Exception as exc:
        return CanonFactOriginWriteResult(
            succeeded=False,
            written=False,
            skipped_duplicate=False,
            blocking_flags=[
                "v8_13_origin_duplicate_check_failed:"
                f"{exc}"
            ],
        )

    if existing is not None:
        return CanonFactOriginWriteResult(
            succeeded=True,
            written=False,
            skipped_duplicate=True,
            commitment_id=existing.commitment_id,
            existing_commitment_id=(
                existing.commitment_id
            ),
            commitment=existing,
            lineage=require_canon_fact_lineage(
                trunk_store,
                existing.commitment_id,
            ),
            warning_flags=[
                "v8_13_leaf_fact_duplicate_skipped"
            ],
        )

    factory = commitment_id_factory or (
        lambda: (
            "v8_13_canon_fact_"
            f"{uuid.uuid4().hex}"
        )
    )
    commitment_id = (
        _clean_text(factory())
        or (
            "v8_13_canon_fact_"
            f"{uuid.uuid4().hex}"
        )
    )
    commitment = Commitment(
        commitment_id=commitment_id,
        text=cleaned_fact_text,
        node_key=cleaned_node_key,
        depth=int(depth or 0),
        cycle=int(cycle or 0),
        type_tag=CANON_FACT_TYPE_TAG,
        global_sequence_index=None,
        superseded_by=None,
        embedding=None,
    )

    try:
        write_canon_fact_superseding(
            trunk_store,
            commitment=commitment,
            source_commitment_ids=[],
            superseded_commitment_ids=[],
            resolution_form=(
                CANON_RESOLUTION_FORM_ORIGIN
            ),
            scope_node_keys=[cleaned_node_key],
        )
        lineage = require_canon_fact_lineage(
            trunk_store,
            commitment_id,
        )
    except Exception as exc:
        return CanonFactOriginWriteResult(
            succeeded=False,
            written=False,
            skipped_duplicate=False,
            commitment_id=commitment_id,
            commitment=commitment,
            blocking_flags=[
                "v8_13_origin_write_failed:"
                f"{exc}"
            ],
        )

    return CanonFactOriginWriteResult(
        succeeded=True,
        written=True,
        skipped_duplicate=False,
        commitment_id=commitment_id,
        commitment=commitment,
        lineage=lineage,
    )