from __future__ import annotations

import re
from typing import Any, Optional

from crankshaft_canopy_tree import CanopyNode, CanopyTree, flatten_canopy_sequence
from crankshaft_core_facts import detect_internal_identifier_leak


CANOPY_PROSE_TYPE_TAG = "canopy_prose"


class IncompleteCanopyError(RuntimeError):
    """Raised when deterministic assembly finds an unwritten canopy leaf."""


def strip_internal_identifiers_for_export(
    text: str,
) -> tuple[str, list[str]]:
    """
    V8.9/V8.11 reader-view internal-identifier stripping.

    Uses the unchanged V8.6 narrow detector. Stored canopy commitments are
    never edited. Whitespace repair is limited to lines where a recognized
    identifier was actually removed.
    """
    source_text = str(text or "")
    matches = detect_internal_identifier_leak(
        source_text
    )

    if not matches:
        return source_text, []

    cleaned_lines: list[str] = []

    for source_line in source_text.splitlines(
        keepends=True
    ):
        cleaned_line = source_line
        line_changed = False

        for matched_text in matches:
            if matched_text not in cleaned_line:
                continue

            cleaned_line = cleaned_line.replace(
                matched_text,
                "",
            )
            line_changed = True

        if line_changed:
            line_ending = ""

            if cleaned_line.endswith("\r\n"):
                line_ending = "\r\n"
                line_body = cleaned_line[:-2]
            elif cleaned_line.endswith("\n"):
                line_ending = "\n"
                line_body = cleaned_line[:-1]
            elif cleaned_line.endswith("\r"):
                line_ending = "\r"
                line_body = cleaned_line[:-1]
            else:
                line_body = cleaned_line

            indentation_match = re.match(
                r"^[ \t]*",
                line_body,
            )
            indentation = (
                indentation_match.group(0)
                if indentation_match is not None
                else ""
            )
            line_content = line_body[
                len(indentation):
            ]

            line_content = re.sub(
                r"[ \t]{2,}",
                " ",
                line_content,
            )
            line_content = re.sub(
                r"[ \t]+([,.;:!?])",
                r"\1",
                line_content,
            )

            cleaned_line = (
                indentation
                + line_content
                + line_ending
            )

        cleaned_lines.append(cleaned_line)

    return "".join(cleaned_lines), list(matches)


def _active_canopy_commitment_for_leaf(
    *,
    trunk_store: Any,
    leaf: CanopyNode,
    global_sequence_index: int,
) -> Optional[Any]:
    commitments = list(trunk_store.read_by_node_key(leaf.node_id) or [])
    candidates = []

    for commitment in commitments:
        if (
            str(getattr(commitment, "type_tag", "") or "").strip()
            != CANOPY_PROSE_TYPE_TAG
        ):
            continue

        if str(getattr(commitment, "superseded_by", "") or "").strip():
            continue

        sequence_index = getattr(
            commitment,
            "global_sequence_index",
            None,
        )

        if sequence_index is None:
            continue

        try:
            if int(sequence_index) != int(global_sequence_index):
                continue
        except (TypeError, ValueError):
            continue

        candidates.append(commitment)

    if not candidates:
        return None

    candidates.sort(
        key=lambda commitment: (
            int(getattr(commitment, "cycle", 0) or 0),
            str(getattr(commitment, "commitment_id", "") or ""),
        )
    )
    return candidates[-1]


def assemble_canopy_artifact(
    trunk_store: Any,
    canopy_tree: CanopyTree,
) -> str:
    """
    V8.4 deterministic assembly.

    Reads every active canopy_prose commitment in true canopy sequence order
    and concatenates the stored text without rewriting, smoothing, trimming,
    or calling a provider/embedding system.
    """
    if canopy_tree is None:
        raise IncompleteCanopyError("Canopy tree is missing.")

    if trunk_store is None:
        raise IncompleteCanopyError("Trunk store is missing.")

    ordered_leaves = flatten_canopy_sequence(canopy_tree)

    if not ordered_leaves:
        raise IncompleteCanopyError("Canopy has no writable leaves.")

    sections: list[str] = []

    for global_sequence_index, leaf in enumerate(ordered_leaves):
        commitment = _active_canopy_commitment_for_leaf(
            trunk_store=trunk_store,
            leaf=leaf,
            global_sequence_index=global_sequence_index,
        )

        if commitment is None:
            raise IncompleteCanopyError(
                f"{leaf.label} has no written commitment"
            )

        sections.append(
            f"## {leaf.label}\n\n{getattr(commitment, 'text', '')}"
        )

    return "\n\n".join(sections)