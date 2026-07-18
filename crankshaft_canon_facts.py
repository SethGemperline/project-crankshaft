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

@dataclass(frozen=True)
class CanonFactReconciliationWriteResult:
    """
    Result of converting one parsed synthesis
    reconciliation record into durable canon state.
    """

    succeeded: bool
    written: bool
    skipped_idempotent: bool

    resolution_form: str
    commitment_id: str = ""
    existing_commitment_id: str = ""

    commitment: Optional[Commitment] = None
    lineage: Optional[CanonFactLineage] = None

    source_commitment_ids: list[str] = field(
        default_factory=list
    )
    superseded_commitment_ids: list[str] = field(
        default_factory=list
    )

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

@dataclass(frozen=True)
class CanonFactGenerationPath:
    """
    One source-lineage path from the queried canon fact
    backward to one ORIGIN commitment.

    commitment_ids are ordered:
        queried fact -> ... -> ORIGIN

    FACT hops identify the commitments whose stored
    resolution_form regenerated wording above the leaf.
    """

    origin_commitment_id: str
    commitment_ids: list[str]
    fact_hop_commitment_ids: list[str]
    generation_count: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanonFactGenerationCountResult:
    """
    Read-only generation-count evidence for one canon fact.

    A simple CARRY/RESOLVE chain has one path. A FACT merge
    may have several source paths. generation_count records
    the maximum FACT-hop count across those paths while the
    complete path set remains available for audit.
    """

    commitment_id: str
    node_key: str

    generation_count: int
    minimum_generation_count: int
    all_paths_zero_fact_hops: bool

    path_count: int
    origin_commitment_ids: list[str]
    traversed_commitment_ids: list[str]
    fact_hop_commitment_ids: list[str]

    paths: list[CanonFactGenerationPath]

    uses_source_lineage_only: bool = True
    uses_supersession_as_ancestry: bool = False
    uses_similarity_search: bool = False
    uses_embeddings: bool = False

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["paths"] = [
            path.to_dict()
            for path in self.paths
        ]
        return payload



@dataclass(frozen=True)
class CanonFactCandidate:
    """
    One active direct-child fact exposed to one synthesis
    call through a temporary alias.

    commitment_id remains system-side data. Prompt builders
    may display alias, child_label, and fact_text only.
    """

    alias: str
    commitment_id: str
    child_node_key: str
    child_label: str
    fact_text: str
    depth: int
    cycle: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanonFactCandidatePacket:
    """
    V8.13 direct-child-only synthesis packet.

    The alias mapping is durable only for the lifetime of the
    call and audit record. Real identifiers must never enter
    model-visible prompt text.
    """

    built: bool
    parent_node_key: str
    parent_depth: int

    direct_child_node_keys: list[str]
    candidates: list[CanonFactCandidate]

    candidate_count: int
    total_candidate_chars: int

    alias_to_commitment_id: dict[str, str]
    scope_node_keys: list[str]

    reads_direct_children_only: bool = True
    sibling_fact_channel_used: bool = False
    uses_similarity_search: bool = False
    uses_embeddings: bool = False

    warning_flags: list[str] = field(
        default_factory=list
    )
    blocking_flags: list[str] = field(
        default_factory=list
    )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["candidates"] = [
            candidate.to_dict()
            for candidate in self.candidates
        ]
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


def build_child_canon_fact_packet(
    trunk_store: Any,
    *,
    parent_node_key: str,
    parent_depth: int,
    direct_child_node_keys: list[str],
    child_labels_by_node_key: (
        dict[str, str] | None
    ) = None,
) -> CanonFactCandidatePacket:
    """
    Build one synthesis call's fact channel.

    Scope is deliberately narrower than V7.8 prose
    chainmail: active canon facts owned by the synthesizing
    node's direct children only. Siblings, grandchildren,
    ancestors, broad trunk reads, similarity search, and
    embeddings are all excluded.

    Aliases are deterministic for this call:
        supplied child order
        -> each child's active facts in canonical store order
        -> F1, F2, F3, ...

    Real commitment ids remain inside the packet for runtime
    resolution and prompt-record audit. They must not be
    rendered into model-visible text.
    """
    cleaned_parent_node_key = _clean_text(
        parent_node_key
    )

    if not cleaned_parent_node_key:
        raise ValueError(
            "v8_13_candidate_packet_missing_parent_node_key"
        )

    cleaned_child_keys: list[str] = []
    seen_child_keys: set[str] = set()

    for raw_child_key in list(
        direct_child_node_keys or []
    ):
        child_key = _clean_text(raw_child_key)

        if not child_key:
            raise ValueError(
                "v8_13_candidate_packet_empty_child_node_key"
            )

        if child_key == cleaned_parent_node_key:
            raise ValueError(
                "v8_13_candidate_packet_parent_listed_as_child"
            )

        if child_key in seen_child_keys:
            raise ValueError(
                "v8_13_candidate_packet_duplicate_child_node_key:"
                f"{child_key}"
            )

        seen_child_keys.add(child_key)
        cleaned_child_keys.append(child_key)

    raw_labels = dict(
        child_labels_by_node_key or {}
    )
    cleaned_labels = {
        _clean_text(node_key): _clean_text(label)
        for node_key, label in raw_labels.items()
        if _clean_text(node_key)
    }

    candidates: list[CanonFactCandidate] = []
    seen_commitment_ids: set[str] = set()

    for child_node_key in cleaned_child_keys:
        child_label = (
            cleaned_labels.get(
                child_node_key,
                "",
            )
            or child_node_key
        )

        child_facts = get_active_canon_facts(
            trunk_store,
            child_node_key,
        )

        for commitment in child_facts:
            commitment_id = _clean_text(
                commitment.commitment_id
            )
            fact_text = _clean_text(
                commitment.text
            )

            if not commitment_id:
                raise RuntimeError(
                    "v8_13_candidate_fact_missing_commitment_id"
                )

            if commitment_id in seen_commitment_ids:
                raise RuntimeError(
                    "v8_13_candidate_fact_repeated_across_children:"
                    f"{commitment_id}"
                )

            if not fact_text:
                raise RuntimeError(
                    "v8_13_candidate_fact_empty_text:"
                    f"{commitment_id}"
                )

            if commitment.node_key != child_node_key:
                raise RuntimeError(
                    "v8_13_candidate_fact_wrong_owner:"
                    f"{commitment_id}"
                )

            seen_commitment_ids.add(commitment_id)
            alias = f"F{len(candidates) + 1}"

            candidates.append(
                CanonFactCandidate(
                    alias=alias,
                    commitment_id=commitment_id,
                    child_node_key=child_node_key,
                    child_label=child_label,
                    fact_text=fact_text,
                    depth=int(
                        getattr(
                            commitment,
                            "depth",
                            0,
                        )
                        or 0
                    ),
                    cycle=int(
                        getattr(
                            commitment,
                            "cycle",
                            0,
                        )
                        or 0
                    ),
                )
            )

    alias_to_commitment_id = {
        candidate.alias: candidate.commitment_id
        for candidate in candidates
    }

    return CanonFactCandidatePacket(
        built=True,
        parent_node_key=cleaned_parent_node_key,
        parent_depth=int(parent_depth or 0),
        direct_child_node_keys=list(
            cleaned_child_keys
        ),
        candidates=list(candidates),
        candidate_count=len(candidates),
        total_candidate_chars=sum(
            len(candidate.fact_text)
            for candidate in candidates
        ),
        alias_to_commitment_id=(
            alias_to_commitment_id
        ),
        scope_node_keys=[
            cleaned_parent_node_key,
            *cleaned_child_keys,
        ],
        reads_direct_children_only=True,
        sibling_fact_channel_used=False,
        uses_similarity_search=False,
        uses_embeddings=False,
        warning_flags=[],
        blocking_flags=[],
    )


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

def get_canon_fact_generation_count(
    trunk_store: Any,
    commitment_id: str,
    *,
    expected_node_key: str | None = None,
) -> CanonFactGenerationCountResult:
    """
    Walk durable SOURCE lineage from one canon fact back to
    every reachable ORIGIN and count FACT hops.

    CARRY and RESOLVE add zero because their text is copied
    byte-for-byte by the system.

    FACT adds one because it is the only above-leaf form that
    permits model-generated wording.

    For merged lineage DAGs, generation_count is the maximum
    count across source paths. Every path remains exposed so
    the result can be audited without relying on the summary.

    SUPERSEDED commitments are validated for existence and
    lineage integrity, but loser edges are not ancestry and
    therefore are not followed when calculating generation
    count.
    """
    ensure_canon_fact_lineage_schema(
        trunk_store
    )

    cleaned_commitment_id = _clean_text(
        commitment_id
    )
    cleaned_expected_node_key = _clean_text(
        expected_node_key
    )

    if not cleaned_commitment_id:
        raise ValueError(
            "v8_13_generation_count_missing_commitment_id"
        )

    memoized_paths: dict[
        str,
        list[CanonFactGenerationPath],
    ] = {}
    active_walk: set[str] = set()
    traversed_order: list[str] = []
    traversed_seen: set[str] = set()

    def remember_traversed(
        current_commitment_id: str,
    ) -> None:
        if (
            current_commitment_id
            not in traversed_seen
        ):
            traversed_seen.add(
                current_commitment_id
            )
            traversed_order.append(
                current_commitment_id
            )

    def load_canon_commitment(
        current_commitment_id: str,
    ) -> Commitment:
        loaded = _load_commitments_by_ids(
            trunk_store,
            [current_commitment_id],
        )
        commitment = loaded.get(
            current_commitment_id
        )

        if commitment is None:
            raise RuntimeError(
                "v8_13_generation_count_missing_commitment:"
                f"{current_commitment_id}"
            )

        if (
            _clean_text(commitment.type_tag)
            != CANON_FACT_TYPE_TAG
        ):
            raise RuntimeError(
                "v8_13_generation_count_non_canon_commitment:"
                f"{current_commitment_id}"
            )

        if commitment.embedding is not None:
            raise RuntimeError(
                "v8_13_generation_count_canon_has_embedding:"
                f"{current_commitment_id}"
            )

        return commitment

    def walk_source_lineage(
        current_commitment_id: str,
    ) -> list[CanonFactGenerationPath]:
        if current_commitment_id in memoized_paths:
            return list(
                memoized_paths[
                    current_commitment_id
                ]
            )

        if current_commitment_id in active_walk:
            raise RuntimeError(
                "v8_13_generation_count_lineage_cycle:"
                f"{current_commitment_id}"
            )

        active_walk.add(
            current_commitment_id
        )

        try:
            commitment = load_canon_commitment(
                current_commitment_id
            )
            remember_traversed(
                current_commitment_id
            )

            lineage = require_canon_fact_lineage(
                trunk_store,
                current_commitment_id,
            )

            if (
                lineage.commitment_id
                != current_commitment_id
            ):
                raise RuntimeError(
                    "v8_13_generation_count_lineage_id_mismatch:"
                    f"{current_commitment_id}"
                )

            if (
                lineage.node_key
                != commitment.node_key
            ):
                raise RuntimeError(
                    "v8_13_generation_count_lineage_node_mismatch:"
                    f"{current_commitment_id}"
                )

            if (
                int(lineage.cycle)
                != int(commitment.cycle)
            ):
                raise RuntimeError(
                    "v8_13_generation_count_lineage_cycle_mismatch:"
                    f"{current_commitment_id}"
                )

            source_ids = list(
                lineage.source_commitment_ids
            )
            superseded_ids = list(
                lineage.superseded_commitment_ids
            )
            resolution_form = _clean_text(
                lineage.resolution_form
            ).upper()

            _validate_resolution_form_contract(
                resolution_form=resolution_form,
                source_commitment_ids=source_ids,
                superseded_commitment_ids=(
                    superseded_ids
                ),
            )

            # Every lineage reference must point to a real
            # canon commitment with its own lineage row,
            # including rejected conflict losers.
            referenced_ids: list[str] = []
            referenced_seen: set[str] = set()

            for referenced_id in [
                *source_ids,
                *superseded_ids,
            ]:
                if referenced_id in referenced_seen:
                    continue

                referenced_seen.add(
                    referenced_id
                )
                referenced_ids.append(
                    referenced_id
                )

            for referenced_id in referenced_ids:
                load_canon_commitment(
                    referenced_id
                )
                require_canon_fact_lineage(
                    trunk_store,
                    referenced_id,
                )

            if (
                resolution_form
                == CANON_RESOLUTION_FORM_ORIGIN
            ):
                paths = [
                    CanonFactGenerationPath(
                        origin_commitment_id=(
                            current_commitment_id
                        ),
                        commitment_ids=[
                            current_commitment_id
                        ],
                        fact_hop_commitment_ids=[],
                        generation_count=0,
                    )
                ]

            else:
                paths: list[
                    CanonFactGenerationPath
                ] = []

                for source_id in source_ids:
                    source_paths = (
                        walk_source_lineage(
                            source_id
                        )
                    )

                    for source_path in source_paths:
                        is_fact_hop = (
                            resolution_form
                            == CANON_RESOLUTION_FORM_FACT
                        )
                        fact_hop_ids = [
                            *(
                                [
                                    current_commitment_id
                                ]
                                if is_fact_hop
                                else []
                            ),
                            *source_path
                            .fact_hop_commitment_ids,
                        ]

                        paths.append(
                            CanonFactGenerationPath(
                                origin_commitment_id=(
                                    source_path
                                    .origin_commitment_id
                                ),
                                commitment_ids=[
                                    current_commitment_id,
                                    *source_path
                                    .commitment_ids,
                                ],
                                fact_hop_commitment_ids=(
                                    fact_hop_ids
                                ),
                                generation_count=(
                                    source_path
                                    .generation_count
                                    + (
                                        1
                                        if is_fact_hop
                                        else 0
                                    )
                                ),
                            )
                        )

                if not paths:
                    raise RuntimeError(
                        "v8_13_generation_count_no_origin_path:"
                        f"{current_commitment_id}"
                    )

            memoized_paths[
                current_commitment_id
            ] = list(paths)

            return list(paths)

        finally:
            active_walk.discard(
                current_commitment_id
            )

    queried_commitment = load_canon_commitment(
        cleaned_commitment_id
    )

    if (
        cleaned_expected_node_key
        and queried_commitment.node_key
        != cleaned_expected_node_key
    ):
        raise ValueError(
            "v8_13_generation_count_unexpected_node_key:"
            f"{queried_commitment.node_key}:"
            f"expected_{cleaned_expected_node_key}"
        )

    paths = walk_source_lineage(
        cleaned_commitment_id
    )
    path_counts = [
        int(path.generation_count)
        for path in paths
    ]

    if not path_counts:
        raise RuntimeError(
            "v8_13_generation_count_no_paths:"
            f"{cleaned_commitment_id}"
        )

    origin_ids: list[str] = []
    origin_seen: set[str] = set()
    fact_hop_ids: list[str] = []
    fact_hop_seen: set[str] = set()

    for path in paths:
        if (
            path.origin_commitment_id
            not in origin_seen
        ):
            origin_seen.add(
                path.origin_commitment_id
            )
            origin_ids.append(
                path.origin_commitment_id
            )

        for fact_hop_id in (
            path.fact_hop_commitment_ids
        ):
            if fact_hop_id in fact_hop_seen:
                continue

            fact_hop_seen.add(
                fact_hop_id
            )
            fact_hop_ids.append(
                fact_hop_id
            )

    generation_count = max(
        path_counts
    )
    minimum_generation_count = min(
        path_counts
    )

    return CanonFactGenerationCountResult(
        commitment_id=cleaned_commitment_id,
        node_key=queried_commitment.node_key,
        generation_count=generation_count,
        minimum_generation_count=(
            minimum_generation_count
        ),
        all_paths_zero_fact_hops=(
            generation_count == 0
        ),
        path_count=len(paths),
        origin_commitment_ids=origin_ids,
        traversed_commitment_ids=list(
            traversed_order
        ),
        fact_hop_commitment_ids=(
            fact_hop_ids
        ),
        paths=list(paths),
        uses_source_lineage_only=True,
        uses_supersession_as_ancestry=False,
        uses_similarity_search=False,
        uses_embeddings=False,
    )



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

def write_reconciled_canon_fact(
    trunk_store: Any,
    *,
    parent_node_key: str,
    parent_depth: int,
    cycle: int,
    reconciliation_record: dict[str, Any],
    alias_to_commitment_id: dict[str, str],
    scope_node_keys: list[str],
    commitment_id_factory: (
        Callable[[], str] | None
    ) = None,
) -> CanonFactReconciliationWriteResult:
    """
    Persist one parsed synthesis reconciliation record.

    CARRY and RESOLVE never trust model-written fact text.
    Their resulting text is copied byte-for-byte from the
    winning source commitment.

    FACT is the only above-leaf form allowed to introduce
    newly reconciled wording.

    Repeated synthesis is idempotent when an active
    parent-owned fact already has the same normalized text,
    source-id set, and superseded-id set.
    """
    cleaned_parent_node_key = _clean_text(
        parent_node_key
    )

    if not cleaned_parent_node_key:
        return CanonFactReconciliationWriteResult(
            succeeded=False,
            written=False,
            skipped_idempotent=False,
            resolution_form="",
            blocking_flags=[
                "v8_13_reconciliation_missing_parent_node_key"
            ],
        )

    if not isinstance(
        reconciliation_record,
        dict,
    ):
        return CanonFactReconciliationWriteResult(
            succeeded=False,
            written=False,
            skipped_idempotent=False,
            resolution_form="",
            blocking_flags=[
                "v8_13_reconciliation_record_not_dict"
            ],
        )

    resolution_form = _clean_text(
        reconciliation_record.get(
            "resolution_form",
            "",
        )
    ).upper()

    if resolution_form not in {
        CANON_RESOLUTION_FORM_CARRY,
        CANON_RESOLUTION_FORM_RESOLVE,
        CANON_RESOLUTION_FORM_FACT,
    }:
        return CanonFactReconciliationWriteResult(
            succeeded=False,
            written=False,
            skipped_idempotent=False,
            resolution_form=resolution_form,
            blocking_flags=[
                "v8_13_reconciliation_invalid_resolution_form:"
                f"{resolution_form or '[missing]'}"
            ],
        )

    try:
        if not isinstance(
            alias_to_commitment_id,
            dict,
        ):
            raise ValueError(
                "v8_13_reconciliation_alias_map_not_dict"
            )

        cleaned_alias_map: dict[str, str] = {}
        seen_commitment_ids: set[str] = set()

        for raw_alias, raw_commitment_id in (
            alias_to_commitment_id.items()
        ):
            alias = _clean_text(
                raw_alias
            ).upper()
            commitment_id = _clean_text(
                raw_commitment_id
            )

            if not alias:
                raise ValueError(
                    "v8_13_reconciliation_alias_map_empty_alias"
                )

            if not commitment_id:
                raise ValueError(
                    "v8_13_reconciliation_alias_map_empty_id:"
                    f"{alias}"
                )

            if alias in cleaned_alias_map:
                raise ValueError(
                    "v8_13_reconciliation_alias_map_duplicate_alias:"
                    f"{alias}"
                )

            if commitment_id in seen_commitment_ids:
                raise ValueError(
                    "v8_13_reconciliation_alias_map_duplicate_id:"
                    f"{commitment_id}"
                )

            cleaned_alias_map[alias] = (
                commitment_id
            )
            seen_commitment_ids.add(
                commitment_id
            )

        def clean_record_aliases(
            field_name: str,
        ) -> list[str]:
            raw_values = reconciliation_record.get(
                field_name,
                [],
            )

            if not isinstance(
                raw_values,
                (list, tuple),
            ):
                raise ValueError(
                    "v8_13_reconciliation_alias_field_not_list:"
                    f"{field_name}"
                )

            aliases: list[str] = []
            seen_aliases: set[str] = set()

            for raw_alias in raw_values:
                alias = _clean_text(
                    raw_alias
                ).upper()

                if not alias:
                    raise ValueError(
                        "v8_13_reconciliation_empty_alias:"
                        f"{field_name}"
                    )

                if alias in seen_aliases:
                    raise ValueError(
                        "v8_13_reconciliation_duplicate_alias:"
                        f"{field_name}:{alias}"
                    )

                if alias not in cleaned_alias_map:
                    raise ValueError(
                        "v8_13_reconciliation_unknown_alias:"
                        f"{alias}"
                    )

                seen_aliases.add(alias)
                aliases.append(alias)

            return aliases

        source_aliases = clean_record_aliases(
            "source_aliases"
        )
        superseded_aliases = (
            clean_record_aliases(
                "superseded_aliases"
            )
        )
        winning_alias = _clean_text(
            reconciliation_record.get(
                "winning_alias",
                "",
            )
        ).upper()

        if (
            winning_alias
            and winning_alias not in cleaned_alias_map
        ):
            raise ValueError(
                "v8_13_reconciliation_unknown_winner:"
                f"{winning_alias}"
            )

        source_commitment_ids = [
            cleaned_alias_map[alias]
            for alias in source_aliases
        ]
        superseded_commitment_ids = [
            cleaned_alias_map[alias]
            for alias in superseded_aliases
        ]

        if resolution_form == (
            CANON_RESOLUTION_FORM_CARRY
        ):
            if len(source_aliases) != 1:
                raise ValueError(
                    "v8_13_carry_requires_one_source_alias"
                )

            if winning_alias != source_aliases[0]:
                raise ValueError(
                    "v8_13_carry_winner_source_mismatch"
                )

            if superseded_aliases != source_aliases:
                raise ValueError(
                    "v8_13_carry_supersession_mismatch"
                )

        elif resolution_form == (
            CANON_RESOLUTION_FORM_RESOLVE
        ):
            if len(source_aliases) != 1:
                raise ValueError(
                    "v8_13_resolve_requires_one_source_alias"
                )

            if winning_alias != source_aliases[0]:
                raise ValueError(
                    "v8_13_resolve_winner_source_mismatch"
                )

            if (
                winning_alias
                not in superseded_aliases
            ):
                raise ValueError(
                    "v8_13_resolve_winner_not_superseded"
                )

            if len(superseded_aliases) < 2:
                raise ValueError(
                    "v8_13_resolve_requires_loser"
                )

        elif resolution_form == (
            CANON_RESOLUTION_FORM_FACT
        ):
            if winning_alias:
                raise ValueError(
                    "v8_13_fact_may_not_have_winning_alias"
                )

            if not source_aliases:
                raise ValueError(
                    "v8_13_fact_requires_source_alias"
                )

            if not set(
                source_aliases
            ).issubset(
                set(superseded_aliases)
            ):
                raise ValueError(
                    "v8_13_fact_sources_not_subset_of_supersedes"
                )

        _validate_resolution_form_contract(
            resolution_form=resolution_form,
            source_commitment_ids=(
                source_commitment_ids
            ),
            superseded_commitment_ids=(
                superseded_commitment_ids
            ),
        )

        if resolution_form in {
            CANON_RESOLUTION_FORM_CARRY,
            CANON_RESOLUTION_FORM_RESOLVE,
        }:
            winning_commitment_id = (
                cleaned_alias_map[
                    winning_alias
                ]
            )
            winning_commitments = (
                _load_commitments_by_ids(
                    trunk_store,
                    [winning_commitment_id],
                )
            )
            winning_commitment = (
                winning_commitments.get(
                    winning_commitment_id
                )
            )

            if winning_commitment is None:
                raise ValueError(
                    "v8_13_reconciliation_winner_missing:"
                    f"{winning_commitment_id}"
                )

            if (
                winning_commitment.type_tag
                != CANON_FACT_TYPE_TAG
            ):
                raise ValueError(
                    "v8_13_reconciliation_winner_not_canon:"
                    f"{winning_commitment_id}"
                )

            if (
                winning_commitment.embedding
                is not None
            ):
                raise ValueError(
                    "v8_13_reconciliation_winner_has_embedding:"
                    f"{winning_commitment_id}"
                )

            fact_text = winning_commitment.text

        else:
            fact_text = _clean_text(
                reconciliation_record.get(
                    "fact_text",
                    "",
                )
            )

            if not fact_text:
                raise ValueError(
                    "v8_13_reconciled_fact_empty_text"
                )

        cleaned_scope_node_keys = _clean_id_list(
            scope_node_keys,
            field_name="scope_node_keys",
        )

        if (
            cleaned_parent_node_key
            not in set(cleaned_scope_node_keys)
        ):
            raise ValueError(
                "v8_13_reconciliation_parent_outside_scope"
            )

        existing = (
            find_active_canon_fact_by_signature(
                trunk_store,
                node_key=cleaned_parent_node_key,
                fact_text=fact_text,
                source_commitment_ids=(
                    source_commitment_ids
                ),
                superseded_commitment_ids=(
                    superseded_commitment_ids
                ),
            )
        )

        if existing is not None:
            existing_lineage = (
                require_canon_fact_lineage(
                    trunk_store,
                    existing.commitment_id,
                )
            )

            return CanonFactReconciliationWriteResult(
                succeeded=True,
                written=False,
                skipped_idempotent=True,
                resolution_form=resolution_form,
                commitment_id=(
                    existing.commitment_id
                ),
                existing_commitment_id=(
                    existing.commitment_id
                ),
                commitment=existing,
                lineage=existing_lineage,
                source_commitment_ids=list(
                    source_commitment_ids
                ),
                superseded_commitment_ids=list(
                    superseded_commitment_ids
                ),
                warning_flags=[
                    "v8_13_reconciliation_idempotent_skip"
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
            text=fact_text,
            node_key=cleaned_parent_node_key,
            depth=int(parent_depth or 0),
            cycle=int(cycle or 0),
            type_tag=CANON_FACT_TYPE_TAG,
            global_sequence_index=None,
            superseded_by=None,
            embedding=None,
        )

        write_canon_fact_superseding(
            trunk_store,
            commitment=commitment,
            source_commitment_ids=(
                source_commitment_ids
            ),
            superseded_commitment_ids=(
                superseded_commitment_ids
            ),
            resolution_form=resolution_form,
            scope_node_keys=(
                cleaned_scope_node_keys
            ),
        )
        lineage = require_canon_fact_lineage(
            trunk_store,
            commitment_id,
        )

        return CanonFactReconciliationWriteResult(
            succeeded=True,
            written=True,
            skipped_idempotent=False,
            resolution_form=resolution_form,
            commitment_id=commitment_id,
            commitment=commitment,
            lineage=lineage,
            source_commitment_ids=list(
                source_commitment_ids
            ),
            superseded_commitment_ids=list(
                superseded_commitment_ids
            ),
        )

    except Exception as exc:
        return CanonFactReconciliationWriteResult(
            succeeded=False,
            written=False,
            skipped_idempotent=False,
            resolution_form=resolution_form,
            source_commitment_ids=list(
                locals().get(
                    "source_commitment_ids",
                    [],
                )
                or []
            ),
            superseded_commitment_ids=list(
                locals().get(
                    "superseded_commitment_ids",
                    [],
                )
                or []
            ),
            blocking_flags=[
                "v8_13_reconciliation_write_failed:"
                f"{exc}"
            ],
        )