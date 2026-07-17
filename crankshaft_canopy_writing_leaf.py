from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from crankshaft_canopy_assembly import (
    strip_internal_identifiers_for_export,
)
from crankshaft_canopy_tree import CanopyNode, CanopyTree, flatten_canopy_sequence
from crankshaft_canon_facts import (
    get_active_canon_facts,
)
from crankshaft_core_facts import (
    detect_internal_identifier_leak,
)
from crankshaft_reasoning_anchor import (
    get_reasoning_anchor,
)
from crankshaft_trunk_store import Commitment


CANOPY_PROSE_TYPE_TAG = "canopy_prose"
V8_3_REASONING_TOP_K = 3
V8_3_REASONING_SEARCH_TOP_K = 6


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


@dataclass(frozen=True)
class CanopyWritingPromptBuildResult:
    prompt_text: str
    prompt_record: dict[str, Any]
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)
    reasoning_anchor_commitment: Optional[
        Commitment
    ] = None
    canon_fact_commitments: list[
        Commitment
    ] = field(default_factory=list)

    # V8.13:
    # Retained only for backward-compatible diagnostic
    # serialization. Core Facts no longer participates in
    # production prompt construction.
    core_facts_commitment: Optional[
        Commitment
    ] = None

    immediate_prior_commitment: Optional[
        Commitment
    ] = None
    relevant_commitments: list[
        dict[str, Any]
    ] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["core_facts_commitment"] = (
            asdict(self.core_facts_commitment)
            if self.core_facts_commitment is not None
            else None
        )
        payload["immediate_prior_commitment"] = (
            asdict(self.immediate_prior_commitment)
            if self.immediate_prior_commitment is not None
            else None
        )
        return payload


@dataclass(frozen=True)
class CanopyWritingParseResult:
    succeeded: bool
    prose_text: str
    raw_text: str
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class CanopyWritingCommitResult:
    succeeded: bool
    commitment_id: str = ""
    node_key: str = ""
    global_sequence_index: int = -1
    text_chars: int = 0
    immediate_prior_retrievable_after_write: bool = False
    internal_identifier_leak_detected: bool = False
    internal_identifier_matches: list[str] = field(default_factory=list)
    commitment: Optional[Commitment] = None
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["commitment"] = (
            asdict(self.commitment)
            if self.commitment is not None
            else None
        )
        return payload


@dataclass(frozen=True)
class NextWritableCanopyPosition:
    found: bool
    complete: bool
    global_sequence_index: int = -1
    total_units: int = 0
    canopy_node: Optional[CanopyNode] = None
    written_positions: list[int] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["canopy_node"] = (
            self.canopy_node.to_dict()
            if self.canopy_node is not None
            else None
        )
        return payload


def canopy_node_depth(tree: CanopyTree, node: CanopyNode) -> int:
    if tree is None or node is None:
        return 0

    depth = 0
    current = node
    visited_node_ids: set[str] = set()

    while current.parent_id:
        if current.node_id in visited_node_ids:
            raise ValueError(
                "Cycle detected while computing canopy node depth at node_id: "
                f"{current.node_id}"
            )

        visited_node_ids.add(current.node_id)
        parent = tree.get_node(current.parent_id)

        if parent is None:
            break

        depth += 1
        current = parent

    return depth


def _format_relevant_commitment(
    *,
    commitment: Commitment,
    score: float,
    index: int,
) -> str:
    text = _clean_text(
        getattr(
            commitment,
            "text",
            "",
        )
    )

    return f"""[RELEVANT_REASONING {index}]
{text}""".rstrip()


def _reasoning_record(
    *,
    commitment: Commitment,
    score: float,
) -> dict[str, Any]:
    text = _clean_text(getattr(commitment, "text", ""))

    return {
        "commitment_id": _clean_text(getattr(commitment, "commitment_id", "")),
        "node_key": _clean_text(getattr(commitment, "node_key", "")),
        "type_tag": _clean_text(getattr(commitment, "type_tag", "")) or "reasoning",
        "score": float(score),
        "text": text,
        "text_chars": len(text),
    }


def build_canopy_writing_prompt(
    *,
    canopy_node: CanopyNode,
    global_sequence_index: int,
    total_units: int,
    trunk_store: Any,
    embed_callable: Callable[
        [str],
        list[float],
    ],
    root_node_key: str = "",
    top_k: int = V8_3_REASONING_TOP_K,
    search_top_k: int = (
        V8_3_REASONING_SEARCH_TOP_K
    ),
) -> CanopyWritingPromptBuildResult:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if canopy_node is None:
        blocking_flags.append(
            "v8_3_missing_canopy_node"
        )
        node_label = ""
        unit_type = ""
        node_key = ""
    else:
        node_label = _clean_text(
            getattr(
                canopy_node,
                "label",
                "",
            )
        )
        unit_type = _clean_text(
            getattr(
                canopy_node,
                "unit_type",
                "",
            )
        )
        node_key = _clean_text(
            getattr(
                canopy_node,
                "node_id",
                "",
            )
        )

    safe_global_sequence_index = int(
        global_sequence_index
    )
    safe_total_units = max(
        0,
        int(total_units or 0),
    )
    cleaned_root_node_key = _clean_text(
        root_node_key
    )

    if safe_global_sequence_index < 0:
        blocking_flags.append(
            "v8_3_invalid_global_sequence_index"
        )

    if not node_label:
        blocking_flags.append(
            "v8_3_missing_canopy_node_label"
        )

    if not unit_type:
        blocking_flags.append(
            "v8_3_missing_canopy_node_unit_type"
        )

    if trunk_store is None:
        blocking_flags.append(
            "v8_3_missing_trunk_store"
        )

    if not cleaned_root_node_key:
        blocking_flags.append(
            "v8_13_missing_root_node_key"
        )

    reasoning_anchor_commitment = None
    canon_fact_commitments: list[
        Commitment
    ] = []

    if trunk_store is not None:
        try:
            reasoning_anchor_commitment = (
                get_reasoning_anchor(
                    trunk_store
                )
            )
        except Exception as exc:
            blocking_flags.append(
                "v8_13_reasoning_anchor_"
                f"retrieval_failed:{exc}"
            )

        if reasoning_anchor_commitment is None:
            blocking_flags.append(
                "v8_8_active_reasoning_anchor_missing"
            )
        else:
            anchor_text = _clean_text(
                getattr(
                    reasoning_anchor_commitment,
                    "text",
                    "",
                )
            )
            anchor_type_tag = _clean_text(
                getattr(
                    reasoning_anchor_commitment,
                    "type_tag",
                    "",
                )
            )

            if not anchor_text:
                blocking_flags.append(
                    "v8_8_active_reasoning_anchor_"
                    "text_empty"
                )

            if (
                anchor_type_tag
                != "reasoning_anchor"
            ):
                blocking_flags.append(
                    "v8_8_active_reasoning_anchor_"
                    "wrong_type"
                )

            if (
                getattr(
                    reasoning_anchor_commitment,
                    "embedding",
                    None,
                )
                is not None
            ):
                blocking_flags.append(
                    "v8_8_reasoning_anchor_may_not_"
                    "have_embedding"
                )

            if (
                getattr(
                    reasoning_anchor_commitment,
                    "global_sequence_index",
                    None,
                )
                is not None
            ):
                blocking_flags.append(
                    "v8_8_reasoning_anchor_may_not_"
                    "have_global_sequence_index"
                )

        if cleaned_root_node_key:
            try:
                canon_fact_commitments = (
                    get_active_canon_facts(
                        trunk_store,
                        cleaned_root_node_key,
                    )
                )
            except Exception as exc:
                blocking_flags.append(
                    "v8_13_root_canon_"
                    f"retrieval_failed:{exc}"
                )

    immediate_prior = None

    if trunk_store is not None:
        immediate_prior = (
            trunk_store
            .get_immediate_prior_commitment(
                safe_global_sequence_index
            )
        )

    if (
        safe_global_sequence_index > 0
        and immediate_prior is None
    ):
        blocking_flags.append(
            "v8_3_missing_immediate_prior_"
            "for_nonzero_index"
        )

    query_text = " — ".join(
        part
        for part in [
            node_label,
            unit_type,
        ]
        if part
    ).strip()
    relevant_commitments: list[
        dict[str, Any]
    ] = []
    relevant_blocks: list[str] = []
    requested_top_k = int(
        top_k or V8_3_REASONING_TOP_K
    )

    if not query_text:
        warning_flags.append(
            "v8_3_empty_similarity_query_text"
        )
    elif (
        trunk_store is not None
        and not blocking_flags
    ):
        try:
            query_vector = embed_callable(
                query_text
            )
            search_results = (
                trunk_store.search_by_vector(
                    query_vector,
                    top_k=max(
                        int(
                            search_top_k or 0
                        ),
                        requested_top_k,
                    ),
                    type_tag="reasoning",
                )
            )

            for commitment, score in list(
                search_results or []
            ):
                commitment_type = _clean_text(
                    getattr(
                        commitment,
                        "type_tag",
                        "",
                    )
                ) or "reasoning"

                if commitment_type != "reasoning":
                    continue

                if (
                    _clean_text(
                        getattr(
                            commitment,
                            "node_key",
                            "",
                        )
                    )
                    == node_key
                ):
                    continue

                record = _reasoning_record(
                    commitment=commitment,
                    score=score,
                )
                relevant_commitments.append(
                    record
                )
                relevant_blocks.append(
                    _format_relevant_commitment(
                        commitment=commitment,
                        score=score,
                        index=(
                            len(
                                relevant_blocks
                            )
                            + 1
                        ),
                    )
                )

                if (
                    len(relevant_blocks)
                    >= requested_top_k
                ):
                    break
        except Exception as exc:
            blocking_flags.append(
                "v8_3_similarity_retrieval_"
                f"failed:{exc}"
            )

    if (
        len(relevant_commitments)
        < requested_top_k
    ):
        warning_flags.append(
            "v8_10_reasoning_yield_below_top_k:"
            f"{len(relevant_commitments)}/"
            f"{requested_top_k}"
        )

    reasoning_anchor_text = (
        _clean_text(
            getattr(
                reasoning_anchor_commitment,
                "text",
                "",
            )
        )
        if reasoning_anchor_commitment
        is not None
        else "[missing reasoning anchor]"
    )

    canon_fact_lines: list[str] = []

    for canon_fact in list(
        canon_fact_commitments or []
    ):
        fact_text = _clean_text(
            getattr(
                canon_fact,
                "text",
                "",
            )
        )
        commitment_id = _clean_text(
            getattr(
                canon_fact,
                "commitment_id",
                "",
            )
        )

        if not fact_text:
            blocking_flags.append(
                "v8_13_root_canon_fact_"
                f"text_empty:{commitment_id}"
            )
            continue

        canon_fact_lines.append(
            f"- {fact_text}"
        )

    established_canon_text = (
        "\n".join(
            canon_fact_lines
        ).strip()
        if canon_fact_lines
        else "[no established canon facts]"
    )

    if immediate_prior is None:
        prior_block = (
            "This is the first section. There is "
            "no prior section to continue from."
        )
    else:
        prior_text = _clean_text(
            getattr(
                immediate_prior,
                "text",
                "",
            )
        )
        (
            prior_block,
            stripped_prior_matches,
        ) = strip_internal_identifiers_for_export(
            prior_text
        )

        for matched_identifier in (
            stripped_prior_matches
        ):
            warning_flags.append(
                "v8_11_prior_block_identifier_"
                f"stripped:{matched_identifier}"
            )

    reasoning_block = (
        "\n\n".join(
            relevant_blocks
        ).strip()
        if relevant_blocks
        else (
            "No relevant established reasoning "
            "was retrieved."
        )
    )

    final_section_signal_injected = bool(
        safe_total_units > 0
        and (
            safe_global_sequence_index + 1
            == safe_total_units
        )
    )
    final_section_signal_text = (
        "This is the final section of the "
        "artifact. Bring it to its\n"
        "intended conclusion. Do not introduce "
        "new threads or set up\n"
        "further sections."
        if final_section_signal_injected
        else ""
    )

    prompt_text = f"""=== SECTION TO WRITE ===
{node_label or '[missing label]'} [{unit_type or 'missing'}] — section {safe_global_sequence_index + 1} of {safe_total_units}
{final_section_signal_text}

=== REASONING ANCHOR (fixed for this entire run) ===
This applies to every section, not just this one.
Do not invent, rename, or alter an identity element already
decided here. Let the section serve the operational shape
established below rather than drifting into unrelated themes.

{reasoning_anchor_text}
=== END REASONING ANCHOR ===

=== ESTABLISHED CANON (reconciled throughout reasoning) ===
These are the active, authoritative facts promoted to the
reasoning root. They apply to every section. Do not contradict
them, rename what they establish, or drift away from them.

{established_canon_text}
=== END ESTABLISHED CANON ===

=== IMMEDIATE PRIOR SECTION (exact predecessor) ===
{prior_block}

You must continue directly from this exact predecessor when one exists. Do not restart, do not contradict what it establishes, and do not substitute a merely similar section for continuity.
=== END IMMEDIATE PRIOR ===

=== RELEVANT ESTABLISHED REASONING (reference only) ===
This material is background for consistency, not instruction text to restate and not a replacement for the fixed Reasoning Anchor, Established Canon, or immediate-prior continuity requirement.

{reasoning_block}
=== END RELEVANT REASONING ===

TASK: Write the prose content for this section now.
Return only the prose.""".strip()

    canon_fact_ids = [
        _clean_text(
            getattr(
                commitment,
                "commitment_id",
                "",
            )
        )
        for commitment in (
            canon_fact_commitments
        )
    ]

    return CanopyWritingPromptBuildResult(
        prompt_text=prompt_text,
        prompt_record={
            "v8_3_canopy_writing_prompt": True,
            "canopy_node_id": node_key,
            "canopy_node_label": node_label,
            "unit_type": unit_type,
            "global_sequence_index": (
                safe_global_sequence_index
            ),
            "total_units": safe_total_units,
            "final_section_signal_injected": (
                final_section_signal_injected
            ),
            "query_text": query_text,
            "uses_similarity_search": True,
            "uses_immediate_prior_lookup": True,

            "v8_8_reasoning_anchor_injected": (
                reasoning_anchor_commitment
                is not None
            ),
            "v8_8_reasoning_anchor_present": (
                reasoning_anchor_commitment
                is not None
            ),
            "v8_8_reasoning_anchor_commitment_id": (
                _clean_text(
                    getattr(
                        reasoning_anchor_commitment,
                        "commitment_id",
                        "",
                    )
                )
                if reasoning_anchor_commitment
                is not None
                else ""
            ),
            "v8_8_reasoning_anchor_text": (
                reasoning_anchor_text
            ),
            "v8_8_reasoning_anchor_text_chars": len(
                reasoning_anchor_text
            ),
            "v8_8_reasoning_anchor_retrieval_mode": (
                "fixed_node_key_exact_match"
            ),
            "v8_8_reasoning_anchor_reads_broad_trunk": (
                False
            ),
            "v8_8_reasoning_anchor_uses_similarity_search": (
                False
            ),

            "v8_13_established_canon_injected": True,
            "v8_13_root_node_key": (
                cleaned_root_node_key
            ),
            "v8_13_canon_retrieval_mode": (
                "root_node_key_exact_match"
            ),
            "v8_13_canon_reads_broad_trunk": False,
            "v8_13_canon_uses_similarity_search": False,
            "v8_13_canon_uses_embeddings": False,
            "v8_13_canon_active_only": True,
            "v8_13_canon_fact_count": len(
                canon_fact_commitments
            ),
            "v8_13_canon_fact_commitment_ids": (
                canon_fact_ids
            ),
            "v8_13_canon_fact_text": (
                established_canon_text
            ),
            "v8_13_canon_fact_text_chars": len(
                established_canon_text
            ),
            "v8_13_real_commitment_ids_model_visible": (
                False
            ),

            # Core Facts remains available elsewhere as
            # an optional report generator, but is neither
            # read nor trusted by this production prompt.
            "v8_13_core_facts_demoted": True,
            "v8_13_core_facts_authoritative": False,
            "v8_6_core_facts_injected": False,
            "uses_core_facts_exact_lookup": False,
            "core_facts_present": False,
            "core_facts_commitment_id": "",
            "core_facts_node_key": "",
            "core_facts_text": "",
            "core_facts_text_chars": 0,

            "immediate_prior_present": (
                immediate_prior is not None
            ),
            "immediate_prior_commitment_id": (
                _clean_text(
                    getattr(
                        immediate_prior,
                        "commitment_id",
                        "",
                    )
                )
                if immediate_prior is not None
                else ""
            ),
            "relevant_reasoning_count": len(
                relevant_commitments
            ),
            "relevant_reasoning_requested": (
                requested_top_k
            ),
            "relevant_reasoning_yield": len(
                relevant_commitments
            ),
            "differentiated_context_blocks": True,
            "context_block_count": 4,
            "return_only_prose": True,
            "prompt_text_chars": len(
                prompt_text
            ),
        },
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
        reasoning_anchor_commitment=(
            reasoning_anchor_commitment
        ),
        canon_fact_commitments=list(
            canon_fact_commitments
        ),
        core_facts_commitment=None,
        immediate_prior_commitment=(
            immediate_prior
        ),
        relevant_commitments=(
            relevant_commitments
        ),
    )


def parse_canopy_writing_response(response_text: str) -> CanopyWritingParseResult:
    raw_text = str(response_text or "")
    prose_text = raw_text.strip()
    blocking_flags: list[str] = []

    if (
        "<think>" in raw_text
        or "</think>" in raw_text
    ):
        blocking_flags.append(
            "v8_12_think_block_in_canopy_prose_response"
        )

    if not prose_text:
        blocking_flags.append(
            "v8_3_empty_canopy_prose_response"
        )

    if prose_text.upper().startswith("ERROR"):
        blocking_flags.append(
            "v8_3_malformed_canopy_prose_response"
        )

    return CanopyWritingParseResult(
        succeeded=not blocking_flags,
        prose_text=(
            prose_text
            if not blocking_flags
            else ""
        ),
        raw_text=raw_text,
        blocking_flags=blocking_flags,
        warning_flags=[],
    )


def write_canopy_prose_commitment(
    *,
    trunk_store: Any,
    canopy_tree: CanopyTree,
    canopy_node: CanopyNode,
    global_sequence_index: int,
    prose_text: str,
    cycle: int,
    embed_callable: Callable[[str], list[float]],
    commitment_id_factory: Callable[[], str] | None = None,
) -> CanopyWritingCommitResult:
    clean_prose = _clean_text(prose_text)
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    internal_identifier_matches = (
        detect_internal_identifier_leak(clean_prose)
        if clean_prose
        else []
    )
    internal_identifier_leak_detected = bool(
        internal_identifier_matches
    )

    if trunk_store is None:
        blocking_flags.append("v8_3_missing_trunk_store")

    if canopy_node is None:
        blocking_flags.append("v8_3_missing_canopy_node")
        node_key = ""
    else:
        node_key = _clean_text(
            getattr(canopy_node, "node_id", "")
        )

    if not clean_prose:
        blocking_flags.append(
            "v8_3_empty_canopy_prose_commitment"
        )

    existing_indexes: set[int] = set()

    if trunk_store is not None:
        index_reader = getattr(
            trunk_store,
            "read_active_sequence_indexes",
            None,
        )

        if callable(index_reader):
            try:
                existing_indexes = {
                    int(sequence_index)
                    for sequence_index in index_reader(
                        CANOPY_PROSE_TYPE_TAG
                    )
                }
            except Exception as exc:
                blocking_flags.append(
                    "v8_10_duplicate_active_canopy_prose_check_failed:"
                    f"{exc}"
                )
        else:
            warning_flags.append(
                "v8_10_duplicate_guard_lean_index_query_unavailable"
            )

            try:
                for commitment in list(
                    trunk_store.read_all()
                ):
                    if (
                        _clean_text(
                            getattr(
                                commitment,
                                "type_tag",
                                "",
                            )
                        )
                        != CANOPY_PROSE_TYPE_TAG
                    ):
                        continue

                    if _clean_text(
                        getattr(
                            commitment,
                            "superseded_by",
                            "",
                        )
                    ):
                        continue

                    stored_index = getattr(
                        commitment,
                        "global_sequence_index",
                        None,
                    )

                    if stored_index is None:
                        continue

                    existing_indexes.add(
                        int(stored_index)
                    )
            except Exception as exc:
                blocking_flags.append(
                    "v8_10_duplicate_active_canopy_prose_check_failed:"
                    f"{exc}"
                )

    if (
        int(global_sequence_index)
        in existing_indexes
    ):
        blocking_flags.append(
            "v8_10_duplicate_active_canopy_prose_at_index:"
            f"{int(global_sequence_index)}"
        )

    if blocking_flags:
        return CanopyWritingCommitResult(
            succeeded=False,
            node_key=node_key,
            global_sequence_index=int(
                global_sequence_index
            ),
            internal_identifier_leak_detected=(
                internal_identifier_leak_detected
            ),
            internal_identifier_matches=list(
                internal_identifier_matches
            ),
            blocking_flags=blocking_flags,
            warning_flags=warning_flags,
        )

    try:
        embedding = embed_callable(clean_prose)
    except Exception as exc:
        return CanopyWritingCommitResult(
            succeeded=False,
            node_key=node_key,
            global_sequence_index=int(
                global_sequence_index
            ),
            text_chars=len(clean_prose),
            internal_identifier_leak_detected=(
                internal_identifier_leak_detected
            ),
            internal_identifier_matches=list(
                internal_identifier_matches
            ),
            blocking_flags=[
                f"v8_3_canopy_prose_embedding_failed:{exc}"
            ],
            warning_flags=warning_flags,
        )

    factory = commitment_id_factory or (
        lambda: f"v8_3_canopy_prose_{uuid.uuid4().hex}"
    )
    commitment_id = (
        _clean_text(factory())
        or f"v8_3_canopy_prose_{uuid.uuid4().hex}"
    )

    commitment = Commitment(
        commitment_id=commitment_id,
        text=clean_prose,
        node_key=node_key,
        depth=canopy_node_depth(
            canopy_tree,
            canopy_node,
        ),
        cycle=int(cycle or 0),
        type_tag=CANOPY_PROSE_TYPE_TAG,
        global_sequence_index=int(
            global_sequence_index
        ),
        superseded_by=None,
        embedding=embedding,
    )
    trunk_store.write_commitment(commitment)

    immediate_prior = (
        trunk_store.get_immediate_prior_commitment(
            int(global_sequence_index) + 1
        )
    )
    immediate_prior_retrievable = bool(
        immediate_prior is not None
        and _clean_text(
            getattr(
                immediate_prior,
                "commitment_id",
                "",
            )
        )
        == commitment_id
    )

    if not immediate_prior_retrievable:
        warning_flags.append(
            "v8_3_written_commitment_not_immediately_retrievable"
        )

    for matched_identifier in (
        internal_identifier_matches
    ):
        warning_flags.append(
            "v8_6_internal_identifier_leak_detected:"
            f"{matched_identifier}"
        )

    return CanopyWritingCommitResult(
        succeeded=True,
        commitment_id=commitment_id,
        node_key=node_key,
        global_sequence_index=int(
            global_sequence_index
        ),
        text_chars=len(clean_prose),
        immediate_prior_retrievable_after_write=(
            immediate_prior_retrievable
        ),
        internal_identifier_leak_detected=(
            internal_identifier_leak_detected
        ),
        internal_identifier_matches=list(
            internal_identifier_matches
        ),
        commitment=commitment,
        blocking_flags=[],
        warning_flags=warning_flags,
    )


def find_next_writable_canopy_position(
    *,
    canopy_tree: CanopyTree,
    trunk_store: Any,
) -> NextWritableCanopyPosition:
    if canopy_tree is None:
        return NextWritableCanopyPosition(
            found=False,
            complete=False,
            blocking_flags=["v8_3_missing_canopy_tree"],
        )

    flattened = flatten_canopy_sequence(canopy_tree)

    if not flattened:
        return NextWritableCanopyPosition(
            found=False,
            complete=False,
            total_units=0,
            blocking_flags=["v8_3_empty_canopy_sequence"],
        )

    if trunk_store is None:
        return NextWritableCanopyPosition(
            found=False,
            complete=False,
            total_units=len(flattened),
            blocking_flags=["v8_3_missing_trunk_store"],
        )

    warning_flags: list[str] = []
    written_positions: set[int] = set()
    index_reader = getattr(
        trunk_store,
        "read_active_sequence_indexes",
        None,
    )

    if callable(index_reader):
        written_positions = {
            int(sequence_index)
            for sequence_index in index_reader(
                CANOPY_PROSE_TYPE_TAG
            )
        }
    else:
        warning_flags.append(
            "v8_10_lean_index_query_unavailable"
        )

        for commitment in list(
            trunk_store.read_all()
        ):
            if (
                _clean_text(
                    getattr(
                        commitment,
                        "type_tag",
                        "",
                    )
                )
                != CANOPY_PROSE_TYPE_TAG
            ):
                continue

            if _clean_text(
                getattr(
                    commitment,
                    "superseded_by",
                    "",
                )
            ):
                continue

            global_sequence_index = getattr(
                commitment,
                "global_sequence_index",
                None,
            )

            if global_sequence_index is None:
                continue

            try:
                written_positions.add(
                    int(global_sequence_index)
                )
            except (TypeError, ValueError):
                continue

    for global_index, node in enumerate(flattened):
        if global_index in written_positions:
            continue

        return NextWritableCanopyPosition(
            found=True,
            complete=False,
            global_sequence_index=global_index,
            total_units=len(flattened),
            canopy_node=node,
            written_positions=sorted(
                written_positions
            ),
            blocking_flags=[],
            warning_flags=warning_flags,
        )

    return NextWritableCanopyPosition(
        found=False,
        complete=True,
        global_sequence_index=-1,
        total_units=len(flattened),
        canopy_node=None,
        written_positions=sorted(
            written_positions
        ),
        blocking_flags=[],
        warning_flags=warning_flags,
    )

def write_all_remaining_canopy_sections(
    *,
    canopy_tree: CanopyTree,
    trunk_store: Any,
    write_next_callable: Callable[[], dict[str, Any]],
    progress_callback: Optional[Callable[[dict[str, Any]], None]] = None,
) -> dict[str, Any]:
    """
    V8.4 bounded orchestration over the proven V8.3 single-write path.

    The callable must perform exactly one existing V8.3 write attempt. This
    function decides only whether another attempt is needed, stops loudly on
    the first failure, and never skips or retries a failed position.
    """
    written: list[dict[str, Any]] = []
    attempted_positions: set[int] = set()

    while True:
        next_position = find_next_writable_canopy_position(
            canopy_tree=canopy_tree,
            trunk_store=trunk_store,
        )

        if next_position.complete:
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": True,
                "written": written,
                "written_count": len(written),
                "failed_at": None,
                "reason": [],
                "blocking_flags": [],
                "warning_flags": [],
                "completion_position": next_position.to_dict(),
            }

        if not next_position.found or next_position.canopy_node is None:
            blockers = list(
                next_position.blocking_flags
                or ["v8_4_no_next_writable_canopy_position"]
            )
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": written,
                "written_count": len(written),
                "failed_at": next_position.to_dict(),
                "reason": blockers,
                "blocking_flags": blockers,
                "warning_flags": list(next_position.warning_flags),
            }

        position_index = int(next_position.global_sequence_index)

        if position_index in attempted_positions:
            blockers = ["v8_4_no_forward_progress_after_successful_write"]
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": written,
                "written_count": len(written),
                "failed_at": next_position.to_dict(),
                "reason": blockers,
                "blocking_flags": blockers,
                "warning_flags": [],
            }

        attempted_positions.add(position_index)
        result = write_next_callable()

        if not isinstance(result, dict):
            blockers = ["v8_4_invalid_single_write_result"]
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": written,
                "written_count": len(written),
                "failed_at": next_position.to_dict(),
                "reason": blockers,
                "blocking_flags": blockers,
                "warning_flags": [],
            }

        if not bool(result.get("succeeded", False)):
            blockers = list(
                result.get("blocking_flags", [])
                or ["v8_4_single_write_failed"]
            )
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": written,
                "written_count": len(written),
                "failed_at": next_position.to_dict(),
                "failed_result": dict(result),
                "reason": blockers,
                "blocking_flags": blockers,
                "warning_flags": list(
                    result.get("warning_flags", []) or []
                ),
            }

        try:
            result_position = int(
                result.get("global_sequence_index", -1)
            )
        except (TypeError, ValueError):
            result_position = -1

        if result_position != position_index:
            blockers = ["v8_4_single_write_position_mismatch"]
            return {
                "v8_4_sequential_canopy_completion": True,
                "completed": False,
                "written": written,
                "written_count": len(written),
                "failed_at": next_position.to_dict(),
                "failed_result": dict(result),
                "reason": blockers,
                "blocking_flags": blockers,
                "warning_flags": [],
            }

        written_result = dict(result)
        written.append(written_result)

        if progress_callback is not None:
            progress_callback(written_result)