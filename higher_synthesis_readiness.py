from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from upward_synthesis import (
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY,
)


# ============================================================
# PROJECT CRANKSHAFT V5.13.3
# ZERO-INTERRUPTION MULTI-WORKSTREAM PRODUCTION FOUNDATION
# ============================================================
#
# Purpose:
# - Read already-attached workstream parent synthesis artifacts.
# - Treat those artifacts as preserved inputs for future higher synthesis.
# - Prove multiple workstreams can become simultaneously available upward.
#
# Production rule:
# - Completing a parent/workstream artifact does not force question capture.
# - Collaboration/review remains available later as a maintenance path.
#
# Boundary:
# - No AI call.
# - No parent synthesis generation.
# - No root synthesis generation.
# - No question capture.
# - No Node Chat.
# - No guidance consumption.
# - No RuntimeTask creation.
# - No RuntimeTopology mutation.
# - No ObjectiveTree structural mutation.
# - Reads existing artifact attachment metadata only.


HIGHER_SYNTHESIS_READINESS_VERSION = (
    "v5_13_3_zero_interruption_multi_workstream_production_foundation"
)

HIGHER_SYNTHESIS_FIRST_PREVIEW_MINIMUM_INPUT_COUNT = 3

WORKSTREAM_INPUT_STATUS_AVAILABLE = "available_for_higher_synthesis"
WORKSTREAM_INPUT_STATUS_MISSING = "not_yet_available"


@dataclass(frozen=True)
class HigherSynthesisWorkstreamInput:
    workstream_node_id: str
    workstream_label: str
    artifact_available: bool
    status: str

    latest_artifact_id: str = ""
    latest_artifact_title: str = ""
    latest_artifact_type: str = ""
    integrated_summary: str = ""
    accepted_facts: list[str] = field(default_factory=list)
    source_child_packet_refs: list[str] = field(default_factory=list)
    attached_at: str = ""
    warning_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class HigherSynthesisReadinessReport:
    version: str
    built: bool
    root_node_id: str
    root_label: str
    total_workstream_count: int
    available_input_count: int
    missing_input_count: int
    sufficient_for_first_multi_workstream_preview: bool
    question_interruption_required: bool
    workstream_inputs: list[HigherSynthesisWorkstreamInput] = field(
        default_factory=list
    )
    missing_workstream_labels: list[str] = field(default_factory=list)
    message: str = ""
    warning_flags: list[str] = field(default_factory=list)
    blocking_flags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _clean_string_list(values: Any) -> list[str]:
    if not isinstance(values, list):
        return []

    cleaned: list[str] = []

    for value in values:
        text = _clean_text(value)

        if text:
            cleaned.append(text)

    return cleaned


def _node_metadata(node: Any) -> dict[str, Any]:
    metadata = getattr(node, "metadata", {}) or {}

    if not isinstance(metadata, dict):
        return {}

    return metadata


def _latest_attached_artifact_payload(node: Any) -> dict[str, Any] | None:
    metadata = _node_metadata(node)

    latest_payload = metadata.get(PARENT_SYNTHESIS_LATEST_ARTIFACT_METADATA_KEY)

    if (
        isinstance(latest_payload, dict)
        and _clean_text(latest_payload.get("artifact_id", ""))
    ):
        return latest_payload

    attachment_payloads = metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

    if not isinstance(attachment_payloads, list):
        return None

    for payload in reversed(attachment_payloads):
        if (
            isinstance(payload, dict)
            and _clean_text(payload.get("artifact_id", ""))
        ):
            return payload

    return None


def _workstream_input_from_node(node: Any) -> HigherSynthesisWorkstreamInput:
    node_id = _clean_text(getattr(node, "objective_node_id", ""))
    node_label = _clean_text(getattr(node, "label", "")) or node_id
    payload = _latest_attached_artifact_payload(node)

    if payload is None:
        return HigherSynthesisWorkstreamInput(
            workstream_node_id=node_id,
            workstream_label=node_label,
            artifact_available=False,
            status=WORKSTREAM_INPUT_STATUS_MISSING,
        )

    artifact_payload = payload.get("artifact", {})

    if not isinstance(artifact_payload, dict):
        artifact_payload = {}

    warnings: list[str] = []

    integrated_summary = _clean_text(
        artifact_payload.get("integrated_summary", "")
    )

    if not integrated_summary:
        warnings.append("attached_artifact_missing_integrated_summary")

    return HigherSynthesisWorkstreamInput(
        workstream_node_id=node_id,
        workstream_label=node_label,
        artifact_available=True,
        status=WORKSTREAM_INPUT_STATUS_AVAILABLE,
        latest_artifact_id=_clean_text(payload.get("artifact_id", "")),
        latest_artifact_title=_clean_text(
            payload.get("title", "")
            or artifact_payload.get("title", "")
        ),
        latest_artifact_type=_clean_text(
            payload.get("artifact_type", "")
            or artifact_payload.get("artifact_type", "")
        ),
        integrated_summary=integrated_summary,
        accepted_facts=_clean_string_list(
            artifact_payload.get("accepted_facts", [])
        ),
        source_child_packet_refs=_clean_string_list(
            payload.get("source_child_packet_refs", [])
            or artifact_payload.get("source_child_packet_refs", [])
        ),
        attached_at=_clean_text(payload.get("attached_at", "")),
        warning_flags=warnings,
    )


def build_higher_synthesis_readiness_report(
    *,
    tree: Any,
) -> HigherSynthesisReadinessReport:
    nodes_by_id = getattr(tree, "nodes_by_id", {}) if tree is not None else {}

    if not isinstance(nodes_by_id, dict) or not nodes_by_id:
        return HigherSynthesisReadinessReport(
            version=HIGHER_SYNTHESIS_READINESS_VERSION,
            built=False,
            root_node_id="",
            root_label="",
            total_workstream_count=0,
            available_input_count=0,
            missing_input_count=0,
            sufficient_for_first_multi_workstream_preview=False,
            question_interruption_required=False,
            message="Cannot evaluate higher synthesis readiness: no ObjectiveTree is available.",
            blocking_flags=["missing_objective_tree"],
        )

    root_nodes = [
        node
        for node in nodes_by_id.values()
        if not _clean_text(getattr(node, "parent_objective_node_id", ""))
    ]

    if not root_nodes:
        return HigherSynthesisReadinessReport(
            version=HIGHER_SYNTHESIS_READINESS_VERSION,
            built=False,
            root_node_id="",
            root_label="",
            total_workstream_count=0,
            available_input_count=0,
            missing_input_count=0,
            sufficient_for_first_multi_workstream_preview=False,
            question_interruption_required=False,
            message="Cannot evaluate higher synthesis readiness: no root objective node exists.",
            blocking_flags=["missing_root_objective_node"],
        )

    root = root_nodes[0]
    root_id = _clean_text(getattr(root, "objective_node_id", ""))
    root_label = _clean_text(getattr(root, "label", "")) or root_id

    workstream_nodes = [
        node
        for node in nodes_by_id.values()
        if _clean_text(getattr(node, "parent_objective_node_id", "")) == root_id
    ]

    workstream_inputs = [
        _workstream_input_from_node(node)
        for node in workstream_nodes
    ]

    available_inputs = [
        item
        for item in workstream_inputs
        if item.artifact_available
    ]

    missing_inputs = [
        item
        for item in workstream_inputs
        if not item.artifact_available
    ]

    available_count = len(available_inputs)
    total_count = len(workstream_inputs)
    missing_count = len(missing_inputs)

    sufficient = (
        available_count >= HIGHER_SYNTHESIS_FIRST_PREVIEW_MINIMUM_INPUT_COUNT
    )

    if sufficient:
        message = (
            f"{available_count}/{total_count} workstream parent artifacts are "
            "preserved for higher synthesis. First multi-workstream upward "
            "preview threshold reached."
        )
    else:
        message = (
            f"{available_count}/{total_count} workstream parent artifacts are "
            "preserved for higher synthesis. Continue producing workstream "
            "artifacts until at least "
            f"{HIGHER_SYNTHESIS_FIRST_PREVIEW_MINIMUM_INPUT_COUNT} are available."
        )

    return HigherSynthesisReadinessReport(
        version=HIGHER_SYNTHESIS_READINESS_VERSION,
        built=True,
        root_node_id=root_id,
        root_label=root_label,
        total_workstream_count=total_count,
        available_input_count=available_count,
        missing_input_count=missing_count,
        sufficient_for_first_multi_workstream_preview=sufficient,
        question_interruption_required=False,
        workstream_inputs=workstream_inputs,
        missing_workstream_labels=[
            item.workstream_label
            for item in missing_inputs
        ],
        message=message,
    )


def format_higher_synthesis_readiness_summary_line(
    report: HigherSynthesisReadinessReport | None,
) -> str:
    if report is None or not report.built:
        return "Higher synthesis inputs: no preserved workstream artifacts available yet."

    preview_status = (
        "ready"
        if report.sufficient_for_first_multi_workstream_preview
        else "not ready"
    )

    return (
        f"Higher synthesis inputs: {report.available_input_count}/"
        f"{report.total_workstream_count} workstream artifacts available; "
        f"first upward preview {preview_status}."
    )


def format_higher_synthesis_readiness_report(
    report: HigherSynthesisReadinessReport | None,
) -> str:
    lines = [
        "V5.13.3 ZERO-INTERRUPTION MULTI-WORKSTREAM PRODUCTION READINESS",
        "=================================================================",
    ]

    if report is None:
        lines.append("No higher-synthesis readiness report has been built yet.")
        return "\n".join(lines)

    lines.extend(
        [
            f"Version: {report.version}",
            f"Built: {report.built}",
            f"Message: {report.message}",
            "",
            f"Root Objective: {report.root_label or '(none)'}",
            f"Root Node ID: {report.root_node_id or '(none)'}",
            (
                "Available Workstream Inputs: "
                f"{report.available_input_count}/{report.total_workstream_count}"
            ),
            (
                "First Multi-Workstream Upward Preview Threshold: "
                + (
                    "REACHED"
                    if report.sufficient_for_first_multi_workstream_preview
                    else "NOT YET REACHED"
                )
            ),
            "",
            "WORKSTREAM INPUTS",
            "-----------------",
        ]
    )

    if not report.workstream_inputs:
        lines.append("- No immediate workstreams found.")

    for item in report.workstream_inputs:
        lines.append(
            f"- {item.workstream_label}: {item.status}"
        )

        if item.artifact_available:
            lines.append(f"  Artifact ID: {item.latest_artifact_id}")

            if item.latest_artifact_title:
                lines.append(f"  Artifact: {item.latest_artifact_title}")

            if item.integrated_summary:
                lines.append(f"  Summary: {item.integrated_summary}")

    lines.extend(
        [
            "",
            "QUESTION INTERRUPTION POLICY",
            "----------------------------",
            "Production workstream completion does not capture parent review questions.",
            "Attached workstream artifacts are preserved as higher-synthesis inputs.",
            "Maintenance / Collaboration remains available later for explicit use.",
            "",
            "BOUNDARY",
            "--------",
            "This report does not execute root synthesis yet.",
            "It proves the required workstream inputs are accumulating upward.",
        ]
    )

    if report.warning_flags:
        lines.extend(["", f"Warnings: {report.warning_flags}"])

    if report.blocking_flags:
        lines.extend(["", f"Blocking: {report.blocking_flags}"])

    return "\n".join(lines)

