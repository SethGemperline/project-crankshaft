from __future__ import annotations

import uuid
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Optional

from crankshaft_canopy_tree import CanopyNode, CanopyTree, flatten_canopy_sequence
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
    immediate_prior_commitment: Optional[Commitment] = None
    relevant_commitments: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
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
    text = _clean_text(getattr(commitment, "text", ""))

    return f"""[RELEVANT_REASONING {index}]
commitment_id: {_clean_text(getattr(commitment, "commitment_id", ""))}
node_key: {_clean_text(getattr(commitment, "node_key", ""))}
type_tag: {_clean_text(getattr(commitment, "type_tag", "")) or "reasoning"}
score: {float(score):.6f}
text:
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
    embed_callable: Callable[[str], list[float]],
    top_k: int = V8_3_REASONING_TOP_K,
    search_top_k: int = V8_3_REASONING_SEARCH_TOP_K,
) -> CanopyWritingPromptBuildResult:
    blocking_flags: list[str] = []
    warning_flags: list[str] = []

    if canopy_node is None:
        blocking_flags.append("v8_3_missing_canopy_node")
        node_label = ""
        unit_type = ""
        node_key = ""
    else:
        node_label = _clean_text(getattr(canopy_node, "label", ""))
        unit_type = _clean_text(getattr(canopy_node, "unit_type", ""))
        node_key = _clean_text(getattr(canopy_node, "node_id", ""))

    safe_global_sequence_index = int(global_sequence_index)
    safe_total_units = max(0, int(total_units or 0))

    if safe_global_sequence_index < 0:
        blocking_flags.append("v8_3_invalid_global_sequence_index")

    if not node_label:
        blocking_flags.append("v8_3_missing_canopy_node_label")

    if not unit_type:
        blocking_flags.append("v8_3_missing_canopy_node_unit_type")

    if trunk_store is None:
        blocking_flags.append("v8_3_missing_trunk_store")

    immediate_prior = None

    if trunk_store is not None:
        immediate_prior = trunk_store.get_immediate_prior_commitment(
            safe_global_sequence_index
        )

    if safe_global_sequence_index > 0 and immediate_prior is None:
        blocking_flags.append("v8_3_missing_immediate_prior_for_nonzero_index")

    query_text = " — ".join(
        part
        for part in [node_label, unit_type]
        if part
    ).strip()
    relevant_commitments: list[dict[str, Any]] = []
    relevant_blocks: list[str] = []

    if not query_text:
        warning_flags.append("v8_3_empty_similarity_query_text")
    elif trunk_store is not None and not blocking_flags:
        try:
            query_vector = embed_callable(query_text)
            search_results = trunk_store.search_by_vector(
                query_vector,
                top_k=max(int(search_top_k or 0), int(top_k or 0)),
            )

            for commitment, score in list(search_results or []):
                commitment_type = _clean_text(
                    getattr(commitment, "type_tag", "")
                ) or "reasoning"

                if commitment_type != "reasoning":
                    continue

                if _clean_text(getattr(commitment, "node_key", "")) == node_key:
                    continue

                record = _reasoning_record(
                    commitment=commitment,
                    score=score,
                )
                relevant_commitments.append(record)
                relevant_blocks.append(
                    _format_relevant_commitment(
                        commitment=commitment,
                        score=score,
                        index=len(relevant_blocks) + 1,
                    )
                )

                if len(relevant_blocks) >= int(top_k or V8_3_REASONING_TOP_K):
                    break
        except Exception as exc:
            blocking_flags.append(f"v8_3_similarity_retrieval_failed:{exc}")

    if immediate_prior is None:
        prior_block = (
            "This is the first section. There is no prior section to "
            "continue from."
        )
    else:
        prior_block = _clean_text(getattr(immediate_prior, "text", ""))

    reasoning_block = (
        "\n\n".join(relevant_blocks).strip()
        if relevant_blocks
        else "No relevant established reasoning was retrieved."
    )

    prompt_text = f"""=== SECTION TO WRITE ===
{node_label or '[missing label]'} [{unit_type or 'missing'}] — position {safe_global_sequence_index} of {safe_total_units}
canopy_node_id: {node_key or '[missing node id]'}

=== IMMEDIATE PRIOR SECTION (exact predecessor) ===
{prior_block}

You must continue directly from this exact predecessor when one exists. Do not restart, do not contradict what it establishes, and do not substitute a merely similar section for continuity.
=== END IMMEDIATE PRIOR ===

=== RELEVANT ESTABLISHED REASONING (reference only) ===
This material is background for consistency, not instruction text to restate and not a replacement for the immediate-prior continuity requirement.

{reasoning_block}
=== END RELEVANT REASONING ===

TASK: Write the prose content for this section now.
Return only the prose.""".strip()

    return CanopyWritingPromptBuildResult(
        prompt_text=prompt_text,
        prompt_record={
            "v8_3_canopy_writing_prompt": True,
            "canopy_node_id": node_key,
            "canopy_node_label": node_label,
            "unit_type": unit_type,
            "global_sequence_index": safe_global_sequence_index,
            "total_units": safe_total_units,
            "query_text": query_text,
            "uses_similarity_search": True,
            "uses_immediate_prior_lookup": True,
            "immediate_prior_present": immediate_prior is not None,
            "immediate_prior_commitment_id": (
                _clean_text(getattr(immediate_prior, "commitment_id", ""))
                if immediate_prior is not None
                else ""
            ),
            "relevant_reasoning_count": len(relevant_commitments),
            "differentiated_context_blocks": True,
            "return_only_prose": True,
            "prompt_text_chars": len(prompt_text),
        },
        blocking_flags=blocking_flags,
        warning_flags=warning_flags,
        immediate_prior_commitment=immediate_prior,
        relevant_commitments=relevant_commitments,
    )


def parse_canopy_writing_response(response_text: str) -> CanopyWritingParseResult:
    raw_text = str(response_text or "")
    prose_text = raw_text.strip()
    blocking_flags: list[str] = []

    if not prose_text:
        blocking_flags.append("v8_3_empty_canopy_prose_response")

    if prose_text.upper().startswith("ERROR"):
        blocking_flags.append("v8_3_malformed_canopy_prose_response")

    return CanopyWritingParseResult(
        succeeded=not blocking_flags,
        prose_text=prose_text if not blocking_flags else "",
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

    if trunk_store is None:
        blocking_flags.append("v8_3_missing_trunk_store")

    if canopy_node is None:
        blocking_flags.append("v8_3_missing_canopy_node")
        node_key = ""
    else:
        node_key = _clean_text(getattr(canopy_node, "node_id", ""))

    if not clean_prose:
        blocking_flags.append("v8_3_empty_canopy_prose_commitment")

    if blocking_flags:
        return CanopyWritingCommitResult(
            succeeded=False,
            node_key=node_key,
            global_sequence_index=int(global_sequence_index),
            blocking_flags=blocking_flags,
        )

    try:
        embedding = embed_callable(clean_prose)
    except Exception as exc:
        return CanopyWritingCommitResult(
            succeeded=False,
            node_key=node_key,
            global_sequence_index=int(global_sequence_index),
            text_chars=len(clean_prose),
            blocking_flags=[f"v8_3_canopy_prose_embedding_failed:{exc}"],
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
        depth=canopy_node_depth(canopy_tree, canopy_node),
        cycle=int(cycle or 0),
        type_tag=CANOPY_PROSE_TYPE_TAG,
        global_sequence_index=int(global_sequence_index),
        superseded_by=None,
        embedding=embedding,
    )
    trunk_store.write_commitment(commitment)

    immediate_prior = trunk_store.get_immediate_prior_commitment(
        int(global_sequence_index) + 1
    )
    immediate_prior_retrievable = bool(
        immediate_prior is not None
        and _clean_text(getattr(immediate_prior, "commitment_id", ""))
        == commitment_id
    )

    return CanopyWritingCommitResult(
        succeeded=True,
        commitment_id=commitment_id,
        node_key=node_key,
        global_sequence_index=int(global_sequence_index),
        text_chars=len(clean_prose),
        immediate_prior_retrievable_after_write=immediate_prior_retrievable,
        commitment=commitment,
        blocking_flags=[],
        warning_flags=(
            []
            if immediate_prior_retrievable
            else ["v8_3_written_commitment_not_immediately_retrievable"]
        ),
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

    written_positions: set[int] = set()

    for commitment in list(trunk_store.read_all()):
        if _clean_text(getattr(commitment, "type_tag", "")) != CANOPY_PROSE_TYPE_TAG:
            continue

        if _clean_text(getattr(commitment, "superseded_by", "")):
            continue

        global_sequence_index = getattr(commitment, "global_sequence_index", None)

        if global_sequence_index is None:
            continue

        try:
            written_positions.add(int(global_sequence_index))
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
            written_positions=sorted(written_positions),
            blocking_flags=[],
            warning_flags=[],
        )

    return NextWritableCanopyPosition(
        found=False,
        complete=True,
        global_sequence_index=-1,
        total_units=len(flattened),
        canopy_node=None,
        written_positions=sorted(written_positions),
        blocking_flags=[],
        warning_flags=[],
    )