from __future__ import annotations

import json
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkinter.scrolledtext import ScrolledText
from typing import Optional, Callable
from objective_integrity import (
    build_objective_integrity_snapshot,
    format_objective_field_summary,
)

from runtime_topology import (
    TOPOLOGY_LINK_TYPE_REFERENCE,
    TOPOLOGY_LINK_TYPE_SEQUENCE,
    build_runtime_topology_from_cycle,
    validate_runtime_topology,
    format_runtime_topology,
    format_runtime_topology_validation_result,
)

from objective_quality import (
    build_objective_quality_assessment,
    format_objective_quality_assessment,
)

from objective_tree import (
    ObjectiveTree,
    build_objective_tree_from_cycle,
    format_objective_tree,
    format_objective_tree_validation_result,
    validate_objective_tree,
)

from objective_tree_demo_templates import (
    build_default_novel_objective_tree,
    summarize_default_novel_objective_tree,
)

from objective_tree_roles import (
    get_objective_tree_role_metadata_contract,
    infer_objective_structural_role,
)

from objective_tree_preview import (
    ObjectiveTreePreview,
    build_objective_tree_preview_from_decomposition_proposal,
    format_objective_tree_preview,
    validate_objective_tree_preview,
)

from objective_tree_inspector import (
    inspect_objective_tree_node,
    format_objective_tree_node_inspection_with_metadata_detail,
)

from objective_tree_visual_skeleton import (
    build_selected_path_visual_map,
    format_leaf_concept_display_notes,
    format_selected_path_operator_map,
    format_selected_path_visual_map,
    format_visual_band_overflow_notes,
)

from objective_tree_application import (
    ObjectiveTreePreviewApplicationResult,
    apply_objective_tree_preview_to_tree,
    format_objective_tree_preview_application_result,
)

from objective_tree_orchestration_linkage import (
    ObjectiveTreeOrchestrationLinkageResult,
    link_parent_orchestration_to_objective_tree,
    format_objective_tree_orchestration_linkage_result,
)

from objective_decomposer import (
    DecompositionDependencyRecord,
    DECOMPOSITION_DECISION_APPROVE,
    apply_decomposition_decision_to_tree,
    build_objective_decomposition_decision,
    build_objective_decomposition_proposal_from_cycle,
    format_approved_objective_tree_mutation,
    format_objective_decomposition_decision,
    format_objective_decomposition_proposal,
    format_decomposition_proposal_validation_result,
    validate_decomposition_proposal_model,
)

from objective_tree_subdecomposition import (
    SelectedObjectiveNodeDecompositionResult,
    request_selected_objective_node_decomposition,
    format_selected_objective_node_decomposition_result,
)

from ai_decomposition_adapter import (
    OllamaAIDecompositionClient,
    build_ai_decomposition_input_from_cycle,
    format_ai_decomposition_adapter_result,
    request_ai_decomposition_proposal,
)

from triad_registry import (
    build_triad_registry_from_cycle,
    validate_triad_registry,
    format_triad_registry_validation_result,
)

from hierarchy_reporting import (
    build_objective_node_progress_summary,
    build_parent_objective_rollup,
    format_objective_node_progress_summary,
    format_parent_objective_rollup,
)

from microcycle import build_demo_microcycle
from system_state import SystemController, build_demo_system_state
from selection import SelectionController
from workspace import build_workspace_view
from triad_workspace import build_triad_workspace_view
from interventions import InterventionLog
from agent_runtime import (
    build_operator_context_view,
    get_assignment_for_node,
)
from completion_layer import format_completion_decision_for_operator
from judgment_history import format_judgment_history_summary_for_operator
from judgment_observer import format_pairwise_judgment_observations_for_operator
from judgment_visual_signals import (
    build_node_judgment_visual_signals,
    build_triad_judgment_visual_signal,
    format_judgment_visual_signal_compact,
    format_judgment_visual_signals_compact,
)

from runtime_task import (
    OPERATOR_REVIEW_APPROVE,
    OPERATOR_REVIEW_BLOCK,
    OPERATOR_REVIEW_FOLLOW_UP,
    OPERATOR_REVIEW_REVISE,
    RUNTIME_TASK_STATE_COMPLETE,
    RUNTIME_TASK_STATE_REVIEW_PENDING,
    RuntimeTask,
    apply_operator_review_decision,
    create_runtime_task,
    format_runtime_task,
    format_runtime_task_validation_result,
    validate_runtime_task,
)
from runtime_execution_bridge import (
    RuntimeExecutionBridgeResult,
    execute_runtime_task_with_microcycle,
    format_runtime_execution_bridge_result,
)

from runtime_task_output_persistence import (
    DEFAULT_RUNTIME_TASK_OUTPUT_DIR,
    RuntimeTaskOutputSaveResult,
    format_runtime_task_output_save_result,
    save_accepted_runtime_task_output,
)

from parent_orchestration import (
    CHILD_ASSIGNMENT_STATUS_ACTIVE,
    CHILD_ASSIGNMENT_STATUS_BLOCKED,
    CHILD_ASSIGNMENT_STATUS_COMPLETE,
    CHILD_ASSIGNMENT_STATUS_PROPOSED,
    CHILD_ASSIGNMENT_STATUS_READY,
    CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
    ChildWorkAssignment,
    ParentOrchestrationRollup,
    ParentOrchestrationUnit,
    add_child_work_assignment,
    build_parent_orchestration_rollup,
    create_parent_orchestration_unit,
    format_parent_orchestration_rollup,
    format_parent_orchestration_unit,
    format_parent_orchestration_validation_result,
    get_child_assignment,
    validate_parent_orchestration_unit,
)
from parent_orchestration_bridge import (
    ChildAssignmentRuntimeExecutionResult,
    build_runtime_task_from_child_assignment,
    complete_child_assignment_from_approved_runtime_task,
    execute_child_assignment_with_microcycle,
    format_child_assignment_runtime_execution_result,
)

from parent_context_carryforward import (
    build_family_scoped_child_context_packet,
    format_family_scoped_child_context_packet,
)
from parent_canon import (
    add_or_update_parent_canon_fact,
    add_parent_canon_open_question,
    build_parent_canon_context_block,
    format_parent_canon_state,
    get_parent_canon_state,
)
from parent_dependency import (
    ParentDependencyPlan,
    build_parent_dependency_plan,
    format_parent_dependency_plan,
    promote_dependency_ready_child_assignments,
    select_next_dependency_ready_child_assignment,
    set_child_assignment_dependencies,
)
from parent_synthesis import (
    ParentSynthesisRuntimeTaskBuildResult,
    attach_parent_synthesis_artifact_to_parent,
    build_parent_synthesis_bundle,
    build_runtime_task_from_parent_synthesis,
    format_parent_synthesis_bundle,
    format_parent_synthesis_runtime_task_build_result,
    is_parent_synthesis_runtime_task,
)
from decomposition_parent_bridge import (
    DecompositionParentApprovalResult,
    approve_decomposition_proposal_into_parent_assignments,
    format_decomposition_parent_approval_result,
)

from upward_synthesis import (
    ParentSynthesisReviewItemRegenerationFeedback,
    build_regeneration_feedback_from_review_item,
    first_revision_requested_review_item_for_child,
    format_parent_synthesis_review_item_regeneration_feedback,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED,
    PARENT_SYNTHESIS_REBUILD_FROM_REVISED_OUTPUTS_VERSION,
    PARENT_SYNTHESIS_REBUILD_METADATA_KEY,
    ParentSynthesisRebuildResult,
    build_parent_synthesis_rebuild_result,
    format_parent_synthesis_rebuild_result,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
    CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED,
    CHILD_OUTPUT_REVIEW_ACCEPTANCE_VERSION,
    CHILD_OUTPUT_SOURCE_CONTRACT_VERSION,
    CHILD_OUTPUT_SOURCE_METADATA_KEY,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY,
    CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_VERSION,
    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY,
    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION,
    PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY,
    PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY,
    PARENT_SYNTHESIS_READINESS_GATE_VERSION,
    PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_REGENERATION_FEEDBACK_METADATA_KEY,
    PARENT_SYNTHESIS_REVIEW_TO_REGENERATION_BRIDGE_VERSION,
    ParentSynthesisArtifact,
    ParentSynthesisArtifactAttachmentResult,
    ParentSynthesisPacket,
    ParentSynthesisReadinessGateResult,
    ParentSynthesisReviewCaptureResult,
    ChildOutputSource,
    ChildOutputUpwardSourceBridgeResult,
    UPWARD_COMPLETENESS_PARENT_READY,
    UPWARD_COMPLETENESS_PARTIAL,
    UPWARD_OUTPUT_SOURCE_METADATA_KEY,
    accept_child_output_source_for_upward_synthesis,
    attach_parent_synthesis_artifact_to_objective_node,
    build_child_output_source_from_generated_content,
    build_parent_synthesis_artifact_from_packet,
    build_parent_synthesis_packet_for_selected_node,
    build_parent_synthesis_review_items_from_artifact,
    build_upward_output_packet_from_child_summary,
    capture_parent_synthesis_review_items_on_attached_artifact,
    evaluate_parent_synthesis_readiness_gate,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
    PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
    PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
    first_parent_synthesis_review_item_id_with_status,
    format_parent_synthesis_review_status_summary,
    update_parent_synthesis_review_capture_item_status,
    ChildOutputPromptContext,
    build_child_output_prompt_context,
    format_child_output_generation_prompt_from_context,
    CHILD_OUTPUT_QUALITY_METADATA_KEY,
    CHILD_OUTPUT_QUALITY_VALIDATION_VERSION,
    CHILD_OUTPUT_REGENERATION_METADATA_KEY,
    CHILD_OUTPUT_REGENERATION_WITH_NOTES_VERSION,
    child_output_source_with_regeneration_metadata,
    format_child_output_regeneration_metadata,
    format_child_output_regeneration_prompt_from_context,
    ChildOutputQualityValidationResult,
    child_output_source_with_quality_validation_metadata,
    format_child_output_quality_validation_result,
    validate_child_output_quality,
    format_child_output_prompt_context,
    format_child_output_source_summary,
    format_child_output_upward_source_bridge_result,
    format_parent_synthesis_artifact_attachment_result,
    format_parent_synthesis_artifact_preview,
    format_parent_synthesis_packet_preview,
    format_parent_synthesis_readiness_gate_result,
    format_parent_synthesis_review_capture_result,
    reject_child_output_source_for_upward_synthesis,
    validate_child_output_source,
    validate_parent_synthesis_artifact,
    validate_parent_synthesis_packet,
    write_child_output_source_to_upward_source_metadata,
)
from collaboration_context import (
    SelectedNodeCollaborationContextPackage,
    build_selected_node_collaboration_context_package,
    format_selected_node_collaboration_context_package,
)

from collaboration_ai import (
    GroundedNodeAICollaborationTurnResult,
    format_grounded_node_ai_collaboration_turn,
    request_grounded_node_ai_collaboration_turn,
)

from collaboration_conversation import (
    NodeCollaborationThread,
    append_ai_result_to_thread,
    append_operator_message_to_thread,
    build_node_collaboration_thread,
    build_node_collaboration_thread_key,
    format_node_collaboration_compact_header,
    format_node_collaboration_thread,
    provider_history_from_thread,
)

from collaboration_guidance import (
    ConversationGuidanceCaptureResult,
    capture_approved_guidance_from_conversation,
    format_conversation_guidance_capture_result,
)
from collaboration_consumption import (
    ApprovedGuidanceConsumptionPreview,
    build_approved_guidance_consumption_preview,
    format_approved_guidance_consumption_preview,
)
from collaboration_production_context import (
    AppliedGuidanceProductionContext,
    build_applied_guidance_production_context,
    format_applied_guidance_production_context,
)
from synthesis_question_calibration import (
    SynthesisQuestionCalibrationReport,
    build_synthesis_question_calibration_report,
    format_synthesis_question_calibration_report,
    format_synthesis_question_calibration_summary_line,
)
from higher_synthesis_readiness import (
    HigherSynthesisReadinessReport,
    build_higher_synthesis_readiness_report,
    format_higher_synthesis_readiness_report,
    format_higher_synthesis_readiness_summary_line,
)
from higher_synthesis import (
    HigherSynthesisPacket,
    HigherSynthesisRootDraftPreview,
    build_higher_synthesis_packet_from_tree,
    build_higher_synthesis_root_draft_preview_from_packet,
    format_higher_synthesis_packet,
    format_higher_synthesis_root_draft_preview,
)
from higher_synthesis_generation import (
    HigherSynthesisGenerationResult,
    format_higher_synthesis_generation_result,
    generate_higher_synthesis_root_draft_from_packet,
)
from higher_synthesis_attachment import (
    HigherSynthesisRootDraftAttachmentResult,
    attach_higher_synthesis_root_draft_to_objective_node,
    format_higher_synthesis_root_draft_attachment_result,
)
# ============================================================
# PROJECT CRANKSHAFT V5.2.1
# MAIN UI MODE SYSTEM
# ============================================================
#
# Purpose:
# - Introduce a clear top-level UI mode structure.
# - Make ObjectiveTree Mode the default operator surface.
# - Preserve Runtime/Triad and Diagnostics surfaces without deleting tools.
#
# Boundary:
# - Does not rebuild ObjectiveTree Mode layout yet.
# - Does not remove legacy tools.
# - Does not mutate ObjectiveTree.
# - Does not mutate RuntimeTopology.
# - Does not create RuntimeTasks.
# - Does not execute work.
# - Does not add multi-triad runtime.

UI_MODE_OBJECTIVE_TREE = "objective_tree"
UI_MODE_RUNTIME_TRIAD = "runtime_triad"
UI_MODE_DIAGNOSTICS = "diagnostics"

DEFAULT_UI_MODE = UI_MODE_OBJECTIVE_TREE

CRANKSHAFT_UI_VERSION_LABEL = "V5.2"
CRANKSHAFT_UI_WINDOW_TITLE = (
    "Project Crankshaft V5.2 - ObjectiveTree Main UI"
)
CRANKSHAFT_UI_HEADER_TITLE = (
    "Project Crankshaft V5.2 — ObjectiveTree Main UI"
)
CRANKSHAFT_UI_HEADER_SUBTITLE = (
    "ObjectiveTree-first workflow surface with Runtime/Triad and Diagnostics modes available."
)

_ALLOWED_UI_MODES = {
    UI_MODE_OBJECTIVE_TREE,
    UI_MODE_RUNTIME_TRIAD,
    UI_MODE_DIAGNOSTICS,
}

_UI_MODE_LABELS = {
    UI_MODE_OBJECTIVE_TREE: "ObjectiveTree Mode",
    UI_MODE_RUNTIME_TRIAD: "Runtime / Triad Mode",
    UI_MODE_DIAGNOSTICS: "Diagnostics Mode",
}

_UI_MODE_DESCRIPTIONS = {
    UI_MODE_OBJECTIVE_TREE: (
        "Default V5.2 operator surface for ObjectiveTree workflow, selected "
        "objective details, proposal/tree actions, and workflow state."
    ),
    UI_MODE_RUNTIME_TRIAD: (
        "Legacy/runtime testing surface for triad map, scoped runtime tasks, "
        "checkpoint review, and live single-triad execution tools."
    ),
    UI_MODE_DIAGNOSTICS: (
        "Developer/diagnostic surface for raw inspectors, Judgment diagnostics, "
        "metadata dumps, logs, and backend evidence."
    ),
}

class CrankshaftUIShell:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(CRANKSHAFT_UI_WINDOW_TITLE)
        self.root.geometry("1650x980")
        self.root.minsize(1380, 860)

        self.cycle = build_demo_microcycle()
        self.system_state = build_demo_system_state()
        self.controller = SystemController(self.system_state)
        self.selection = SelectionController()
        self.intervention_log = InterventionLog()
        self.maintenance_session_id: Optional[str] = None

        self.selection_mode = "node"
        self.drawer_lines: list[str] = []
        self.runtime_task_active = False
        self.runtime_stage_delay_seconds = 0.20

        self.run_button: Optional[ttk.Button] = None
        self.request_maintenance_button: Optional[ttk.Button] = None
        self.resume_button: Optional[ttk.Button] = None
        self.step_button: Optional[ttk.Button] = None
        self.refresh_button: Optional[ttk.Button] = None

        self.status_var = tk.StringVar(value="Ready.")
        self.selected_target_var = tk.StringVar(value="Target: Agent A")
        self.runtime_var = tk.StringVar(value="")
        self.stage_var = tk.StringVar(value="")
        self.cycle_var = tk.StringVar(value="")
        self.drawer_target_var = tk.StringVar(value="Target: Agent A")
        self.task_var = tk.StringVar(value="Task: none")

        # V5.2.1 main UI mode system.
        # ObjectiveTree Mode is now the default operating posture.
        # This is UI state only; it does not change runtime behavior.
        self.current_ui_mode = DEFAULT_UI_MODE
        self.ui_mode_var = tk.StringVar(
            value=f"Mode: {_UI_MODE_LABELS[DEFAULT_UI_MODE]}"
        )
        self.ui_mode_description_var = tk.StringVar(
            value=_UI_MODE_DESCRIPTIONS[DEFAULT_UI_MODE]
)

        self.map_canvas: Optional[tk.Canvas] = None
        self.objective_tree_main_view_text: Optional[ScrolledText] = None
        self.objective_tree_visual_skeleton_text: Optional[ScrolledText] = None
        self.objective_tree_visual_debug_text: Optional[ScrolledText] = None
        self.objective_tree_visual_skeleton_node_tag_map: dict[str, str] = {}

        # V5.6.7 actual Tk card surface prototype.
        self.objective_tree_card_map_canvas: Optional[tk.Canvas] = None
        self.objective_tree_card_map_frame: Optional[tk.Frame] = None
        self.objective_tree_card_map_window: Optional[int] = None
        self.objective_tree_card_map_node_widgets: dict[str, tk.Widget] = {}
        self.objective_tree_main_view_node_tag_map: dict[str, str] = {}
        self.objective_tree_selected_detail_text: Optional[ScrolledText] = None
        self.objective_tree_workflow_state_text: Optional[ScrolledText] = None
        self.objective_tree_main_view_scroll_target_node_id: Optional[str] = None

        self.objective_tree_center_notebook: Optional[ttk.Notebook] = None
        self.objective_tree_right_notebook: Optional[ttk.Notebook] = None

        # V5.11.1 Review Item Dashboard / Center Map Entry.
        #
        # Right-side Review / Collaboration panel:
        # - shows captured parent synthesis review items
        # - starts the future human/AI collaboration surface
        # - does not answer, resolve, regenerate, or route items yet
        self.objective_tree_review_collaboration_tab: Optional[ttk.Frame] = None
        self.objective_tree_review_collaboration_text: Optional[ScrolledText] = None
        self.objective_tree_review_collaboration_selected_item_id: Optional[str] = None
        self.objective_tree_review_collaboration_message = (
            "No review item selected."
        )

        self.artifact_text: Optional[ScrolledText] = None
        self.inspector_text: Optional[ScrolledText] = None
        self.drawer_text: Optional[ScrolledText] = None
        self.command_entry: Optional[ttk.Entry] = None

        # V5.12.1 Collaboration Workspace Reclamation.
        #
        # Default operator view keeps only a compact last-action/status bar.
        # Full command/report history remains accessible as a developer/
        # diagnostic fallback rather than occupying primary workspace height.
        self.command_report_history_window: Optional[tk.Toplevel] = None
        self.command_report_history_text: Optional[ScrolledText] = None

        self.judgment_diagnostics_window: Optional[tk.Toplevel] = None
        self.judgment_diagnostics_text: Optional[ScrolledText] = None

        self.objective_hierarchy_window: Optional[tk.Toplevel] = None
        self.objective_hierarchy_text: Optional[ScrolledText] = None

        # V4.13.1 / V4.13.2 ObjectiveTree Inspector UI state.
        #
        # V4.13.1:
        # - read-only inspector window
        #
        # V4.13.2:
        # - UI holds an ObjectiveTree state snapshot
        # - UI tracks selected_objective_node_id separately from map/runtime selection
        # - inspector follows selected node when valid
        #
        # Boundary:
        # - no manual tree editing
        # - no ParentOrchestrationUnit creation
        # - no RuntimeTask creation
        # - no RuntimeTopology mutation
        # - no execution
        # - no map redraw
        self.objective_tree_inspector_window: Optional[tk.Toplevel] = None
        self.legacy_tools_window: Optional[tk.Toplevel] = None
        self.objective_tree_inspector_text: Optional[ScrolledText] = None
        self.objective_tree_state: Optional[ObjectiveTree] = None
        self.selected_objective_node_id: Optional[str] = None
        self.objective_tree_selection_message = (
            "No ObjectiveTree node selected. Inspector will use the root node."
        )

        # V4.13.3 proposal -> ObjectiveTree preview UI state.
        #
        # Preview only:
        # - built from current edited decomposition proposal
        # - targets selected/root ObjectiveTree node
        # - does not create ObjectiveTree nodes
        # - does not create ParentOrchestrationUnit / ChildWorkAssignments
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_objective_tree_preview: Optional[ObjectiveTreePreview] = None
        self.latest_objective_tree_preview_message = (
            "No ObjectiveTree preview built yet."
        )

        # V4.13.4 ObjectiveTree preview application UI state.
        #
        # Explicit operator action only:
        # - applies latest ObjectiveTreePreview to ObjectiveTree
        # - creates ObjectiveTree nodes only
        # - does not form parent assignments
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_objective_tree_application_result: Optional[
            ObjectiveTreePreviewApplicationResult
        ] = None
        self.latest_objective_tree_application_message = (
            "No ObjectiveTree preview application has been performed yet."
        )

        # V4.13.5 ObjectiveTree <-> ParentOrchestration linkage UI state.
        #
        # Explicit operator action only:
        # - links existing ObjectiveTree nodes to existing parent assignments
        # - does not create ObjectiveTree nodes
        # - does not create ParentOrchestrationUnit
        # - does not create ChildWorkAssignments
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_objective_tree_linkage_result: Optional[
            ObjectiveTreeOrchestrationLinkageResult
        ] = None
        self.latest_objective_tree_linkage_message = (
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet."
        )

        # V4.13.6 selected-node sub-decomposition UI state.
        #
        # Explicit operator action only:
        # - uses selected/root ObjectiveTree node as proposal source
        # - creates a decomposition proposal for immediate subchildren
        # - does not create ObjectiveTree nodes
        # - does not create ParentOrchestrationUnit
        # - does not create ChildWorkAssignments
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_selected_node_decomposition_result: Optional[
            SelectedObjectiveNodeDecompositionResult
        ] = None
        self.latest_selected_node_decomposition_message = (
            "No selected-node sub-decomposition proposal has been generated yet."
        )

        # V5.7.3 upward synthesis packet preview UI state.
        #
        # Preview only:
        # - builds a ParentSynthesisPacket for the selected ObjectiveTree node
        # - uses immediate child packet summaries
        # - does not run synthesis
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        # - does not attach artifacts
        # - does not mutate ObjectiveTree
        self.latest_parent_synthesis_packet: Optional[ParentSynthesisPacket] = None
        self.latest_parent_synthesis_packet_message = (
            "No parent synthesis packet has been built yet."
        )
        self.parent_synthesis_packet_preview_window: Optional[tk.Toplevel] = None
        self.parent_synthesis_packet_preview_text: Optional[ScrolledText] = None

        # V5.7.4 parent synthesis artifact draft state.
        #
        # Draft generation only:
        # - does not attach artifact to ObjectiveTree
        # - does not approve artifact
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_parent_synthesis_artifact: Optional[ParentSynthesisArtifact] = None
        self.latest_parent_synthesis_artifact_message = (
            "No parent synthesis artifact draft has been generated yet."
        )

        # V5.7.5 parent synthesis artifact attachment state.
        #
        # Operator-approved attachment only:
        # - attaches latest parent synthesis artifact to selected ObjectiveTree node metadata
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        # - does not create ObjectiveTree nodes
        # - does not attach to unrelated branches
        self.latest_parent_synthesis_artifact_attachment_result: Optional[
            ParentSynthesisArtifactAttachmentResult
        ] = None
        self.latest_parent_synthesis_artifact_attachment_message = (
            "No parent synthesis artifact has been attached yet."
        )

        # V5.7.6 human question / revision request capture state.
        #
        # Capture only:
        # - captures unresolved questions and revision requests from attached artifact
        # - does not answer questions
        # - does not start revision loops
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_parent_synthesis_review_capture_result: Optional[
            ParentSynthesisReviewCaptureResult
        ] = None
        self.latest_parent_synthesis_review_capture_message = (
            "No parent synthesis review items have been captured yet."
        )

        # V5.13.1 Synthesis Question Calibration Path.
        #
        # Read-only attention audit for the latest parent synthesis review
        # capture:
        # - traces which artifact/pass produced review items
        # - separates blocking/operator-required/optional attention
        # - permits a valid zero-question outcome
        # - does not generate questions or execute production work
        self.latest_synthesis_question_calibration_report: Optional[
            SynthesisQuestionCalibrationReport
        ] = None
        self.latest_synthesis_question_calibration_message = (
            "No synthesis question calibration report has been built yet."
        )

        # V5.12.3.1 Per-Parent Collaboration Issue Registry Foundation.
        #
        # V5.12.3 proved active-question visibility on the selected center-map
        # parent/workstream, but the older latest-only capture slot could retain
        # only one parent's questions at a time. This registry preserves the
        # most recent captured review set for each parent/workstream node.
        #
        # Compatibility:
        # - latest_parent_synthesis_review_capture_result remains the active
        #   capture used by the Review / Collaboration detail panel.
        # - this registry supplements that field for ObjectiveTree/map switching.
        self.objective_tree_collaboration_issue_registry: dict[str, object] = {}
        self.objective_tree_collaboration_issue_registry_message = (
            "No per-parent collaboration issue captures have been registered yet."
        )

        # V5.12.4 Selected-Node Collaboration Context Package.
        #
        # Read-only preview state for the future AI collaboration surface:
        # - builds grounding for the selected review question
        # - connects question -> inferred/target node -> parent artifact ->
        #   accepted child upward-source context where available
        # - does not call AI
        # - does not approve guidance
        # - does not mutate ObjectiveTree or review status
        self.latest_selected_node_collaboration_context_package: Optional[
            SelectedNodeCollaborationContextPackage
        ] = None
        self.latest_selected_node_collaboration_context_message = (
            "No selected-node collaboration context package has been built yet."
        )

        # V5.12.5 First Grounded Live AI Collaboration Panel.
        #
        # Response-only live AI state:
        # - asks about the currently selected review question
        # - uses the V5.12.4 grounded context package
        # - may reuse the configured callable Ollama provider seam
        # - does not approve or write durable guidance
        # - does not update review status, regenerate, rebuild, or resume work
        self.collaboration_response_provider: Optional[
            Callable[[str, dict], str]
        ] = None
        self.latest_grounded_node_ai_collaboration_turn: Optional[
            GroundedNodeAICollaborationTurnResult
        ] = None
        self.latest_grounded_node_ai_collaboration_message = (
            "No grounded node AI collaboration turn has been requested yet."
        )
        self.objective_tree_collaboration_query_var: Optional[tk.StringVar] = None
        self.objective_tree_collaboration_query_entry: Optional[ttk.Entry] = None

        # V5.12.6 Node Collaboration Conversation Surface.
        #
        # Primary product-facing collaboration UI:
        # - gives one selected review issue a ChatGPT-like conversation surface
        # - stores conversation history separately per issue
        # - reuses V5.12.4 grounding and V5.12.5 response-only live AI turns
        # - keeps V5.11 lifecycle/regeneration controls in legacy fallback view
        # - does not approve guidance or mutate production state
        self.objective_tree_node_chat_tab: Optional[ttk.Frame] = None
        self.objective_tree_node_chat_text: Optional[ScrolledText] = None
        self.objective_tree_node_chat_query_var: Optional[tk.StringVar] = None
        self.objective_tree_node_chat_query_entry: Optional[ttk.Entry] = None
        self.node_collaboration_threads: dict[str, NodeCollaborationThread] = {}
        self.active_node_collaboration_thread_key = ""
        self.node_collaboration_conversation_message = (
            "No node-grounded collaboration conversation has started yet."
        )

        # V5.12.7 Conversation-to-Guidance Capture.
        #
        # Explicit operator-approved decision state:
        # - converts a discussed Node Chat issue into durable guidance
        # - stores guidance separately per issue/thread
        # - reuses the V5.12.2 maintenance/collaboration contract
        # - does not yet change visible review-item/map status
        # - does not regenerate, rebuild, or resume production
        self.node_collaboration_guidance_registry: dict[
            str, ConversationGuidanceCaptureResult
        ] = {}
        self.latest_node_collaboration_guidance_capture_result: Optional[
            ConversationGuidanceCaptureResult
        ] = None
        self.latest_node_collaboration_guidance_message = (
            "No approved Node Chat guidance has been captured yet."
        )
        self.objective_tree_node_chat_guidance_var: Optional[tk.StringVar] = None
        self.objective_tree_node_chat_guidance_entry: Optional[ttk.Entry] = None

        # V5.12.8 Approved Guidance Addressed-Issue Integration.
        #
        # Operator-facing completion of the Node Chat guidance loop:
        # - approved guidance automatically resolves its originating visible issue
        # - active node/workstream question counts update through existing review status
        # - Node Chat advances to the next still-open issue when available
        # - failed/rejected approval attempts are displayed clearly in Node Chat
        # - no visible reconcile-origin chore
        # - no regeneration, rebuild, upward write, or cycle resume
        self.node_collaboration_guidance_action_message = ""

        # V5.12.9 Approved Guidance Consumption Preview.
        #
        # Read-only bridge from handled collaboration decisions toward future
        # production consumption:
        # - builds a preview packet immediately after guidance is applied
        # - remains visible after the addressed issue leaves active navigation
        # - proves future target node/workstream/provenance routing
        # - does not regenerate, rebuild, write upward, or resume cycles
        self.approved_guidance_consumption_preview_registry: dict[
            str, ApprovedGuidanceConsumptionPreview
        ] = {}
        self.latest_approved_guidance_consumption_preview: Optional[
            ApprovedGuidanceConsumptionPreview
        ] = None
        self.latest_approved_guidance_consumption_preview_message = (
            "No applied guidance consumption preview has been built yet."
        )

        # V5.13.2 Applied Guidance Consumption Contract.
        #
        # Production-context availability only:
        # - converts applied-guidance preview into validated future input
        # - preserves exact node/workstream/provenance scope
        # - stores multiple available guidance contexts by target node
        # - does not consume guidance or execute production work
        self.applied_guidance_production_context_registry: dict[
            str, list[AppliedGuidanceProductionContext]
        ] = {}
        self.latest_applied_guidance_production_context: Optional[
            AppliedGuidanceProductionContext
        ] = None
        self.latest_applied_guidance_production_context_message = (
            "No applied-guidance production context has been built yet."
        )

        # V5.13.3 Zero-Interruption Multi-Workstream Production Foundation.
        #
        # Production-readiness visibility only:
        # - reads already-attached workstream parent artifacts
        # - shows which workstreams are preserved for higher synthesis
        # - does not capture questions
        # - does not run root synthesis yet
        self.latest_higher_synthesis_readiness_report: Optional[
            HigherSynthesisReadinessReport
        ] = None
        self.latest_higher_synthesis_readiness_message = (
            "No workstream parent artifacts have been preserved for higher synthesis yet."
        )

        # V5.13.6 Higher Synthesis UI Visibility.
        #
        # Display/preview only:
        # - builds the current higher synthesis packet from preserved
        #   workstream artifacts
        # - builds the deterministic root draft preview from that packet
        # - exposes the result through existing operator surfaces
        # - does not call AI, attach artifacts, capture questions, or mutate tree structure
        self.latest_higher_synthesis_packet: Optional[
            HigherSynthesisPacket
        ] = None
        self.latest_higher_synthesis_root_draft_preview: Optional[
            HigherSynthesisRootDraftPreview
        ] = None
        self.latest_higher_synthesis_root_preview_message = (
            "No higher-level root draft preview has been built yet."
        )
        # V5.13.8 Higher Root Generation Operator Bridge.
        #
        # Operator/provider bridge only:
        # - builds the current higher synthesis packet from preserved workstream artifacts
        # - calls a configured provider when one is available
        # - stores a generated higher/root draft candidate for review
        # - does not attach, approve, mutate ObjectiveTree, capture questions, or resume cycle mode
        self.latest_higher_synthesis_generation_result: Optional[
            HigherSynthesisGenerationResult
        ] = None
        self.latest_higher_synthesis_generation_message = (
            "No provider-generated higher/root draft candidate has been created yet."
        )
        # V5.13.9 Higher Root Candidate Attachment Contract.
        #
        # Operator-approved metadata attachment only:
        # - attaches the latest generated higher/root draft candidate to the
        #   existing root ObjectiveTree node
        # - preserves provider/source packet/workstream provenance
        # - does not generate content, capture questions, mutate structure,
        #   create RuntimeTasks, or resume cycle mode
        self.latest_higher_synthesis_root_draft_attachment_result: Optional[
            HigherSynthesisRootDraftAttachmentResult
        ] = None
        self.latest_higher_synthesis_root_draft_attachment_message = (
            "No generated higher/root draft candidate has been attached yet."
        )
        # V5.13.13 First Visible Generated Root Artifact.
        #
        # Visibility only:
        # - opens a readable preview window for the generated higher/root draft
        # - shows the generated root artifact text and attachment status
        # - does not call AI by itself
        # - does not attach artifacts by itself
        # - does not mutate ObjectiveTree structure
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.higher_root_artifact_window: Optional[tk.Toplevel] = None
        self.higher_root_artifact_text: Optional[ScrolledText] = None
        self.latest_visible_higher_root_artifact_message = (
            "No visible generated higher/root artifact has been opened yet."
        )
        # V5.9.5 review item status model state.
        #
        # Status only:
        # - lets operator mark captured review items resolved/deferred/ignored/revision_requested
        # - does not answer questions
        # - does not regenerate output
        # - does not start revision loops
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_parent_synthesis_review_status_message = (
            "No parent synthesis review item status update has been performed yet."
        )

        # V5.9.6 review-to-regeneration bridge state.
        #
        # Bridge only:
        # - converts a revision-requested review item into operator regeneration notes
        # - requires operator-selected child node
        # - does not regenerate automatically
        # - does not write upward-source metadata
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_review_item_regeneration_feedback: Optional[
            ParentSynthesisReviewItemRegenerationFeedback
        ] = None
        self.latest_review_item_regeneration_feedback_message = (
            "No review item has been converted into child-output regeneration feedback yet."
        )

        # V5.8.2 selected child output generation state.
        #
        # Generation only:
        # - asks a configured provider to generate child-specific content
        # - stores generated output as latest_child_output_source
        # - does not accept the output yet
        # - does not write upward source metadata yet
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.child_output_generation_provider: Optional[
            Callable[[str, dict], str]
        ] = None
        self.latest_child_output_source: Optional[ChildOutputSource] = None
        self.latest_child_output_generation_message = (
            "No child output has been generated yet."
        )
        self.latest_child_output_generation_raw_text = ""

        # V5.9.1 / V5.9.2 child output prompt context state.
        #
        # Context only:
        # - records the latest prompt context used for child output generation
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_child_output_prompt_context: Optional[
            ChildOutputPromptContext
        ] = None

        # V5.9.3 child output quality validation state.
        #
        # Validation only:
        # - evaluates generated child output before operator acceptance
        # - surfaces blocking/warning flags to the operator
        # - does not regenerate output yet
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_child_output_quality_validation_result: Optional[
            ChildOutputQualityValidationResult
        ] = None
        self.latest_child_output_quality_validation_message = (
            "No child output quality validation has been performed yet."
        )

        # V5.9.4 regeneration with operator notes state.
        #
        # Regeneration only:
        # - stores operator notes for selected child output regeneration
        # - regenerated output remains generated/unaccepted
        # - does not write upward-source metadata
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_child_output_regeneration_operator_notes = ""
        self.latest_child_output_regeneration_message = (
            "No child output regeneration has been requested yet."
        )
        self.latest_child_output_regeneration_count = 0

        # V5.8.3 child output review / acceptance UI state.
        #
        # Review only:
        # - lets operator inspect generated child output
        # - can mark latest generated child output accepted or rejected
        # - does not write upward source metadata yet
        # - does not mutate ObjectiveTree
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_child_output_review_message = (
            "No child output has been reviewed yet."
        )
        self.child_output_review_window: Optional[tk.Toplevel] = None
        self.child_output_review_text: Optional[ScrolledText] = None

        # V5.8.4 accepted output -> upward source bridge state.
        #
        # Bridge only:
        # - writes accepted child output into selected child ObjectiveTree node metadata
        # - writes V5.7-compatible upward source metadata
        # - does not synthesize parent output
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        # - does not create ObjectiveTree nodes
        self.latest_child_output_upward_source_bridge_result: Optional[
            ChildOutputUpwardSourceBridgeResult
        ] = None
        self.latest_child_output_upward_source_bridge_message = (
            "No accepted child output has been bridged into upward-source metadata yet."
        )

        # V5.8.5 parent synthesis readiness gate state.
        #
        # Readiness only:
        # - evaluates whether every immediate child under selected parent/workstream
        #   has accepted child output bridged into upward-source metadata
        # - does not synthesize parent output
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        # - does not create ObjectiveTree nodes
        self.latest_parent_synthesis_readiness_result: Optional[
            ParentSynthesisReadinessGateResult
        ] = None
        self.latest_parent_synthesis_readiness_message = (
            "Parent synthesis readiness has not been evaluated yet."
        )

        # V5.8.6 readiness-gated accepted-output parent synthesis draft state.
        #
        # Draft only:
        # - requires parent synthesis readiness gate to pass
        # - builds parent packet from accepted child upward sources
        # - generates draft parent synthesis artifact
        # - does not attach parent artifact
        # - does not capture review items
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        self.latest_accepted_output_parent_synthesis_message = (
            "No readiness-gated accepted-output parent synthesis draft has been built yet."
        )

        # V5.9.7 parent synthesis rebuild from revised accepted outputs state.
        #
        # Rebuild only:
        # - rebuilds readiness and parent draft from current accepted upward sources
        # - does not attach the rebuilt artifact automatically
        # - does not capture review items automatically
        # - does not create RuntimeTasks
        # - does not mutate RuntimeTopology
        # - does not create ObjectiveTree nodes
        self.latest_parent_synthesis_rebuild_result: Optional[
            ParentSynthesisRebuildResult
        ] = None
        self.latest_parent_synthesis_rebuild_message = (
            "No parent synthesis rebuild from revised outputs has been performed yet."
        )
        self.latest_parent_synthesis_rebuild_count = 0

        # V5.11.9 review-driven parent rebuild provenance state.
        #
        # Rebuild clears the prior artifact's captured-review state because that
        # capture belongs to the old draft. This lightweight provenance snapshot
        # preserves which selected review item caused the rebuilt parent draft
        # so a later reconciliation slice can explicitly resolve or supersede it.
        self.latest_review_driven_parent_rebuild_origin_item = None
        self.latest_review_driven_parent_rebuild_message = (
            "No parent rebuild has been launched from a targeted review revision yet."
        )

        self.runtime_topology_window: Optional[tk.Toplevel] = None
        self.runtime_topology_text: Optional[ScrolledText] = None

        self.runtime_task_window: Optional[tk.Toplevel] = None
        self.runtime_task_text: Optional[ScrolledText] = None
        self.runtime_tasks: list[RuntimeTask] = []
        self.active_runtime_task: Optional[RuntimeTask] = None
        self.latest_runtime_bridge_result: Optional[RuntimeExecutionBridgeResult] = None

        self.runtime_task_output_dir = DEFAULT_RUNTIME_TASK_OUTPUT_DIR
        self.latest_runtime_task_output_save_result: Optional[RuntimeTaskOutputSaveResult] = None

        self.parent_orchestration_window: Optional[tk.Toplevel] = None
        self.parent_orchestration_text: Optional[ScrolledText] = None
        self.parent_orchestration_unit: Optional[ParentOrchestrationUnit] = None
        self.selected_child_assignment_ref: Optional[str] = None
        self.latest_parent_rollup: Optional[ParentOrchestrationRollup] = None
        self.latest_child_execution_result: Optional[ChildAssignmentRuntimeExecutionResult] = None

        self.latest_parent_dependency_plan: Optional[ParentDependencyPlan] = None
        self.latest_parent_synthesis_task_build_result: Optional[
            ParentSynthesisRuntimeTaskBuildResult
        ] = None

        self.decomposition_proposal_window: Optional[tk.Toplevel] = None
        self.decomposition_proposal_text: Optional[ScrolledText] = None
        self.decomposition_proposal_editor_canvas: Optional[tk.Canvas] = None
        self.decomposition_proposal_editor_frame: Optional[ttk.Frame] = None
        self.decomposition_child_editor_widgets: dict[str, dict[str, object]] = {}
        self.latest_decomposition_proposal = None
        self.latest_decomposition_proposal_validation = None

        # V4.11.14 AI decomposition UI wiring.
        #
        # Default posture:
        # - AI adapter path is available.
        # - No live provider is configured by default.
        # - If no provider exists, the UI uses deterministic fallback visibly.
        # - Tests can inject a fake provider through this field.
        self.ai_decomposition_response_provider: Optional[
            Callable[[str, dict], str]
        ] = None
        self.ai_decomposition_allow_deterministic_fallback = True
        self.latest_ai_decomposition_adapter_result = None
        self.latest_decomposition_proposal_source = "none"
        self.latest_decomposition_proposal_source_message = (
            "No decomposition proposal generated yet."
        )

        # V4.11.16 proposal source/history clarity.
        #
        # This is UI/operator visibility only. It does not change proposal
        # generation, parent assignment formation, RuntimeTasks, ObjectiveTree,
        # or RuntimeTopology.
        self.decomposition_proposal_source_text: Optional[ScrolledText] = None
        self.decomposition_proposal_source_history: list[dict[str, str]] = []

        self.latest_decomposition_parent_approval_result: Optional[
            DecompositionParentApprovalResult
        ] = None

        self.objective_tree_state = None
        self.runtime_topology_state = None

        self.node_canvas_refs: dict[str, tuple[int, int]] = {}
        self.selection.select_node("node_a")

        self._configure_styles()
        self._build_ui()
        self._reset_manual_structure_state_from_cycle()
        self.refresh_views("UI shell initialized.")

    def load_demo_novel_objective_tree(self) -> None:
        """
        V5.5.3 Default Multi-Level Novel Template Loader.

        Explicit operator/demo action:
        - loads a known four-level ObjectiveTree template
        - selects the root node
        - refreshes visible ObjectiveTree/operator-map surfaces

        Boundary:
        - does not run AI
        - does not create ParentOrchestrationUnit
        - does not create ChildWorkAssignment
        - does not create RuntimeTask
        - does not mutate RuntimeTopology
        - does not execute work
        - does not route via Judgment
        - does not add leaf execution semantics
        """

        tree = build_default_novel_objective_tree()
        summary = summarize_default_novel_objective_tree(tree)

        selected_node_id = tree.root_objective_node_id

        set_state = getattr(self, "set_objective_tree_state", None)

        if callable(set_state):
            set_state(
                tree,
                selected_objective_node_id=selected_node_id,
                message=(
                    "Loaded V5.5.3 demo novel ObjectiveTree template. "
                    f"Nodes={summary.total_node_count}; "
                    f"workstreams={summary.workstream_count}; "
                    f"child objectives={summary.child_objective_count}; "
                    f"leaf candidates={summary.leaf_candidate_count}."
                ),
            )
        else:
            self.objective_tree_state = tree
            self.selected_objective_node_id = selected_node_id
            self.objective_tree_selection_message = (
                "Loaded V5.5.3 demo novel ObjectiveTree template."
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(
                "Loaded V5.5.3 demo novel ObjectiveTree template "
                f"({summary.total_node_count} nodes)."
            )

        refresh_views = getattr(self, "refresh_views", None)

        if callable(refresh_views):
            refresh_views("Loaded V5.5.3 demo novel ObjectiveTree template.")

        return None

    # ============================================================
    # UI BUILD
    # ============================================================

    def _configure_styles(self) -> None:
        self.root.configure(bg="#11161d")

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        bg_main = "#11161d"
        bg_panel = "#1a212b"
        bg_panel_alt = "#202938"
        fg_main = "#e6edf3"
        fg_muted = "#aeb8c2"
        border = "#2a3441"
        button_bg = "#263242"
        button_active = "#314257"
        entry_bg = "#0f141a"

        style.configure(
            ".",
            background=bg_main,
            foreground=fg_main,
            fieldbackground=entry_bg,
        )

        style.configure("TFrame", background=bg_main)
        style.configure("TLabel", background=bg_main, foreground=fg_main)

        style.configure(
            "TLabelframe",
            background=bg_panel,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "TLabelframe.Label",
            background=bg_panel,
            foreground=fg_main,
        )

        style.configure(
            "TButton",
            background=button_bg,
            foreground=fg_main,
            bordercolor=border,
            focusthickness=1,
            focuscolor=border,
            padding=6,
        )
        style.map(
            "TButton",
            background=[("active", button_active), ("pressed", "#3b4d66")],
            foreground=[("disabled", "#7f8a96"), ("active", fg_main)],
        )

        style.configure("Dark.TFrame", background=bg_panel)
        style.configure("Dark.TLabel", background=bg_panel, foreground=fg_main)

        style.configure(
            "Dark.TLabelframe",
            background=bg_panel,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "Dark.TLabelframe.Label",
            background=bg_panel,
            foreground=fg_main,
        )

        style.configure(
            "DarkAlt.TLabelframe",
            background=bg_panel_alt,
            bordercolor=border,
            relief="solid",
        )
        style.configure(
            "DarkAlt.TLabelframe.Label",
            background=bg_panel_alt,
            foreground=fg_main,
        )

        style.configure(
            "Dark.TButton",
            background=button_bg,
            foreground=fg_main,
            bordercolor=border,
            padding=6,
        )
        style.map(
            "Dark.TButton",
            background=[("active", button_active), ("pressed", "#3b4d66")],
            foreground=[("disabled", "#7f8a96"), ("active", fg_main)],
        )

        style.configure(
            "Dark.TEntry",
            fieldbackground=entry_bg,
            foreground=fg_main,
            insertcolor=fg_main,
            bordercolor=border,
        )

        self.colors = {
            "bg_main": bg_main,
            "bg_panel": bg_panel,
            "bg_panel_alt": bg_panel_alt,
            "fg_main": fg_main,
            "fg_muted": fg_muted,
            "border": border,
            "button_bg": button_bg,
            "button_active": button_active,
            "entry_bg": entry_bg,
            "canvas_bg": "#08101c",
            "map_line": "#74839a",
            "active_ring": "#8dc6ff",
            "selected_ring": "#ffffff",
        }

    def _build_ui(self) -> None:
        """
        Build the main shell.

        V5.12.1 Collaboration Workspace Reclamation:
        - preserve the center ObjectiveTree/card-map as the main work surface
        - preserve the right Review / Collaboration area for the new grounded
          AI collaboration direction
        - remove the large command/report drawer and unused bottom input from
          the default operator view
        - keep a compact last-action/status bar visible
        - preserve full history/debug access through a secondary window

        Legacy note:
        - _build_mode_strip remains available as preserved legacy code.
        - _build_bottom_drawer remains available as preserved legacy code.
        - Default operator path no longer calls either one.

        Boundary:
        - layout/default visibility only
        - does not delete legacy/debug code
        - does not mutate ObjectiveTree
        - does not mutate RuntimeTopology
        - does not create RuntimeTasks
        - does not execute work
        - does not change V5.11 revision behavior
        """

        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=0)
        self.root.rowconfigure(2, weight=0)
        self.root.rowconfigure(3, weight=1)
        self.root.rowconfigure(4, weight=0)

        self._build_menu_strip()
        self._build_runtime_strip()

        show_legacy_mode_strip = False

        if show_legacy_mode_strip:
            # Legacy V5.2 call preserved as gated fallback:
            # self._build_mode_strip()
            self._build_mode_strip()

        self._build_main_body()

        # V5.12.1 primary operator surface:
        # status remains visible, while the old multi-line drawer/input bar is
        # demoted out of the default workspace.
        self._build_compact_last_action_bar()

    def _build_menu_strip(self) -> None:
        """
        V4.7 real menu bar.

        Replaces the old fake File/Edit/View/Runtime/System/Tools labels with
        actual tkinter menus. This is the first UI control-surface cleanup pass.
        """

        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(
            label="New Objective / Job...",
            command=self.open_new_objective_dialog,
        )
        file_menu.add_command(
            label="Load Demo Novel ObjectiveTree",
            command=self.load_demo_novel_objective_tree,
        )
        file_menu.add_command(
            label="Propose Child Assignments...",
            command=self.build_decomposition_proposal_for_current_job,
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Open Project...",
            command=lambda: self._show_placeholder(
                "Open Project",
                "Project file loading is not implemented yet.",
            ),
        )
        file_menu.add_command(
            label="Save Project...",
            command=lambda: self._show_placeholder(
                "Save Project",
                "Project file saving is not implemented yet.",
            ),
        )
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(
            label="Edit Selected...",
            command=lambda: self._show_placeholder(
                "Edit Selected",
                "Selected-object editing is not implemented yet.",
            ),
        )
        menu_bar.add_cascade(label="Edit", menu=edit_menu)

        view_menu = tk.Menu(menu_bar, tearoff=0)
        view_menu.add_command(
            label="Objective Hierarchy",
            command=self.open_objective_hierarchy_window,
        )
        view_menu.add_command(
            label="ObjectiveTree Inspector",
            command=self.open_objective_tree_inspector_window,
        )
        view_menu.add_command(
            label="Decomposition Proposal",
            command=self.open_decomposition_proposal_window,
        )
        view_menu.add_command(
            label="Runtime Task / Checkpoint",
            command=self.open_runtime_task_window,
        )
        view_menu.add_command(
            label="Parent Orchestration",
            command=self.open_parent_orchestration_window,
        )
        view_menu.add_command(
            label="Reset Manual Runtime Topology From Current Cycle",
            command=self.reset_manual_runtime_topology_from_menu,
        )
        view_menu.add_command(
            label="Judgment Diagnostics",
            command=self.open_judgment_diagnostics_window,
        )
        view_menu.add_command(
            label="Command / Report History (Developer)",
            command=self.open_command_report_history_window,
        )
        view_menu.add_separator()
        view_menu.add_command(
            label="Refresh View",
            command=lambda: self.refresh_views("Manual refresh from View menu."),
        )
        menu_bar.add_cascade(label="View", menu=view_menu)

        runtime_menu = tk.Menu(menu_bar, tearoff=0)
        runtime_menu.add_command(label="Run", command=self.run_full_cycle)
        runtime_menu.add_command(label="Step", command=self.step_once)
        runtime_menu.add_command(label="Resume", command=self.resume_system)
        runtime_menu.add_separator()
        runtime_menu.add_command(
            label="New Scoped Runtime Task...",
            command=self.open_new_scoped_runtime_task_dialog,
        )
        runtime_menu.add_command(
            label="Open Runtime Task / Checkpoint",
            command=self.open_runtime_task_window,
        )
        runtime_menu.add_command(
            label="Run Active Scoped Task",
            command=self.run_active_scoped_runtime_task,
        )
        runtime_menu.add_separator()
        runtime_menu.add_command(
            label="Approve Active Scoped Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_APPROVE),
        )
        runtime_menu.add_command(
            label="Save Accepted Scoped Task Output",
            command=self.save_active_runtime_task_output,
        )
        runtime_menu.add_command(
            label="Revise Active Scoped Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_REVISE),
        )
        runtime_menu.add_command(
            label="Block Active Scoped Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_BLOCK),
        )
        runtime_menu.add_separator()
        runtime_menu.add_command(
            label="Open Parent Orchestration",
            command=self.open_parent_orchestration_window,
        )
        runtime_menu.add_command(
            label="Create Demo Parent Orchestration",
            command=self.create_demo_parent_orchestration_unit,
        )
        runtime_menu.add_command(
            label="Run Selected Parent Child Assignment",
            command=self.run_selected_parent_child_assignment,
        )
        runtime_menu.add_command(
            label="Complete Parent Child From Approved Task",
            command=self.complete_selected_parent_child_from_approved_task,
        )
        runtime_menu.add_command(
            label="Create Follow-Up From Active Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_FOLLOW_UP),
        )
        runtime_menu.add_separator()
        runtime_menu.add_command(
            label="Request Maintenance",
            command=self.request_maintenance,
        )
        menu_bar.add_cascade(label="Runtime", menu=runtime_menu)

        system_menu = tk.Menu(menu_bar, tearoff=0)
        system_menu.add_command(
            label="System Summary...",
            command=lambda: self._show_placeholder(
                "System Summary",
                "A dedicated system summary window is not implemented yet.",
            ),
        )
        menu_bar.add_cascade(label="System", menu=system_menu)

        tools_menu = tk.Menu(menu_bar, tearoff=0)
        tools_menu.add_command(
            label="Hierarchy Stabilization Snapshot",
            command=self.open_objective_hierarchy_window,
        )
        tools_menu.add_command(
            label="Raw Judgment Diagnostics",
            command=self.open_judgment_diagnostics_window,
        )
        tools_menu.add_separator()
        tools_menu.add_command(
            label="Configure Ollama AI Decomposition Provider...",
            command=self.open_ollama_ai_decomposition_provider_dialog,
        )
        tools_menu.add_command(
            label="Clear AI Decomposition Provider",
            command=self.clear_ai_decomposition_response_provider,
        )
        menu_bar.add_cascade(label="Tools", menu=tools_menu)

        self.root.config(menu=menu_bar)

        title_strip = ttk.Frame(self.root, padding=(10, 6), style="Dark.TFrame")
        title_strip.grid(row=0, column=0, sticky="ew")
        title_strip.columnconfigure(0, weight=1)
        title_strip.columnconfigure(1, weight=0)

        title_text_frame = ttk.Frame(title_strip, style="Dark.TFrame")
        title_text_frame.grid(row=0, column=0, sticky="w")
        title_text_frame.columnconfigure(0, weight=1)

        ttk.Label(
            title_text_frame,
            text=CRANKSHAFT_UI_HEADER_TITLE,
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            title_text_frame,
            text=CRANKSHAFT_UI_HEADER_SUBTITLE,
            style="Dark.TLabel",
            wraplength=920,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        ttk.Label(
            title_strip,
            text=f"Version: {CRANKSHAFT_UI_VERSION_LABEL}",
            style="Dark.TLabel",
        ).grid(row=0, column=1, sticky="e")

    def _build_runtime_strip(self) -> None:
        runtime_strip = ttk.LabelFrame(
            self.root,
            text="Runtime Belt",
            padding=8,
            style="Dark.TLabelframe",
        )
        runtime_strip.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))

        for col in range(5):
            runtime_strip.columnconfigure(col, weight=0)
        runtime_strip.columnconfigure(5, weight=1)

        button_frame = ttk.Frame(runtime_strip, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, columnspan=5, sticky="w")

        self.run_button = ttk.Button(
            button_frame, text="Run", command=self.run_full_cycle, style="Dark.TButton"
        )
        self.run_button.grid(row=0, column=0, padx=4, pady=2)

        self.request_maintenance_button = ttk.Button(
            button_frame,
            text="Request Maintenance",
            command=self.request_maintenance,
            style="Dark.TButton",
        )
        self.request_maintenance_button.grid(row=0, column=1, padx=4, pady=2)

        self.resume_button = ttk.Button(
            button_frame, text="Resume", command=self.resume_system, style="Dark.TButton"
        )
        self.resume_button.grid(row=0, column=2, padx=4, pady=2)

        self.step_button = ttk.Button(
            button_frame, text="Step", command=self.step_once, style="Dark.TButton"
        )
        self.step_button.grid(row=0, column=3, padx=4, pady=2)

        self.refresh_button = ttk.Button(
            button_frame,
            text="Refresh",
            command=lambda: self.refresh_views("Manual refresh."),
            style="Dark.TButton",
        )
        self.refresh_button.grid(row=0, column=4, padx=4, pady=2)

        ttk.Button(
            button_frame,
            text="Objective Hierarchy",
            command=self.open_objective_hierarchy_window,
            style="Dark.TButton",
        ).grid(row=0, column=5, padx=4, pady=2)

        info_frame = ttk.Frame(runtime_strip, style="Dark.TFrame")
        info_frame.grid(row=0, column=5, sticky="e")

        ttk.Label(info_frame, textvariable=self.runtime_var, style="Dark.TLabel").grid(
            row=0, column=0, padx=(12, 16), sticky="e"
        )
        ttk.Label(info_frame, textvariable=self.stage_var, style="Dark.TLabel").grid(
            row=0, column=1, padx=(0, 16), sticky="e"
        )
        ttk.Label(info_frame, textvariable=self.cycle_var, style="Dark.TLabel").grid(
            row=0, column=2, padx=(0, 16), sticky="e"
        )
        ttk.Label(
            info_frame,
            textvariable=self.selected_target_var,
            style="Dark.TLabel",
        ).grid(row=0, column=3, padx=(0, 16), sticky="e")

        ttk.Label(
            info_frame,
            textvariable=self.task_var,
            style="Dark.TLabel",
        ).grid(row=0, column=4, sticky="e")

    def _build_mode_strip(self) -> None:
        """
        V5.2.1 main UI mode strip.

        This introduces ObjectiveTree / Runtime-Triad / Diagnostics modes without
        deleting old tools or rebuilding the whole layout yet.
        """

        mode_strip = ttk.LabelFrame(
            self.root,
            text="Main UI Mode",
            padding=8,
            style="Dark.TLabelframe",
        )
        mode_strip.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 8))
        mode_strip.columnconfigure(0, weight=0)
        mode_strip.columnconfigure(1, weight=0)
        mode_strip.columnconfigure(2, weight=0)
        mode_strip.columnconfigure(3, weight=1)

        ttk.Button(
            mode_strip,
            text="ObjectiveTree Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_OBJECTIVE_TREE),
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            mode_strip,
            text="Runtime / Triad Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_RUNTIME_TRIAD),
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            mode_strip,
            text="Diagnostics Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_DIAGNOSTICS),
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 12), sticky="w")

        mode_info_frame = ttk.Frame(mode_strip, style="Dark.TFrame")
        mode_info_frame.grid(row=0, column=3, sticky="ew")
        mode_info_frame.columnconfigure(0, weight=1)

        ttk.Label(
            mode_info_frame,
            textvariable=self.ui_mode_var,
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            mode_info_frame,
            textvariable=self.ui_mode_description_var,
            style="Dark.TLabel",
            wraplength=760,
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

    def _build_main_body(self) -> None:
        """
        V5.10.2.1 Expand Center Map by Hiding Legacy Rails.

        The left ObjectiveTree Controls rail is no longer part of the default
        operator path. Its underlying tools remain available through menus and
        the Legacy / Prototype Tools window.

        Layout result:
        - column 0: legacy left rail slot, collapsed by default
        - column 1: expanded center card-map/operator surface
        - column 2: right support panel, already demoted in V5.10.2

        Boundary:
        - layout/default visibility only
        - does not delete _build_left_rail
        - does not delete legacy/prototype tools
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not execute work
        """

        main_frame = ttk.Frame(self.root, padding=(10, 0, 10, 8), style="Dark.TFrame")
        main_frame.grid(row=3, column=0, sticky="nsew")

        # V5.10.2.1:
        # Collapse the old left-rail slot so the center map gets the space.
        # Legacy V5.2 layout used:
        # main_frame.columnconfigure(0, weight=0, minsize=220)
        main_frame.columnconfigure(0, weight=0, minsize=0)

        main_frame.columnconfigure(1, weight=7, minsize=940)
        main_frame.columnconfigure(2, weight=3, minsize=460)
        main_frame.rowconfigure(0, weight=1)

        show_legacy_left_rail = False

        if show_legacy_left_rail:
            # Legacy V5.2 call preserved as gated fallback:
            # self._build_left_rail(main_frame)
            self._build_left_rail(main_frame)

        self._build_center_map(main_frame)
        self._build_right_panels(main_frame)

    def open_legacy_runtime_tools_window(self) -> None:
        """
        V5.2.6 demoted legacy/prototype tools window.

        Keeps old structure/runtime prototype controls accessible without letting
        them dominate the default ObjectiveTree Mode left rail.

        Boundary:
        - opens legacy/prototype controls only
        - does not execute work by itself
        - does not mutate ObjectiveTree by itself
        - does not mutate RuntimeTopology by itself
        - does not delete old tools
        """

        if (
            self.legacy_tools_window is not None
            and self.legacy_tools_window.winfo_exists()
        ):
            self.legacy_tools_window.lift()
            return

        self.legacy_tools_window = tk.Toplevel(self.root)
        self.legacy_tools_window.title("Legacy / Prototype Tools")
        self.legacy_tools_window.geometry("520x620")

        container = ttk.Frame(
            self.legacy_tools_window,
            padding=10,
            style="Dark.TFrame",
        )
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)

        intro = (
            "These controls are preserved for runtime/prototype/debug work, but "
            "they are demoted out of the default ObjectiveTree Mode surface."
        )

        ttk.Label(
            container,
            text=intro,
            style="Dark.TLabel",
            wraplength=470,
        ).grid(row=0, column=0, sticky="ew", pady=(0, 10))

        structure_tools = ttk.LabelFrame(
            container,
            text="Legacy Manual Structure Tools",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        structure_tools.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        structure_tools.columnconfigure(0, weight=1)

        ttk.Button(
            structure_tools,
            text="Add Objective Node",
            command=lambda: self._show_placeholder(
                "Add Objective Node",
                "Manual objective-node creation is not wired into the UI yet.",
            ),
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=2)

        ttk.Button(
            structure_tools,
            text="Add Triad",
            command=self.open_add_triad_dialog,
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=2)

        ttk.Button(
            structure_tools,
            text="Add Agent Node",
            command=self.open_add_agent_node_dialog,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=2)

        ttk.Button(
            structure_tools,
            text="Link Selected",
            command=self.open_link_selected_dialog,
            style="Dark.TButton",
        ).grid(row=3, column=0, sticky="ew", pady=2)

        ttk.Button(
            structure_tools,
            text="Assign Triad to Objective",
            command=self.open_assign_triad_to_objective_dialog,
            style="Dark.TButton",
        ).grid(row=4, column=0, sticky="ew", pady=2)

        runtime_tools = ttk.LabelFrame(
            container,
            text="Legacy Scoped Runtime Task Tools",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        runtime_tools.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        runtime_tools.columnconfigure(0, weight=1)

        ttk.Button(
            runtime_tools,
            text="New Scoped Task",
            command=self.open_new_scoped_runtime_task_dialog,
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=2)

        ttk.Button(
            runtime_tools,
            text="Task / Checkpoint Window",
            command=self.open_runtime_task_window,
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=2)

        ttk.Button(
            runtime_tools,
            text="Run Active Task",
            command=self.run_active_scoped_runtime_task,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=2)

        ttk.Button(
            runtime_tools,
            text="Approve Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_APPROVE),
            style="Dark.TButton",
        ).grid(row=3, column=0, sticky="ew", pady=2)

        ttk.Button(
            runtime_tools,
            text="Revise Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_REVISE),
            style="Dark.TButton",
        ).grid(row=4, column=0, sticky="ew", pady=2)

        ttk.Button(
            runtime_tools,
            text="Block Task",
            command=lambda: self.review_active_scoped_runtime_task(OPERATOR_REVIEW_BLOCK),
            style="Dark.TButton",
        ).grid(row=5, column=0, sticky="ew", pady=2)

        diagnostics_tools = ttk.LabelFrame(
            container,
            text="Diagnostics / Raw Views",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        diagnostics_tools.grid(row=3, column=0, sticky="ew")
        diagnostics_tools.columnconfigure(0, weight=1)

        ttk.Button(
            diagnostics_tools,
            text="Runtime Task / Checkpoint",
            command=self.open_runtime_task_window,
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=2)

        ttk.Button(
            diagnostics_tools,
            text="Parent Orchestration",
            command=self.open_parent_orchestration_window,
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=2)

        ttk.Button(
            diagnostics_tools,
            text="Judgment Diagnostics",
            command=self.open_judgment_diagnostics_window,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=2)

    def _build_left_rail(self, parent: ttk.Frame) -> None:
        """
        V5.2.8 validation-fix polish for the left ObjectiveTree controls rail.

        Keeps the V5.2.6 demotion of old prototype controls, but removes the note
        block that was causing Mode / Legacy Access to be cut off on laptop screens.

        Boundary:
        - layout/visibility cleanup only
        - does not remove legacy tools
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not execute work
        """

        left_frame = ttk.LabelFrame(
            parent,
            text="ObjectiveTree Controls",
            padding=6,
            style="Dark.TLabelframe",
        )
        left_frame.grid(row=0, column=0, sticky="ns", padx=(0, 8))
        left_frame.configure(width=240)
        left_frame.columnconfigure(0, weight=1)

        objective_tools = ttk.LabelFrame(
            left_frame,
            text="Primary Workflow",
            padding=5,
            style="DarkAlt.TLabelframe",
        )
        objective_tools.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        objective_tools.columnconfigure(0, weight=1)

        ttk.Button(
            objective_tools,
            text="New Objective / Job",
            command=self.open_new_objective_dialog,
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=1)

        ttk.Button(
            objective_tools,
            text="Propose Child Assignments",
            command=self.build_decomposition_proposal_for_current_job,
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=1)

        ttk.Button(
            objective_tools,
            text="Open Proposal Review",
            command=self.open_decomposition_proposal_window,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=1)

        tree_tools = ttk.LabelFrame(
            left_frame,
            text="ObjectiveTree Views",
            padding=5,
            style="DarkAlt.TLabelframe",
        )
        tree_tools.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        tree_tools.columnconfigure(0, weight=1)

        ttk.Button(
            tree_tools,
            text="Refresh ObjectiveTree",
            command=self.refresh_objective_tree_state,
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=1)

        ttk.Button(
            tree_tools,
            text="ObjectiveTree Inspector",
            command=self.open_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=1)

        ttk.Button(
            tree_tools,
            text="Objective Hierarchy",
            command=self.open_objective_hierarchy_window,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=1)

        mode_tools = ttk.LabelFrame(
            left_frame,
            text="Mode / Legacy Access",
            padding=5,
            style="DarkAlt.TLabelframe",
        )
        mode_tools.grid(row=2, column=0, sticky="ew")
        mode_tools.columnconfigure(0, weight=1)

        ttk.Button(
            mode_tools,
            text="Runtime / Triad Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_RUNTIME_TRIAD),
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="ew", pady=1)

        ttk.Button(
            mode_tools,
            text="Diagnostics Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_DIAGNOSTICS),
            style="Dark.TButton",
        ).grid(row=1, column=0, sticky="ew", pady=1)

        ttk.Button(
            mode_tools,
            text="Legacy / Prototype Tools",
            command=self.open_legacy_runtime_tools_window,
            style="Dark.TButton",
        ).grid(row=2, column=0, sticky="ew", pady=1)

    def _build_center_map(self, parent: ttk.Frame) -> None:
        """
        V5.5.1 Operator Map vs Debug Map Split.

        Center panel now separates:
        - Selected-Path Map tab: clean operator-facing selected-path map.
        - Debug Map tab: preserved dense V5.4 diagnostic selected-path report.
        - ObjectiveTree tab: preserved V5.3 text-tree fallback / diagnostics.
        - Legacy Triad Map tab: preserved compact triad/runtime preview.

        Boundary:
        - layout/visibility only
        - does not mutate ObjectiveTree
        - does not create ParentOrchestrationUnit
        - does not create ChildWorkAssignment
        - does not create RuntimeTask
        - does not mutate RuntimeTopology
        - does not execute work
        - does not route via Judgment
        - does not add leaf execution semantics
        - keeps text ObjectiveTree and legacy triad map accessible
        """

        center_frame = ttk.LabelFrame(
            parent,
            text="ObjectiveTree Mode — Main Work Surface",
            padding=8,
            style="Dark.TLabelframe",
        )
        center_frame.grid(row=0, column=1, sticky="nsew", padx=8)
        center_frame.columnconfigure(0, weight=1)
        center_frame.rowconfigure(0, weight=1)

        self.objective_tree_center_notebook = ttk.Notebook(center_frame)
        self.objective_tree_center_notebook.grid(row=0, column=0, sticky="nsew")

        visual_skeleton_tab = ttk.Frame(
            self.objective_tree_center_notebook,
            style="Dark.TFrame",
        )
        visual_skeleton_tab.columnconfigure(0, weight=1)
        visual_skeleton_tab.rowconfigure(1, weight=1)

        self.objective_tree_center_notebook.add(
            visual_skeleton_tab,
            text="Selected-Path Map",
        )

        visual_skeleton_button_frame = ttk.Frame(
            visual_skeleton_tab,
            style="Dark.TFrame",
        )
        visual_skeleton_button_frame.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 6),
        )
        visual_skeleton_button_frame.columnconfigure(5, weight=1)

        ttk.Button(
            visual_skeleton_button_frame,
            text="Refresh Operator Map",
            command=self._safe_refresh_objective_tree_visual_skeleton_surface,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            visual_skeleton_button_frame,
            text="Refresh ObjectiveTree",
            command=self.refresh_objective_tree_state,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            visual_skeleton_button_frame,
            text="Open Inspector",
            command=self.open_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            visual_skeleton_button_frame,
            text="Open Proposal Review",
            command=self.open_decomposition_proposal_window,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Button(
            visual_skeleton_button_frame,
            text="Open Debug Map",
            command=lambda: self.objective_tree_center_notebook.select(debug_map_tab),
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), sticky="w")

        ttk.Label(
            visual_skeleton_button_frame,
            text=(
                "V5.6 Card Surface: click cards to select; "
                "details stay in Selected Detail / Workflow / Debug Map."
            ),
            style="Dark.TLabel",
            wraplength=520,
        ).grid(row=0, column=5, sticky="e")

        # V5.6.7 Actual Tk Card Surface Prototype.
        #
        # The primary Selected-Path Map is now a real Tk card surface.
        # objective_tree_visual_skeleton_text remains available as a fallback for
        # headless/fake-widget tests, but normal UI rendering should use the card map.
        self.objective_tree_visual_skeleton_text = None

        card_scroll_frame = ttk.Frame(
            visual_skeleton_tab,
            style="Dark.TFrame",
        )
        card_scroll_frame.grid(row=1, column=0, sticky="nsew")
        card_scroll_frame.columnconfigure(0, weight=1)
        card_scroll_frame.rowconfigure(0, weight=1)

        self.objective_tree_card_map_canvas = tk.Canvas(
            card_scroll_frame,
            bg=self.colors.get("panel", self.colors.get("canvas_bg", "#111820")),
            highlightthickness=0,
            bd=0,
        )
        self.objective_tree_card_map_canvas.grid(row=0, column=0, sticky="nsew")

        card_scrollbar = ttk.Scrollbar(
            card_scroll_frame,
            orient="vertical",
            command=self.objective_tree_card_map_canvas.yview,
        )
        card_scrollbar.grid(row=0, column=1, sticky="ns")

        self.objective_tree_card_map_canvas.configure(
            yscrollcommand=card_scrollbar.set,
        )

        self.objective_tree_card_map_frame = tk.Frame(
            self.objective_tree_card_map_canvas,
            bg=self.colors.get("panel", self.colors.get("canvas_bg", "#111820")),
        )

        self.objective_tree_card_map_window = self.objective_tree_card_map_canvas.create_window(
            (0, 0),
            window=self.objective_tree_card_map_frame,
            anchor="nw",
        )

        def _resize_card_map_frame(event):
            canvas = getattr(self, "objective_tree_card_map_canvas", None)
            window_id = getattr(self, "objective_tree_card_map_window", None)

            if canvas is not None and window_id is not None:
                canvas.itemconfigure(window_id, width=event.width)

        self.objective_tree_card_map_canvas.bind("<Configure>", _resize_card_map_frame)

        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            self.objective_tree_card_map_canvas,
        )
        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            self.objective_tree_card_map_frame,
        )

        debug_map_tab = ttk.Frame(
            self.objective_tree_center_notebook,
            style="Dark.TFrame",
        )
        debug_map_tab.columnconfigure(0, weight=1)
        debug_map_tab.rowconfigure(1, weight=1)

        self.objective_tree_center_notebook.add(
            debug_map_tab,
            text="Debug Map",
        )

        debug_map_button_frame = ttk.Frame(
            debug_map_tab,
            style="Dark.TFrame",
        )
        debug_map_button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        debug_map_button_frame.columnconfigure(2, weight=1)

        ttk.Button(
            debug_map_button_frame,
            text="Refresh Debug Map",
            command=self._safe_refresh_objective_tree_visual_debug_surface,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            debug_map_button_frame,
            text="Back to Operator Map",
            command=lambda: self.objective_tree_center_notebook.select(
                visual_skeleton_tab
            ),
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Label(
            debug_map_button_frame,
            text=(
                "Dense V5.4 selected-path report preserved for diagnostics: "
                "IDs, sync status, leaf reasons, overflow notes, and raw model debug."
            ),
            style="Dark.TLabel",
            wraplength=680,
        ).grid(row=0, column=2, sticky="e")

        self.objective_tree_visual_debug_text = self._make_text_widget(
            debug_map_tab,
            height=30,
        )
        self.objective_tree_visual_debug_text.grid(
            row=1,
            column=0,
            sticky="nsew",
        )

        objective_tree_tab = ttk.Frame(
            self.objective_tree_center_notebook,
            style="Dark.TFrame",
        )
        objective_tree_tab.columnconfigure(0, weight=1)
        objective_tree_tab.rowconfigure(1, weight=1)

        self.objective_tree_center_notebook.add(
            objective_tree_tab,
            text="ObjectiveTree",
        )

        objective_tree_button_frame = ttk.Frame(
            objective_tree_tab,
            style="Dark.TFrame",
        )
        objective_tree_button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        objective_tree_button_frame.columnconfigure(4, weight=1)

        ttk.Button(
            objective_tree_button_frame,
            text="Refresh ObjectiveTree View",
            command=self.refresh_objective_tree_state,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            objective_tree_button_frame,
            text="Open Inspector",
            command=self.open_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            objective_tree_button_frame,
            text="Open Proposal Review",
            command=self.open_decomposition_proposal_window,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            objective_tree_button_frame,
            text="Runtime / Triad Mode",
            command=lambda: self.set_main_ui_mode(UI_MODE_RUNTIME_TRIAD),
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Label(
            objective_tree_button_frame,
            text=(
                "ObjectiveTree text view remains available as the V5.3 "
                "fallback / diagnostic surface."
            ),
            style="Dark.TLabel",
            wraplength=520,
        ).grid(row=0, column=4, sticky="e")

        self.objective_tree_main_view_text = self._make_text_widget(
            objective_tree_tab,
            height=30,
        )
        self.objective_tree_main_view_text.grid(row=1, column=0, sticky="nsew")

        legacy_map_tab = ttk.Frame(
            self.objective_tree_center_notebook,
            style="Dark.TFrame",
        )
        legacy_map_tab.columnconfigure(0, weight=1)
        legacy_map_tab.rowconfigure(1, weight=1)

        self.objective_tree_center_notebook.add(
            legacy_map_tab,
            text="Legacy Triad Map",
        )

        legacy_map_header = ttk.Frame(
            legacy_map_tab,
            style="Dark.TFrame",
        )
        legacy_map_header.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        legacy_map_header.columnconfigure(0, weight=1)

        ttk.Label(
            legacy_map_header,
            text=(
                "Legacy Triad Map — Compact Runtime Preview. "
                "Demoted in ObjectiveTree Mode; use Runtime / Triad Mode "
                "for full runtime testing."
            ),
            style="Dark.TLabel",
            wraplength=760,
        ).grid(row=0, column=0, sticky="w")

        self.map_canvas = tk.Canvas(
            legacy_map_tab,
            bg=self.colors["canvas_bg"],
            highlightthickness=0,
            bd=0,
            height=260,
        )
        self.map_canvas.grid(row=1, column=0, sticky="nsew")
        self.map_canvas.bind("<Configure>", self._on_canvas_resize)

        # V5.5.1: default to the clean Operator Map surface.
        self.objective_tree_center_notebook.select(visual_skeleton_tab)

    # ============================================================
    # V5.1.7 MAIN UI WORKFLOW ENTRY POINTS
    # ============================================================

    def _main_workflow_refresh_after_action(self) -> None:
        """
        V5.1.7 shared refresh after a main UI workflow entry action.

        Refresh only. Does not mutate ObjectiveTree, ParentOrchestration,
        RuntimeTasks, RuntimeTopology, or execution state.
        """

        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)
        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )
        if callable(refresh_inspector):
            refresh_inspector()

        refresh_parent = getattr(self, "_refresh_parent_orchestration_window", None)
        if callable(refresh_parent):
            refresh_parent()

        refresh_hierarchy = getattr(self, "_refresh_objective_hierarchy_window", None)
        if callable(refresh_hierarchy):
            refresh_hierarchy()


    def _run_main_workflow_entry_action(
        self,
        *,
        action_name: str = "",
        action_names: Optional[list[str]] = None,
        missing_message: str,
        success_message: str = "",
    ) -> bool:
        """
        V5.2.10 workflow button wiring / state evidence fix.

        Delegates to already-existing UI actions, supports multiple candidate
        action names, catches action failures, and always refreshes the main
        ObjectiveTree workflow state after the attempted action.

        Boundary:
        - does not implement backend proposal/preview/application/linkage logic
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not execute work
        """

        candidate_names: list[str] = []

        if action_name:
            candidate_names.append(action_name)

        if action_names:
            for candidate in action_names:
                if candidate and candidate not in candidate_names:
                    candidate_names.append(candidate)

        action = None
        resolved_action_name = ""

        for candidate in candidate_names:
            possible_action = getattr(self, candidate, None)

            if callable(possible_action):
                action = possible_action
                resolved_action_name = candidate
                break

        if not callable(action):
            status_var = getattr(self, "status_var", None)
            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(missing_message)

            append_line = getattr(self, "_append_drawer_line", None)
            if callable(append_line):
                append_line(f"[main-workflow] {missing_message}")

            CrankshaftUIShell._main_workflow_refresh_after_action(self)
            return False

        try:
            action()
        except Exception as exc:
            failure_message = (
                f"Main workflow action failed: {resolved_action_name}; error={exc}"
            )

            status_var = getattr(self, "status_var", None)
            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(failure_message)

            append_line = getattr(self, "_append_drawer_line", None)
            if callable(append_line):
                append_line(f"[main-workflow] {failure_message}")

            CrankshaftUIShell._main_workflow_refresh_after_action(self)
            return False

        CrankshaftUIShell._main_workflow_refresh_after_action(self)

        message = success_message or (
            f"Main workflow action completed: {resolved_action_name}"
        )

        status_var = getattr(self, "status_var", None)
        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)
        if callable(append_line):
            append_line(f"[main-workflow] {message}")

        return True


    def _main_workflow_propose_subchildren_for_selected_node(self) -> bool:
        """
        V5.2.10 selected-node sub-decomposition workflow button.

        Supports the known V4.13.6 selected-node method name and a defensive alias.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_names=[
                "propose_subchildren_for_selected_objective_tree_node",
                "propose_subchildren_for_selected_objective_node",
            ],
            missing_message="Selected-node sub-decomposition action is not available.",
            success_message="Selected-node sub-decomposition action completed.",
        )


    def _main_workflow_open_proposal_review(self) -> bool:
        """
        V5.1.7 main UI entry point for opening Decomposition Proposal Review.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_name="open_decomposition_proposal_window",
            missing_message="Decomposition Proposal Review action is not available.",
        )


    def _main_workflow_preview_objective_tree_nodes(self) -> bool:
        """
        V5.1.7 main UI entry point for ObjectiveTree preview generation.

        Delegates to the existing V4.13.3 non-mutating preview action.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_name="preview_current_decomposition_proposal_as_objective_tree",
            missing_message="Preview ObjectiveTree Nodes action is not available.",
        )


    def _main_workflow_apply_preview_to_objective_tree(self) -> bool:
        """
        V5.1.7 main UI entry point for applying the latest ObjectiveTree preview.

        Delegates to the existing V4.13.4 explicit-approval apply action.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_name="apply_current_objective_tree_preview_to_objective_tree",
            missing_message="Apply Preview to ObjectiveTree action is not available.",
        )


    def _main_workflow_form_parent_assignments(self) -> bool:
        """
        V5.1.7 main UI entry point for forming ParentOrchestration assignments.

        Delegates to the existing V4.11.5 proposal-to-parent assignment action.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_name="approve_current_decomposition_proposal_into_parent_assignments",
            missing_message="Form Parent Assignments action is not available.",
        )


    def _main_workflow_link_objective_tree_to_parent_assignments(self) -> bool:
        """
        V5.2.10 ObjectiveTree / Parent Assignment linkage workflow button.

        Delegates to the existing V4.13.5 linkage action and refreshes workflow
        state after completion.
        """

        return CrankshaftUIShell._run_main_workflow_entry_action(
            self,
            action_name="link_current_objective_tree_to_parent_assignments",
            missing_message="Link ObjectiveTree to Parent Assignments action is not available.",
            success_message="ObjectiveTree / Parent Assignment linkage action completed.",
        )


    # ============================================================
    # V5.2.4 WORKFLOW STATE CLARITY PANEL
    # ============================================================

    def _workflow_state_badge(self, is_done: bool) -> str:
        return "[DONE]" if is_done else "[TODO]"


    def _workflow_state_count(self, value) -> int:
        try:
            return len(value or [])
        except TypeError:
            return 0


    def _workflow_state_proposal_exists(self) -> bool:
        return getattr(self, "latest_decomposition_proposal", None) is not None


    def _workflow_state_preview_exists(self) -> bool:
        return getattr(self, "latest_objective_tree_preview", None) is not None


    def _workflow_state_tree(self):
        return CrankshaftUIShell._get_objective_tree_for_inspector(self)


    def _workflow_state_tree_node_count(self) -> int:
        tree = CrankshaftUIShell._workflow_state_tree(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return 0

        return len(tree.nodes_by_id)


    def _workflow_state_applied_objective_node_count(self) -> int:
        """
        V5.3.1 durable ObjectiveTree application evidence.

        Counts applied ObjectiveTree nodes beyond the root. This lets Workflow
        State report applied tree structure even if latest application result
        objects/messages are stale or missing.
        """

        node_count = CrankshaftUIShell._workflow_state_tree_node_count(self)

        if node_count <= 1:
            return 0

        return node_count - 1


    def _workflow_state_application_exists(self) -> bool:
        if getattr(self, "latest_objective_tree_application_result", None) is not None:
            return True

        return CrankshaftUIShell._workflow_state_applied_objective_node_count(self) > 0


    def _workflow_state_parent_assignment_count(self) -> int:
        parent_unit = getattr(self, "parent_orchestration_unit", None)

        if parent_unit is not None:
            return CrankshaftUIShell._workflow_state_count(
                self,
                getattr(parent_unit, "child_assignments", []),
            )

        parent_approval = getattr(
            self,
            "latest_decomposition_parent_approval_result",
            None,
        )

        if parent_approval is not None:
            parent_unit = getattr(parent_approval, "parent_unit", None)

            if parent_unit is not None:
                return CrankshaftUIShell._workflow_state_count(
                    self,
                    getattr(parent_unit, "child_assignments", []),
                )

        return 0


    def _workflow_state_parent_assignments_exist(self) -> bool:
        if getattr(self, "latest_decomposition_parent_approval_result", None) is not None:
            return True

        if getattr(self, "parent_orchestration_unit", None) is not None:
            return True

        return CrankshaftUIShell._workflow_state_parent_assignment_count(self) > 0


    def _workflow_state_target_node_id(self) -> str:
        tree = CrankshaftUIShell._workflow_state_tree(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return ""

        try:
            target_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
                self,
                tree,
            )
        except Exception:
            target_id = getattr(self, "selected_objective_node_id", "") or ""

        return target_id or ""


    def _workflow_state_target_node_label(self) -> str:
        tree = CrankshaftUIShell._workflow_state_tree(self)
        target_id = CrankshaftUIShell._workflow_state_target_node_id(self)

        if tree is not None and target_id in getattr(tree, "nodes_by_id", {}):
            return tree.get_node(target_id).label

        return "none"


    def _workflow_state_selected_node_child_count(self) -> int:
        tree = CrankshaftUIShell._workflow_state_tree(self)
        target_id = CrankshaftUIShell._workflow_state_target_node_id(self)

        if tree is None or target_id not in getattr(tree, "nodes_by_id", {}):
            return 0

        node = tree.get_node(target_id)

        return CrankshaftUIShell._workflow_state_count(
            self,
            getattr(node, "child_objective_node_ids", []),
        )


    def _workflow_state_value_has_linked_assignment_refs(self, value) -> bool:
        """
        V5.3.1 durable linkage detector.

        Recursively searches metadata-like values for linked assignment refs.
        Display-state evidence only. Does not perform linkage.
        """

        if isinstance(value, dict):
            for key, item in value.items():
                key_text = str(key)

                if (
                    "linked_child_assignment_refs" in key_text
                    or "linked_assignment_refs" in key_text
                    or "child_assignment_refs" in key_text
                ):
                    if item:
                        return True

                if CrankshaftUIShell._workflow_state_value_has_linked_assignment_refs(
                    self,
                    item,
                ):
                    return True

        if isinstance(value, (list, tuple, set)):
            for item in value:
                if CrankshaftUIShell._workflow_state_value_has_linked_assignment_refs(
                    self,
                    item,
                ):
                    return True

        return False


    def _workflow_state_inferred_linked_objective_node_count(self) -> int:
        """
        V5.3.1 infer linkage evidence from ObjectiveTree node metadata.

        Used when latest_objective_tree_linkage_result is missing or stale but
        ObjectiveTree / Selected Detail facts show linked child assignment refs.
        """

        tree = CrankshaftUIShell._workflow_state_tree(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return 0

        count = 0

        for node in tree.nodes_by_id.values():
            metadata = getattr(node, "metadata", {}) or {}

            if CrankshaftUIShell._workflow_state_value_has_linked_assignment_refs(
                self,
                metadata,
            ):
                count += 1

        return count


    def _workflow_state_linked_assignment_count(self) -> int:
        """
        V5.3.1 durable linked-assignment count.

        First tries the same inspector path used by Selected Detail. Falls back
        to ObjectiveTree metadata inference.
        """

        tree = CrankshaftUIShell._workflow_state_tree(self)
        target_id = CrankshaftUIShell._workflow_state_target_node_id(self)

        if tree is not None and target_id:
            try:
                report = inspect_objective_tree_node(
                    tree=tree,
                    objective_node_id=target_id,
                    parent_unit=getattr(self, "parent_orchestration_unit", None),
                )

                linked_ref_count = CrankshaftUIShell._workflow_state_count(
                    self,
                    getattr(report, "linked_child_assignment_refs", []),
                )
                linked_assignment_count = CrankshaftUIShell._workflow_state_count(
                    self,
                    getattr(report, "linked_assignments", []),
                )

                count = max(linked_ref_count, linked_assignment_count)

                if count > 0:
                    return count
            except Exception:
                pass

        return CrankshaftUIShell._workflow_state_inferred_linked_objective_node_count(
            self
        )


    def _workflow_state_linkage_exists(self) -> bool:
        if getattr(self, "latest_objective_tree_linkage_result", None) is not None:
            return True

        return CrankshaftUIShell._workflow_state_linked_assignment_count(self) > 0


    def _workflow_state_selected_subchildren_exists(self) -> bool:
        if getattr(self, "latest_selected_node_decomposition_result", None) is not None:
            return True

        return CrankshaftUIShell._workflow_state_selected_node_child_count(self) > 0


    def _workflow_state_line(
        self,
        *,
        label: str,
        is_done: bool,
        detail: str,
    ) -> str:
        return f"{CrankshaftUIShell._workflow_state_badge(self, is_done)} {label}: {detail}"

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.1
    # GUIDED OPERATOR WORKFLOW STATE MODEL
    # ============================================================
    #
    # Purpose:
    # - Make the selected parent/workstream workflow readable.
    # - Summarize child output readiness, parent synthesis readiness,
    #   review capture, revision feedback, and rebuild state in one place.
    #
    # Boundary:
    # - UI/read-only display state only.
    # - Does not generate child output.
    # - Does not accept child output.
    # - Does not write upward-source metadata.
    # - Does not build parent synthesis.
    # - Does not capture or resolve review items.
    # - Does not create RuntimeTasks.
    # - Does not mutate RuntimeTopology.
    # - Does not execute work.



    def _workflow_state_recommended_next_step(self) -> str:
        proposal_exists = CrankshaftUIShell._workflow_state_proposal_exists(self)
        preview_exists = CrankshaftUIShell._workflow_state_preview_exists(self)
        application_exists = CrankshaftUIShell._workflow_state_application_exists(self)
        parent_assignments_exist = CrankshaftUIShell._workflow_state_parent_assignments_exist(self)
        linkage_exists = CrankshaftUIShell._workflow_state_linkage_exists(self)
        selected_subchildren_exists = CrankshaftUIShell._workflow_state_selected_subchildren_exists(self)
        selected_child_count = CrankshaftUIShell._workflow_state_selected_node_child_count(self)

        if not proposal_exists:
            return "Create/propose child assignments from the current objective."

        if not preview_exists and not application_exists:
            return "Review/save proposal edits, then click Preview Tree Nodes."

        if not application_exists:
            return "Apply Preview to ObjectiveTree when ready."

        if not parent_assignments_exist:
            return "Form Parent Assignments."

        if not linkage_exists:
            return "Link ObjectiveTree to Parent Assignments."

        if selected_subchildren_exists and selected_child_count == 0:
            return "Open Proposal Review to inspect selected-node subchildren proposal."

        if selected_child_count > 0:
            return "Selected node already has child nodes; select a child or continue review."

        return "Select a node, review detail, or propose subchildren for the selected node."


    def _format_objective_tree_workflow_state_panel(self) -> str:
        """
        V5.3.1 Workflow State Source Cleanup.

        Plain-language workflow state panel derived from durable ObjectiveTree /
        Selected Detail facts first, with latest_* objects/messages used as
        secondary evidence.

        Display-only. Does not perform workflow actions.
        """

        proposal = getattr(self, "latest_decomposition_proposal", None)
        validation = getattr(self, "latest_decomposition_proposal_validation", None)
        preview = getattr(self, "latest_objective_tree_preview", None)
        application = getattr(self, "latest_objective_tree_application_result", None)
        linkage = getattr(self, "latest_objective_tree_linkage_result", None)
        selected_subchildren = getattr(self, "latest_selected_node_decomposition_result", None)

        selected_id = CrankshaftUIShell._workflow_state_target_node_id(self)
        selected_label = CrankshaftUIShell._workflow_state_target_node_label(self)

        proposal_exists = CrankshaftUIShell._workflow_state_proposal_exists(self)
        preview_exists = CrankshaftUIShell._workflow_state_preview_exists(self)
        application_exists = CrankshaftUIShell._workflow_state_application_exists(self)
        parent_assignments_exist = CrankshaftUIShell._workflow_state_parent_assignments_exist(self)
        linkage_exists = CrankshaftUIShell._workflow_state_linkage_exists(self)
        selected_subchildren_exists = CrankshaftUIShell._workflow_state_selected_subchildren_exists(self)

        applied_node_count = CrankshaftUIShell._workflow_state_applied_objective_node_count(self)
        selected_child_count = CrankshaftUIShell._workflow_state_selected_node_child_count(self)
        linked_assignment_count = CrankshaftUIShell._workflow_state_linked_assignment_count(self)

        proposal_child_count = CrankshaftUIShell._workflow_state_count(
            self,
            getattr(proposal, "proposed_children", [])
            if proposal is not None
            else [],
        )

        preview_child_count = CrankshaftUIShell._workflow_state_count(
            self,
            getattr(preview, "child_previews", [])
            if preview is not None
            else [],
        )

        parent_child_count = CrankshaftUIShell._workflow_state_parent_assignment_count(
            self
        )

        linked_node_count = 0
        if linkage is not None:
            linked_map = getattr(linkage, "objective_node_to_assignment_refs_map", {})
            if isinstance(linked_map, dict):
                linked_node_count = len(linked_map)

        if linked_node_count == 0:
            linked_node_count = (
                CrankshaftUIShell._workflow_state_inferred_linked_objective_node_count(
                    self
                )
            )

        validation_text = "not checked"
        if validation is not None:
            validation_text = (
                "valid"
                if getattr(validation, "is_valid", False)
                else "has warnings"
            )

        proposal_status = (
            getattr(proposal, "proposal_status", "none")
            if proposal is not None
            else "none"
        )

        selected_subchildren_message = getattr(
            self,
            "latest_selected_node_decomposition_message",
            "No selected-node sub-decomposition proposal has been generated yet.",
        )

        if application_exists:
            if applied_node_count > 0:
                application_detail = (
                    f"applied to ObjectiveTree; applied nodes beyond root={applied_node_count}"
                )
            elif application is not None:
                application_detail = "applied to ObjectiveTree"
            else:
                application_detail = "applied structure detected"
        else:
            application_detail = getattr(
                self,
                "latest_objective_tree_application_message",
                "not applied yet",
            )

        if linkage_exists:
            linkage_detail = (
                f"linked; objective nodes linked={linked_node_count}; "
                f"linked assignments={linked_assignment_count}"
            )
        else:
            linkage_detail = getattr(
                self,
                "latest_objective_tree_linkage_message",
                "not linked yet",
            )

        selected_target_summary = CrankshaftUIShell._selected_node_target_summary_line(
            self
        )

        if selected_subchildren_exists:
            if selected_child_count > 0:
                selected_subchildren_detail = (
                    f"{selected_target_summary}; selected node has child nodes={selected_child_count}"
                )
            else:
                selected_subchildren_detail = (
                    f"{selected_target_summary}; {selected_subchildren_message}"
                )
        else:
            selected_subchildren_detail = (
                f"{selected_target_summary}; not generated for current selected node"
            )

        lines = [
            "WORKFLOW STATE",
            "==============",
            "",
            "V5.3.1 workflow state source cleanup.",
            "",
            "Current selection:",
            f"- Selected node: {selected_label}",
            f"- Selected node id: {selected_id or 'none'}",
            f"- Selected node children: {selected_child_count}",
            "",
            "Main workflow:",
            CrankshaftUIShell._workflow_state_line(
                self,
                label="Proposal",
                is_done=proposal_exists,
                detail=(
                    f"available; status={proposal_status}; children={proposal_child_count}; validation={validation_text}"
                    if proposal_exists
                    else "not created yet"
                ),
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="Proposal edits",
                is_done=proposal_exists,
                detail=(
                    "proposal exists; use Save Proposal Edits before previewing"
                    if proposal_exists
                    else "no proposal to edit yet"
                ),
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="ObjectiveTree preview",
                is_done=preview_exists,
                detail=(
                    f"built; preview children={preview_child_count}"
                    if preview_exists
                    else getattr(self, "latest_objective_tree_preview_message", "not built yet")
                ),
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="ObjectiveTree applied",
                is_done=application_exists,
                detail=application_detail,
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="Parent assignments",
                is_done=parent_assignments_exist,
                detail=(
                    f"formed; child assignments={parent_child_count}"
                    if parent_assignments_exist
                    else "not formed yet"
                ),
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="Tree/assignment linkage",
                is_done=linkage_exists,
                detail=linkage_detail,
            ),
            CrankshaftUIShell._workflow_state_line(
                self,
                label="Selected-node subchildren",
                is_done=selected_subchildren_exists,
                detail=selected_subchildren_detail,
            ),
            "",
            "Durable state evidence:",
            f"- ObjectiveTree node count: {CrankshaftUIShell._workflow_state_tree_node_count(self)}",
            f"- Applied nodes beyond root: {applied_node_count}",
            f"- Selected node child count: {selected_child_count}",
            f"- Linked assignment count: {linked_assignment_count}",
            "",
            "Recommended next step:",
            f"- {CrankshaftUIShell._workflow_state_recommended_next_step(self)}",
            "",
            "Boundary:",
            "- Display only.",
            "- Does not approve proposals.",
            "- Does not apply tree previews.",
            "- Does not form parent assignments.",
            "- Does not link assignments.",
            "- Does not create RuntimeTasks.",
            "- Does not mutate RuntimeTopology.",
            "- Does not execute work.",
        ]

        lines.extend(
            [
                "",
                CrankshaftUIShell._format_selected_node_synthesis_artifact_status(
                    self
                ),
            ]
        )

        lines.extend(
            [
                "",
                CrankshaftUIShell._format_latest_child_output_generation_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_child_output_upward_source_bridge_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_parent_synthesis_readiness_gate_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_accepted_output_parent_synthesis_status(
                    self
                ),
            ]
        )
        return "\n".join(lines)

    def _refresh_objective_tree_workflow_state_panel(self) -> None:
        text_widget = getattr(self, "objective_tree_workflow_state_text", None)

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_objective_tree_workflow_state_panel(self),
        )
        text_widget.configure(state="disabled")


    def _safe_refresh_objective_tree_workflow_state_panel(self) -> None:
        refresh = getattr(self, "_refresh_objective_tree_workflow_state_panel", None)

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_objective_tree_workflow_state_panel(self)

    # ============================================================
    # PROJECT CRANKSHAFT V5.11.1
    # REVIEW ITEM DASHBOARD / CENTER MAP ENTRY
    # ============================================================
    #
    # Purpose:
    # - Add a right-side Review / Collaboration dashboard for captured
    #   parent synthesis review items.
    # - Let the center-map Review N Items action activate this panel.
    # - Seed the future human/AI collaboration surface without building
    #   a full chat system yet.
    #
    # Boundary:
    # - UI/dashboard only
    # - does not answer review items
    # - does not change review item status
    # - does not request revision
    # - does not regenerate child output
    # - does not rebuild parent synthesis
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_review_items_from_latest_capture(self) -> list:
        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if result is None:
            return []

        return list(getattr(result, "review_items", []) or [])


    def _v5_11_review_item_identifier(self, item, index: int) -> str:
        for attr_name in (
            "review_item_id",
            "item_id",
            "id",
            "review_id",
        ):
            value = getattr(item, attr_name, "")

            if value:
                return str(value)

        return f"review_item_{index + 1}"


    def _v5_11_review_item_status(self, item) -> str:
        return str(getattr(item, "status", "") or "open")


    def _v5_11_review_item_question(self, item) -> str:
        for attr_name in (
            "question_or_prompt",
            "question",
            "prompt",
            "open_question",
            "summary",
            "description",
            "text",
        ):
            value = getattr(item, attr_name, "")

            if value:
                return str(value)

        return "Review item detail is not available yet."


    def _v5_11_review_item_source_line(self, item) -> str:
        source_label = (
            getattr(item, "source_label", "")
            or getattr(item, "source_node_label", "")
            or getattr(item, "objective_node_label", "")
            or ""
        )
        source_id = (
            getattr(item, "source_node_id", "")
            or getattr(item, "objective_node_id", "")
            or ""
        )
        artifact_ref = (
            getattr(item, "source_artifact_ref", "")
            or getattr(item, "artifact_id", "")
            or ""
        )

        parts = []

        if source_label:
            parts.append(f"source={source_label}")

        if source_id:
            parts.append(f"id={source_id}")

        if artifact_ref:
            parts.append(f"artifact={artifact_ref}")

        if not parts:
            return "source: not yet classified"

        return "; ".join(parts)

    def _v5_11_review_item_metadata_value(
        self,
        item,
        key: str,
        default: str = "",
    ) -> str:
        metadata = getattr(item, "metadata", None)

        if isinstance(metadata, dict):
            value = metadata.get(key, default)

            if value:
                return str(value)

        return default


    def _v5_11_review_item_target_parts(self, item) -> dict:
        target_type = (
            getattr(item, "target_type", "")
            or CrankshaftUIShell._v5_11_review_item_metadata_value(
                self,
                item,
                "target_type",
            )
            or "unresolved"
        )
        target_label = (
            getattr(item, "target_label", "")
            or getattr(item, "target_node_label", "")
            or CrankshaftUIShell._v5_11_review_item_metadata_value(
                self,
                item,
                "target_label",
            )
            or CrankshaftUIShell._v5_11_review_item_metadata_value(
                self,
                item,
                "target_node_label",
            )
            or ""
        )
        target_id = (
            getattr(item, "target_node_id", "")
            or CrankshaftUIShell._v5_11_review_item_metadata_value(
                self,
                item,
                "target_node_id",
            )
            or ""
        )

        return {
            "target_type": target_type,
            "target_label": target_label,
            "target_node_id": target_id,
        }


    def _v5_11_format_review_item_target_line(self, item) -> str:
        target = CrankshaftUIShell._v5_11_review_item_target_parts(self, item)

        line = f"Likely target: {target['target_type']}"

        if target["target_label"]:
            line += f" / {target['target_label']}"

        if target["target_node_id"]:
            line += f" ({target['target_node_id']})"

        return line

    def _v5_11_review_item_context_excerpt(self, item) -> str:
        for attr_name in (
            "context_excerpt",
            "relevant_excerpt",
            "source_excerpt",
            "excerpt",
            "supporting_context",
            "context",
        ):
            value = getattr(item, attr_name, "")

            if value:
                return str(value).strip()

        return ""


    def _v5_11_review_item_why_exists(self, item) -> str:
        for attr_name in (
            "why_exists",
            "rationale",
            "reason",
            "capture_reason",
            "review_reason",
        ):
            value = getattr(item, attr_name, "")

            if value:
                return str(value).strip()

        item_type = getattr(item, "item_type", "") or ""

        if item_type:
            return f"Captured as review item type: {item_type}."

        return ""


    def _v5_11_review_item_related_context_line(self, item) -> str:
        related_label = (
            getattr(item, "related_label", "")
            or getattr(item, "related_node_label", "")
            or getattr(item, "related_child_label", "")
            or getattr(item, "parent_label", "")
            or ""
        )
        related_id = (
            getattr(item, "related_node_id", "")
            or getattr(item, "related_child_node_id", "")
            or getattr(item, "parent_node_id", "")
            or ""
        )
        related_type = (
            getattr(item, "related_type", "")
            or getattr(item, "related_node_type", "")
            or ""
        )

        parts = []

        if related_type:
            parts.append(f"type={related_type}")

        if related_label:
            parts.append(f"label={related_label}")

        if related_id:
            parts.append(f"id={related_id}")

        if not parts:
            return "related context: not available yet"

        return "; ".join(parts)


    def _v5_11_format_selected_review_item_context_block(
        self,
        item,
        *,
        selected_item_id: str,
    ) -> list[str]:
        """
        V5.11.2 Review Item Context Panel.

        Builds compact context for the selected review item without turning the
        panel into a giant raw metadata dump.

        Boundary:
        - display/context only
        - does not answer review items
        - does not edit target
        - does not request revision
        - does not regenerate output
        - does not mutate review status
        """

        selected_status = CrankshaftUIShell._v5_11_review_item_status(
            self,
            item,
        )
        selected_question = CrankshaftUIShell._v5_11_review_item_question(
            self,
            item,
        )
        source_line = CrankshaftUIShell._v5_11_review_item_source_line(
            self,
            item,
        )
        context_excerpt = CrankshaftUIShell._v5_11_review_item_context_excerpt(
            self,
            item,
        )
        why_exists = CrankshaftUIShell._v5_11_review_item_why_exists(
            self,
            item,
        )
        related_line = CrankshaftUIShell._v5_11_review_item_related_context_line(
            self,
            item,
        )

        target_line = CrankshaftUIShell._v5_11_format_review_item_target_line(
            self,
            item,
        )

        if not context_excerpt:
            context_excerpt = (
                "Context excerpt is not available yet. Future collaboration "
                "mode should let the operator ask what this means, where it "
                "came from, or whether the assumption should be revised."
            )

        if not why_exists:
            why_exists = (
                "Capture rationale is not available yet. This item was captured "
                "from parent synthesis review output, but the exact reasoning "
                "has not been classified."
            )

        feedback = getattr(
            self,
            "latest_review_item_regeneration_feedback",
            None,
        )
        feedback_item_id = getattr(feedback, "review_item_id", "") if feedback else ""

        if feedback_item_id == selected_item_id:
            feedback_status_line = (
                "Regeneration feedback: loaded for targeted child."
            )
        else:
            feedback_status_line = (
                "Regeneration feedback: not loaded for this review item yet."
            )

        latest_source = getattr(self, "latest_child_output_source", None)
        latest_source_status = (
            getattr(latest_source, "acceptance_status", "")
            if latest_source is not None
            else ""
        )
        latest_source_label = (
            getattr(latest_source, "child_label", "")
            if latest_source is not None
            else ""
        )
        feedback_target_label = (
            getattr(feedback, "target_child_label", "")
            if feedback is not None
            else ""
        )

        if (
            feedback_item_id == selected_item_id
            and latest_source is not None
            and latest_source_label == feedback_target_label
            and latest_source_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        ):
            regenerated_review_status_line = (
                "Regenerated output review: accepted; upward write not run yet."
            )
        elif (
            feedback_item_id == selected_item_id
            and latest_source is not None
            and latest_source_label == feedback_target_label
            and latest_source_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
        ):
            regenerated_review_status_line = (
                "Regenerated output review: rejected; item remains available."
            )
        elif (
            feedback_item_id == selected_item_id
            and latest_source is not None
            and latest_source_label == feedback_target_label
            and latest_source_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
        ):
            regenerated_review_status_line = (
                "Regenerated output review: awaiting operator acceptance."
            )
        elif feedback_item_id == selected_item_id:
            regenerated_review_status_line = (
                "Regenerated output review: no matching generated output yet."
            )
        else:
            regenerated_review_status_line = (
                "Regenerated output review: not linked to this review item."
            )
        
        bridge_result = getattr(
            self,
            "latest_child_output_upward_source_bridge_result",
            None,
        )
        bridge_bridged = bool(getattr(bridge_result, "bridged", False))

        if (
            feedback_item_id == selected_item_id
            and latest_source is not None
            and latest_source_label == feedback_target_label
            and latest_source_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
            and bridge_bridged
        ):
            upward_write_status_line = (
                "Upward write: complete for accepted regenerated output."
            )
        elif (
            feedback_item_id == selected_item_id
            and latest_source is not None
            and latest_source_label == feedback_target_label
            and latest_source_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        ):
            upward_write_status_line = (
                "Upward write: pending for accepted regenerated output."
            )
        elif feedback_item_id == selected_item_id:
            upward_write_status_line = (
                "Upward write: waiting for accepted regenerated output."
            )
        else:
            upward_write_status_line = (
                "Upward write: not linked to this review item."
            )

        latest_review_rebuild_origin = getattr(
            self,
            "latest_review_driven_parent_rebuild_origin_item",
            None,
        )
        rebuild_origin_item_id = (
            getattr(latest_review_rebuild_origin, "review_item_id", "")
            if latest_review_rebuild_origin is not None
            else ""
        )
        parent_rebuild_result = getattr(
            self,
            "latest_parent_synthesis_rebuild_result",
            None,
        )

        if (
            selected_item_id
            and rebuild_origin_item_id == selected_item_id
            and getattr(parent_rebuild_result, "rebuilt", False)
        ):
            parent_rebuild_status_line = (
                "Parent rebuild: complete from revised child output; "
                "review reconciliation still pending."
            )
        elif feedback_item_id == selected_item_id and bridge_bridged:
            parent_rebuild_status_line = (
                "Parent rebuild: revised upward source ready for rebuild."
            )
        elif feedback_item_id == selected_item_id:
            parent_rebuild_status_line = (
                "Parent rebuild: waiting for revised upward source."
            )
        else:
            parent_rebuild_status_line = (
                "Parent rebuild: not linked to this review item."
            )

        latest_regeneration_message = getattr(
            self,
            "latest_child_output_regeneration_message",
            "No child output regeneration has been requested yet.",
        )

        if feedback_item_id == selected_item_id and str(
            latest_regeneration_message or ""
        ).startswith("Regenerated child output"):
            regeneration_status_line = (
                "Regeneration run: completed; output remains unaccepted."
            )
        elif feedback_item_id == selected_item_id:
            regeneration_status_line = (
                "Regeneration run: not run yet for this loaded feedback."
            )
        else:
            regeneration_status_line = (
                "Regeneration run: not linked to this review item."
            )

        action_hint = "Available actions: Resolve / Defer / Ignore / Request Revision"

        if selected_status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED:
            action_hint = "This item is resolved. You can still change status if needed."
        elif selected_status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED:
            action_hint = "This item is deferred for later review."
        elif selected_status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED:
            action_hint = "This item is ignored unless reopened later."
        elif selected_status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
            action_hint = (
                "Revision requested. Later slices will route this to a target child "
                "and load regeneration feedback."
            )

        return [
            f"ID: {selected_item_id}",
            f"Status: {selected_status}",
            f"Lifecycle: {action_hint}",
            feedback_status_line,
            regeneration_status_line,
            regenerated_review_status_line,
            upward_write_status_line,
            parent_rebuild_status_line,
            f"Source: {source_line}",
            target_line,
            f"Related context: {related_line}",
            "",
            "Question / prompt:",
            selected_question,
            "",
            "Context excerpt:",
            context_excerpt,
            "",
            "Why this item exists:",
            why_exists,
            "",
            "Future collaboration mode:",
            "- ask for context, e.g. “Who is Lily?”",
            "- revise the premise if the generated assumption is wrong",
            "- redirect the item to a child, parent, or operator/global target",
            "- use AI assistance later through Use Recommended",
            "",
            "Available now in V5.11.9:",
            "- select next open item",
            "- request revision",
            "- target selected node / parent / unresolved",
            "- load targeted review item as regeneration feedback",
            "- regenerate targeted child output from loaded feedback",
            "- review / accept / reject regenerated child output",
            "- write accepted regenerated output upward",
            "- rebuild parent draft from revised upward source",
            "- mark resolved / deferred / ignored",
            "",
            "Available in later V5.11 slices:",
            "- select item explicitly from the list",
            "- answer freeform",
            "- edit target",
            "- load as regeneration feedback",
        ]

    def _v5_11_selected_review_item_id(self, items: list) -> str:
        selected_id = getattr(
            self,
            "objective_tree_review_collaboration_selected_item_id",
            None,
        )

        if selected_id:
            return selected_id

        if not items:
            return ""

        return CrankshaftUIShell._v5_11_review_item_identifier(
            self,
            items[0],
            0,
        )

    # ============================================================
    # PROJECT CRANKSHAFT V5.11.3
    # REVIEW ITEM LIFECYCLE ACTIONS
    # ============================================================
    #
    # Purpose:
    # - Make captured review items actionable from the Review / Collaboration
    #   panel.
    # - Apply operator-controlled lifecycle statuses to the selected review item.
    # - Keep the center map review counts current after status changes.
    #
    # Boundary:
    # - status/lifecycle actions only
    # - does not capture freeform answers
    # - does not edit targets
    # - does not request regeneration
    # - does not regenerate child output
    # - does not rebuild parent synthesis
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_find_review_item_by_id(
        self,
        review_item_id: str,
    ):
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)

        for index, item in enumerate(items):
            item_id = CrankshaftUIShell._v5_11_review_item_identifier(
                self,
                item,
                index,
            )

            if item_id == review_item_id:
                return item

        return None


    def _v5_11_select_review_item(
        self,
        review_item_id: str,
        *,
        message: str = "",
    ) -> bool:
        if not review_item_id:
            return False

        item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            review_item_id,
        )

        if item is None:
            return False

        self.objective_tree_review_collaboration_selected_item_id = review_item_id

        if message:
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        return True


    def _v5_11_select_next_open_review_item(self) -> bool:
        """
        Select the next open review item after the currently selected item.

        V5.11 behavior originally selected the first open item, which was
        sufficient when the operator closed items one by one. V5.12.6 Node
        Chat requires navigation across still-open issues without resolving
        the current conversation first, so this now cycles forward and wraps.
        """

        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)

        open_item_ids = []

        for index, item in enumerate(items):
            status = CrankshaftUIShell._v5_11_review_item_status(self, item)

            if status != PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN:
                continue

            open_item_ids.append(
                CrankshaftUIShell._v5_11_review_item_identifier(
                    self,
                    item,
                    index,
                )
            )

        if not open_item_ids:
            message = "No open review item is available to select."

            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        current_item_id = str(
            getattr(
                self,
                "objective_tree_review_collaboration_selected_item_id",
                "",
            )
            or ""
        ).strip()

        if current_item_id in open_item_ids:
            current_index = open_item_ids.index(current_item_id)
            next_item_id = open_item_ids[(current_index + 1) % len(open_item_ids)]
        else:
            next_item_id = open_item_ids[0]

        message = f"Selected next open review item: {next_item_id}"

        selected = CrankshaftUIShell._v5_11_select_review_item(
            self,
            next_item_id,
            message=message,
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        return selected

    def _v5_11_set_selected_review_item_status(
        self,
        new_status: str,
        *,
        reason: str,
    ) -> bool:
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)
        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        if not selected_item_id:
            message = "Cannot update review item status: no review item selected."

            self.latest_parent_synthesis_review_status_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        before_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        CrankshaftUIShell.update_latest_parent_synthesis_review_item_status(
            self,
            review_item_id=selected_item_id,
            new_status=new_status,
            reason=reason,
        )

        after_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        updated_item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )
        updated_status = (
            CrankshaftUIShell._v5_11_review_item_status(self, updated_item)
            if updated_item is not None
            else ""
        )

        if updated_status != new_status and before_result is not None:
            # V5.11.3 fallback for lightweight/fake review item objects used by
            # UI smoke tests. The production path above remains the canonical
            # V5.9.5 backend updater for real review capture results.
            for index, item in enumerate(
                list(getattr(before_result, "review_items", []) or [])
            ):
                item_id = CrankshaftUIShell._v5_11_review_item_identifier(
                    self,
                    item,
                    index,
                )

                if item_id == selected_item_id:
                    setattr(item, "status", new_status)
                    break

            review_items = list(getattr(before_result, "review_items", []) or [])
            open_count = sum(
                1
                for item in review_items
                if CrankshaftUIShell._v5_11_review_item_status(self, item)
                == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN
            )

            try:
                before_result.open_item_count = open_count
            except Exception:
                pass

            self.latest_parent_synthesis_review_capture_result = before_result
            after_result = before_result

            self.latest_parent_synthesis_review_status_message = (
                f"Updated review item {selected_item_id} to {new_status}."
            )
            self.latest_parent_synthesis_review_capture_message = (
                self.latest_parent_synthesis_review_status_message
            )

        self.objective_tree_review_collaboration_selected_item_id = selected_item_id

        message = getattr(
            self,
            "latest_parent_synthesis_review_status_message",
            f"Updated review item {selected_item_id} to {new_status}.",
        )

        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        # V5.12.3.1: also covers the SimpleNamespace fallback path used in
        # focused lifecycle tests, which may not persist through node metadata.
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(
            self
        )

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        updated_item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )
        updated_status = (
            CrankshaftUIShell._v5_11_review_item_status(self, updated_item)
            if updated_item is not None
            else ""
        )

        return updated_status == new_status

    def _v5_11_resolve_selected_review_item(self) -> bool:
        return CrankshaftUIShell._v5_11_set_selected_review_item_status(
            self,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            reason="Operator marked selected review item resolved from V5.11.3 panel.",
        )


    def _v5_11_defer_selected_review_item(self) -> bool:
        return CrankshaftUIShell._v5_11_set_selected_review_item_status(
            self,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
            reason="Operator deferred selected review item from V5.11.3 panel.",
        )


    def _v5_11_ignore_selected_review_item(self) -> bool:
        return CrankshaftUIShell._v5_11_set_selected_review_item_status(
            self,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
            reason="Operator ignored selected review item from V5.11.3 panel.",
        )


    def _v5_11_request_revision_for_selected_review_item(self) -> bool:
        return CrankshaftUIShell._v5_11_set_selected_review_item_status(
            self,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            reason=(
                "Operator requested revision for selected review item from "
                "V5.11.3 panel."
            ),
        )


    # ============================================================
    # PROJECT CRANKSHAFT V5.11.4
    # REVIEW ITEM REVISION TARGETING
    # ============================================================
    #
    # Purpose:
    # - Let the operator assign a selected review item to a revision target.
    # - Supports selected ObjectiveTree node, parent/workstream, or unresolved.
    # - Prepares later regeneration bridge work without starting regeneration.
    #
    # Boundary:
    # - target metadata only
    # - does not answer review items
    # - does not regenerate child output
    # - does not rebuild parent synthesis
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_selected_review_target_parent_node(self):
        tree, parent_node = CrankshaftUIShell._v5_10_selected_center_workflow_parent(
            self
        )

        if tree is None or parent_node is None:
            return None

        return parent_node


    def _v5_11_selected_objective_node_for_review_target(self):
        tree = getattr(self, "objective_tree_state", None)
        selected_node_id = getattr(self, "selected_objective_node_id", None)

        if tree is None or not selected_node_id:
            return None

        nodes_by_id = getattr(tree, "nodes_by_id", {}) or {}

        if selected_node_id not in nodes_by_id:
            return None

        return tree.get_node(selected_node_id)


    def _v5_11_apply_selected_review_item_target(
        self,
        *,
        target_type: str,
        target_node_id: str = "",
        target_label: str = "",
        reason: str,
    ) -> bool:
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)
        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        if not selected_item_id:
            message = "Cannot target review item: no review item selected."

            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )

        if item is None:
            message = f"Cannot target review item: {selected_item_id} was not found."

            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        try:
            setattr(item, "target_type", target_type)
            setattr(item, "target_node_id", target_node_id)
            setattr(item, "target_label", target_label)
        except Exception:
            pass

        metadata = getattr(item, "metadata", None)

        if not isinstance(metadata, dict):
            metadata = {}

            try:
                setattr(item, "metadata", metadata)
            except Exception:
                metadata = {}

        metadata["target_type"] = target_type
        metadata["target_node_id"] = target_node_id
        metadata["target_label"] = target_label
        metadata["target_reason"] = reason
        metadata["targeting_version"] = "V5.11.4"

        self.objective_tree_review_collaboration_selected_item_id = selected_item_id

        if target_type == "unresolved":
            message = f"Cleared target for review item {selected_item_id}."
        else:
            message = (
                f"Targeted review item {selected_item_id} to "
                f"{target_type}: {target_label or target_node_id or 'unknown'}."
            )

        self.objective_tree_review_collaboration_message = message
        self.latest_parent_synthesis_review_status_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._persist_latest_review_capture_status_to_selected_node(
            self
        )
        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return True


    def _v5_11_target_selected_review_item_to_selected_node(self) -> bool:
        node = CrankshaftUIShell._v5_11_selected_objective_node_for_review_target(
            self
        )

        if node is None:
            return CrankshaftUIShell._v5_11_apply_selected_review_item_target(
                self,
                target_type="unresolved",
                target_node_id="",
                target_label="",
                reason="No selected ObjectiveTree node was available.",
            )

        node_id = getattr(node, "objective_node_id", "") or ""
        label = getattr(node, "label", "") or node_id

        # V5.11.4 rule:
        # Revision targeting should be anchored to the review capture parent
        # when available, not only to the current center-map workflow parent.
        # This prevents a selected child card from being misclassified as the
        # parent/workstream target.
        capture_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )
        capture_parent_id = (
            getattr(capture_result, "objective_node_id", "")
            if capture_result is not None
            else ""
        )

        if capture_parent_id:
            parent_id = capture_parent_id
        else:
            parent_node = CrankshaftUIShell._v5_11_selected_review_target_parent_node(
                self
            )
            parent_id = (
                getattr(parent_node, "objective_node_id", "")
                if parent_node is not None
                else ""
            )

        target_type = "parent" if node_id == parent_id else "child"

        return CrankshaftUIShell._v5_11_apply_selected_review_item_target(
            self,
            target_type=target_type,
            target_node_id=node_id,
            target_label=label,
            reason="Operator targeted selected review item to selected ObjectiveTree node.",
        )


    def _v5_11_target_selected_review_item_to_parent(self) -> bool:
        # V5.11.4 rule:
        # Target Parent should prefer the review capture owner. If the review
        # items were captured from Character System, then parent targeting
        # should resolve to Character System even if the operator currently
        # has Protagonist selected on the map.
        capture_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        capture_parent_id = (
            getattr(capture_result, "objective_node_id", "")
            if capture_result is not None
            else ""
        )

        tree = getattr(self, "objective_tree_state", None)

        if (
            tree is not None
            and capture_parent_id
            and capture_parent_id in getattr(tree, "nodes_by_id", {})
        ):
            parent_node = tree.get_node(capture_parent_id)
        else:
            parent_node = CrankshaftUIShell._v5_11_selected_review_target_parent_node(
                self
            )

        if parent_node is None:
            return CrankshaftUIShell._v5_11_apply_selected_review_item_target(
                self,
                target_type="unresolved",
                target_node_id="",
                target_label="",
                reason="No parent/workstream target was available.",
            )

        parent_id = getattr(parent_node, "objective_node_id", "") or ""
        label = getattr(parent_node, "label", "") or parent_id

        return CrankshaftUIShell._v5_11_apply_selected_review_item_target(
            self,
            target_type="parent",
            target_node_id=parent_id,
            target_label=label,
            reason="Operator targeted selected review item to parent/workstream.",
        )


    def _v5_11_clear_selected_review_item_target(self) -> bool:
        return CrankshaftUIShell._v5_11_apply_selected_review_item_target(
            self,
            target_type="unresolved",
            target_node_id="",
            target_label="",
            reason="Operator cleared selected review item target.",
        )

    # ============================================================
    # PROJECT CRANKSHAFT V5.11.5
    # REVIEW ITEM TO TARGETED REGENERATION FEEDBACK BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Convert the selected revision-requested review item into regeneration
    #   feedback for its targeted child ObjectiveTree node.
    # - Bridge V5.11 Review / Collaboration selection into the existing V5.9.6
    #   review-to-regeneration feedback path.
    #
    # Boundary:
    # - feedback bridge only
    # - does not regenerate child output
    # - does not accept child output
    # - does not write upward-source metadata
    # - does not rebuild parent synthesis
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_load_selected_review_item_as_regeneration_feedback(self) -> bool:
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)
        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        if not selected_item_id:
            message = (
                "Cannot load regeneration feedback: no review item is selected."
            )
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )

        if item is None:
            message = (
                f"Cannot load regeneration feedback: review item "
                f"{selected_item_id} was not found."
            )
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        status = CrankshaftUIShell._v5_11_review_item_status(self, item)

        if status != PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
            message = (
                "Cannot load regeneration feedback: selected review item must "
                "be marked revision_requested first."
            )
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        target = CrankshaftUIShell._v5_11_review_item_target_parts(self, item)
        target_type = target.get("target_type", "unresolved")
        target_label = target.get("target_label", "")
        target_node_id = target.get("target_node_id", "")

        if target_type != "child" or not target_label:
            message = (
                "Cannot load regeneration feedback: selected review item must "
                "target a child node first."
            )
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        bridge_ref = f"operator_v5_11_5_review_to_regeneration_{selected_item_id}"

        try:
            feedback = build_regeneration_feedback_from_review_item(
                item,
                target_child_label=target_label,
                operator_bridge_ref=bridge_ref,
            )
        except Exception as exc:
            message = (
                "Cannot load regeneration feedback: existing V5.9.6 bridge "
                f"rejected the selected review item: {exc}"
            )
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        self.latest_review_item_regeneration_feedback = feedback

        blocking_flags = getattr(feedback, "blocking_flags", []) or []

        if blocking_flags:
            message = (
                "Cannot load regeneration feedback: "
                f"{blocking_flags}."
            )
            self.latest_review_item_regeneration_feedback_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        regeneration_notes = getattr(feedback, "regeneration_notes", "") or ""

        self.latest_child_output_regeneration_operator_notes = regeneration_notes
        self.latest_child_output_regeneration_message = (
            f"Loaded targeted review item {selected_item_id} as regeneration "
            f"notes for {target_label}. Regeneration has not run yet."
        )
        self.latest_review_item_regeneration_feedback_message = (
            f"Loaded targeted review item {selected_item_id} as regeneration "
            f"feedback for child {target_label}."
        )
        self.objective_tree_review_collaboration_message = (
            self.latest_review_item_regeneration_feedback_message
        )

        if target_node_id:
            tree = getattr(self, "objective_tree_state", None)
            nodes_by_id = getattr(tree, "nodes_by_id", {}) if tree is not None else {}

            if target_node_id in nodes_by_id:
                self.selected_objective_node_id = target_node_id
                self.objective_tree_selection_message = (
                    f"Selected regeneration feedback target child: {target_label}"
                )

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(self.latest_review_item_regeneration_feedback_message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_review_item_regeneration_feedback_message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        try:
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)
        except Exception:
            pass

        return True

    # ============================================================
    # PROJECT CRANKSHAFT V5.11.6
    # TARGETED FEEDBACK TO CHILD OUTPUT REGENERATION
    # ============================================================
    #
    # Purpose:
    # - Use loaded V5.11.5 targeted review feedback as operator notes for
    #   child output regeneration.
    # - Regenerate only the targeted child ObjectiveTree node.
    #
    # Boundary:
    # - operator-triggered regeneration only
    # - regenerated output remains generated/unaccepted
    # - does not accept child output
    # - does not write upward-source metadata
    # - does not rebuild parent synthesis
    # - does not resolve review items automatically
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_find_objective_node_by_label(
        self,
        label: str,
    ):
        tree = getattr(self, "objective_tree_state", None)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return None

        target_label = str(label or "").strip()

        if not target_label:
            return None

        for node in tree.nodes_by_id.values():
            if getattr(node, "label", "") == target_label:
                return node

        return None


    def _v5_11_regenerate_child_output_from_loaded_feedback(self) -> bool:
        feedback = getattr(
            self,
            "latest_review_item_regeneration_feedback",
            None,
        )

        if feedback is None:
            message = (
                "Cannot regenerate from review feedback: no targeted feedback "
                "has been loaded yet."
            )
            self.latest_child_output_regeneration_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        target_child_label = str(
            getattr(feedback, "target_child_label", "") or ""
        ).strip()
        regeneration_notes = str(
            getattr(feedback, "regeneration_notes", "") or ""
        ).strip()

        if not target_child_label:
            message = (
                "Cannot regenerate from review feedback: loaded feedback has "
                "no target child label."
            )
            self.latest_child_output_regeneration_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        if not regeneration_notes:
            message = (
                "Cannot regenerate from review feedback: loaded feedback has "
                "no regeneration notes."
            )
            self.latest_child_output_regeneration_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        target_node = CrankshaftUIShell._v5_11_find_objective_node_by_label(
            self,
            target_child_label,
        )

        if target_node is None:
            message = (
                "Cannot regenerate from review feedback: target child "
                f"{target_child_label} was not found in the ObjectiveTree."
            )
            self.latest_child_output_regeneration_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        target_node_id = getattr(target_node, "objective_node_id", "") or ""

        if not target_node_id:
            message = (
                "Cannot regenerate from review feedback: target child has no "
                "ObjectiveTree node id."
            )
            self.latest_child_output_regeneration_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        self.selected_objective_node_id = target_node_id
        self.objective_tree_selection_message = (
            f"Selected V5.11.6 regeneration target child: {target_child_label}"
        )
        self.latest_child_output_regeneration_operator_notes = regeneration_notes

        result = CrankshaftUIShell._main_workflow_regenerate_child_output_with_operator_notes(
            self
        )

        source = getattr(self, "latest_child_output_source", None)

        if not result or source is None:
            message = getattr(
                self,
                "latest_child_output_regeneration_message",
                "Child output regeneration from targeted feedback failed.",
            )
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        message = (
            f"Regenerated child output for {target_child_label} from loaded "
            "targeted review feedback. Output remains unaccepted."
        )

        self.latest_child_output_regeneration_message = message
        self.latest_child_output_generation_message = (
            f"Generated V5.8.2 child output for {target_child_label}. "
            "V5.11.6 targeted review feedback regeneration applied; "
            "output remains unaccepted until operator acceptance."
        )
        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        try:
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)
        except Exception:
            pass

        return True
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.11.7
    # REGENERATED CHILD OUTPUT REVIEW / ACCEPTANCE BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Let the operator review, accept, or reject the child output regenerated
    #   from V5.11.6 targeted review feedback.
    # - Reuse existing V5.8.3 child-output review/accept/reject methods.
    #
    # Boundary:
    # - review/acceptance state only
    # - does not write upward-source metadata
    # - does not rebuild parent synthesis
    # - does not resolve review items automatically
    # - does not recapture review items
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_latest_regenerated_child_output_matches_loaded_feedback(
        self,
    ) -> tuple[bool, str]:
        feedback = getattr(
            self,
            "latest_review_item_regeneration_feedback",
            None,
        )

        if feedback is None:
            return (
                False,
                "No targeted review feedback has been loaded yet.",
            )

        target_child_label = str(
            getattr(feedback, "target_child_label", "") or ""
        ).strip()

        if not target_child_label:
            return (
                False,
                "Loaded review feedback has no target child label.",
            )

        source = getattr(self, "latest_child_output_source", None)

        if source is None:
            return (
                False,
                "No regenerated child output is available for review.",
            )

        source_child_label = str(getattr(source, "child_label", "") or "").strip()

        if source_child_label != target_child_label:
            return (
                False,
                (
                    "Latest child output does not match loaded feedback target: "
                    f"expected {target_child_label}, got {source_child_label or 'none'}."
                ),
            )

        return True, f"Latest regenerated child output matches {target_child_label}."


    def _v5_11_open_regenerated_child_output_review(self) -> bool:
        matches, message = (
            CrankshaftUIShell._v5_11_latest_regenerated_child_output_matches_loaded_feedback(
                self
            )
        )

        if not matches:
            self.latest_child_output_review_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        source = getattr(self, "latest_child_output_source", None)
        child_label = getattr(source, "child_label", "child")

        self.latest_child_output_review_message = (
            f"Opened regenerated child output review for {child_label}."
        )
        self.objective_tree_review_collaboration_message = (
            self.latest_child_output_review_message
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_review_message)

        try:
            CrankshaftUIShell.open_child_output_review_window(self)
        except Exception:
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        return True


    def _v5_11_accept_regenerated_child_output_for_review_loop(self) -> bool:
        matches, message = (
            CrankshaftUIShell._v5_11_latest_regenerated_child_output_matches_loaded_feedback(
                self
            )
        )

        if not matches:
            self.latest_child_output_review_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        result = CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
            self
        )

        source = getattr(self, "latest_child_output_source", None)

        if not result or source is None:
            message = getattr(
                self,
                "latest_child_output_review_message",
                "Could not accept regenerated child output.",
            )
            self.objective_tree_review_collaboration_message = message
            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        child_label = getattr(source, "child_label", "child")
        message = (
            f"Accepted regenerated child output for {child_label}. "
            "Upward write has not run yet."
        )

        self.latest_child_output_review_message = message
        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return True


    def _v5_11_reject_regenerated_child_output_for_review_loop(self) -> bool:
        matches, message = (
            CrankshaftUIShell._v5_11_latest_regenerated_child_output_matches_loaded_feedback(
                self
            )
        )

        if not matches:
            self.latest_child_output_review_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        result = CrankshaftUIShell._main_workflow_reject_child_output_for_upward_synthesis(
            self
        )

        source = getattr(self, "latest_child_output_source", None)

        if not result or source is None:
            message = getattr(
                self,
                "latest_child_output_review_message",
                "Could not reject regenerated child output.",
            )
            self.objective_tree_review_collaboration_message = message
            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        child_label = getattr(source, "child_label", "child")
        message = (
            f"Rejected regenerated child output for {child_label}. "
            "Review item remains available for later revision."
        )

        self.latest_child_output_review_message = message
        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return True
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.11.8
    # ACCEPTED REGENERATED OUTPUT UPWARD WRITE BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Write an accepted regenerated child output upward as current child
    #   source metadata for parent synthesis.
    # - Reuse existing V5.8.4 accepted-output upward source bridge.
    #
    # Boundary:
    # - upward-source write only
    # - does not rebuild parent synthesis
    # - does not resolve review items automatically
    # - does not recapture review items
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_write_accepted_regenerated_child_output_upward_source(
        self,
    ) -> bool:
        matches, message = (
            CrankshaftUIShell._v5_11_latest_regenerated_child_output_matches_loaded_feedback(
                self
            )
        )

        if not matches:
            self.latest_child_output_upward_source_bridge_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        source = getattr(self, "latest_child_output_source", None)

        if source is None:
            message = "Cannot write regenerated output upward: no child output exists."

            self.latest_child_output_upward_source_bridge_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        child_label = getattr(source, "child_label", "child")
        child_node_id = getattr(source, "child_objective_node_id", "") or ""

        if (
            getattr(source, "acceptance_status", "")
            != CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        ):
            message = (
                f"Cannot write regenerated output upward for {child_label}: "
                "regenerated output has not been accepted yet."
            )

            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        if child_node_id:
            self.selected_objective_node_id = child_node_id
            self.objective_tree_selection_message = (
                f"Selected V5.11.8 upward-write target child: {child_label}"
            )

        result = CrankshaftUIShell._main_workflow_write_accepted_child_output_upward_source(
            self
        )

        bridge_result = getattr(
            self,
            "latest_child_output_upward_source_bridge_result",
            None,
        )

        if not result or bridge_result is None or not getattr(
            bridge_result,
            "bridged",
            False,
        ):
            message = getattr(
                self,
                "latest_child_output_upward_source_bridge_message",
                "Accepted regenerated child output upward-source write failed.",
            )

            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        message = (
            f"Wrote accepted regenerated child output for {child_label} upward. "
            "Parent synthesis has not been rebuilt yet."
        )

        self.latest_child_output_upward_source_bridge_message = message
        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        try:
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)
        except Exception:
            pass

        return True

    # ============================================================
    # PROJECT CRANKSHAFT V5.11.9
    # REVIEW-DRIVEN REVISED PARENT SYNTHESIS REBUILD BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Rebuild the parent synthesis draft after an accepted regenerated child
    #   output has been written upward.
    # - Reuse the existing V5.9.7 parent synthesis rebuild path.
    # - Preserve a lightweight snapshot of the originating review item before
    #   rebuild clears the old draft's stale capture state.
    #
    # Boundary:
    # - parent draft rebuild only
    # - does not attach rebuilt artifact automatically
    # - does not resolve review items automatically
    # - does not recapture review items automatically
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment

    def _v5_11_rebuild_parent_synthesis_from_revised_feedback(self) -> bool:
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)
        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        if not selected_item_id:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                "no review item is selected."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        origin_item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )

        if origin_item is None:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                f"selected review item {selected_item_id} was not found."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        origin_status = CrankshaftUIShell._v5_11_review_item_status(
            self,
            origin_item,
        )

        if origin_status != PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                "selected review item must be revision_requested."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        feedback = getattr(
            self,
            "latest_review_item_regeneration_feedback",
            None,
        )
        source = getattr(self, "latest_child_output_source", None)
        bridge_result = getattr(
            self,
            "latest_child_output_upward_source_bridge_result",
            None,
        )

        if feedback is None or source is None:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                "no regenerated child feedback/output is available."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        child_label = str(getattr(source, "child_label", "") or "").strip()
        feedback_child_label = str(
            getattr(feedback, "target_child_label", "") or ""
        ).strip()

        if not child_label or child_label != feedback_child_label:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                "latest child output does not match the loaded feedback target."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        if not getattr(bridge_result, "bridged", False):
            message = (
                f"Cannot rebuild parent synthesis from revision feedback for "
                f"{child_label}: revised child output has not been written upward yet."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        capture_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )
        parent_node_id = (
            getattr(capture_result, "objective_node_id", "")
            if capture_result is not None
            else ""
        )

        if not parent_node_id:
            parent_node_id = str(
                getattr(source, "parent_objective_node_id", "") or ""
            ).strip()

        tree = getattr(self, "objective_tree_state", None)
        nodes_by_id = getattr(tree, "nodes_by_id", {}) if tree is not None else {}

        if not parent_node_id or parent_node_id not in nodes_by_id:
            message = (
                "Cannot rebuild parent synthesis from revision feedback: "
                "owning parent/workstream node was not found."
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        parent_node = tree.get_node(parent_node_id)
        parent_label = getattr(parent_node, "label", "") or parent_node_id

        # Preserve review origin before V5.9.7 correctly clears stale capture
        # state belonging to the prior parent draft.
        self.latest_review_driven_parent_rebuild_origin_item = origin_item

        self.selected_objective_node_id = parent_node_id
        self.objective_tree_selection_message = (
            f"Selected V5.11.9 revised parent rebuild target: {parent_label}"
        )

        rebuilt = (
            CrankshaftUIShell._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs(
                self
            )
        )

        rebuild_result = getattr(
            self,
            "latest_parent_synthesis_rebuild_result",
            None,
        )

        if not rebuilt or rebuild_result is None or not getattr(
            rebuild_result,
            "rebuilt",
            False,
        ):
            message = getattr(
                self,
                "latest_parent_synthesis_rebuild_message",
                "Parent synthesis rebuild from review-driven revision failed.",
            )
            self.latest_review_driven_parent_rebuild_message = message
            self.objective_tree_review_collaboration_message = message

            CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
            return False

        message = (
            f"Rebuilt parent synthesis draft for {parent_label} from revised "
            f"child output for {child_label}. Originating review item remains "
            "pending explicit reconciliation."
        )

        self.latest_review_driven_parent_rebuild_message = message
        self.objective_tree_review_collaboration_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return True

    def _format_v5_11_review_collaboration_panel(self) -> str:
        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)

        if result is None:
            return "\n".join(
                [
                    "V5.11.1 REVIEW / COLLABORATION DASHBOARD",
                    "========================================",
                    "",
                    "Future full AI chat / collaboration system",
                    "",
                    "No captured parent synthesis review items yet.",
                    "",
                    "Entry point:",
                    "- Use the center-map parent action after Capture Review Items.",
                    "- The Review N Items button will activate this panel.",
                    "",
                    "Boundary:",
                    "- dashboard only",
                    "- no answering",
                    "- no revision routing",
                    "- no regeneration",
                    "- no automatic resolution",
                ]
            )

        total_count = int(
            getattr(result, "review_item_count", len(items)) or 0
        )
        open_count = int(getattr(result, "open_item_count", 0) or 0)

        status_counts = {
            "open": 0,
            "revision_requested": 0,
            "resolved": 0,
            "deferred": 0,
            "ignored": 0,
        }

        for item in items:
            status = CrankshaftUIShell._v5_11_review_item_status(self, item)

            if status in status_counts:
                status_counts[status] += 1

        if open_count == 0 and status_counts["open"]:
            open_count = status_counts["open"]

        if total_count == 0 and items:
            total_count = len(items)

        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        selected_item = None

        for index, item in enumerate(items):
            item_id = CrankshaftUIShell._v5_11_review_item_identifier(
                self,
                item,
                index,
            )

            if item_id == selected_item_id:
                selected_item = item
                break

        lines = [
            "V5.11.1 REVIEW / COLLABORATION DASHBOARD",
            "========================================",
            "",
            "Future full AI chat / collaboration system",
            "",
            f"Captured review items: {total_count}",
            (
                "Status: "
                f"{open_count} open; "
                f"{status_counts['revision_requested']} revision requested; "
                f"{status_counts['resolved']} resolved; "
                f"{status_counts['deferred']} deferred; "
                f"{status_counts['ignored']} ignored"
            ),
            "",
            "Review item list:",
        ]

        if not items:
            lines.extend(
                [
                    "- No review items are available in the latest capture.",
                    "",
                    "Selected item:",
                    "No item selected.",
                ]
            )
            return "\n".join(lines)

        for index, item in enumerate(items):
            item_id = CrankshaftUIShell._v5_11_review_item_identifier(
                self,
                item,
                index,
            )
            status = CrankshaftUIShell._v5_11_review_item_status(self, item)
            question = CrankshaftUIShell._v5_11_review_item_question(
                self,
                item,
            )
            marker = ">" if item_id == selected_item_id else "-"
            compact_question = question.replace("\n", " ").strip()

            if len(compact_question) > 120:
                compact_question = compact_question[:117] + "..."

            lines.append(
                f"{marker} {index + 1}. [{status}] {compact_question}"
            )

        lines.append("")
        lines.append("Selected item:")
        lines.append("--------------")

        if selected_item is None:
            lines.append("No item selected.")
        else:
            lines.extend(
                CrankshaftUIShell._v5_11_format_selected_review_item_context_block(
                    self,
                    selected_item,
                    selected_item_id=selected_item_id,
                )
            )

            # V5.12.4:
            # Preview the node/artifact/output grounding that a future live AI
            # collaboration turn will receive. This remains read-only.
            lines.extend(["", ""])
            lines.extend(
                CrankshaftUIShell._v5_12_4_format_selected_review_item_collaboration_context_package(
                    self,
                    selected_item,
                )
            )

            # V5.12.5:
            # Live AI response is grounded in the context package above but
            # remains conversational only until later approved-guidance work.
            lines.extend(["", ""])
            lines.extend(
                CrankshaftUIShell._v5_12_5_format_live_grounded_collaboration_block(
                    self,
                    selected_item,
                )
            )

        return "\n".join(lines)

    def _refresh_v5_11_review_collaboration_panel(self) -> None:
        text_widget = getattr(
            self,
            "objective_tree_review_collaboration_text",
            None,
        )

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_v5_11_review_collaboration_panel(self),
        )
        text_widget.configure(state="disabled")


    def _safe_refresh_v5_11_review_collaboration_panel(self) -> None:
        refresh = getattr(
            self,
            "_refresh_v5_11_review_collaboration_panel",
            None,
        )

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_v5_11_review_collaboration_panel(self)


    def open_v5_11_review_collaboration_panel_from_center_map(self) -> bool:
        """
        Open collaboration from the center-map review/question entry point.

        V5.12.3.1:
        - activate the selected parent/workstream's registered issue capture.

        V5.12.6:
        - Node Chat becomes the primary operator-facing collaboration surface.
        - The preserved V5.11 mechanical dashboard remains accessible in the
          separate Legacy Review Tools tab.
        """

        snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)
        parent_id = str(snapshot.get("parent_id", "") or "").strip()

        if parent_id:
            CrankshaftUIShell._v5_12_3_1_activate_registered_review_capture_for_parent(
                self,
                parent_id,
            )

        notebook = getattr(self, "objective_tree_right_notebook", None)
        node_chat_tab = getattr(self, "objective_tree_node_chat_tab", None)

        if notebook is not None and node_chat_tab is not None:
            try:
                notebook.select(node_chat_tab)
            except Exception:
                pass

        CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)

        message = "Opened V5.12.6 Node Chat for selected workstream issue."

        self.objective_tree_review_collaboration_message = message
        self.node_collaboration_conversation_message = message

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(message)

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        return True

    def _build_right_panels(self, parent: ttk.Frame) -> None:
        """
        V5.2.9 Tabbed Layout Consolidation.
        V5.10.2 Right Workflow Panel Demotion.

        Right panel now shows one support surface at a time:
        - Selected Detail tab: default right-side verification surface.
        - Workflow tab: legacy/fallback action buttons + workflow state.
        - Diagnostics tab: raw/developer views access.

        V5.10.2 rule:
        - center card map owns the operator workflow
        - right Workflow tab remains available but is no longer the default cockpit

        Boundary:
        - layout/display only
        - does not mutate ObjectiveTree
        - does not create ParentOrchestrationUnit
        - does not create ChildWorkAssignment
        - does not create RuntimeTask
        - does not mutate RuntimeTopology
        - does not execute work
        - keeps full inspector/debug surfaces available
        """

        right_frame = ttk.Frame(parent, style="Dark.TFrame")
        right_frame.grid(row=0, column=2, sticky="nsew", padx=(8, 0))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)

        self.objective_tree_right_notebook = ttk.Notebook(right_frame)
        self.objective_tree_right_notebook.grid(row=0, column=0, sticky="nsew")

        workflow_tab = ttk.Frame(
            self.objective_tree_right_notebook,
            style="Dark.TFrame",
        )
        workflow_tab.columnconfigure(0, weight=1)
        workflow_tab.rowconfigure(1, weight=1)

        self.objective_tree_right_notebook.add(
            workflow_tab,
            text="Workflow",
        )

        workflow_actions_frame = ttk.LabelFrame(
            workflow_tab,
            text="Main Workflow Actions — Grouped",
            padding=6,
            style="Dark.TLabelframe",
        )
        workflow_actions_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        workflow_actions_frame.columnconfigure(0, weight=1)

        workflow_actions_notebook = ttk.Notebook(workflow_actions_frame)
        workflow_actions_notebook.grid(row=0, column=0, sticky="ew")

        # V5.8.9 grouped workflow actions.
        #
        # Purpose:
        # - reduce vertical button pile
        # - restore Workflow State readability
        # - keep all existing workflow commands available
        # - layout only; no backend behavior changes
        #
        # Groups:
        # - Tree
        # - Child Output
        # - Parent Synthesis
        # - Review / Attach

        tree_actions_tab = ttk.Frame(
            workflow_actions_notebook,
            style="Dark.TFrame",
            padding=6,
        )
        tree_actions_tab.columnconfigure(0, weight=1)
        tree_actions_tab.columnconfigure(1, weight=1)
        tree_actions_tab.columnconfigure(2, weight=1)

        workflow_actions_notebook.add(
            tree_actions_tab,
            text="Tree",
        )

        ttk.Button(
            tree_actions_tab,
            text="Propose Subchildren",
            command=self._main_workflow_propose_subchildren_for_selected_node,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            tree_actions_tab,
            text="Open Proposal Review",
            command=self._main_workflow_open_proposal_review,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            tree_actions_tab,
            text="Preview Tree Nodes",
            command=self._main_workflow_preview_objective_tree_nodes,
            style="Dark.TButton",
        ).grid(row=0, column=2, pady=(0, 4), sticky="ew")

        ttk.Button(
            tree_actions_tab,
            text="Apply Preview",
            command=self._main_workflow_apply_preview_to_objective_tree,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), sticky="ew")

        ttk.Button(
            tree_actions_tab,
            text="Form Parent Assignments",
            command=self._main_workflow_form_parent_assignments,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), sticky="ew")

        ttk.Button(
            tree_actions_tab,
            text="Link Tree + Assignments",
            command=self._main_workflow_link_objective_tree_to_parent_assignments,
            style="Dark.TButton",
        ).grid(row=1, column=2, sticky="ew")

        child_output_actions_tab = ttk.Frame(
            workflow_actions_notebook,
            style="Dark.TFrame",
            padding=6,
        )
        child_output_actions_tab.columnconfigure(0, weight=1)
        child_output_actions_tab.columnconfigure(1, weight=1)
        child_output_actions_tab.columnconfigure(2, weight=1)

        workflow_actions_notebook.add(
            child_output_actions_tab,
            text="Child Output",
        )

        ttk.Button(
            child_output_actions_tab,
            text="Generate Child Output",
            command=self._main_workflow_generate_child_output_for_selected_node,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Open Child Output Review",
            command=self.open_child_output_review_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Accept Child Output",
            command=self._main_workflow_accept_child_output_for_upward_synthesis,
            style="Dark.TButton",
        ).grid(row=0, column=2, pady=(0, 4), sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Write Upward Source",
            command=self._main_workflow_write_accepted_child_output_upward_source,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Add Regen Note",
            command=self._main_workflow_set_child_output_regeneration_notes,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Regenerate Output",
            command=self._main_workflow_regenerate_child_output_with_operator_notes,
            style="Dark.TButton",
        ).grid(row=1, column=2, sticky="ew")

        ttk.Button(
            child_output_actions_tab,
            text="Load Review Feedback",
            command=self._main_workflow_load_review_feedback_for_selected_child_regeneration,
            style="Dark.TButton",
        ).grid(row=2, column=0, padx=(0, 6), pady=(4, 0), sticky="ew")

        parent_synthesis_actions_tab = ttk.Frame(
            workflow_actions_notebook,
            style="Dark.TFrame",
            padding=6,
        )
        parent_synthesis_actions_tab.columnconfigure(0, weight=1)
        parent_synthesis_actions_tab.columnconfigure(1, weight=1)
        parent_synthesis_actions_tab.columnconfigure(2, weight=1)

        workflow_actions_notebook.add(
            parent_synthesis_actions_tab,
            text="Parent Synthesis",
        )

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Build Synthesis Packet",
            command=self._main_workflow_build_parent_synthesis_packet,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Open Synthesis Preview",
            command=self.open_parent_synthesis_packet_preview_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Check Synthesis Readiness",
            command=self._main_workflow_check_parent_synthesis_readiness,
            style="Dark.TButton",
        ).grid(row=0, column=2, pady=(0, 4), sticky="ew")

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Generate Synthesis Draft",
            command=self._main_workflow_generate_parent_synthesis_artifact,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), sticky="ew")

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Build Ready Parent Draft",
            command=self._main_workflow_build_ready_parent_synthesis_draft,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), sticky="ew")

        ttk.Button(
            parent_synthesis_actions_tab,
            text="Rebuild Parent Draft",
            command=self._main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs,
            style="Dark.TButton",
        ).grid(row=2, column=0, padx=(0, 6), pady=(4, 0), sticky="ew")

        review_attach_actions_tab = ttk.Frame(
            workflow_actions_notebook,
            style="Dark.TFrame",
            padding=6,
        )
        review_attach_actions_tab.columnconfigure(0, weight=1)
        review_attach_actions_tab.columnconfigure(1, weight=1)
        review_attach_actions_tab.columnconfigure(2, weight=1)

        workflow_actions_notebook.add(
            review_attach_actions_tab,
            text="Review / Attach",
        )

        ttk.Button(
            review_attach_actions_tab,
            text="Approve + Attach Synthesis",
            command=self._main_workflow_attach_parent_synthesis_artifact,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            review_attach_actions_tab,
            text="Capture Review Items",
            command=self._main_workflow_capture_parent_synthesis_review_items,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            review_attach_actions_tab,
            text="Resolve First Open",
            command=self._main_workflow_resolve_first_open_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            review_attach_actions_tab,
            text="Defer First Open",
            command=self._main_workflow_defer_first_open_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), pady=(0, 4), sticky="ew")

        ttk.Button(
            review_attach_actions_tab,
            text="Ignore First Open",
            command=self._main_workflow_ignore_first_open_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=2, pady=(0, 4), sticky="ew")

        ttk.Button(
            review_attach_actions_tab,
            text="Request Revision",
            command=self._main_workflow_request_revision_for_first_open_review_item,
            style="Dark.TButton",
        ).grid(row=2, column=0, padx=(0, 6), sticky="ew")

        workflow_state_frame = ttk.LabelFrame(
            workflow_tab,
            text="Workflow State",
            padding=8,
            style="Dark.TLabelframe",
        )
        workflow_state_frame.grid(row=1, column=0, sticky="nsew")
        workflow_state_frame.columnconfigure(0, weight=1)
        workflow_state_frame.rowconfigure(0, weight=1)

        self.objective_tree_workflow_state_text = self._make_text_widget(
            workflow_state_frame,
            height=24,
        )
        self.objective_tree_workflow_state_text.grid(row=0, column=0, sticky="nsew")

        selected_detail_tab = ttk.Frame(
            self.objective_tree_right_notebook,
            style="Dark.TFrame",
        )
        selected_detail_tab.columnconfigure(0, weight=1)
        selected_detail_tab.rowconfigure(1, weight=1)

        self.objective_tree_right_notebook.add(
            selected_detail_tab,
            text="Selected Detail",
        )

        selected_button_frame = ttk.Frame(
            selected_detail_tab,
            style="Dark.TFrame",
        )
        selected_button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        selected_button_frame.columnconfigure(4, weight=1)

        ttk.Button(
            selected_button_frame,
            text="Refresh Detail",
            command=self._refresh_selected_objective_detail_panel,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            selected_button_frame,
            text="Open Full Inspector",
            command=self.open_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            selected_button_frame,
            text="Generate Higher Root Draft",
            command=lambda: CrankshaftUIShell._v5_13_11_generate_higher_root_draft_manual_action(self),
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            selected_button_frame,
            text="Attach Higher Root Draft",
            command=lambda: CrankshaftUIShell._v5_13_12_attach_higher_root_draft_manual_action(self),
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            selected_button_frame,
            text="Propose Subchildren",
            command=self._main_workflow_propose_subchildren_for_selected_node,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Label(
            selected_button_frame,
            text="Selected Objective Detail — Primary Verification Panel",
            style="Dark.TLabel",
        ).grid(row=0, column=4, sticky="e")

        selected_detail_frame = ttk.LabelFrame(
            selected_detail_tab,
            text=(
                "Selected Objective Detail — Primary Verification Panel "
                "| V5.10.2 default right support; center map owns workflow"
            ),
            padding=8,
            style="Dark.TLabelframe",
        )
        selected_detail_frame.grid(row=1, column=0, sticky="nsew")
        selected_detail_frame.columnconfigure(0, weight=1)
        selected_detail_frame.rowconfigure(0, weight=1)

        self.objective_tree_selected_detail_text = self._make_text_widget(
            selected_detail_frame,
            height=30,
        )
        self.objective_tree_selected_detail_text.grid(row=0, column=0, sticky="nsew")

        # V5.11.1 Review Item Dashboard / Center Map Entry.
        #
        # This tab starts the right-side collaboration surface. It is activated
        # from the center-map Review N Items action and remains dashboard-only
        # for this slice.
        # ========================================================
        # V5.12.6 NODE COLLABORATION CONVERSATION SURFACE
        # ========================================================
        #
        # Primary operator-facing collaboration surface.
        # The older V5.11 action-heavy review panel remains below as a
        # separate legacy/fallback tab for mechanical testing and debugging.

        node_chat_tab = ttk.Frame(
            self.objective_tree_right_notebook,
            style="Dark.TFrame",
        )
        node_chat_tab.columnconfigure(0, weight=1)
        node_chat_tab.rowconfigure(1, weight=1)

        self.objective_tree_node_chat_tab = node_chat_tab

        self.objective_tree_right_notebook.add(
            node_chat_tab,
            text="Node Chat",
        )

        node_chat_header = ttk.LabelFrame(
            node_chat_tab,
            text="Node-Grounded Collaboration",
            padding=8,
            style="Dark.TLabelframe",
        )
        node_chat_header.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        node_chat_header.columnconfigure(0, weight=1)

        ttk.Label(
            node_chat_header,
            text=(
                "Discuss the selected issue naturally. "
                "Conversation remains response-only until guidance writeback exists."
            ),
            style="Dark.TLabel",
            wraplength=580,
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))

        ttk.Button(
            node_chat_header,
            text="Next Issue",
            command=self._v5_12_6_select_next_open_issue_for_chat,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            node_chat_header,
            text="Legacy Review Tools",
            command=self._v5_12_6_open_legacy_review_tools_tab,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            node_chat_header,
            text="Refresh Chat",
            command=self._refresh_v5_12_6_node_chat_surface,
            style="Dark.TButton",
        ).grid(row=1, column=2, sticky="w")

        node_chat_transcript_frame = ttk.LabelFrame(
            node_chat_tab,
            text="Conversation",
            padding=8,
            style="Dark.TLabelframe",
        )
        node_chat_transcript_frame.grid(row=1, column=0, sticky="nsew")
        node_chat_transcript_frame.columnconfigure(0, weight=1)
        node_chat_transcript_frame.rowconfigure(0, weight=1)

        self.objective_tree_node_chat_text = self._make_text_widget(
            node_chat_transcript_frame,
            height=30,
        )
        self.objective_tree_node_chat_text.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        node_chat_input_frame = ttk.LabelFrame(
            node_chat_tab,
            text="Message Node AI — discussion only",
            padding=8,
            style="Dark.TLabelframe",
        )
        node_chat_input_frame.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        node_chat_input_frame.columnconfigure(0, weight=1)

        self.objective_tree_node_chat_query_var = tk.StringVar(value="")
        self.objective_tree_node_chat_query_entry = ttk.Entry(
            node_chat_input_frame,
            textvariable=self.objective_tree_node_chat_query_var,
        )
        self.objective_tree_node_chat_query_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8),
        )
        self.objective_tree_node_chat_query_entry.bind(
            "<Return>",
            lambda _event: self.ask_selected_node_ai_about_review_item(),
        )

        ttk.Button(
            node_chat_input_frame,
            text="Send Message",
            command=self.ask_selected_node_ai_about_review_item,
            style="Dark.TButton",
        ).grid(row=0, column=1, sticky="e")

        ttk.Label(
            node_chat_input_frame,
            text=(
                "Messages remain discussion until you explicitly approve "
                "guidance below."
            ),
            style="Dark.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))

        # V5.12.7 explicit conversation-to-guidance capture.
        #
        # The operator writes or edits the concise decision to preserve.
        # Nothing is silently extracted or approved by the AI.
        node_chat_guidance_frame = ttk.LabelFrame(
            node_chat_tab,
            text="Apply Decision as Guidance — future production use",
            padding=8,
            style="Dark.TLabelframe",
        )
        node_chat_guidance_frame.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(8, 0),
        )
        node_chat_guidance_frame.columnconfigure(0, weight=1)

        self.objective_tree_node_chat_guidance_var = tk.StringVar(value="")
        self.objective_tree_node_chat_guidance_entry = ttk.Entry(
            node_chat_guidance_frame,
            textvariable=self.objective_tree_node_chat_guidance_var,
        )
        self.objective_tree_node_chat_guidance_entry.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8),
        )

        ttk.Button(
            node_chat_guidance_frame,
            text="Apply Guidance",
            command=self.approve_guidance_from_node_chat_conversation,
            style="Dark.TButton",
        ).grid(row=0, column=1, sticky="e")

        ttk.Label(
            node_chat_guidance_frame,
            text=(
                "Type a direct answer or discuss first; Apply Guidance stores "
                "the decision and removes the addressed issue from active counts."
            ),
            style="Dark.TLabel",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))
        review_collaboration_tab = ttk.Frame(
            self.objective_tree_right_notebook,
            style="Dark.TFrame",
        )
        review_collaboration_tab.columnconfigure(0, weight=1)
        review_collaboration_tab.rowconfigure(1, weight=1)
        review_collaboration_tab.rowconfigure(2, weight=0)

        self.objective_tree_review_collaboration_tab = review_collaboration_tab

        # Preserved V5.11 tab role: "Review / Collaboration".
        # V5.12.6 demotes mechanical lifecycle/regeneration actions behind a
        # secondary fallback tab while Node Chat becomes the primary surface.
        self.objective_tree_right_notebook.add(
            review_collaboration_tab,
            text="Legacy Review Tools",
        )

        review_button_frame = ttk.Frame(
            review_collaboration_tab,
            style="Dark.TFrame",
        )
        review_button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        review_button_frame.columnconfigure(4, weight=1)

        ttk.Button(
            review_button_frame,
            text="Refresh Review",
            command=self._refresh_v5_11_review_collaboration_panel,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Open Parent Preview",
            command=self.open_parent_synthesis_packet_preview_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        # V5.11.1 legacy placeholder label retained in source history:
        # "Use Recommended (future)" is replaced by live grounded assistance.
        #
        # V5.12.5:
        # Ask Node AI produces a response only. It does not approve guidance,
        # resolve an item, regenerate output, or resume production work.
        ttk.Button(
            review_button_frame,
            text="Ask Node AI",
            command=self.ask_selected_node_ai_about_review_item,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Label(
            review_button_frame,
            text="Grounded Node AI collaboration — response only",
            style="Dark.TLabel",
        ).grid(row=0, column=4, sticky="e")

        # Preserved V5.11.1 wording for legacy source-regression coverage:
        # Future full AI chat / collaboration system

        # V5.11.3 Review Item Lifecycle Actions.
        #
        # These actions update only the selected review item status. They do not
        # answer, retarget, regenerate, or start an automatic revision loop.
        ttk.Button(
            review_button_frame,
            text="Next Open",
            command=self._v5_11_select_next_open_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Resolve",
            command=self._v5_11_resolve_selected_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Defer",
            command=self._v5_11_defer_selected_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=2, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Ignore",
            command=self._v5_11_ignore_selected_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=3, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Request Revision",
            command=self._v5_11_request_revision_for_selected_review_item,
            style="Dark.TButton",
        ).grid(row=1, column=4, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.4 Review Item Revision Targeting.
        #
        # Targeting answers where a revision-requested item should go later.
        # It does not regenerate, answer, or rebuild anything yet.
        ttk.Button(
            review_button_frame,
            text="Target Selected Node",
            command=self._v5_11_target_selected_review_item_to_selected_node,
            style="Dark.TButton",
        ).grid(row=2, column=0, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Target Parent",
            command=self._v5_11_target_selected_review_item_to_parent,
            style="Dark.TButton",
        ).grid(row=2, column=1, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Clear Target",
            command=self._v5_11_clear_selected_review_item_target,
            style="Dark.TButton",
        ).grid(row=2, column=2, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.5 Review Item -> Targeted Regeneration Feedback Bridge.
        #
        # Converts the selected revision-requested child-targeted review item
        # into regeneration notes. It does not regenerate automatically.
        ttk.Button(
            review_button_frame,
            text="Load Feedback",
            command=self._v5_11_load_selected_review_item_as_regeneration_feedback,
            style="Dark.TButton",
        ).grid(row=2, column=3, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.6 Targeted Feedback -> Child Output Regeneration.
        #
        # Runs operator-triggered regeneration for the loaded feedback target.
        # The generated output remains unaccepted and is not written upward.
        ttk.Button(
            review_button_frame,
            text="Regenerate Child",
            command=self._v5_11_regenerate_child_output_from_loaded_feedback,
            style="Dark.TButton",
        ).grid(row=2, column=4, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.7 Regenerated Child Output Review / Acceptance Bridge.
        #
        # Reuses existing V5.8.3 child output review/accept/reject methods.
        # It does not write upward metadata or rebuild parent synthesis.
        ttk.Button(
            review_button_frame,
            text="Review Regen",
            command=self._v5_11_open_regenerated_child_output_review,
            style="Dark.TButton",
        ).grid(row=3, column=0, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Accept Regen",
            command=self._v5_11_accept_regenerated_child_output_for_review_loop,
            style="Dark.TButton",
        ).grid(row=3, column=1, padx=(0, 6), pady=(6, 0), sticky="w")

        ttk.Button(
            review_button_frame,
            text="Reject Regen",
            command=self._v5_11_reject_regenerated_child_output_for_review_loop,
            style="Dark.TButton",
        ).grid(row=3, column=2, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.8 Accepted Regenerated Output Upward Write Bridge.
        #
        # Writes the accepted regenerated child output into upward-source metadata.
        # It does not rebuild parent synthesis or resolve the review item.
        ttk.Button(
            review_button_frame,
            text="Write Regen Upward",
            command=self._v5_11_write_accepted_regenerated_child_output_upward_source,
            style="Dark.TButton",
        ).grid(row=3, column=3, padx=(0, 6), pady=(6, 0), sticky="w")


        # V5.11.9 Review-Driven Revised Parent Synthesis Rebuild Bridge.
        #
        # Rebuilds the owning parent/workstream draft from the revised upward
        # child source. It does not attach the draft or resolve review items.
        ttk.Button(
            review_button_frame,
            text="Rebuild Revised Parent",
            command=self._v5_11_rebuild_parent_synthesis_from_revised_feedback,
            style="Dark.TButton",
        ).grid(row=3, column=4, padx=(0, 6), pady=(6, 0), sticky="w")

        review_collaboration_frame = ttk.LabelFrame(
            review_collaboration_tab,
            text=(
                "Review / Collaboration — V5.11.9 revised parent rebuild + "
                "V5.12.5 grounded Node AI response; center map remains entry point"
            ),
            padding=8,
            style="Dark.TLabelframe",
        )
        review_collaboration_frame.grid(row=1, column=0, sticky="nsew")
        review_collaboration_frame.columnconfigure(0, weight=1)
        review_collaboration_frame.rowconfigure(0, weight=1)

        self.objective_tree_review_collaboration_text = self._make_text_widget(
            review_collaboration_frame,
            height=30,
        )
        self.objective_tree_review_collaboration_text.grid(
            row=0,
            column=0,
            sticky="nsew",
        )

        # V5.12.5 compact freeform question input.
        #
        # One input and one repurposed existing action replace the old disabled
        # future placeholder without adding another mechanical workflow row.
        collaboration_query_frame = ttk.LabelFrame(
            review_collaboration_tab,
            text="Ask about the selected question — response only",
            padding=8,
            style="Dark.TLabelframe",
        )
        collaboration_query_frame.grid(
            row=2,
            column=0,
            sticky="ew",
            pady=(8, 0),
        )
        collaboration_query_frame.columnconfigure(0, weight=1)

        self.objective_tree_collaboration_query_var = tk.StringVar(
            value=(
                "Explain this selected question using only the available "
                "grounding. What premise should I confirm or revise?"
            )
        )
        self.objective_tree_collaboration_query_entry = ttk.Entry(
            collaboration_query_frame,
            textvariable=self.objective_tree_collaboration_query_var,
        )
        self.objective_tree_collaboration_query_entry.grid(
            row=0,
            column=0,
            sticky="ew",
        )
        self.objective_tree_collaboration_query_entry.bind(
            "<Return>",
            lambda _event: self.ask_selected_node_ai_about_review_item(),
        )

        ttk.Label(
            collaboration_query_frame,
            text=(
                "Uses the selected node context package. "
                "Responses are not approved guidance."
            ),
            style="Dark.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(5, 0))

        diagnostics_tab = ttk.Frame(
            self.objective_tree_right_notebook,
            style="Dark.TFrame",
        )
        diagnostics_tab.columnconfigure(0, weight=1)
        diagnostics_tab.rowconfigure(1, weight=1)
        diagnostics_tab.rowconfigure(2, weight=1)

        self.objective_tree_right_notebook.add(
            diagnostics_tab,
            text="Diagnostics",
        )

        diagnostic_access_frame = ttk.LabelFrame(
            diagnostics_tab,
            text="Diagnostics / Raw Views Access",
            padding=8,
            style="Dark.TLabelframe",
        )
        diagnostic_access_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        diagnostic_access_frame.columnconfigure(0, weight=1)
        diagnostic_access_frame.columnconfigure(1, weight=1)
        diagnostic_access_frame.columnconfigure(2, weight=1)

        ttk.Label(
            diagnostic_access_frame,
            text=(
                "Artifact / Output Summary and Compact Metadata / Inspector Summary "
                "are diagnostics surfaces, not default ObjectiveTree homepage panels."
            ),
            style="Dark.TLabel",
            wraplength=520,
        ).grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 6))

        ttk.Button(
            diagnostic_access_frame,
            text="Open Full Inspector",
            command=self.open_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), sticky="ew")

        ttk.Button(
            diagnostic_access_frame,
            text="Parent Orchestration",
            command=self.open_parent_orchestration_window,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), sticky="ew")

        ttk.Button(
            diagnostic_access_frame,
            text="Judgment Diagnostics",
            command=self.open_judgment_diagnostics_window,
            style="Dark.TButton",
        ).grid(row=1, column=2, sticky="ew")

        artifact_frame = ttk.LabelFrame(
            diagnostics_tab,
            text="Artifact / Output Summary",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        artifact_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 8))
        artifact_frame.columnconfigure(0, weight=1)
        artifact_frame.rowconfigure(0, weight=1)

        self.artifact_text = self._make_text_widget(
            artifact_frame,
            height=8,
        )
        self.artifact_text.grid(row=0, column=0, sticky="nsew")

        inspector_frame = ttk.LabelFrame(
            diagnostics_tab,
            text="Compact Metadata / Inspector Summary",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        inspector_frame.grid(row=2, column=0, sticky="nsew")
        inspector_frame.columnconfigure(0, weight=1)
        inspector_frame.rowconfigure(0, weight=1)

        self.inspector_text = self._make_text_widget(
            inspector_frame,
            height=8,
        )
        self.inspector_text.grid(row=0, column=0, sticky="nsew")

        # V5.10.2:
        # Default to Selected Detail so the right panel no longer behaves like
        # the main workflow cockpit. The Workflow tab remains available as a
        # legacy/fallback action surface while the center card map owns the
        # operator workflow.
        self.objective_tree_right_notebook.select(selected_detail_tab)

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.1
    # COLLABORATION WORKSPACE RECLAMATION
    # ============================================================
    #
    # Purpose:
    # - Reclaim vertical workspace for the center ObjectiveTree/card-map and
    #   the right Review / Collaboration surface.
    # - Keep the useful live last-action/status confirmation visible.
    # - Move command/report history to developer access instead of leaving a
    #   multi-line drawer and unused input bar in the primary operator view.
    #
    # Boundary:
    # - UI layout/default visibility only
    # - does not remove drawer history data
    # - does not mutate ObjectiveTree
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not execute work
    # - does not change V5.11 review/revision behavior

    def _build_compact_last_action_bar(self) -> None:
        """
        V5.12.1 default bottom surface.

        The primary operator view keeps one compact status row only. Full
        report history is preserved through open_command_report_history_window.
        """

        status_bar = ttk.LabelFrame(
            self.root,
            text="Last Action / Status",
            padding=(8, 5),
            style="Dark.TLabelframe",
        )
        status_bar.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 8))
        status_bar.columnconfigure(0, weight=1)
        status_bar.columnconfigure(1, weight=0)
        status_bar.columnconfigure(2, weight=0)

        ttk.Label(
            status_bar,
            textvariable=self.status_var,
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            status_bar,
            textvariable=self.drawer_target_var,
            style="Dark.TLabel",
        ).grid(row=0, column=1, sticky="e", padx=(8, 10))

        ttk.Button(
            status_bar,
            text="Open History / Debug Drawer",
            command=self.open_command_report_history_window,
            style="Dark.TButton",
        ).grid(row=0, column=2, sticky="e")


    def open_command_report_history_window(self) -> None:
        """
        V5.12.1 developer/diagnostic fallback for command/report history.

        The old report stream remains available without dominating the normal
        ObjectiveTree + Collaboration operator workspace.
        """

        if (
            self.command_report_history_window is not None
            and self.command_report_history_window.winfo_exists()
        ):
            self.command_report_history_window.lift()
            self._refresh_command_report_history_window()
            return

        self.command_report_history_window = tk.Toplevel(self.root)
        self.command_report_history_window.title(
            "Developer / Diagnostic Command History"
        )
        self.command_report_history_window.geometry("980x480")

        container = ttk.Frame(
            self.command_report_history_window,
            padding=10,
            style="Dark.TFrame",
        )
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(1, weight=1)

        ttk.Label(
            container,
            text=(
                "Preserved command/report history. This diagnostic surface is "
                "demoted from the primary V5.12 collaboration workspace."
            ),
            style="Dark.TLabel",
            wraplength=920,
        ).grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self.command_report_history_text = self._make_text_widget(
            container,
            height=20,
        )
        self.command_report_history_text.grid(
            row=1,
            column=0,
            sticky="nsew",
        )

        button_frame = ttk.Frame(container, style="Dark.TFrame")
        button_frame.grid(row=2, column=0, sticky="e", pady=(8, 0))

        ttk.Button(
            button_frame,
            text="Clear History",
            command=self.clear_drawer,
            style="Dark.TButton",
        ).grid(row=0, column=0, sticky="e")

        self._refresh_command_report_history_window()


    def _refresh_command_report_history_window(self) -> None:
        """
        Refresh the demoted command/report history window when it is open.
        """

        history_text = getattr(self, "command_report_history_text", None)

        if history_text is None:
            return

        if (
            self.command_report_history_window is None
            or not self.command_report_history_window.winfo_exists()
        ):
            return

        if not self.drawer_lines:
            self.drawer_lines = [
                "[system] Drawer ready.",
                "[system] Click node = inspect node | Inspect Triad = triad view.",
                "[system] Maintenance actions require an active maintenance session.",
            ]

        self._set_text(history_text, "\n".join(self.drawer_lines))

    def _build_bottom_drawer(self) -> None:
        """
        Preserved legacy V5.2.2 compact command/report drawer.

        V5.12.1 no longer calls this function from the default operator path.
        The large report area and unused guidance-entry concept are retained as
        fallback code while normal operator use receives the compact last-action
        bar and developer history window instead.
        """

        drawer_frame = ttk.LabelFrame(
            self.root,
            text="Command / Report Drawer — Compact",
            padding=8,
            style="Dark.TLabelframe",
        )
        drawer_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))
        drawer_frame.columnconfigure(0, weight=1)
        drawer_frame.columnconfigure(1, weight=0)
        drawer_frame.columnconfigure(2, weight=0)
        drawer_frame.rowconfigure(1, weight=1)

        status_frame = ttk.Frame(drawer_frame, style="Dark.TFrame")
        status_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 6))
        status_frame.columnconfigure(0, weight=1)
        status_frame.columnconfigure(1, weight=0)

        ttk.Label(
            status_frame,
            textvariable=self.status_var,
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            status_frame,
            textvariable=self.drawer_target_var,
            style="Dark.TLabel",
        ).grid(row=0, column=1, sticky="e")

        self.drawer_text = self._make_text_widget(
            drawer_frame,
            height=4,
        )
        self.drawer_text.grid(row=1, column=0, columnspan=3, sticky="ew")

        self.command_entry = ttk.Entry(drawer_frame, style="Dark.TEntry")
        self.command_entry.grid(row=2, column=0, sticky="ew", pady=(8, 0))
        self.command_entry.bind("<Return>", self._on_command_enter)

        ttk.Button(
            drawer_frame,
            text="Add Guidance",
            command=self.add_guidance_from_entry,
            style="Dark.TButton",
        ).grid(row=2, column=1, padx=(8, 0), pady=(8, 0))

        ttk.Button(
            drawer_frame,
            text="Clear",
            command=self.clear_drawer,
            style="Dark.TButton",
        ).grid(row=2, column=2, padx=(8, 0), pady=(8, 0))

    # ============================================================
    # V4.8 MANUAL STRUCTURE STATE HELPERS
    # ============================================================

    def _make_next_manual_agent_ref(self) -> str:
        """
        Generate a stable manual agent ref for the persistent RuntimeTopology.

        This avoids collisions with existing imported runtime nodes like:
        node_a, node_b, node_c.
        """

        topology = self._get_runtime_topology_state()

        index = 1
        while True:
            candidate = f"manual_agent_{index:03d}"
            if not topology.has_agent_node(candidate):
                return candidate
            index += 1

    def _make_next_manual_triad_ref(self) -> str:
        """
        Generate a stable manual triad ref for the persistent RuntimeTopology.

        This avoids collisions with imported triads like triad_001.
        """

        topology = self._get_runtime_topology_state()

        index = 1
        while True:
            candidate = f"manual_triad_{index:03d}"
            if not topology.has_triad_cell(candidate):
                return candidate
            index += 1

    def _get_objective_node_options_for_dialog(self) -> list[tuple[str, str]]:
        """
        Return display/value pairs for objective-node selection dialogs.
        """

        tree = self._get_objective_tree_state()
        options: list[tuple[str, str]] = [("none", "")]

        for node in tree.nodes_by_id.values():
            display = (
                f"{node.label} "
                f"[depth={node.depth}, id={node.objective_node_id}]"
            )
            options.append((display, node.objective_node_id))

        return options

    def _get_triad_options_for_dialog(self) -> list[tuple[str, str]]:
        """
        Return display/value pairs for runtime triad selection dialogs.
        """

        topology = self._get_runtime_topology_state()
        options: list[tuple[str, str]] = [("none", "")]

        for triad in topology.triads_by_ref.values():
            display = f"{triad.label} [ref={triad.triad_ref}]"
            options.append((display, triad.triad_ref))

        return options

    def _get_runtime_topology_object_options_for_dialog(self) -> list[tuple[str, str]]:
        """
        Return display/value pairs for runtime topology object selection.

        Includes runtime triads and runtime agent nodes.
        Does not include ObjectiveTree nodes; triad/objective assignment has
        its own dedicated workflow.
        """

        topology = self._get_runtime_topology_state()
        options: list[tuple[str, str]] = []

        for triad in topology.triads_by_ref.values():
            display = f"Triad: {triad.label} [ref={triad.triad_ref}]"
            options.append((display, triad.triad_ref))

        for node in topology.agent_nodes_by_ref.values():
            display = f"Agent: {node.label} [ref={node.node_ref}]"
            options.append((display, node.node_ref))

        return options


    def open_add_agent_node_dialog(self) -> None:
        """
        V4.8 manual Add Agent Node dialog.

        Creates a topology-only RuntimeAgentNode in the persistent
        runtime_topology_state.

        Boundary:
        - Does not spawn a live model agent.
        - Does not run work.
        - Does not route.
        - Does not affect Completion or Judgment.
        """

        topology = self._get_runtime_topology_state()

        window = tk.Toplevel(self.root)
        window.title("Add Agent Node")
        window.geometry("640x520")
        window.minsize(560, 460)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(11, weight=1)

        ttk.Label(frame, text="Agent Node Ref", style="Dark.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        node_ref_entry = ttk.Entry(frame, style="Dark.TEntry")
        node_ref_entry.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        node_ref_entry.insert(0, self._make_next_manual_agent_ref())

        ttk.Label(frame, text="Label", style="Dark.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        label_entry = ttk.Entry(frame, style="Dark.TEntry")
        label_entry.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        label_entry.insert(0, "New Agent Node")

        ttk.Label(frame, text="Role Name", style="Dark.TLabel").grid(
            row=4, column=0, sticky="w"
        )
        role_entry = ttk.Entry(frame, style="Dark.TEntry")
        role_entry.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        role_entry.insert(0, "Conversation Agent")

        ttk.Label(frame, text="Agent Kind", style="Dark.TLabel").grid(
            row=6, column=0, sticky="w"
        )
        kind_entry = ttk.Entry(frame, style="Dark.TEntry")
        kind_entry.grid(row=7, column=0, sticky="ew", pady=(0, 8))
        kind_entry.insert(0, "conversation_agent")

        triad_options = self._get_triad_options_for_dialog()
        triad_display_values = [display for display, value in triad_options]
        triad_lookup = dict(triad_options)

        ttk.Label(frame, text="Assign to Runtime Triad", style="Dark.TLabel").grid(
            row=8, column=0, sticky="w"
        )
        triad_combo = ttk.Combobox(
            frame,
            values=triad_display_values,
            state="readonly",
        )
        triad_combo.grid(row=9, column=0, sticky="ew", pady=(0, 8))
        if len(triad_display_values) > 1:
            triad_combo.set(triad_display_values[1])
        else:
            triad_combo.set("none")

        objective_options = self._get_objective_node_options_for_dialog()
        objective_display_values = [display for display, value in objective_options]
        objective_lookup = dict(objective_options)

        ttk.Label(frame, text="Assign to Objective Node", style="Dark.TLabel").grid(
            row=10, column=0, sticky="w"
        )
        objective_combo = ttk.Combobox(
            frame,
            values=objective_display_values,
            state="readonly",
        )
        objective_combo.grid(row=11, column=0, sticky="ew", pady=(0, 8))
        if len(objective_display_values) > 1:
            objective_combo.set(objective_display_values[1])
        else:
            objective_combo.set("none")

        ttk.Label(frame, text="Notes", style="Dark.TLabel").grid(
            row=12, column=0, sticky="w"
        )
        notes_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=6,
        )
        notes_text.grid(row=13, column=0, sticky="nsew", pady=(0, 12))
        notes_text.insert(
            "1.0",
            "Topology-only manual agent node. Does not spawn a live model agent.",
        )

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=14, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def add_agent() -> None:
            node_ref = node_ref_entry.get().strip()
            label = label_entry.get().strip()
            role_name = role_entry.get().strip()
            agent_kind = kind_entry.get().strip()
            selected_triad_display = triad_combo.get().strip()
            selected_objective_display = objective_combo.get().strip()
            notes = notes_text.get("1.0", "end").strip()

            assigned_triad_ref = triad_lookup.get(selected_triad_display) or None
            assigned_objective_node_id = (
                objective_lookup.get(selected_objective_display) or None
            )

            if not node_ref:
                messagebox.showinfo(
                    "Agent Ref Required",
                    "Please enter an agent node ref.",
                )
                return

            if not label:
                messagebox.showinfo(
                    "Agent Label Required",
                    "Please enter an agent node label.",
                )
                return

            try:
                topology.add_agent_node(
                    node_ref=node_ref,
                    label=label,
                    role_name=role_name,
                    agent_kind=agent_kind or "conversation_agent",
                    assigned_triad_ref=assigned_triad_ref,
                    assigned_objective_node_id=assigned_objective_node_id,
                    notes=notes,
                    metadata={
                        "source": "v4_8_ui_add_agent_node_dialog",
                        "topology_only": True,
                    },
                )

                tree = self._get_objective_tree_state()
                validation = validate_runtime_topology(
                    topology,
                    objective_tree=tree,
                )

                if not validation.is_valid:
                    messagebox.showinfo(
                        "Agent Added With Validation Warnings",
                        (
                            "Agent node was added, but runtime topology validation "
                            f"reported warnings: {validation.warning_flags}"
                        ),
                    )
                else:
                    messagebox.showinfo(
                        "Agent Node Added",
                        f"Added topology-only agent node: {node_ref}",
                    )

                self.refresh_views(f"Added runtime agent node: {node_ref}")
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Add Agent Node Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Add Agent Node",
            command=add_agent,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        label_entry.focus_set()

    def open_add_triad_dialog(self) -> None:
        """
        V4.8 manual Add Triad dialog.

        Creates a topology-only RuntimeTriadCell in the persistent
        runtime_topology_state.

        Boundary:
        - Does not spawn a live triad.
        - Does not create runnable agents.
        - Does not route work.
        - Does not affect Completion or Judgment.
        """

        topology = self._get_runtime_topology_state()

        window = tk.Toplevel(self.root)
        window.title("Add Runtime Triad")
        window.geometry("680x560")
        window.minsize(580, 480)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(13, weight=1)

        ttk.Label(frame, text="Triad Ref", style="Dark.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        triad_ref_entry = ttk.Entry(frame, style="Dark.TEntry")
        triad_ref_entry.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        triad_ref_entry.insert(0, self._make_next_manual_triad_ref())

        ttk.Label(frame, text="Label", style="Dark.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        label_entry = ttk.Entry(frame, style="Dark.TEntry")
        label_entry.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        label_entry.insert(0, "New Runtime Triad")

        ttk.Label(frame, text="Purpose", style="Dark.TLabel").grid(
            row=4, column=0, sticky="w"
        )
        purpose_entry = ttk.Entry(frame, style="Dark.TEntry")
        purpose_entry.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        purpose_entry.insert(0, "Topology-only manual triad / work cell.")

        parent_options = self._get_triad_options_for_dialog()
        parent_display_values = [display for display, value in parent_options]
        parent_lookup = dict(parent_options)

        ttk.Label(frame, text="Parent Triad", style="Dark.TLabel").grid(
            row=6, column=0, sticky="w"
        )
        parent_combo = ttk.Combobox(
            frame,
            values=parent_display_values,
            state="readonly",
        )
        parent_combo.grid(row=7, column=0, sticky="ew", pady=(0, 8))

        if len(parent_display_values) > 1:
            parent_combo.set(parent_display_values[1])
        else:
            parent_combo.set("none")

        objective_options = self._get_objective_node_options_for_dialog()
        objective_display_values = [display for display, value in objective_options]
        objective_lookup = dict(objective_options)

        ttk.Label(frame, text="Assign to Objective Node", style="Dark.TLabel").grid(
            row=8, column=0, sticky="w"
        )
        objective_combo = ttk.Combobox(
            frame,
            values=objective_display_values,
            state="readonly",
        )
        objective_combo.grid(row=9, column=0, sticky="ew", pady=(0, 8))

        if len(objective_display_values) > 1:
            objective_combo.set(objective_display_values[1])
        else:
            objective_combo.set("none")

        ttk.Label(frame, text="Status", style="Dark.TLabel").grid(
            row=10, column=0, sticky="w"
        )
        status_combo = ttk.Combobox(
            frame,
            values=[
                "proposed",
                "active",
                "paused",
                "blocked",
                "complete",
                "archived",
            ],
            state="readonly",
        )
        status_combo.grid(row=11, column=0, sticky="ew", pady=(0, 8))
        status_combo.set("proposed")

        ttk.Label(frame, text="Notes", style="Dark.TLabel").grid(
            row=12, column=0, sticky="w"
        )
        notes_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=7,
        )
        notes_text.grid(row=13, column=0, sticky="nsew", pady=(0, 12))
        notes_text.insert(
            "1.0",
            (
                "Topology-only manual triad. This does not create a live "
                "Microcycle, run agents, or route work."
            ),
        )

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=14, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def add_triad() -> None:
            triad_ref = triad_ref_entry.get().strip()
            label = label_entry.get().strip()
            purpose = purpose_entry.get().strip()
            selected_parent_display = parent_combo.get().strip()
            selected_objective_display = objective_combo.get().strip()
            status = status_combo.get().strip()
            notes = notes_text.get("1.0", "end").strip()

            parent_triad_ref = parent_lookup.get(selected_parent_display) or None
            assigned_objective_node_id = (
                objective_lookup.get(selected_objective_display) or None
            )

            if not triad_ref:
                messagebox.showinfo(
                    "Triad Ref Required",
                    "Please enter a triad ref.",
                )
                return

            if not label:
                messagebox.showinfo(
                    "Triad Label Required",
                    "Please enter a triad label.",
                )
                return

            try:
                topology.register_triad_cell(
                    triad_ref=triad_ref,
                    label=label,
                    assigned_objective_node_id=assigned_objective_node_id,
                    status=status or "proposed",
                    purpose=purpose,
                    parent_triad_ref=parent_triad_ref,
                    notes=notes,
                    metadata={
                        "source": "v4_8_ui_add_triad_dialog",
                        "topology_only": True,
                    },
                )

                tree = self._get_objective_tree_state()
                validation = validate_runtime_topology(
                    topology,
                    objective_tree=tree,
                )

                if not validation.is_valid:
                    messagebox.showinfo(
                        "Triad Added With Validation Warnings",
                        (
                            "Triad was added, but runtime topology validation "
                            f"reported warnings: {validation.warning_flags}"
                        ),
                    )
                else:
                    messagebox.showinfo(
                        "Runtime Triad Added",
                        f"Added topology-only runtime triad: {triad_ref}",
                    )

                self.refresh_views(f"Added runtime triad: {triad_ref}")
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Add Triad Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Add Triad",
            command=add_triad,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        label_entry.focus_set()

    def open_assign_triad_to_objective_dialog(self) -> None:
        """
        V4.8 manual Assign Triad to Objective dialog.

        Reassigns a topology-only RuntimeTriadCell to an ObjectiveTree node
        inside the persistent manual structure state.

        Boundary:
        - Does not route work.
        - Does not start a triad.
        - Does not spawn agents.
        - Does not affect Completion or Judgment.
        """

        topology = self._get_runtime_topology_state()

        window = tk.Toplevel(self.root)
        window.title("Assign Triad to Objective")
        window.geometry("660x360")
        window.minsize(560, 320)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)

        triad_options = self._get_triad_options_for_dialog()
        triad_display_values = [
            display
            for display, value in triad_options
            if value
        ]
        triad_lookup = dict(triad_options)

        objective_options = self._get_objective_node_options_for_dialog()
        objective_display_values = [
            display
            for display, value in objective_options
            if value
        ]
        objective_lookup = dict(objective_options)

        ttk.Label(frame, text="Runtime Triad", style="Dark.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        triad_combo = ttk.Combobox(
            frame,
            values=triad_display_values,
            state="readonly",
        )
        triad_combo.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        if triad_display_values:
            triad_combo.set(triad_display_values[0])

        ttk.Label(frame, text="Objective Node", style="Dark.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        objective_combo = ttk.Combobox(
            frame,
            values=objective_display_values,
            state="readonly",
        )
        objective_combo.grid(row=3, column=0, sticky="ew", pady=(0, 10))

        if objective_display_values:
            objective_combo.set(objective_display_values[0])

        current_assignment_label = ttk.Label(
            frame,
            text="Current assignment: select a triad.",
            style="Dark.TLabel",
        )
        current_assignment_label.grid(row=4, column=0, sticky="w", pady=(0, 12))

        def update_current_assignment_label(event=None) -> None:
            selected_triad_display = triad_combo.get().strip()
            triad_ref = triad_lookup.get(selected_triad_display)

            if not triad_ref:
                current_assignment_label.configure(
                    text="Current assignment: none"
                )
                return

            try:
                triad = topology.get_triad_cell(triad_ref)
                current_assignment_label.configure(
                    text=(
                        "Current assignment: "
                        f"{triad.assigned_objective_node_id or 'none'}"
                    )
                )
            except Exception as exc:
                current_assignment_label.configure(
                    text=f"Current assignment unavailable: {exc}"
                )

        triad_combo.bind("<<ComboboxSelected>>", update_current_assignment_label)
        update_current_assignment_label()

        boundary_text = (
            "This changes topology assignment only. It does not route work, "
            "start a triad, spawn agents, or change Completion/Judgment."
        )
        ttk.Label(
            frame,
            text=boundary_text,
            style="Dark.TLabel",
            wraplength=600,
        ).grid(row=5, column=0, sticky="w", pady=(0, 12))

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=6, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def assign_triad() -> None:
            selected_triad_display = triad_combo.get().strip()
            selected_objective_display = objective_combo.get().strip()

            triad_ref = triad_lookup.get(selected_triad_display)
            objective_node_id = objective_lookup.get(selected_objective_display)

            if not triad_ref:
                messagebox.showinfo(
                    "Triad Required",
                    "Please select a runtime triad.",
                )
                return

            if not objective_node_id:
                messagebox.showinfo(
                    "Objective Required",
                    "Please select an objective node.",
                )
                return

            try:
                topology.assign_triad_to_objective_node(
                    triad_ref=triad_ref,
                    objective_node_id=objective_node_id,
                )

                tree = self._get_objective_tree_state()
                validation = validate_runtime_topology(
                    topology,
                    objective_tree=tree,
                )

                if not validation.is_valid:
                    messagebox.showinfo(
                        "Assignment Updated With Validation Warnings",
                        (
                            "Assignment was updated, but runtime topology "
                            f"validation reported warnings: {validation.warning_flags}"
                        ),
                    )
                else:
                    messagebox.showinfo(
                        "Triad Assignment Updated",
                        (
                            f"Assigned {triad_ref} to objective node "
                            f"{objective_node_id}."
                        ),
                    )

                self.refresh_views(
                    f"Assigned runtime triad {triad_ref} to objective node {objective_node_id}"
                )
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Assign Triad Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Assign",
            command=assign_triad,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

    def open_link_selected_dialog(self) -> None:
        """
        V4.8 manual Link Selected dialog.

        First-pass manual topology link workflow.

        This creates generic topology-only links between runtime topology
        objects. It intentionally exposes only non-structural link types:
        reference and sequence.

        Boundary:
        - Does not route work.
        - Does not spawn agents or triads.
        - Does not update parent/child triad refs.
        - Does not assign triads to objectives.
        - Does not affect Completion or Judgment.
        """

        topology = self._get_runtime_topology_state()

        window = tk.Toplevel(self.root)
        window.title("Link Runtime Topology Objects")
        window.geometry("700x460")
        window.minsize(600, 380)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(11, weight=1)

        object_options = self._get_runtime_topology_object_options_for_dialog()
        object_display_values = [display for display, value in object_options]
        object_lookup = dict(object_options)

        if len(object_display_values) < 2:
            messagebox.showinfo(
                "Not Enough Runtime Objects",
                "Create at least two runtime topology objects before linking.",
            )
            window.destroy()
            return

        ttk.Label(frame, text="Source Runtime Object", style="Dark.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        source_combo = ttk.Combobox(
            frame,
            values=object_display_values,
            state="readonly",
        )
        source_combo.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        source_combo.set(object_display_values[0])

        ttk.Label(frame, text="Target Runtime Object", style="Dark.TLabel").grid(
            row=2, column=0, sticky="w"
        )
        target_combo = ttk.Combobox(
            frame,
            values=object_display_values,
            state="readonly",
        )
        target_combo.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        target_combo.set(object_display_values[1])

        ttk.Label(frame, text="Link Type", style="Dark.TLabel").grid(
            row=4, column=0, sticky="w"
        )
        link_type_combo = ttk.Combobox(
            frame,
            values=[
                TOPOLOGY_LINK_TYPE_REFERENCE,
                TOPOLOGY_LINK_TYPE_SEQUENCE,
            ],
            state="readonly",
        )
        link_type_combo.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        link_type_combo.set(TOPOLOGY_LINK_TYPE_REFERENCE)

        ttk.Label(frame, text="Label", style="Dark.TLabel").grid(
            row=6, column=0, sticky="w"
        )
        label_entry = ttk.Entry(frame, style="Dark.TEntry")
        label_entry.grid(row=7, column=0, sticky="ew", pady=(0, 10))
        label_entry.insert(0, "manual_topology_link")

        ttk.Label(frame, text="Notes", style="Dark.TLabel").grid(
            row=8, column=0, sticky="w"
        )
        notes_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=6,
        )
        notes_text.grid(row=9, column=0, sticky="nsew", pady=(0, 12))
        notes_text.insert(
            "1.0",
            (
                "Topology-only manual link. This does not route work or change "
                "runtime execution."
            ),
        )

        boundary_text = (
            "Use this for lightweight reference/sequence links only. "
            "Triad membership, parent/child triads, and objective assignment "
            "use dedicated workflows."
        )
        ttk.Label(
            frame,
            text=boundary_text,
            style="Dark.TLabel",
            wraplength=640,
        ).grid(row=10, column=0, sticky="w", pady=(0, 12))

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=11, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def add_link() -> None:
            source_display = source_combo.get().strip()
            target_display = target_combo.get().strip()
            link_type = link_type_combo.get().strip()
            label = label_entry.get().strip()
            notes = notes_text.get("1.0", "end").strip()

            source_ref = object_lookup.get(source_display)
            target_ref = object_lookup.get(target_display)

            if not source_ref:
                messagebox.showinfo(
                    "Source Required",
                    "Please select a source runtime object.",
                )
                return

            if not target_ref:
                messagebox.showinfo(
                    "Target Required",
                    "Please select a target runtime object.",
                )
                return

            if source_ref == target_ref:
                messagebox.showinfo(
                    "Invalid Link",
                    "Source and target cannot be the same runtime object.",
                )
                return

            try:
                topology.add_link(
                    source_ref=source_ref,
                    target_ref=target_ref,
                    link_type=link_type,
                    label=label or "manual_topology_link",
                    notes=notes,
                    metadata={
                        "source": "v4_8_ui_link_selected_dialog",
                        "topology_only": True,
                    },
                )

                tree = self._get_objective_tree_state()
                validation = validate_runtime_topology(
                    topology,
                    objective_tree=tree,
                )

                if not validation.is_valid:
                    messagebox.showinfo(
                        "Link Added With Validation Warnings",
                        (
                            "Link was added, but runtime topology validation "
                            f"reported warnings: {validation.warning_flags}"
                        ),
                    )
                else:
                    messagebox.showinfo(
                        "Runtime Topology Link Added",
                        f"Added {link_type} link: {source_ref} -> {target_ref}",
                    )

                self.refresh_views(
                    f"Added runtime topology link: {source_ref} -> {target_ref}"
                )
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Add Runtime Link Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Add Link",
            command=add_link,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

    def reset_manual_runtime_topology_from_menu(self) -> None:
        self._reset_manual_structure_state_from_cycle()
        self.refresh_views("Manual runtime topology reset from current cycle.")
        messagebox.showinfo(
            "Runtime Topology Reset",
            "Manual runtime topology state was reset from the current cycle.",
        )

    def _reset_manual_structure_state_from_cycle(self) -> None:
        """
        V4.8 persistent manual structure state.

        Builds the editable/manual structure baseline from the current single
        Microcycle once, then stores it on the UI shell.

        This is the state future Structure Tools buttons should act on.

        Important:
        ObjectiveTree and RuntimeTopology are reset together so topology
        objective assignments point to the same objective node IDs that the
        persisted ObjectiveTree uses.
        """

        self.objective_tree_state = build_objective_tree_from_cycle(self.cycle)
        self.runtime_topology_state = build_runtime_topology_from_cycle(
            self.cycle,
            objective_tree=self.objective_tree_state,
        )

    def _get_objective_tree_state(self):
        if self.objective_tree_state is None:
            self._reset_manual_structure_state_from_cycle()

        return self.objective_tree_state

    def _get_runtime_topology_state(self):
        if self.runtime_topology_state is None:
            self._reset_manual_structure_state_from_cycle()

        return self.runtime_topology_state

    def _validate_manual_structure_state(self):
        """
        Validate the persisted ObjectiveTree + RuntimeTopology pair.
        """

        tree = self._get_objective_tree_state()
        topology = self._get_runtime_topology_state()

        tree_validation = validate_objective_tree(tree)
        topology_validation = validate_runtime_topology(
            topology,
            objective_tree=tree,
        )

        return tree, topology, tree_validation, topology_validation
        
    def _format_runtime_topology_validation_summary(self, validation) -> str:
        """
        Compact V4.8 runtime topology validation summary.

        The full validation check list is useful for smoke tests, but too noisy
        for normal operator inspection.
        """

        failed_checks = [
            check
            for check in validation.checks
            if not check.passed
        ]

        lines = [
            "RUNTIME TOPOLOGY VALIDATION SUMMARY",
            "===================================",
            f"Valid: {validation.is_valid}",
            f"Warnings: {', '.join(validation.warning_flags) if validation.warning_flags else 'none'}",
            f"Checks Passed: {len(validation.checks) - len(failed_checks)}",
            f"Checks Failed: {len(failed_checks)}",
        ]

        if failed_checks:
            lines.extend(
                [
                    "",
                    "FAILED CHECKS",
                    "-------------",
                ]
            )

            for check in failed_checks:
                lines.append(f"- {check.check_name}")
                if check.notes:
                    lines.append(f"  notes={check.notes}")

        return "\n".join(lines)

    # ============================================================
    # BASIC TEXT HELPERS
    # ============================================================

    def _show_placeholder(self, title: str, message: str) -> None:
        messagebox.showinfo(title, message)

    def _make_text_widget(self, parent, height: int = 18) -> ScrolledText:
        text = ScrolledText(
            parent,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=height,
        )
        text.grid(row=0, column=0, sticky="nsew")
        return text

    def _set_text(self, widget: Optional[ScrolledText], content: str) -> None:
        if widget is None:
            return
        widget.config(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert("1.0", content)
        widget.config(state="disabled")

    def _append_drawer_line(self, line: str) -> None:
        self.drawer_lines.append(line)
        max_lines = 200
        if len(self.drawer_lines) > max_lines:
            self.drawer_lines = self.drawer_lines[-max_lines:]

    # ============================================================
    # THREAD / BACKGROUND TASK HELPERS
    # ============================================================

    def _set_runtime_buttons_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        for button in [
            self.run_button,
            self.request_maintenance_button,
            self.resume_button,
            self.step_button,
            self.refresh_button,
        ]:
            if button is not None:
                button.config(state=state)

    def _queue_status_refresh(self, status_message: str) -> None:
        self.root.after(0, lambda: self.refresh_views(status_message))

    def _queue_drawer_progress(self, line: str, status_message: str) -> None:
        def apply_update() -> None:
            self._append_drawer_line(line)
            self.refresh_views(status_message)
        self.root.after(0, apply_update)

    def _start_runtime_task(self, busy_message: str, worker: Callable[[], dict]) -> None:
        if self.runtime_task_active:
            messagebox.showinfo(
                "Runtime Busy",
                "A runtime task is already in progress. Please wait for it to finish.",
            )
            return

        self.runtime_task_active = True
        self._set_runtime_buttons_enabled(False)
        self.status_var.set(busy_message)
        self.refresh_views(busy_message)

        def background_worker() -> None:
            try:
                result = worker()
                self.root.after(0, lambda: self._finish_runtime_task(result=result, error=None))
            except Exception as exc:
                self.root.after(0, lambda: self._finish_runtime_task(result=None, error=exc))

        threading.Thread(target=background_worker, daemon=True).start()

    def _finish_runtime_task(self, result: Optional[dict], error: Optional[Exception]) -> None:
        self.runtime_task_active = False
        self._set_runtime_buttons_enabled(True)

        if error is not None:
            self._append_drawer_line(f"[error] {error}")
            self.refresh_views("Runtime task failed.")
            messagebox.showerror("Runtime Error", str(error))
            return

        if result is None:
            self.refresh_views("Runtime task finished with no result.")
            return

        status_message = result.get("status_message", "Runtime task complete.")

        extra_lines = result.get("extra_lines", [])
        for line in extra_lines:
            self._append_drawer_line(line)

        if result.get("start_maintenance_session", False):
            self.maintenance_session_id = self.intervention_log.begin_session(
                cycle_id=self.cycle.cycle_state.cycle_id,
                triad_ref=self.cycle.triad.triad_id,
                reason="manual_request",
            )

        if result.get("end_maintenance_session", False):
            self.intervention_log.end_session()

        self.refresh_views(status_message)

    def _run_progressive_cycle(self, *, drawer_prefix: str, status_prefix: str) -> None:
        starting_cycle_id = self.cycle.cycle_state.cycle_id

        while True:
            if self.cycle.cycle_state.stage.value == "PAUSED":
                break

            current_stage = self.cycle.cycle_state.stage.value
            self._queue_status_refresh(f"{status_prefix} {current_stage}...")

            message = self.cycle.step()

            current_target = self._current_selected_label()
            current_stage_after_step = self.cycle.cycle_state.stage.value
            progress_line = f"{drawer_prefix} {message}"
            progress_status = f"{status_prefix} {current_stage_after_step}... Target: {current_target}"

            self._queue_drawer_progress(progress_line, progress_status)
            time.sleep(self.runtime_stage_delay_seconds)

            if self.cycle.cycle_state.stage.value == "PAUSED":
                break

            if self.cycle.cycle_state.cycle_id != starting_cycle_id:
                break

    # ============================================================
    # REFRESH / VIEW BUILD
    # ============================================================

    def refresh_views(self, status_message: str) -> None:
        self.controller.sync_from_microcycle(self.cycle)

        selected_node_id = self._current_selected_node_id()
        triad_workspace = build_triad_workspace_view(self.cycle, self.intervention_log)
        node_workspace = build_workspace_view(
            self.cycle,
            selected_node_id,
            self.intervention_log,
        )

        self._refresh_runtime_labels()
        CrankshaftUIShell._refresh_main_ui_mode_state(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)
        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        self._refresh_artifact_panel(triad_workspace, node_workspace)
        self._refresh_inspector(triad_workspace, node_workspace)
        self._refresh_drawer()
        self._refresh_judgment_diagnostics_window()
        self._refresh_objective_hierarchy_window()
        self._refresh_objective_tree_inspector_window()
        self._refresh_runtime_topology_window()
        self._refresh_runtime_task_window()
        self._refresh_parent_orchestration_window()
        self._draw_triad_map()

        self.status_var.set(status_message)

    def _refresh_runtime_labels(self) -> None:
        self.runtime_var.set(f"Status: {self.cycle.cycle_state.status}")
        self.stage_var.set(f"Stage: {self.cycle.cycle_state.stage.value}")
        self.cycle_var.set(f"Cycle: {self.cycle.cycle_state.cycle_id}")

        selected_label = self._current_selected_label()
        if self.selection_mode == "triad":
            target_text = f"Target: {selected_label} (Triad)"
        else:
            target_text = f"Target: {selected_label}"
        self.selected_target_var.set(target_text)
        self.drawer_target_var.set(target_text)
        if self.active_runtime_task is None:
            self.task_var.set("Task: none")
        else:
            self.task_var.set(
                f"Task: {self.active_runtime_task.state} | {self.active_runtime_task.label}"
            )

    def _refresh_artifact_panel(self, triad_workspace, node_workspace) -> None:
        if self.artifact_text is None:
            return

        if self.selection_mode == "triad":
            content = self._format_triad_artifact_panel(triad_workspace)
        else:
            content = self._format_node_artifact_panel(node_workspace)

        self._set_text(self.artifact_text, content)

    def _refresh_inspector(self, triad_workspace, node_workspace) -> None:
        if self.inspector_text is None:
            return

        if self.selection_mode == "triad":
            content = self._format_triad_metadata_panel(triad_workspace)
        else:
            content = self._format_node_metadata_panel(node_workspace)

        self._set_text(self.inspector_text, content)

    def _refresh_drawer(self) -> None:
        """
        Refresh preserved command/report history surfaces.

        V5.12.1:
        - default operator view uses status_var in the compact last-action bar
        - full multi-line history refreshes only when a legacy/developer
          history surface is open
        """

        if not self.drawer_lines:
            self.drawer_lines = [
                "[system] Drawer ready.",
                "[system] Click node = inspect node | Inspect Triad = triad view.",
                "[system] Maintenance actions require an active maintenance session.",
            ]

        if self.drawer_text is not None:
            self._set_text(self.drawer_text, "\n".join(self.drawer_lines))

        CrankshaftUIShell._refresh_command_report_history_window(self)
    # ============================================================
    # V4.8 RUNTIME TOPOLOGY WINDOW
    # ============================================================

    def open_runtime_topology_window(self) -> None:
        """
        V4.8 standalone Runtime Topology window.

        This view shows the runtime/node/triad topology separately from the
        ObjectiveTree. It is read-only and does not mutate runtime state.
        """

        if (
            self.runtime_topology_window is not None
            and self.runtime_topology_window.winfo_exists()
        ):
            self.runtime_topology_window.lift()
            self._refresh_runtime_topology_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft — Runtime Topology")
        window.geometry("1150x850")
        window.minsize(900, 650)
        window.configure(bg=self.colors["bg_main"])

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        text = self._make_text_widget(frame, height=32)

        self.runtime_topology_window = window
        self.runtime_topology_text = text

        def _on_close() -> None:
            self.runtime_topology_window = None
            self.runtime_topology_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", _on_close)

        self._refresh_runtime_topology_window()

    def _refresh_runtime_topology_window(self) -> None:
        if (
            self.runtime_topology_window is None
            or not self.runtime_topology_window.winfo_exists()
            or self.runtime_topology_text is None
        ):
            return

        self._set_text(
            self.runtime_topology_text,
            self._format_runtime_topology_window(),
        )

    def _format_runtime_topology_window(self) -> str:
        """
        V4.8 dedicated runtime topology view.

        RuntimeTopology answers:
            What runtime structure exists to do the work?

        ObjectiveTree answers:
            What work exists?

        This view does not spawn agents, run multiple triads, route work,
        mutate Microcycle, or affect Completion/Judgment.
        """

        try:
            tree, topology, tree_validation, validation = (
                self._validate_manual_structure_state()
            )

        except Exception as exc:
            return (
                "PROJECT CRANKSHAFT — RUNTIME TOPOLOGY\n"
                "=====================================\n\n"
                f"Runtime topology view failed: {exc}"
            )

        lines = [
            "PROJECT CRANKSHAFT — RUNTIME TOPOLOGY",
            "=====================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "Read-only V4.8 runtime/node/triad topology view.",
            "This window separates runtime structure from objective hierarchy.",
            "It does not spawn agents, route work, run multiple triads, mutate Microcycle, or affect Completion/Judgment.",
            "",
            "ARCHITECTURE DISTINCTION",
            "------------------------",
            "ObjectiveTree = what work exists.",
            "RuntimeTopology = what runtime structure exists to do the work.",
            "",
            "RUNTIME SNAPSHOT",
            "----------------",
            f"Cycle: {self.cycle.cycle_state.cycle_id}",
            f"Stage: {self.cycle.cycle_state.stage.value}",
            f"Triad: {self.cycle.triad.triad_id}",
            f"Triad Status: {self.cycle.triad.status}",
            "",
            format_runtime_topology(topology),
            "",
            self._format_runtime_topology_validation_summary(validation),
            "",
            "BOUNDARY NOTE",
            "-------------",
            "This topology is now persistent manual UI state, initialized from the current Microcycle.",
            "Manual structure-tool buttons can create topology-only agents, triads, links, and assignments.",
            "These tools do not create live runtime execution yet.",
            "This is not yet a live multi-triad runtime.",
            "No routing, autonomous spawning, Completion changes, or Judgment control are performed here.",
        ]

        return "\n".join(lines)

    # ============================================================
    # V4.7 OBJECTIVE HIERARCHY WINDOW
    # ============================================================

    def open_objective_hierarchy_window(self) -> None:
        """
        V4.7 standalone Objective Hierarchy window.

        This is the first hierarchy-facing UI reflection pass.
        It is read-only and does not mutate runtime state.
        """

        if (
            self.objective_hierarchy_window is not None
            and self.objective_hierarchy_window.winfo_exists()
        ):
            self.objective_hierarchy_window.lift()
            self._refresh_objective_hierarchy_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft — Objective Hierarchy")
        window.geometry("1150x850")
        window.minsize(900, 650)
        window.configure(bg=self.colors["bg_main"])

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        text = self._make_text_widget(frame, height=32)

        self.objective_hierarchy_window = window
        self.objective_hierarchy_text = text

        def _on_close() -> None:
            self.objective_hierarchy_window = None
            self.objective_hierarchy_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", _on_close)

        self._refresh_objective_hierarchy_window()

    def _refresh_objective_hierarchy_window(self) -> None:
        if (
            self.objective_hierarchy_window is None
            or not self.objective_hierarchy_window.winfo_exists()
            or self.objective_hierarchy_text is None
        ):
            return

        self._set_text(
            self.objective_hierarchy_text,
            self._format_objective_hierarchy_window(),
        )

    # ============================================================
    # V4.13.1 OBJECTIVETREE INSPECTOR WINDOW
    # ============================================================

    def open_objective_tree_inspector_window(self) -> None:
        """
        V4.13.1 ObjectiveTree Inspector UI Window.

        Read-only operator/developer visibility for V4.12 ObjectiveTree
        structure, metadata/provenance, parent orchestration links, artifact
        refs, and future Judgment-ready refs.

        Boundary:
        - Does not mutate ObjectiveTree.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        if (
            self.objective_tree_inspector_window is not None
            and self.objective_tree_inspector_window.winfo_exists()
        ):
            self.objective_tree_inspector_window.lift()
            self._refresh_objective_tree_inspector_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft — ObjectiveTree Inspector")
        window.geometry("1200x900")
        window.minsize(900, 650)
        window.configure(bg=self.colors["bg_main"])

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        frame.rowconfigure(1, weight=0)

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        text = self._make_text_widget(frame, height=34)
        text.grid(row=0, column=0, sticky="nsew")

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        button_frame.columnconfigure(0, weight=0)
        button_frame.columnconfigure(1, weight=0)
        button_frame.columnconfigure(2, weight=1)

        ttk.Button(
            button_frame,
            text="Refresh Tree State",
            command=self.refresh_objective_tree_state,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Refresh Inspector",
            command=self._refresh_objective_tree_inspector_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Select Node...",
            command=self.open_select_objective_tree_node_dialog,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Inspect Root",
            command=self.inspect_objective_tree_root_node,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Propose Subchildren",
            command=self.propose_subchildren_for_selected_objective_tree_node,
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), sticky="w")

        self.objective_tree_inspector_window = window
        self.objective_tree_inspector_text = text

        def _on_close() -> None:
            self.objective_tree_inspector_window = None
            self.objective_tree_inspector_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", _on_close)

        self._refresh_objective_tree_inspector_window()

    def inspect_objective_tree_root_node(self) -> None:
        """
        V4.13.2 root-selection bridge.

        Clears selected_objective_node_id so the inspector falls back to the
        current ObjectiveTree root. This does not mutate the tree.
        """

        self.selected_objective_node_id = None
        self.objective_tree_selection_message = (
            "Root inspection requested. Inspector will use the ObjectiveTree root node."
        )

        refresh = getattr(self, "_refresh_objective_tree_inspector_window", None)
        if callable(refresh):
            refresh()

    def _refresh_objective_tree_inspector_window(self) -> None:
        if (
            self.objective_tree_inspector_window is None
            or not self.objective_tree_inspector_window.winfo_exists()
            or self.objective_tree_inspector_text is None
        ):
            return

        self._set_text(
            self.objective_tree_inspector_text,
            self._format_objective_tree_inspector_window(),
        )

    # ============================================================
    # V5.2.7 TITLE / VERSION / LABEL CLEANUP
    # ============================================================

    def _format_ui_identity_summary(self) -> str:
        """
        V5.2.7 visible UI identity summary.

        Display-only helper for tests/diagnostics. Keeps the main UI identity
        aligned with the current V5.2 ObjectiveTree-first workflow.
        """

        lines = [
            "PROJECT CRANKSHAFT UI IDENTITY",
            "==============================",
            "",
            f"Version Label: {CRANKSHAFT_UI_VERSION_LABEL}",
            f"Window Title: {CRANKSHAFT_UI_WINDOW_TITLE}",
            f"Header Title: {CRANKSHAFT_UI_HEADER_TITLE}",
            f"Header Subtitle: {CRANKSHAFT_UI_HEADER_SUBTITLE}",
            "",
            "Current Direction:",
            "- ObjectiveTree-first main operating surface.",
            "- Runtime / Triad mode remains available for legacy/runtime testing.",
            "- Diagnostics mode remains available for raw inspector and developer evidence.",
            "",
            "Boundary:",
            "- Display labels only.",
            "- Does not mutate ObjectiveTree.",
            "- Does not mutate RuntimeTopology.",
            "- Does not create RuntimeTasks.",
            "- Does not execute work.",
        ]

        return "\n".join(lines)

    # ============================================================
    # V5.2.1 MAIN UI MODE SYSTEM
    # ============================================================

    def _normalize_main_ui_mode(self, mode: str) -> str:
        cleaned = str(mode or "").strip().lower().replace("-", "_").replace(" ", "_")

        aliases = {
            "objective": UI_MODE_OBJECTIVE_TREE,
            "objective_tree": UI_MODE_OBJECTIVE_TREE,
            "objectivetree": UI_MODE_OBJECTIVE_TREE,
            "tree": UI_MODE_OBJECTIVE_TREE,
            "runtime": UI_MODE_RUNTIME_TRIAD,
            "runtime_triad": UI_MODE_RUNTIME_TRIAD,
            "triad": UI_MODE_RUNTIME_TRIAD,
            "runtime/triad": UI_MODE_RUNTIME_TRIAD,
            "runtime_triage": UI_MODE_RUNTIME_TRIAD,
            "diagnostic": UI_MODE_DIAGNOSTICS,
            "diagnostics": UI_MODE_DIAGNOSTICS,
            "debug": UI_MODE_DIAGNOSTICS,
        }

        normalized = aliases.get(cleaned, cleaned)

        if normalized in _ALLOWED_UI_MODES:
            return normalized

        return DEFAULT_UI_MODE


    def _main_ui_mode_label(self, mode: str) -> str:
        normalized = CrankshaftUIShell._normalize_main_ui_mode(self, mode)

        return _UI_MODE_LABELS.get(
            normalized,
            _UI_MODE_LABELS[DEFAULT_UI_MODE],
        )


    def _main_ui_mode_description(self, mode: str) -> str:
        normalized = CrankshaftUIShell._normalize_main_ui_mode(self, mode)

        return _UI_MODE_DESCRIPTIONS.get(
            normalized,
            _UI_MODE_DESCRIPTIONS[DEFAULT_UI_MODE],
        )


    def _format_main_ui_mode_summary(self) -> str:
        mode = getattr(self, "current_ui_mode", DEFAULT_UI_MODE)
        normalized = CrankshaftUIShell._normalize_main_ui_mode(self, mode)

        lines = [
            "PROJECT CRANKSHAFT — MAIN UI MODE SYSTEM",
            "========================================",
            "",
            "V5.2.1 mode system.",
            "",
            f"Current Mode: {CrankshaftUIShell._main_ui_mode_label(self, normalized)}",
            f"Mode Key: {normalized}",
            "",
            "DESCRIPTION",
            "-----------",
            CrankshaftUIShell._main_ui_mode_description(self, normalized),
            "",
            "AVAILABLE MODES",
            "---------------",
            f"- {_UI_MODE_LABELS[UI_MODE_OBJECTIVE_TREE]}: default ObjectiveTree workflow surface",
            f"- {_UI_MODE_LABELS[UI_MODE_RUNTIME_TRIAD]}: legacy/runtime triad testing surface",
            f"- {_UI_MODE_LABELS[UI_MODE_DIAGNOSTICS]}: raw inspection and developer evidence surface",
            "",
            "BOUNDARY",
            "--------",
            "- V5.2.1 adds mode state and mode controls only.",
            "- It does not delete legacy tools.",
            "- It does not rebuild ObjectiveTree Mode layout yet.",
            "- It does not mutate ObjectiveTree.",
            "- It does not mutate RuntimeTopology.",
            "- It does not create RuntimeTasks.",
            "- It does not execute work.",
        ]

        return "\n".join(lines)


    def _refresh_main_ui_mode_state(self) -> None:
        mode = getattr(self, "current_ui_mode", DEFAULT_UI_MODE)
        normalized = CrankshaftUIShell._normalize_main_ui_mode(self, mode)

        if hasattr(self, "ui_mode_var"):
            self.ui_mode_var.set(
                f"Mode: {CrankshaftUIShell._main_ui_mode_label(self, normalized)}"
            )

        if hasattr(self, "ui_mode_description_var"):
            self.ui_mode_description_var.set(
                CrankshaftUIShell._main_ui_mode_description(self, normalized)
            )


    def set_main_ui_mode(self, mode: str) -> str:
        """
        V5.2.1 set main UI mode.

        This changes only UI mode state/labels. It does not hide/delete controls yet
        and does not change runtime behavior.
        """

        normalized = CrankshaftUIShell._normalize_main_ui_mode(self, mode)
        self.current_ui_mode = normalized

        CrankshaftUIShell._refresh_main_ui_mode_state(self)

        label = CrankshaftUIShell._main_ui_mode_label(self, normalized)
        message = f"Main UI mode set to: {label}"

        status_var = getattr(self, "status_var", None)
        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_drawer_line = getattr(self, "_append_drawer_line", None)
        if callable(append_drawer_line):
            append_drawer_line(message)

        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)

        return normalized


    def get_main_ui_mode(self) -> str:
        return CrankshaftUIShell._normalize_main_ui_mode(
            self,
            getattr(self, "current_ui_mode", DEFAULT_UI_MODE),
        )

    # ============================================================
    # V5.1.3 OBJECTIVETREE MAIN VIEW SKELETON
    # ============================================================

    def _objective_tree_main_view_nodes_in_display_order(self, tree) -> list:
        """
        V5.1.3 read-only display ordering for the ObjectiveTree main view.

        This produces root-first depth order without mutating the tree.
        """

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return []

        root = tree.get_root_node()

        if root is None:
            return sorted(
                tree.nodes_by_id.values(),
                key=lambda node: (
                    node.depth,
                    node.label,
                    node.objective_node_id,
                ),
            )

        ordered = []
        seen: set[str] = set()

        def visit(node) -> None:
            if node.objective_node_id in seen:
                return

            seen.add(node.objective_node_id)
            ordered.append(node)

            child_ids = list(getattr(node, "child_objective_node_ids", []) or [])
            children = [
                tree.get_node(child_id)
                for child_id in child_ids
                if child_id in tree.nodes_by_id
            ]

            for child in sorted(
                children,
                key=lambda child_node: (
                    child_node.label,
                    child_node.objective_node_id,
                ),
            ):
                visit(child)

        visit(root)

        remaining = [
            node
            for node in tree.nodes_by_id.values()
            if node.objective_node_id not in seen
        ]

        ordered.extend(
            sorted(
                remaining,
                key=lambda node: (
                    node.depth,
                    node.label,
                    node.objective_node_id,
                ),
            )
        )

        return ordered


    def _objective_tree_main_view_role_for_node(self, tree, node) -> tuple[str, str, str]:
        """
        V5.1.3 role display helper.

        Uses attached V5.1 role metadata if present; otherwise reads an inferred
        role without attaching metadata or mutating the tree.
        """

        metadata = get_objective_tree_role_metadata_contract(node)

        if metadata and metadata.get("role"):
            role = str(metadata.get("role", "unknown"))
            role_label = str(metadata.get("role_label", role))
            role_source = str(metadata.get("role_source", "metadata"))

            return role, role_label, role_source

        inference = infer_objective_structural_role(
            tree=tree,
            node=node,
            respect_explicit_override=True,
        )

        return (
            inference.inferred_role,
            inference.role_label,
            "inferred_read_only",
        )

    def _objective_tree_structural_depth_label(
        self,
        *,
        depth: int,
        child_count: int = 0,
        role: str = "",
    ) -> str:
        """
        V5.3.4 human-readable structural depth label.

        Display only. This does not alter ObjectiveTree role metadata,
        tree structure, runtime behavior, or execution semantics.
        """

        try:
            normalized_depth = max(0, int(depth))
        except (TypeError, ValueError):
            normalized_depth = 0

        if normalized_depth == 0:
            return "Root Objective"

        if normalized_depth == 1:
            return "Workstream"

        if normalized_depth == 2:
            return "Child Objective"

        return "Leaf Task"


    def _objective_tree_operator_role_hint(
        self,
        *,
        structural_level: str,
        depth: int,
        child_count: int,
        role: str = "",
    ) -> str:
        """
        V5.3.4 plain-language operator hint for structural position.

        This is intentionally separate from the lower-level inferred role. The
        inferred role remains useful for diagnostics; this hint is operator-facing.
        """

        normalized_level = str(structural_level or "").strip()

        if normalized_level == "Root Objective":
            return "Top-level objective / grandparent frame"

        if normalized_level == "Workstream":
            if child_count > 0:
                return "Parent workstream with child objectives"
            return "Workstream candidate; can be decomposed into child objectives"

        if normalized_level == "Child Objective":
            if child_count > 0:
                return "Child objective with deeper substructure"
            return "Child objective; may become a leaf task if not decomposed further"

        if normalized_level == "Leaf Task":
            return "Leaf task / terminal execution candidate"

        return "Unknown structural position"


    def _format_objective_tree_structural_role_line(
        self,
        *,
        depth: int,
        child_count: int,
        role: str,
    ) -> str:
        """
        V5.3.4 compact structural role/depth summary line.
        """

        structural_level = CrankshaftUIShell._objective_tree_structural_depth_label(
            self,
            depth=depth,
            child_count=child_count,
            role=role,
        )
        operator_hint = CrankshaftUIShell._objective_tree_operator_role_hint(
            self,
            structural_level=structural_level,
            depth=depth,
            child_count=child_count,
            role=role,
        )

        return (
            f"structural_level={structural_level}; "
            f"operator_role_hint={operator_hint}"
        )

    def _objective_tree_node_children_for_display(self, tree, node) -> list:
        """
        V5.3.5 helper for readable multi-level tree display.

        Returns child nodes in the ObjectiveTree's stored child order.
        Display only.
        """

        child_ids = list(getattr(node, "child_objective_node_ids", []) or [])
        children = []

        for child_id in child_ids:
            if child_id in getattr(tree, "nodes_by_id", {}):
                children.append(tree.get_node(child_id))

        return children


    def _objective_tree_node_parent_label_for_display(self, tree, node) -> str:
        """
        V5.3.5 readable parent label helper.
        """

        parent_id = getattr(node, "parent_objective_node_id", None)

        if not parent_id:
            return "none"

        if parent_id not in getattr(tree, "nodes_by_id", {}):
            return str(parent_id)

        return tree.get_node(parent_id).label


    def _objective_tree_readable_node_id(self, node) -> str:
        """
        V5.3.5 compact objective_node_id display.

        Keeps raw IDs available for debugging without making them the main
        operator-facing language.
        """

        node_id = str(getattr(node, "objective_node_id", "") or "")

        if not node_id:
            return "none"

        if len(node_id) <= 18:
            return node_id

        return f"{node_id[:18]}..."


    def _objective_tree_branch_marker_for_node(self, tree, node) -> str:
        """
        V5.3.5 branch marker for text-tree readability.

        Uses simple ASCII-safe markers so the display remains stable in Tk text.
        """

        depth = max(0, int(getattr(node, "depth", 0)))

        if depth == 0:
            return "*"

        parent_id = getattr(node, "parent_objective_node_id", None)

        if not parent_id or parent_id not in getattr(tree, "nodes_by_id", {}):
            return "+"

        parent = tree.get_node(parent_id)
        siblings = list(getattr(parent, "child_objective_node_ids", []) or [])

        if siblings and siblings[-1] == getattr(node, "objective_node_id", None):
            return "`-"

        return "+-"


    def _objective_tree_readable_indent_for_node(self, node) -> str:
        """
        V5.3.5 compact indentation for text-tree hierarchy.
        """

        depth = max(0, int(getattr(node, "depth", 0)))

        if depth <= 0:
            return ""

        return "  " * depth


    def _objective_tree_node_line_for_main_view(self, tree, node, selected_id) -> list[str]:
        """
        V5.3.5 readable ObjectiveTree node block.

        Returns a small list of lines for one node. Display only.
        """

        depth = max(0, int(getattr(node, "depth", 0)))
        child_count = len(getattr(node, "child_objective_node_ids", []) or [])
        selected = node.objective_node_id == selected_id

        role, role_label, role_source = (
            CrankshaftUIShell._objective_tree_main_view_role_for_node(
                self,
                tree,
                node,
            )
        )

        cue = CrankshaftUIShell._objective_tree_main_view_visual_cue(
            self,
            role=role,
            status=node.status,
            selected=selected,
            depth=depth,
            child_count=child_count,
        )

        structural_level = (
            CrankshaftUIShell._objective_tree_structural_depth_label(
                self,
                depth=depth,
                child_count=child_count,
                role=role,
            )
        )

        structural_role_line = (
            CrankshaftUIShell._format_objective_tree_structural_role_line(
                self,
                depth=depth,
                child_count=child_count,
                role=role,
            )
        )

        indent = CrankshaftUIShell._objective_tree_readable_indent_for_node(
            self,
            node,
        )
        branch = CrankshaftUIShell._objective_tree_branch_marker_for_node(
            self,
            tree,
            node,
        )
        selected_marker = ">>" if selected else "  "
        parent_label = CrankshaftUIShell._objective_tree_node_parent_label_for_display(
            self,
            tree,
            node,
        )
        readable_id = CrankshaftUIShell._objective_tree_readable_node_id(
            self,
            node,
        )

        first_line = (
            f"{indent}{selected_marker} {branch} {node.label} "
            f"[{structural_level}] {cue['role_badge']} {cue['status_badge']}"
        )

        second_line = (
            f"{indent}     depth={depth}; children={child_count}; "
            f"parent={parent_label}"
        )

        third_line = (
            f"{indent}     {structural_role_line}"
        )

        fourth_line = (
            f"{indent}     role={role}; role_label={role_label}; "
            f"role_source={role_source}; id={readable_id}"
        )

        return [
            first_line,
            second_line,
            third_line,
            fourth_line,
        ]

    def _format_objective_tree_main_view(self) -> str:
        """
        V5.1.3 ObjectiveTree main-view formatter.

        Read-only main UI summary. This does not select nodes, mutate tree
        structure, create runtime work, or redraw the map.

        V5.1.6:
        Adds lightweight role/status visual cues using text badges.

        V5.3.4:
        Adds human-readable structural depth labels:
        Root Objective -> Workstream -> Child Objective -> Leaf Task.

        V5.3.5:
        Improves multi-level readability with branch markers, compact node
        blocks, parent/child summaries, and less operator-hostile ID display.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", None)
        selection_message = getattr(
            self,
            "objective_tree_selection_message",
            "No ObjectiveTree selection message.",
        )

        lines = [
            "PROJECT CRANKSHAFT — OBJECTIVETREE MAIN VIEW",
            "============================================",
            "",
            "V5.1.3 ObjectiveTree-first main UI skeleton.",
            "V5.1.6 Basic role/status visual cues.",
            "V5.3.4 Structural role/depth UX.",
            "V5.3.5 Multi-level tree readability cleanup.",
            "",
            "BOUNDARY",
            "--------",
            "- Read-only structure display.",
            "- Click selection is allowed through V5.1.4 selection bridge.",
            "- Does not mutate ObjectiveTree.",
            "- Does not create ParentOrchestrationUnit.",
            "- Does not create ChildWorkAssignment.",
            "- Does not create RuntimeTask.",
            "- Does not mutate RuntimeTopology.",
            "- Does not execute work.",
            "- Does not give Judgment control authority.",
            "",
        ]

        if tree is None or not getattr(tree, "nodes_by_id", None):
            lines.extend(
                [
                    "NO OBJECTIVETREE STATE",
                    "----------------------",
                    "No ObjectiveTree state is currently available.",
                    "Use File -> New Objective / Job or Refresh ObjectiveTree View.",
                ]
            )
            return "\n".join(lines)

        root = tree.get_root_node()
        nodes = CrankshaftUIShell._objective_tree_main_view_nodes_in_display_order(
            self,
            tree,
        )

        depth_counts: dict[int, int] = {}

        for node in nodes:
            depth = max(0, int(getattr(node, "depth", 0)))
            depth_counts[depth] = depth_counts.get(depth, 0) + 1

        depth_summary = ", ".join(
            f"depth {depth}: {count}"
            for depth, count in sorted(depth_counts.items())
        )

        lines.extend(
            [
                "TREE SUMMARY",
                "------------",
                f"Tree ID: {tree.tree_id}",
                f"Tree Label: {tree.label}",
                f"Root Node: {root.label if root else 'none'}",
                f"Node Count: {len(tree.nodes_by_id)}",
                f"Depth Summary: {depth_summary or 'none'}",
                f"Selected Node ID: {selected_id or 'none'}",
                f"Selection Message: {selection_message}",
                "",
                "STRUCTURAL DEPTH LEGEND",
                "-----------------------",
                "Depth 0 = Root Objective",
                "Depth 1 = Workstream",
                "Depth 2 = Child Objective",
                "Depth 3+ = Leaf Task",
                "",
                "TEXT TREE LEGEND",
                "----------------",
                "*  root objective",
                "+- branch node with siblings after it",
                "`- final sibling at this level",
                ">> selected ObjectiveTree node",
                "IDs are kept as compact secondary debug text.",
                "",
                "VISUAL CUE LEGEND",
                "-----------------",
                "[ROOT] top objective",
                "[INTEGRATION] synthesis / combining node",
                "[WORKSTREAM] child objective / branch of work",
                "[LEAF] terminal one-shot task candidate",
                "[ACTIVE] / [PROPOSED] / [COMPLETE] / [BLOCKED] / [PAUSED] node status",
                "",
                "VISIBLE OBJECTIVE STRUCTURE",
                "---------------------------",
            ]
        )

        for node in nodes:
            node_lines = CrankshaftUIShell._objective_tree_node_line_for_main_view(
                self,
                tree,
                node,
                selected_id,
            )
            lines.extend(node_lines)

        lines.extend(
            [
                "",
                "V5.1.3 NOTE",
                "-----------",
                "This is the first main-window ObjectiveTree skeleton view. "
                "It intentionally keeps objective_node_id visible as secondary developer text. "
                "Click-to-select from this main view comes in V5.1.4.",
                "V5.1.4 update: rendered objective node label/id lines are now clickable for selection.",
                "V5.1.6 update: role and status badges now make root/integration/workstream/leaf structure easier to scan.",
                "V5.3.4 update: human-readable structural levels now show Root Objective, Workstream, Child Objective, and Leaf Task.",
                "V5.3.5 update: branch markers and compact node blocks make multi-level structure easier to verify without opening raw inspectors.",
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # V5.6.7 ACTUAL TK CARD SURFACE PROTOTYPE
    # ============================================================

    def _on_objective_tree_card_map_mousewheel(self, event) -> str:
        """
        V5.6.9 card-surface mousewheel support.

        Allows the actual Tk card map canvas to scroll naturally when the
        pointer is over the canvas, bands, cards, or card labels.

        Boundary:
        - display/usability only
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not execute work
        """

        canvas = getattr(self, "objective_tree_card_map_canvas", None)

        if canvas is None:
            return "break"

        event_num = getattr(event, "num", None)
        event_delta = int(getattr(event, "delta", 0) or 0)

        if event_num == 4:
            scroll_units = -1
        elif event_num == 5:
            scroll_units = 1
        elif event_delta > 0:
            scroll_units = -1
        elif event_delta < 0:
            scroll_units = 1
        else:
            return "break"

        canvas.yview_scroll(scroll_units, "units")

        return "break"


    def _bind_objective_tree_card_map_mousewheel(self, widget) -> None:
        """
        V5.6.9 bind mousewheel events to a card-map widget.

        Tkinter mousewheel events differ across platforms:
        - Windows/macOS usually use <MouseWheel>
        - some Linux/X11 environments use <Button-4>/<Button-5>
        """

        if widget is None:
            return

        widget.bind(
            "<MouseWheel>",
            lambda event: CrankshaftUIShell._on_objective_tree_card_map_mousewheel(
                self,
                event,
            ),
        )
        widget.bind(
            "<Button-4>",
            lambda event: CrankshaftUIShell._on_objective_tree_card_map_mousewheel(
                self,
                event,
            ),
        )
        widget.bind(
            "<Button-5>",
            lambda event: CrankshaftUIShell._on_objective_tree_card_map_mousewheel(
                self,
                event,
            ),
        )

    def _clear_objective_tree_card_map_surface(self) -> None:
        frame = getattr(self, "objective_tree_card_map_frame", None)

        if frame is None:
            return

        for child in frame.winfo_children():
            child.destroy()

        self.objective_tree_card_map_node_widgets = {}


    def _card_map_colors(self) -> dict[str, str]:
        return {
            "bg": self.colors.get("panel", "#111820"),
            "card": self.colors.get("surface", "#18212b"),
            "card_alt": self.colors.get("canvas_bg", "#0b121a"),
            "border": self.colors.get("muted", "#7f8b99"),
            "text": self.colors.get("text", "#dce6f2"),
            "muted": self.colors.get("muted", "#9aa7b5"),
        }


    def _card_map_border_width_for_visual_node(self, visual_node) -> int:
        if getattr(visual_node, "is_selected", False):
            return 4

        if getattr(visual_node, "is_in_selected_path", False):
            return 3

        return 1


    def _card_map_relief_for_visual_node(self, visual_node) -> str:
        if getattr(visual_node, "is_selected", False):
            return "solid"

        if getattr(visual_node, "is_in_selected_path", False):
            return "ridge"

        return "groove"


    def _card_map_marker_for_visual_node(self, visual_node) -> str:
        if getattr(visual_node, "is_selected", False):
            return "SELECTED"

        if getattr(visual_node, "is_in_selected_path", False):
            return "PATH"

        return "OPTION"

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.1
    # CENTER MAP WORKFLOW OWNERSHIP
    # ============================================================
    #
    # Purpose:
    # - Make the center card map the first operator workflow surface.
    # - Show selected parent/workstream child-output state where the cards live.
    # - Start demoting the right Workflow tab by making the center surface useful.
    #
    # Boundary:
    # - Display/state only.
    # - Does not generate child output.
    # - Does not accept child output.
    # - Does not write upward-source metadata.
    # - Does not build parent synthesis.
    # - Does not capture review items.
    # - Does not regenerate child output.
    # - Does not create RuntimeTasks.
    # - Does not mutate RuntimeTopology.
    # - Does not execute work.

    def _v5_10_node_metadata_dict(self, node) -> dict:
        metadata = getattr(node, "metadata", {}) or {}

        if isinstance(metadata, dict):
            return metadata

        return {}


    def _v5_10_selected_center_workflow_parent(self):
        """
        Return the selected workflow parent/workstream for center-map ownership.

        If the selected node has children, the selected node owns the workflow.
        If the selected node is a child/leaf, its parent owns the workflow.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", None)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return None, None

        if selected_id not in tree.nodes_by_id:
            root = tree.get_root_node()
            return tree, root

        selected_node = tree.get_node(selected_id)

        if getattr(selected_node, "child_objective_node_ids", None):
            return tree, selected_node

        parent_id = getattr(selected_node, "parent_objective_node_id", None)

        if parent_id and parent_id in tree.nodes_by_id:
            return tree, tree.get_node(parent_id)

        return tree, selected_node


    def _v5_10_latest_child_output_source_matches(self, child_node):
        latest_source = getattr(self, "latest_child_output_source", None)

        if latest_source is None:
            return None

        child_id = getattr(child_node, "objective_node_id", "") or ""

        if getattr(latest_source, "child_objective_node_id", "") == child_id:
            return latest_source

        return None


    def _v5_10_child_output_status_for_center_card(self, child_node) -> dict:
        child_id = getattr(child_node, "objective_node_id", "") or ""
        child_label = getattr(child_node, "label", "") or child_id or "Child Objective"

        metadata = CrankshaftUIShell._v5_10_node_metadata_dict(self, child_node)

        source_payload = metadata.get(CHILD_OUTPUT_SOURCE_METADATA_KEY, {})
        if not isinstance(source_payload, dict):
            source_payload = {}

        bridge_payload = metadata.get(
            CHILD_OUTPUT_UPWARD_SOURCE_BRIDGE_METADATA_KEY,
            {},
        )
        if not isinstance(bridge_payload, dict):
            bridge_payload = {}

        upward_payload = metadata.get(UPWARD_OUTPUT_SOURCE_METADATA_KEY, {})
        if not isinstance(upward_payload, dict):
            upward_payload = {}

        latest_source = CrankshaftUIShell._v5_10_latest_child_output_source_matches(
            self,
            child_node,
        )

        generated = bool(source_payload) or latest_source is not None

        acceptance_status = (
            source_payload.get("acceptance_status")
            or getattr(latest_source, "acceptance_status", "")
            or "not_generated"
        )

        accepted = acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        rejected = acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED

        upward_written = bool(upward_payload) or bool(bridge_payload)

        source_metadata = source_payload.get("metadata", {})
        if not isinstance(source_metadata, dict):
            source_metadata = {}

        quality_payload = source_metadata.get(CHILD_OUTPUT_QUALITY_METADATA_KEY, {})
        if not isinstance(quality_payload, dict):
            quality_payload = {}

        quality_status = "not checked"

        if quality_payload:
            blocking = quality_payload.get("blocking_flags", []) or []
            warnings = quality_payload.get("warning_flags", []) or []

            if blocking:
                quality_status = "blocking"
            elif warnings:
                quality_status = "warnings"
            else:
                quality_status = "pass"

        summary = (
            source_payload.get("parent_ready_summary", "")
            or upward_payload.get("parent_ready_summary", "")
            or getattr(latest_source, "parent_ready_summary", "")
            or ""
        )

        if not summary:
            generated_content = (
                source_payload.get("generated_content", "")
                or getattr(latest_source, "generated_content", "")
                or ""
            )
            summary = generated_content[:180].strip()

        if not generated:
            next_action = "Generate child output"
        elif rejected:
            next_action = "Regenerate child output"
        elif not accepted:
            next_action = "Review / accept child output"
        elif not upward_written:
            next_action = "Write upward source"
        else:
            next_action = "Ready for parent synthesis"

        return {
            "child_id": child_id,
            "child_label": child_label,
            "generated": generated,
            "accepted": accepted,
            "rejected": rejected,
            "acceptance_status": acceptance_status,
            "quality_status": quality_status,
            "upward_written": upward_written,
            "summary": summary,
            "next_action": next_action,
        }

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.8
    # PARENT REVIEW STATUS / NEXT-STEP CLARITY
    # ============================================================
    #
    # Purpose:
    # - After parent review items are captured, show the operator what happened.
    # - Surface captured/open/revision/resolved counts in the center workflow.
    # - Make the next parent action read like Review N Items instead of a vague
    #   parent-ready state.
    #
    # Boundary:
    # - UI status/descriptor clarity only
    # - does not answer review items
    # - does not resolve review items
    # - does not regenerate output
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment
    # - does not add autonomous review

    def _v5_10_parent_review_counts_for_center_workflow(
        self,
        parent_id: str,
    ) -> dict:
        """
        V5.10.8 Parent Review Status / Next-Step Clarity.
        V5.12.3.1 Per-Parent Collaboration Issue Registry Foundation.

        Parent review counts now resolve through the selected parent's
        registered capture while retaining latest-capture compatibility.
        """

        result = (
            CrankshaftUIShell._v5_12_3_1_registered_review_capture_for_parent(
                self,
                parent_id,
            )
        )

        default_counts = {
            "captured": False,
            "total": 0,
            "open": 0,
            "revision_requested": 0,
            "resolved": 0,
            "deferred": 0,
            "ignored": 0,
            "message": "No parent synthesis review items have been captured yet.",
        }

        if result is None:
            return default_counts

        review_items = list(getattr(result, "review_items", []) or [])

        total_count = int(
            getattr(result, "review_item_count", len(review_items)) or 0
        )
        open_count = int(
            getattr(result, "open_item_count", 0) or 0
        )

        status_counts = {
            "revision_requested": 0,
            "resolved": 0,
            "deferred": 0,
            "ignored": 0,
        }

        explicit_open_count = 0

        for item in review_items:
            status = getattr(item, "status", "") or ""

            if status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN:
                explicit_open_count += 1
            elif status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED:
                status_counts["revision_requested"] += 1
            elif status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED:
                status_counts["resolved"] += 1
            elif status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED:
                status_counts["deferred"] += 1
            elif status == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED:
                status_counts["ignored"] += 1

        if open_count == 0 and explicit_open_count:
            open_count = explicit_open_count

        if total_count == 0 and review_items:
            total_count = len(review_items)

        return {
            "captured": bool(getattr(result, "captured", False)),
            "total": total_count,
            "open": open_count,
            "revision_requested": status_counts["revision_requested"],
            "resolved": status_counts["resolved"],
            "deferred": status_counts["deferred"],
            "ignored": status_counts["ignored"],
            "message": getattr(result, "message", "") or "",
        }


    def _v5_10_format_parent_review_status_line(self, snapshot: dict) -> str:
        review_counts = snapshot.get("review_counts", {}) or {}

        if not review_counts.get("captured", False):
            return ""

        total_count = int(review_counts.get("total", 0) or 0)
        open_count = int(review_counts.get("open", 0) or 0)
        revision_count = int(review_counts.get("revision_requested", 0) or 0)
        resolved_count = int(review_counts.get("resolved", 0) or 0)

        return (
            f"Parent review: {total_count} captured  ·  "
            f"{open_count} open  ·  "
            f"{revision_count} revision requested  ·  "
            f"{resolved_count} resolved"
        )

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.3.1
    # PER-PARENT COLLABORATION ISSUE REGISTRY FOUNDATION
    # ============================================================
    #
    # Purpose:
    # - Preserve captured parent synthesis review-question state by owning
    #   parent/workstream ObjectiveTree node.
    # - Allow multiple workstreams to retain active collaboration/question
    #   counts while the operator switches between nodes.
    # - Keep the V5.11 latest-capture field as the active right-panel detail
    #   source for backward compatibility.
    #
    # Boundary:
    # - state/display persistence only
    # - does not create questions
    # - does not answer questions
    # - does not approve guidance
    # - does not regenerate output
    # - does not synthesize output
    # - does not create RuntimeTasks
    # - does not mutate ObjectiveTree structure or RuntimeTopology

    def _v5_12_3_1_collaboration_issue_registry(self) -> dict:
        """
        Return the per-parent issue registry, initializing it lazily for older
        focused test stubs that predate V5.12.3.1.
        """

        registry = getattr(
            self,
            "objective_tree_collaboration_issue_registry",
            None,
        )

        if not isinstance(registry, dict):
            registry = {}
            self.objective_tree_collaboration_issue_registry = registry

        return registry


    def _v5_12_3_1_store_latest_review_capture_for_parent(self) -> bool:
        """
        Persist the currently active/latest captured review result under its
        owning parent/workstream ObjectiveTree node ID.
        """

        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if result is None or not getattr(result, "captured", False):
            return False

        parent_id = str(
            getattr(result, "objective_node_id", "") or ""
        ).strip()

        if not parent_id:
            return False

        registry = CrankshaftUIShell._v5_12_3_1_collaboration_issue_registry(
            self
        )
        registry[parent_id] = result

        parent_label = str(
            getattr(result, "objective_node_label", "") or parent_id
        ).strip()
        review_item_count = int(
            getattr(result, "review_item_count", 0) or 0
        )

        self.objective_tree_collaboration_issue_registry_message = (
            f"Registered {review_item_count} collaboration review item(s) "
            f"for parent/workstream {parent_label}."
        )

        return True


    def _v5_12_3_1_registered_review_capture_for_parent(
        self,
        parent_id: str,
    ):
        """
        Retrieve the captured review set belonging to one parent/workstream.

        Compatibility fallback:
        - older focused tests may populate only the existing latest-capture
          field; use that field when it belongs to the requested parent.
        """

        normalized_parent_id = str(parent_id or "").strip()

        if not normalized_parent_id:
            return None

        registry = CrankshaftUIShell._v5_12_3_1_collaboration_issue_registry(
            self
        )
        registered = registry.get(normalized_parent_id)

        if registered is not None:
            return registered

        latest = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )
        latest_parent_id = str(
            getattr(latest, "objective_node_id", "") or ""
        ).strip() if latest is not None else ""

        if latest is not None and latest_parent_id == normalized_parent_id:
            return latest

        return None


    def _v5_12_3_1_activate_registered_review_capture_for_parent(
        self,
        parent_id: str,
    ) -> bool:
        """
        Activate one parent's registered capture in the existing latest-capture
        slot so the preserved V5.11 Review / Collaboration dashboard can show
        that parent's details when opened from its center-map card.
        """

        result = (
            CrankshaftUIShell._v5_12_3_1_registered_review_capture_for_parent(
                self,
                parent_id,
            )
        )

        if result is None:
            return False

        self.latest_parent_synthesis_review_capture_result = result
        self.latest_parent_synthesis_review_capture_message = str(
            getattr(result, "message", "")
            or "Activated registered collaboration issue capture."
        )

        return True


    def _v5_12_3_1_remove_registered_review_capture_for_parent(
        self,
        parent_id: str,
    ) -> bool:
        """
        Remove stale captured-question state for one rebuilt parent draft only.

        Rebuilding a parent draft invalidates that parent's prior capture, but
        must not erase sibling workstreams' collaboration issue state.
        """

        normalized_parent_id = str(parent_id or "").strip()

        if not normalized_parent_id:
            return False

        registry = CrankshaftUIShell._v5_12_3_1_collaboration_issue_registry(
            self
        )

        if normalized_parent_id not in registry:
            return False

        del registry[normalized_parent_id]

        self.objective_tree_collaboration_issue_registry_message = (
            "Removed stale registered collaboration issue capture for rebuilt "
            f"parent/workstream {normalized_parent_id}."
        )

        return True

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.4
    # SELECTED-NODE COLLABORATION CONTEXT PACKAGE UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Build and preview the read-only grounding package for the currently
    #   selected review item in the Review / Collaboration panel.
    # - Let future AI collaboration inherit the right node, artifact, lineage,
    #   and accepted child source context.
    #
    # Boundary:
    # - display/context preview only
    # - no new buttons
    # - no AI/provider calls
    # - no approved guidance writeback
    # - no review status mutation
    # - no regeneration
    # - no synthesis
    # - no ObjectiveTree or RuntimeTopology mutation

    def _v5_12_4_build_selected_review_item_collaboration_context_package(
        self,
        item,
    ):
        """
        Build the read-only V5.12.4 context package for one selected item.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        capture_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if tree is None or capture_result is None or item is None:
            self.latest_selected_node_collaboration_context_package = None
            self.latest_selected_node_collaboration_context_message = (
                "No selected-node collaboration context package is available."
            )
            return None

        package = build_selected_node_collaboration_context_package(
            tree=tree,
            capture_result=capture_result,
            review_item=item,
            operator_selected_node_id=str(
                getattr(self, "selected_objective_node_id", "") or ""
            ).strip(),
        )

        self.latest_selected_node_collaboration_context_package = package
        self.latest_selected_node_collaboration_context_message = (
            "Built selected-node collaboration context package."
            if package.built
            else "Selected-node collaboration context package is unavailable."
        )

        return package


    def _v5_12_4_format_selected_review_item_collaboration_context_package(
        self,
        item,
    ) -> list[str]:
        """
        Format the selected-node grounding package inside the preserved
        V5.11 Review / Collaboration text panel.
        """

        package = (
            CrankshaftUIShell._v5_12_4_build_selected_review_item_collaboration_context_package(
                self,
                item,
            )
        )

        if package is None:
            return [
                "V5.12.4 SELECTED-NODE COLLABORATION CONTEXT PACKAGE",
                "===================================================",
                "",
                "No collaboration grounding package is available yet.",
            ]

        return format_selected_node_collaboration_context_package(
            package
        ).splitlines()
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.12.5
    # FIRST GROUNDED LIVE AI COLLABORATION PANEL
    # ============================================================
    #
    # Purpose:
    # - Let the operator ask a freeform question about the selected review item.
    # - Ground the response through the V5.12.4 context package.
    # - Reuse the existing callable provider seam already used for configured
    #   local AI workflows.
    #
    # Boundary:
    # - response only
    # - no approved guidance writeback
    # - no review status mutation
    # - no regeneration
    # - no upward write
    # - no parent rebuild
    # - no ObjectiveTree or RuntimeTopology mutation
    # - no automatic resume

    def _v5_12_5_get_grounded_collaboration_provider(self):
        """
        Resolve a provider for grounded collaboration.

        Prefer a dedicated test/future collaboration provider. For manual live
        runs, reuse the existing configured AI provider callable already used
        for decomposition and child-output generation.
        """

        dedicated_provider = getattr(
            self,
            "collaboration_response_provider",
            None,
        )

        if callable(dedicated_provider):
            return dedicated_provider, "collaboration_response_provider"

        configured_provider = getattr(
            self,
            "ai_decomposition_response_provider",
            None,
        )

        if callable(configured_provider):
            return configured_provider, "ai_decomposition_response_provider"

        return None, "none"


    def _v5_12_5_selected_review_item_for_live_collaboration(self):
        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)
        selected_item_id = CrankshaftUIShell._v5_11_selected_review_item_id(
            self,
            items,
        )

        return CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            selected_item_id,
        )


    def ask_selected_node_ai_about_review_item(self) -> bool:
        """
        V5.12.6 Node Collaboration Conversation Surface.

        Run one grounded response-only AI conversation turn and preserve the
        visible operator/assistant exchange in the selected issue's thread.

        A response can help the operator understand, answer, or redirect the
        question. It is not approved guidance and cannot modify project state.
        """

        selected_item, package = (
            CrankshaftUIShell._v5_12_6_selected_item_and_context_package(self)
        )

        if selected_item is None:
            message = "Cannot send Node Chat message: no review item is selected."
            self.latest_grounded_node_ai_collaboration_message = message
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            return False

        if package is None:
            message = "Cannot send Node Chat message: grounded context is unavailable."
            self.latest_grounded_node_ai_collaboration_message = message
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            return False

        query_var = getattr(self, "objective_tree_node_chat_query_var", None)

        if query_var is None:
            query_var = getattr(
                self,
                "objective_tree_collaboration_query_var",
                None,
            )

        operator_query = (
            str(query_var.get() or "").strip()
            if query_var is not None and hasattr(query_var, "get")
            else ""
        )

        thread = (
            CrankshaftUIShell._v5_12_6_get_or_create_thread_for_package(
                self,
                package,
            )
        )

        provider_history = provider_history_from_thread(thread)

        provider, provider_source = (
            CrankshaftUIShell._v5_12_5_get_grounded_collaboration_provider(
                self
            )
        )

        result = request_grounded_node_ai_collaboration_turn(
            context_package=package,
            operator_query=operator_query,
            response_provider=provider,
            provider_source=provider_source,
            conversation_history=provider_history,
        )

        if operator_query:
            thread = append_operator_message_to_thread(
                thread,
                operator_query,
            )

        thread = append_ai_result_to_thread(thread, result)

        registry = CrankshaftUIShell._v5_12_6_thread_registry(self)
        registry[thread.thread_key] = thread
        self.active_node_collaboration_thread_key = thread.thread_key

        self.latest_grounded_node_ai_collaboration_turn = result
        self.latest_grounded_node_ai_collaboration_message = (
            "Received grounded Node Chat response."
            if result.succeeded
            else result.error_message
        )
        self.node_collaboration_conversation_message = (
            self.latest_grounded_node_ai_collaboration_message
        )

        if result.succeeded and query_var is not None and hasattr(query_var, "set"):
            query_var.set("")

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(self.latest_grounded_node_ai_collaboration_message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(
                "[node chat] "
                + self.latest_grounded_node_ai_collaboration_message
            )

        CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)

        return result.succeeded

    def _v5_12_5_format_live_grounded_collaboration_block(
        self,
        selected_item,
    ) -> list[str]:
        """
        Format the latest AI response only when it belongs to the selected
        review item currently visible in the legacy collaboration panel.
        """

        result = getattr(
            self,
            "latest_grounded_node_ai_collaboration_turn",
            None,
        )

        if result is not None:
            visible_item_id = CrankshaftUIShell._v5_11_review_item_identifier(
                self,
                selected_item,
                0,
            )

            if result.selected_review_item_id != visible_item_id:
                result = None

        return format_grounded_node_ai_collaboration_turn(result).splitlines()

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.6
    # NODE COLLABORATION CONVERSATION SURFACE
    # ============================================================
    #
    # Purpose:
    # - Make grounded node conversation the primary collaboration experience.
    # - Preserve separate in-memory chat histories by selected review issue.
    # - Keep the V5.11 mechanical review toolchain accessible as a legacy tab.
    #
    # Boundary:
    # - response-only conversation
    # - no approved guidance writeback
    # - no review item status mutation
    # - no regeneration
    # - no upward write
    # - no parent rebuild
    # - no ObjectiveTree or RuntimeTopology mutation
    # - no automatic resume

    def _v5_12_6_selected_item_and_context_package(self):
        selected_item = (
            CrankshaftUIShell._v5_12_5_selected_review_item_for_live_collaboration(
                self
            )
        )

        if selected_item is None:
            return None, None

        package = (
            CrankshaftUIShell._v5_12_4_build_selected_review_item_collaboration_context_package(
                self,
                selected_item,
            )
        )

        if package is None or not package.built:
            return selected_item, None

        return selected_item, package


    def _v5_12_6_thread_registry(self) -> dict:
        registry = getattr(self, "node_collaboration_threads", None)

        if not isinstance(registry, dict):
            registry = {}
            self.node_collaboration_threads = registry

        return registry


    def _v5_12_6_get_or_create_thread_for_package(
        self,
        package: SelectedNodeCollaborationContextPackage,
    ) -> NodeCollaborationThread:
        registry = CrankshaftUIShell._v5_12_6_thread_registry(self)
        thread_key = build_node_collaboration_thread_key(package)
        thread = registry.get(thread_key)

        if thread is None:
            thread = build_node_collaboration_thread(package)
            registry[thread_key] = thread

        self.active_node_collaboration_thread_key = thread_key

        return thread


    def _v5_12_6_current_thread_for_selected_issue(self):
        _selected_item, package = (
            CrankshaftUIShell._v5_12_6_selected_item_and_context_package(self)
        )

        if package is None:
            return None, package

        thread = (
            CrankshaftUIShell._v5_12_6_get_or_create_thread_for_package(
                self,
                package,
            )
        )

        return thread, package


    def _format_v5_12_6_node_chat_surface(self) -> str:
        """
        V5.12.6 Node Collaboration Conversation Surface.
        V5.12.7 Conversation-to-Guidance Capture.
        V5.12.8 Approved Guidance Addressed-Issue Integration.
        V5.12.9 Approved Guidance Consumption Preview.
        V5.13.2 Applied Guidance Consumption Contract.

        Shows grounded issue conversation, applied-guidance feedback, the
        latest handled-guidance preview, and the validated production-context
        contract now available for a later targeted output pass. No production
        action is executed here.
        """

        selected_item, package = (
            CrankshaftUIShell._v5_12_6_selected_item_and_context_package(self)
        )

        action_notice = (
            CrankshaftUIShell._v5_12_8_format_guidance_action_notice(self)
        )
        consumption_preview_block = (
            CrankshaftUIShell._v5_12_9_format_latest_approved_guidance_consumption_preview(
                self
            )
        )
        production_context_block = (
            CrankshaftUIShell._v5_13_2_format_latest_applied_guidance_production_context(
                self
            )
        )

        if selected_item is None:
            blocks = [
                "\n".join(
                    [
                        "V5.12.9 NODE COLLABORATION CONVERSATION",
                        "=======================================",
                        "",
                        "No active review issue is selected.",
                        "",
                        "Open a workstream with active questions from the center map.",
                        "Legacy review mechanics remain available in Legacy Review Tools.",
                    ]
                )
            ]

            if action_notice:
                blocks.append(action_notice)

            blocks.append(consumption_preview_block)
            blocks.append(production_context_block)

            return "\n\n".join(blocks)

        if package is None:
            blocks = [
                "\n".join(
                    [
                        "V5.12.9 NODE COLLABORATION CONVERSATION",
                        "=======================================",
                        "",
                        "The selected issue does not yet have a usable grounding package.",
                    ]
                )
            ]

            if action_notice:
                blocks.append(action_notice)

            blocks.append(consumption_preview_block)
            blocks.append(production_context_block)

            return "\n\n".join(blocks)

        thread = (
            CrankshaftUIShell._v5_12_6_get_or_create_thread_for_package(
                self,
                package,
            )
        )

        guidance_block = CrankshaftUIShell._v5_12_7_format_guidance_block(
            self,
            package,
        )

        blocks = [
            format_node_collaboration_compact_header(package),
            format_node_collaboration_thread(thread),
            guidance_block,
        ]

        if action_notice:
            blocks.append(action_notice)

        blocks.append(consumption_preview_block)
        blocks.append(production_context_block)

        blocks.append(
            "\n".join(
                [
                    "BOUNDARY",
                    "--------",
                    "Ordinary conversation is not applied guidance. Only an "
                    "explicit Apply Guidance action stores a future-production "
                    "decision and addresses its originating active issue. The "
                    "consumption preview and production-context contract do not "
                    "execute work: no regeneration, rebuild, upward write, or "
                    "cycle resume occurs in V5.13.2.",
                ]
            )
        )

        return "\n\n".join(blocks)

    def _refresh_v5_12_6_node_chat_surface(self) -> None:
        text_widget = getattr(self, "objective_tree_node_chat_text", None)

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_v5_12_6_node_chat_surface(self),
        )
        text_widget.configure(state="disabled")
        text_widget.see("end")


    def _safe_refresh_v5_12_6_node_chat_surface(self) -> None:
        refresh = getattr(self, "_refresh_v5_12_6_node_chat_surface", None)

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_v5_12_6_node_chat_surface(self)


    def _v5_12_6_select_next_open_issue_for_chat(self) -> bool:
        selected = CrankshaftUIShell._v5_11_select_next_open_review_item(self)
        CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
        return selected


    def _v5_12_6_open_legacy_review_tools_tab(self) -> bool:
        notebook = getattr(self, "objective_tree_right_notebook", None)
        legacy_tab = getattr(
            self,
            "objective_tree_review_collaboration_tab",
            None,
        )

        if notebook is not None and legacy_tab is not None:
            try:
                notebook.select(legacy_tab)
            except Exception:
                return False

        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        return True

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.7
    # CONVERSATION-TO-GUIDANCE CAPTURE UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Convert one explicitly approved Node Chat decision into durable,
    #   provenance-linked guidance.
    # - Keep the interaction in Node Chat rather than returning the operator
    #   to the V5.11 mechanical workflow surface.
    #
    # Boundary:
    # - approval is explicit and operator-controlled
    # - no visible Reconcile Origin action
    # - no map/review-item status reduction until V5.12.8
    # - no regeneration, upward write, parent rebuild, or cycle resume

    def _v5_12_7_guidance_registry(self) -> dict:
        registry = getattr(
            self,
            "node_collaboration_guidance_registry",
            None,
        )

        if not isinstance(registry, dict):
            registry = {}
            self.node_collaboration_guidance_registry = registry

        return registry


    def _v5_12_7_guidance_result_for_package(
        self,
        package: SelectedNodeCollaborationContextPackage,
    ):
        registry = CrankshaftUIShell._v5_12_7_guidance_registry(self)
        thread_key = build_node_collaboration_thread_key(package)

        return registry.get(thread_key)


    def _v5_12_7_format_guidance_block(
        self,
        package: SelectedNodeCollaborationContextPackage,
    ) -> str:
        result = CrankshaftUIShell._v5_12_7_guidance_result_for_package(
            self,
            package,
        )

        return format_conversation_guidance_capture_result(result)

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.8
    # APPROVED GUIDANCE ADDRESSED-ISSUE INTEGRATION
    # ============================================================
    #
    # Purpose:
    # - Translate an explicitly approved Node Chat guidance result into the
    #   existing visible review-item status system.
    # - Remove answered questions from active center-map attention counts
    #   without exposing a separate reconcile-origin operator step.
    #
    # Boundary:
    # - no regeneration
    # - no upward write
    # - no parent rebuild
    # - no cycle resume
    # - no ObjectiveTree structural mutation
    # - no RuntimeTopology mutation

    def _v5_12_8_format_guidance_action_notice(self) -> str:
        message = str(
            getattr(self, "node_collaboration_guidance_action_message", "")
            or ""
        ).strip()

        if not message:
            return ""

        return "\n".join(
            [
                "GUIDANCE ACTION STATUS",
                "----------------------",
                message,
            ]
        )


    def _v5_12_8_mark_approved_guidance_issue_addressed(
        self,
        result: ConversationGuidanceCaptureResult,
    ) -> bool:
        """
        Apply an approved guidance result to the visible review-item lifecycle.

        V5.12.8:
        - The V5.12.2 guidance backend already records its internal issue as
          addressed.
        - This bridge marks the originating captured review item resolved so
          existing V5.12.3 question-count rendering stops treating it as
          active map work.

        V5.12.9 manual-validation fix:
        - Node Chat may visibly display a fallback-selected open issue before
          objective_tree_review_collaboration_selected_item_id has been
          explicitly synchronized.
        - Resolve by the guidance result's originating review-item ID after
          confirming that item exists in the active capture.
        """

        if result is None or not result.captured:
            return False

        originating_item_id = str(
            getattr(result, "selected_review_item_id", "") or ""
        ).strip()

        if not originating_item_id:
            return False

        originating_item = CrankshaftUIShell._v5_11_find_review_item_by_id(
            self,
            originating_item_id,
        )

        if originating_item is None:
            return False

        # Synchronize the visible lifecycle target to the issue that actually
        # produced the approved guidance. This handles the case where Node Chat
        # displayed a fallback-selected first open issue without previously
        # persisting an explicit selected-item ID.
        self.objective_tree_review_collaboration_selected_item_id = (
            originating_item_id
        )

        return CrankshaftUIShell._v5_11_set_selected_review_item_status(
            self,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            reason=(
                "Addressed through operator-approved Node Chat guidance "
                f"{result.approved_guidance_ref}."
            ),
        )


    def _v5_12_8_advance_after_addressed_guidance(self) -> bool:
        """
        Move the Node Chat surface away from a newly addressed issue and onto
        the next open issue, without requiring a manual reconcile/navigation
        step from the operator.
        """

        items = CrankshaftUIShell._v5_11_review_items_from_latest_capture(self)

        has_open_item = any(
            CrankshaftUIShell._v5_11_review_item_status(self, item)
            == PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN
            for item in items
        )

        if not has_open_item:
            return False

        return CrankshaftUIShell._v5_11_select_next_open_review_item(self)

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.9
    # APPROVED GUIDANCE CONSUMPTION PREVIEW UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Build a read-only preview of how the latest applied Node Chat guidance
    #   can later become Production / Cycle Mode context.
    # - Keep the handled issue visible as future-production context after it
    #   leaves active unresolved-question navigation.
    #
    # Boundary:
    # - preview only
    # - no child regeneration
    # - no upward write
    # - no parent synthesis rebuild
    # - no cycle resume
    # - no ObjectiveTree or RuntimeTopology mutation

    def _v5_12_9_consumption_preview_registry(self) -> dict:
        registry = getattr(
            self,
            "approved_guidance_consumption_preview_registry",
            None,
        )

        if not isinstance(registry, dict):
            registry = {}
            self.approved_guidance_consumption_preview_registry = registry

        return registry

    # ============================================================
    # PROJECT CRANKSHAFT V5.13.2
    # APPLIED GUIDANCE CONSUMPTION CONTRACT UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Convert an applied-guidance preview into validated production context.
    # - Store available context by exact target node for later V5.13 work.
    #
    # Boundary:
    # - availability/inspection only
    # - no child generation or regeneration
    # - no parent synthesis rebuild
    # - no upward write
    # - no cycle resume

    def _v5_13_2_production_context_registry(self) -> dict:
        registry = getattr(
            self,
            "applied_guidance_production_context_registry",
            None,
        )

        if not isinstance(registry, dict):
            registry = {}
            self.applied_guidance_production_context_registry = registry

        return registry


    def _v5_13_2_build_and_store_applied_guidance_production_context(
        self,
        preview: ApprovedGuidanceConsumptionPreview,
    ):
        context = build_applied_guidance_production_context(preview)

        self.latest_applied_guidance_production_context = context
        self.latest_applied_guidance_production_context_message = (
            "Built applied-guidance production context for later targeted output."
            if context.built
            else "Applied-guidance production context could not be built."
        )

        if context.built:
            registry = CrankshaftUIShell._v5_13_2_production_context_registry(
                self
            )
            target_contexts = list(registry.get(context.target_node_id, []))
            target_contexts = [
                existing
                for existing in target_contexts
                if existing.context_ref != context.context_ref
            ]
            target_contexts.append(context)
            registry[context.target_node_id] = target_contexts

        return context


    def _v5_13_2_format_latest_applied_guidance_production_context(
        self,
    ) -> str:
        context = getattr(
            self,
            "latest_applied_guidance_production_context",
            None,
        )

        return format_applied_guidance_production_context(context)

    # ============================================================
    # PROJECT CRANKSHAFT V5.13.3
    # ZERO-INTERRUPTION MULTI-WORKSTREAM PRODUCTION UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Read attached workstream artifacts already stored in ObjectiveTree nodes.
    # - Show progress toward a higher/root synthesis input set.
    #
    # Boundary:
    # - no question capture
    # - no Node Chat requirement
    # - no root synthesis execution
    # - no new ObjectiveTree structure

    def _v5_13_3_refresh_higher_synthesis_readiness(
        self,
    ) -> HigherSynthesisReadinessReport:
        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        report = build_higher_synthesis_readiness_report(
            tree=tree,
        )

        self.latest_higher_synthesis_readiness_report = report
        self.latest_higher_synthesis_readiness_message = (
            format_higher_synthesis_readiness_summary_line(report)
        )

        return report


    def _format_v5_13_3_higher_synthesis_readiness(self) -> str:
        report = getattr(
            self,
            "latest_higher_synthesis_readiness_report",
            None,
        )

        if report is None:
            report = CrankshaftUIShell._v5_13_3_refresh_higher_synthesis_readiness(
                self
            )

        return format_higher_synthesis_readiness_report(report)

    # ============================================================
    # PROJECT CRANKSHAFT V5.13.6
    # HIGHER SYNTHESIS UI VISIBILITY BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Build the current higher synthesis packet from preserved workstream
    #   artifacts.
    # - Build the deterministic root draft preview from that packet.
    # - Expose the result through existing operator surfaces.
    #
    # Boundary:
    # - no AI call
    # - no root artifact attachment
    # - no question capture
    # - no Node Chat expansion
    # - no ObjectiveTree structural mutation
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_6_build_and_store_higher_synthesis_root_preview(
        self,
    ) -> HigherSynthesisRootDraftPreview:
        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        packet = build_higher_synthesis_packet_from_tree(
            tree=tree,
        )

        preview = build_higher_synthesis_root_draft_preview_from_packet(
            packet,
        )

        self.latest_higher_synthesis_packet = packet
        self.latest_higher_synthesis_root_draft_preview = preview

        if preview.built:
            self.latest_higher_synthesis_root_preview_message = (
                "Higher-level root draft preview is ready for operator review."
            )
        else:
            self.latest_higher_synthesis_root_preview_message = (
                "Higher-level root draft preview is not ready yet."
            )

        return preview


    def _format_v5_13_6_higher_synthesis_root_preview(self) -> str:
        preview = CrankshaftUIShell._v5_13_6_build_and_store_higher_synthesis_root_preview(
            self
        )

        packet = getattr(
            self,
            "latest_higher_synthesis_packet",
            None,
        )

        lines = [
            "V5.13.6 HIGHER SYNTHESIS UI VISIBILITY",
            "======================================",
            "",
            getattr(
                self,
                "latest_higher_synthesis_root_preview_message",
                "No higher-level root draft preview has been built yet.",
            ),
            "",
        ]

        if packet is not None:
            lines.extend(
                [
                    format_higher_synthesis_packet(packet),
                    "",
                ]
            )

        lines.extend(
            [
                format_higher_synthesis_root_draft_preview(preview),
                "",
                "UI BOUNDARY",
                "-----------",
                "This surface displays the higher synthesis packet and root preview.",
                "It does not call AI, attach a root artifact, capture questions,",
                "mutate ObjectiveTree structure, or resume Production / Cycle Mode.",
            ]
        )

        return "\n".join(lines)
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.13.8
    # HIGHER ROOT GENERATION OPERATOR BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Use the existing UI/tree state to build a V5.13.4 higher packet.
    # - Call the configured provider to create a V5.13.7 generated root draft candidate.
    # - Store the result for display through existing operator surfaces.
    #
    # Boundary:
    # - no ObjectiveTree mutation
    # - no root artifact attachment
    # - no approval/save
    # - no question capture
    # - no Node Chat
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_8_provider_callable_for_higher_synthesis(self):
        """
        Return a callable provider for higher/root synthesis generation if one
        has been configured on the shell.

        This intentionally supports several existing provider shapes so V5.13.8
        can reuse the current manually configured local/Ollama-style provider
        without adding a new settings surface.
        """

        candidate_names = [
            "higher_synthesis_response_provider",
            "higher_synthesis_provider",
            "ai_decomposition_response_provider",
            "ai_response_provider",
            "response_provider",
            "provider",
        ]

        for name in candidate_names:
            candidate = getattr(self, name, None)

            if callable(candidate):
                return candidate, name

            if candidate is None:
                continue

            for method_name in [
                "generate",
                "complete",
                "respond",
                "ask",
                "invoke",
                "run",
            ]:
                method = getattr(candidate, method_name, None)

                if callable(method):
                    return method, f"{name}.{method_name}"

        return None, ""


    def _v5_13_8_generate_higher_root_draft_candidate(
        self,
    ) -> HigherSynthesisGenerationResult:
        """
        Generate and store an unattached higher/root draft candidate from the
        currently preserved workstream artifacts.

        V5.13.12.1 patch:
        - The Selected Detail formatter may already have built a ready
          V5.13.4 higher synthesis packet.
        - If a fresh packet rebuild reports not-ready but the latest visible
          packet is ready, prefer the latest visible ready packet.
        - This keeps the manual trigger aligned with the operator-visible
          readiness surface.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        fresh_packet = build_higher_synthesis_packet_from_tree(
            tree=tree,
        )

        latest_packet = getattr(
            self,
            "latest_higher_synthesis_packet",
            None,
        )

        packet = fresh_packet

        if (
            latest_packet is not None
            and getattr(
                latest_packet,
                "ready_for_higher_level_draft_preview",
                False,
            )
            and not getattr(
                fresh_packet,
                "ready_for_higher_level_draft_preview",
                False,
            )
        ):
            packet = latest_packet

        self.latest_higher_synthesis_packet = packet

        provider, provider_name = (
            CrankshaftUIShell._v5_13_8_provider_callable_for_higher_synthesis(
                self
            )
        )

        result = generate_higher_synthesis_root_draft_from_packet(
            packet=packet,
            provider=provider,
            provider_name=provider_name or "unconfigured_higher_synthesis_provider",
        )

        self.latest_higher_synthesis_generation_result = result
        self.latest_higher_synthesis_generation_message = result.message

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)

            if getattr(result, "blocking_flags", None):
                append_line(
                    "V5.13.8 generation blocking flags: "
                    + ", ".join(result.blocking_flags)
                )

        return result


    def _format_v5_13_8_higher_root_generation_result(self) -> str:
        result = getattr(
            self,
            "latest_higher_synthesis_generation_result",
            None,
        )

        return format_higher_synthesis_generation_result(result)
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.13.11
    # HIGHER ROOT GENERATION MANUAL TRIGGER
    # ============================================================
    #
    # Purpose:
    # - Expose the V5.13.8 higher-root generation bridge as one clear
    #   operator-triggered action.
    # - Generate an unattached higher/root draft candidate from preserved
    #   workstream artifacts.
    #
    # Boundary:
    # - no ObjectiveTree mutation
    # - no root candidate attachment
    # - no approval/save
    # - no question capture
    # - no Node Chat
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_11_generate_higher_root_draft_manual_action(self):
        print("V5.13.11 MANUAL GENERATE BUTTON FIRED")

        def _set_status(message: str) -> None:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            legacy_status_var = getattr(self, "last_action_status_var", None)

            if legacy_status_var is not None and hasattr(legacy_status_var, "set"):
                legacy_status_var.set(message)

        _set_status("V5.13.11 manual generate button fired.")

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line("V5.13.11: Generate Higher Root Draft button clicked.")

        result = CrankshaftUIShell._v5_13_8_generate_higher_root_draft_candidate(
            self
        )

        self.latest_higher_synthesis_generation_result = result
        self.latest_higher_synthesis_generation_message = getattr(
            result,
            "message",
            "Higher/root draft generation action completed without a message.",
        )

        if getattr(result, "generated", False):
            status_message = (
                "Generated higher/root draft candidate for operator review."
            )
        else:
            status_message = getattr(
                result,
                "message",
                "Higher/root draft generation did not complete.",
            )

        _set_status(status_message)

        if callable(append_line):
            append_line(status_message)

            if getattr(result, "blocking_flags", None):
                append_line(
                    "V5.13.11 blocking flags: "
                    + ", ".join(result.blocking_flags)
                )

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        if getattr(result, "generated", False):
            CrankshaftUIShell.open_v5_13_13_higher_root_artifact_window(self)

        return result

    # ============================================================
    # PROJECT CRANKSHAFT V5.13.9
    # HIGHER ROOT CANDIDATE ATTACHMENT UI BRIDGE
    # ============================================================
    #
    # Purpose:
    # - Attach the latest generated higher/root draft candidate to the existing
    #   root ObjectiveTree node metadata after operator approval.
    #
    # Boundary:
    # - no generation
    # - no question capture
    # - no Node Chat
    # - no ObjectiveTree structural mutation
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_9_attach_latest_higher_root_draft_candidate(
        self,
    ) -> HigherSynthesisRootDraftAttachmentResult:
        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        generation_result = getattr(
            self,
            "latest_higher_synthesis_generation_result",
            None,
        )

        draft = getattr(generation_result, "draft", None)

        if draft is None:
            result = HigherSynthesisRootDraftAttachmentResult(
                version="v5_13_9_higher_root_candidate_attachment_contract",
                attached=False,
                message=(
                    "Cannot attach higher root draft: no generated candidate is available."
                ),
                objective_node_id="",
                objective_node_label="",
                draft_id="",
                metadata_key="v5_13_higher_root_draft_candidates",
                latest_metadata_key="v5_13_latest_higher_root_draft_candidate",
                operator_approval_ref="",
                blocking_flags=["missing_generated_higher_root_draft_candidate"],
            )
        else:
            result = attach_higher_synthesis_root_draft_to_objective_node(
                tree=tree,
                objective_node_id=draft.root_node_id,
                draft=draft,
                operator_approval_ref=f"operator_approval_attach_{draft.draft_id}",
                notes="V5.13.9 operator-approved generated higher/root draft attachment.",
            )

        self.latest_higher_synthesis_root_draft_attachment_result = result
        self.latest_higher_synthesis_root_draft_attachment_message = result.message

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)

        if result.attached:
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
            CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return result


    def _format_v5_13_9_higher_root_draft_attachment_result(self) -> str:
        result = getattr(
            self,
            "latest_higher_synthesis_root_draft_attachment_result",
            None,
        )

        return format_higher_synthesis_root_draft_attachment_result(result)

    # ============================================================
    # PROJECT CRANKSHAFT V5.13.12
    # HIGHER ROOT CANDIDATE ATTACHMENT MANUAL TRIGGER
    # ============================================================
    #
    # Purpose:
    # - Expose the V5.13.9 higher-root candidate attachment bridge as one clear
    #   operator-triggered action.
    # - Attach the latest generated higher/root draft candidate to the existing
    #   root ObjectiveTree node metadata.
    #
    # Boundary:
    # - no generation
    # - no question capture
    # - no Node Chat
    # - no guidance consumption
    # - no child regeneration
    # - no ObjectiveTree structural mutation
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_12_attach_higher_root_draft_manual_action(self):
        print("V5.13.12 MANUAL ATTACH BUTTON FIRED")

        def _set_status(message: str) -> None:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            legacy_status_var = getattr(self, "last_action_status_var", None)

            if legacy_status_var is not None and hasattr(legacy_status_var, "set"):
                legacy_status_var.set(message)

        _set_status("V5.13.12 manual attach button fired.")

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line("V5.13.12: Attach Higher Root Draft button clicked.")

        result = CrankshaftUIShell._v5_13_9_attach_latest_higher_root_draft_candidate(
            self
        )

        self.latest_higher_synthesis_root_draft_attachment_result = result
        self.latest_higher_synthesis_root_draft_attachment_message = getattr(
            result,
            "message",
            "Higher/root draft attachment action completed without a message.",
        )

        if getattr(result, "attached", False):
            status_message = (
                "Attached higher/root draft candidate to root node metadata."
            )
        else:
            status_message = getattr(
                result,
                "message",
                "Higher/root draft candidate attachment did not complete.",
            )

        _set_status(status_message)

        if callable(append_line):
            append_line(status_message)

            if getattr(result, "blocking_flags", None):
                append_line(
                    "V5.13.12 blocking flags: "
                    + ", ".join(result.blocking_flags)
                )

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        if getattr(result, "attached", False):
            opened = CrankshaftUIShell.open_v5_13_13_higher_root_artifact_window(
                self
            )

            if not opened:
                CrankshaftUIShell._refresh_v5_13_13_higher_root_artifact_window(
                    self
                )

        return result
    
    # ============================================================
    # PROJECT CRANKSHAFT V5.13.13
    # FIRST VISIBLE GENERATED ROOT ARTIFACT
    # ============================================================
    #
    # Purpose:
    # - Make the generated higher/root draft candidate visibly inspectable.
    # - Show generated root artifact text in a readable window.
    # - Show whether the latest generated draft has been attached.
    #
    # Boundary:
    # - no AI call by itself
    # - no attachment by itself
    # - no question capture
    # - no Node Chat
    # - no guidance consumption
    # - no child regeneration
    # - no ObjectiveTree structural mutation
    # - no RuntimeTask / RuntimeTopology mutation

    def _v5_13_13_set_status(self, message: str) -> None:
        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        legacy_status_var = getattr(self, "last_action_status_var", None)

        if legacy_status_var is not None and hasattr(legacy_status_var, "set"):
            legacy_status_var.set(message)


    def _format_v5_13_13_visible_higher_root_artifact(self) -> str:
        generation_result = getattr(
            self,
            "latest_higher_synthesis_generation_result",
            None,
        )
        attachment_result = getattr(
            self,
            "latest_higher_synthesis_root_draft_attachment_result",
            None,
        )

        lines = [
            "V5.13.13 VISIBLE GENERATED ROOT ARTIFACT",
            "========================================",
            "",
        ]

        if generation_result is None:
            lines.extend(
                [
                    "No generated higher/root draft candidate is available yet.",
                    "",
                    "Expected path:",
                    "1. Produce at least three workstream parent artifacts.",
                    "2. Select the root objective.",
                    "3. Click Generate Higher Root Draft.",
                    "4. Review the generated root artifact here.",
                    "5. Click Attach Higher Root Draft when ready.",
                    "",
                    "BOUNDARY",
                    "--------",
                    "This view is display-only. It does not call AI, attach artifacts,",
                    "capture questions, mutate ObjectiveTree structure, create RuntimeTasks,",
                    "or mutate RuntimeTopology.",
                ]
            )
            return "\n".join(lines)

        draft = getattr(generation_result, "draft", None)
        generated = bool(getattr(generation_result, "generated", False))

        lines.extend(
            [
                f"Generated: {generated}",
                f"Generation Status: {getattr(generation_result, 'status', '(none)')}",
                f"Generation Message: {getattr(generation_result, 'message', '(none)')}",
                f"Provider: {getattr(generation_result, 'provider_name', '(none)')}",
                "",
            ]
        )

        blocking_flags = getattr(generation_result, "blocking_flags", []) or []

        if blocking_flags:
            lines.extend(
                [
                    f"Generation Blocking: {blocking_flags}",
                    "",
                ]
            )

        if draft is None:
            lines.extend(
                [
                    "No generated draft payload is available.",
                    "",
                    "BOUNDARY",
                    "--------",
                    "This view is display-only. It does not call AI, attach artifacts,",
                    "capture questions, mutate ObjectiveTree structure, create RuntimeTasks,",
                    "or mutate RuntimeTopology.",
                ]
            )
            return "\n".join(lines)

        attached = bool(
            attachment_result is not None
            and getattr(attachment_result, "attached", False)
            and getattr(attachment_result, "draft_id", "") == getattr(draft, "draft_id", "")
        )

        lines.extend(
            [
                "ROOT DRAFT IDENTITY",
                "-------------------",
                f"Draft ID: {getattr(draft, 'draft_id', '(none)')}",
                f"Title: {getattr(draft, 'title', '(none)')}",
                f"Root: {getattr(draft, 'root_label', '(none)')}",
                f"Root Node ID: {getattr(draft, 'root_node_id', '(none)')}",
                f"Source Packet ID: {getattr(draft, 'source_packet_id', '(none)')}",
                f"Provider Run Ref: {getattr(draft, 'provider_run_ref', '(none)')}",
                f"Ready for Operator Review: {getattr(draft, 'ready_for_operator_review', False)}",
                f"Attached to ObjectiveTree: {attached}",
                f"Question Interruption Required: {getattr(draft, 'question_interruption_required', False)}",
                "",
                "SOURCE WORKSTREAMS",
                "------------------",
            ]
        )

        workstream_labels = list(getattr(draft, "workstream_source_labels", []) or [])

        if workstream_labels:
            lines.extend(f"- {label}" for label in workstream_labels)
        else:
            lines.append("- none")

        lines.extend(
            [
                "",
                "GENERATED ROOT ARTIFACT TEXT",
                "----------------------------",
                getattr(draft, "generated_content", "") or "(empty generated content)",
                "",
                "ATTACHMENT STATUS",
                "-----------------",
            ]
        )

        if attachment_result is None:
            lines.append("No attachment attempt has been made for this generated draft.")
        else:
            lines.extend(
                [
                    f"Attached: {getattr(attachment_result, 'attached', False)}",
                    f"Message: {getattr(attachment_result, 'message', '(none)')}",
                    f"Operator Approval Ref: {getattr(attachment_result, 'operator_approval_ref', '(none)')}",
                ]
            )

            attach_blocking = getattr(attachment_result, "blocking_flags", []) or []

            if attach_blocking:
                lines.append(f"Attachment Blocking: {attach_blocking}")

        lines.extend(
            [
                "",
                "BOUNDARY",
                "--------",
                "This is the first visible generated higher/root artifact surface.",
                "It displays the provider-written root draft candidate and attachment status.",
                "It does not call AI, attach artifacts, capture questions, mutate ObjectiveTree",
                "structure, create RuntimeTasks, or mutate RuntimeTopology.",
            ]
        )

        return "\n".join(lines)


    def _refresh_v5_13_13_higher_root_artifact_window(self) -> None:
        text_widget = getattr(self, "higher_root_artifact_text", None)

        if text_widget is None:
            return

        try:
            text_widget.configure(state="normal")
            text_widget.delete("1.0", "end")
            text_widget.insert(
                "1.0",
                CrankshaftUIShell._format_v5_13_13_visible_higher_root_artifact(
                    self
                ),
            )
            text_widget.configure(state="disabled")
        except Exception:
            return


    def open_v5_13_13_higher_root_artifact_window(self) -> bool:
        root = getattr(self, "root", None)

        if root is None:
            return False

        if (
            getattr(self, "higher_root_artifact_window", None) is not None
            and self.higher_root_artifact_window.winfo_exists()
        ):
            self.higher_root_artifact_window.lift()
            CrankshaftUIShell._refresh_v5_13_13_higher_root_artifact_window(self)
            return True

        self.higher_root_artifact_window = tk.Toplevel(root)
        self.higher_root_artifact_window.title(
            "V5.13.13 Generated Higher Root Artifact"
        )
        self.higher_root_artifact_window.geometry("980x760")

        container = ttk.Frame(
            self.higher_root_artifact_window,
            padding=10,
            style="Dark.TFrame",
        )
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(1, weight=1)

        ttk.Label(
            container,
            text="Generated Higher Root Artifact",
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        self.higher_root_artifact_text = self._make_text_widget(
            container,
            height=34,
        )
        self.higher_root_artifact_text.grid(row=1, column=0, sticky="nsew")

        CrankshaftUIShell._refresh_v5_13_13_higher_root_artifact_window(self)

        self.latest_visible_higher_root_artifact_message = (
            "Opened visible generated higher/root artifact window."
        )

        status = getattr(self, "status_var", None)

        if status is not None and hasattr(status, "set"):
            status.set(self.latest_visible_higher_root_artifact_message)

        return True
    
    def _v5_12_9_build_and_store_approved_guidance_consumption_preview(
        self,
        result: ConversationGuidanceCaptureResult,
    ):
        preview = build_approved_guidance_consumption_preview(result)

        self.latest_approved_guidance_consumption_preview = preview
        self.latest_approved_guidance_consumption_preview_message = (
            "Built approved-guidance future-production consumption preview."
            if preview.built
            else "Approved-guidance consumption preview could not be built."
        )

        if preview.built:
            registry = CrankshaftUIShell._v5_12_9_consumption_preview_registry(
                self
            )
            registry[preview.guidance_ref] = preview

            # V5.13.2:
            # Convert the read-only preview into a validated production-context
            # packet. This makes guidance available for future targeted output
            # work, but does not consume it or run any production action.
            CrankshaftUIShell._v5_13_2_build_and_store_applied_guidance_production_context(
                self,
                preview,
            )

        return preview


    def _v5_12_9_format_latest_approved_guidance_consumption_preview(
        self,
    ) -> str:
        preview = getattr(
            self,
            "latest_approved_guidance_consumption_preview",
            None,
        )

        return format_approved_guidance_consumption_preview(preview)

    def approve_guidance_from_node_chat_conversation(self) -> bool:
        """
        V5.12.7 captures one concise operator-approved Node Chat decision.
        V5.12.8 automatically addresses its originating visible review item.

        Once guidance is approved, the operator should not be forced through a
        separate reconcile-origin workflow. The addressed question leaves the
        active map/question surface through the existing review status model.

        Boundary:
        - no regeneration
        - no upward write
        - no parent rebuild
        - no cycle resume
        """

        selected_item, package = (
            CrankshaftUIShell._v5_12_6_selected_item_and_context_package(self)
        )

        if selected_item is None or package is None:
            message = (
                "Cannot approve guidance: no grounded Node Chat issue is selected."
            )
            self.latest_node_collaboration_guidance_message = message
            self.node_collaboration_guidance_action_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
            return False

        thread = (
            CrankshaftUIShell._v5_12_6_get_or_create_thread_for_package(
                self,
                package,
            )
        )

        guidance_var = getattr(
            self,
            "objective_tree_node_chat_guidance_var",
            None,
        )
        guidance_text = (
            str(guidance_var.get() or "").strip()
            if guidance_var is not None and hasattr(guidance_var, "get")
            else ""
        )

        registry = CrankshaftUIShell._v5_12_7_guidance_registry(self)
        existing_result = registry.get(thread.thread_key)
        existing_session = (
            existing_result.maintenance_session
            if existing_result is not None and existing_result.captured
            else None
        )

        result = capture_approved_guidance_from_conversation(
            package=package,
            thread=thread,
            approved_guidance_text=guidance_text,
            existing_session=existing_session,
        )

        self.latest_node_collaboration_guidance_capture_result = result

        if not result.captured:
            message = result.error_message or "Guidance approval did not succeed."
            self.latest_node_collaboration_guidance_message = message
            self.node_collaboration_guidance_action_message = message

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("[guidance] " + message)

            CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
            return False

        registry[thread.thread_key] = result

        # V5.12.9:
        # Build a read-only packet showing what later production may consume
        # from this approved decision. This does not execute production work.
        CrankshaftUIShell._v5_12_9_build_and_store_approved_guidance_consumption_preview(
            self,
            result,
        )

        if guidance_var is not None and hasattr(guidance_var, "set"):
            guidance_var.set("")

        addressed = (
            CrankshaftUIShell._v5_12_8_mark_approved_guidance_issue_addressed(
                self,
                result,
            )
        )

        advanced = False

        if addressed:
            advanced = (
                CrankshaftUIShell._v5_12_8_advance_after_addressed_guidance(
                    self
                )
            )

        if addressed and advanced:
            message = (
                "Approved guidance captured. Originating issue addressed and "
                "removed from active question counts; advanced to the next "
                "open issue."
            )
        elif addressed:
            message = (
                "Approved guidance captured. Originating issue addressed and "
                "removed from active question counts; no remaining open issue "
                "was available to advance to."
            )
        else:
            message = (
                "Approved guidance captured, but the originating visible "
                "review item could not be marked addressed."
            )

        self.latest_node_collaboration_guidance_message = message
        self.node_collaboration_guidance_action_message = message

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(message)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line("[guidance] " + message)

        CrankshaftUIShell._safe_refresh_v5_12_6_node_chat_surface(self)
        CrankshaftUIShell._safe_refresh_v5_11_review_collaboration_panel(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        return addressed

    # ============================================================
    # PROJECT CRANKSHAFT V5.12.3
    # NODE QUESTION COUNTS / CENTER-MAP ENTRY POINT
    # ============================================================
    #
    # Purpose:
    # - Surface active synthesis questions where the operator already works:
    #   on the selected parent/workstream center card and its child cards.
    # - Map explicitly targeted review items to child nodes when available.
    # - For unresolved captured items, infer a child display target from prompt
    #   labels such as "Protagonist:" or "Antagonist / Opposition:".
    #
    # Boundary:
    # - display-only question visibility
    # - does not answer questions
    # - does not begin maintenance sessions
    # - does not approve guidance
    # - does not regenerate output
    # - does not rebuild synthesis
    # - does not create RuntimeTasks
    # - does not mutate ObjectiveTree or RuntimeTopology

    def _v5_12_node_question_counts_for_center_map(
        self,
        *,
        parent_id: str,
        child_statuses: list[dict],
    ) -> dict:
        """
        Derive active question counts for the selected center-map parent and
        its immediate child cards from that parent's registered review capture.

        Active visibility includes open and revision-requested items. Resolved,
        deferred, and ignored items remain history rather than active map noise.
        """

        child_counts = {
            str(child.get("child_id", "") or ""): 0
            for child in child_statuses
            if str(child.get("child_id", "") or "")
        }

        default_result = {
            "captured": False,
            "active_total": 0,
            "mapped_to_children": 0,
            "parent_or_unassigned": 0,
            "child_counts": child_counts,
        }

        capture_result = (
            CrankshaftUIShell._v5_12_3_1_registered_review_capture_for_parent(
                self,
                parent_id,
            )
        )

        if capture_result is None:
            return default_result

        review_items = list(
            getattr(capture_result, "review_items", []) or []
        )
        active_statuses = {
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
        }

        child_ids_by_label = {
            str(child.get("child_label", "") or "").strip().lower(): str(
                child.get("child_id", "") or ""
            ).strip()
            for child in child_statuses
            if str(child.get("child_id", "") or "").strip()
            and str(child.get("child_label", "") or "").strip()
        }

        active_total = 0
        mapped_to_children = 0

        for item in review_items:
            status = CrankshaftUIShell._v5_11_review_item_status(self, item)

            if status not in active_statuses:
                continue

            active_total += 1

            target_type = str(
                getattr(item, "target_type", "") or ""
            ).strip().lower()
            target_node_id = str(
                getattr(item, "target_node_id", "") or ""
            ).strip()
            target_label = str(
                getattr(item, "target_label", "") or ""
            ).strip().lower()
            question = CrankshaftUIShell._v5_11_review_item_question(
                self,
                item,
            ).lower()

            matched_child_id = ""

            if target_node_id in child_counts:
                matched_child_id = target_node_id
            elif (
                target_type == "child"
                and target_label in child_ids_by_label
            ):
                matched_child_id = child_ids_by_label[target_label]
            elif target_type != "parent" and target_node_id != parent_id:
                for child_label, child_id in child_ids_by_label.items():
                    if f"{child_label}:" in question:
                        matched_child_id = child_id
                        break

            if matched_child_id:
                child_counts[matched_child_id] += 1
                mapped_to_children += 1

        return {
            "captured": bool(getattr(capture_result, "captured", False)),
            "active_total": active_total,
            "mapped_to_children": mapped_to_children,
            "parent_or_unassigned": active_total - mapped_to_children,
            "child_counts": child_counts,
        }


    def _v5_12_format_parent_question_badge_line(
        self,
        question_counts: dict,
    ) -> str:
        """
        Compact parent/workstream collaboration attention summary.
        """

        if not question_counts.get("captured", False):
            return ""

        active_total = int(question_counts.get("active_total", 0) or 0)
        mapped_count = int(question_counts.get("mapped_to_children", 0) or 0)
        parent_count = int(question_counts.get("parent_or_unassigned", 0) or 0)

        if active_total == 0:
            return "Collaboration: no active questions remain on this workstream."

        return (
            f"Collaboration: {active_total} active question(s)  ·  "
            f"{mapped_count} mapped to child cards  ·  "
            f"{parent_count} parent / unassigned"
        )


    def _v5_12_format_child_question_badge_line(
        self,
        child: dict,
        question_counts: dict,
    ) -> str:
        """
        Compact child-card question count shown once a review capture exists.
        """

        if not question_counts.get("captured", False):
            return ""

        child_id = str(child.get("child_id", "") or "")
        child_counts = question_counts.get("child_counts", {}) or {}
        active_count = int(child_counts.get(child_id, 0) or 0)

        return f"Questions: {active_count} active"

    def _v5_10_center_workflow_snapshot(self) -> dict:
        """
        V5.10.8 Parent Review Status / Next-Step Clarity.
        V5.12.3 Node Question Counts / Center-Map Entry Point.
        V5.13.3 Zero-Interruption Multi-Workstream Production Foundation.

        Builds the center workflow snapshot, including parent review counts and
        display-only active-question counts mapped to immediate child cards.

        V5.13.3:
        - Recognizes a parent/workstream artifact already preserved on its
          ObjectiveTree node.
        - Shows that workstream as ready for higher synthesis.
        - Does not force review-question capture in the normal production path.
        """

        tree, parent_node = CrankshaftUIShell._v5_10_selected_center_workflow_parent(
            self
        )

        if tree is None or parent_node is None:
            return {
                "has_parent": False,
                "parent_id": "",
                "parent_label": "No selected workstream",
                "child_statuses": [],
                "child_count": 0,
                "generated_count": 0,
                "accepted_count": 0,
                "upward_ready_count": 0,
                "review_counts": {
                    "captured": False,
                    "total": 0,
                    "open": 0,
                    "revision_requested": 0,
                    "resolved": 0,
                    "deferred": 0,
                    "ignored": 0,
                    "message": "No parent synthesis review items have been captured yet.",
                },
                "node_question_counts": {
                    "captured": False,
                    "active_total": 0,
                    "mapped_to_children": 0,
                    "parent_or_unassigned": 0,
                    "child_counts": {},
                },
                "phase": "Select parent/workstream",
                "next_action": "Load or select an ObjectiveTree parent/workstream.",
            }

        child_nodes = []

        for child_id in list(
            getattr(parent_node, "child_objective_node_ids", []) or []
        ):
            if child_id in getattr(tree, "nodes_by_id", {}):
                child_nodes.append(tree.get_node(child_id))

        child_statuses = [
            CrankshaftUIShell._v5_10_child_output_status_for_center_card(
                self,
                child_node,
            )
            for child_node in child_nodes
        ]

        child_count = len(child_statuses)
        generated_count = sum(1 for child in child_statuses if child["generated"])
        accepted_count = sum(1 for child in child_statuses if child["accepted"])
        upward_ready_count = sum(
            1
            for child in child_statuses
            if child["accepted"] and child["upward_written"]
        )

        parent_id = getattr(parent_node, "objective_node_id", "") or ""
        review_counts = (
            CrankshaftUIShell._v5_10_parent_review_counts_for_center_workflow(
                self,
                parent_id,
            )
        )
        node_question_counts = (
            CrankshaftUIShell._v5_12_node_question_counts_for_center_map(
                self,
                parent_id=parent_id,
                child_statuses=child_statuses,
            )
        )

        # V5.13.3:
        # Attached parent/workstream artifacts already live in ObjectiveTree
        # node metadata. Once one exists, this workstream is a preserved input
        # for later higher-level synthesis and does not need to be routed into
        # mandatory question capture.
        parent_metadata = getattr(parent_node, "metadata", {}) or {}

        attached_parent_artifacts = (
            parent_metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])
            if isinstance(parent_metadata, dict)
            else []
        )

        parent_artifact_preserved = any(
            isinstance(item, dict)
            and str(item.get("artifact_id", "") or "").strip()
            for item in list(attached_parent_artifacts or [])
        )

        if child_count == 0:
            phase = "No child workflow available"
            next_action = "Select a parent/workstream with child objectives."
        elif (
            parent_artifact_preserved
            and not review_counts.get("captured", False)
        ):
            phase = "Parent artifact ready for higher synthesis"
            next_action = (
                "Move to another workstream; no question capture required."
            )
        elif review_counts.get("captured", False):
            open_count = int(review_counts.get("open", 0) or 0)
            total_count = int(review_counts.get("total", 0) or 0)

            if open_count > 0:
                phase = "Parent review items captured"
                next_action = f"Review {open_count} open parent item(s)."
            else:
                phase = "Parent review ready"
                next_action = (
                    f"Parent review captured {total_count} item(s); "
                    "review parent artifact or move upward."
                )
        elif upward_ready_count == child_count:
            phase = "Parent synthesis ready"
            next_action = "Build parent draft from accepted child outputs."
        elif accepted_count == child_count:
            phase = "Accepted outputs need upward write"
            next_action = "Write accepted child outputs upward."
        elif generated_count == child_count:
            phase = "Review child outputs"
            next_action = "Review, accept, or regenerate generated child outputs."
        else:
            phase = "Generate child outputs"
            next_action = "Generate missing child outputs."

        return {
            "has_parent": True,
            "parent_id": parent_id,
            "parent_label": getattr(parent_node, "label", "") or "Selected Workstream",
            "child_statuses": child_statuses,
            "child_count": child_count,
            "generated_count": generated_count,
            "accepted_count": accepted_count,
            "upward_ready_count": upward_ready_count,
            "review_counts": review_counts,
            "node_question_counts": node_question_counts,
            "phase": phase,
            "next_action": next_action,
        }

    def _format_v5_10_center_workflow_snapshot(self) -> str:
        snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)

        review_status_line = (
            CrankshaftUIShell._v5_10_format_parent_review_status_line(
                self,
                snapshot,
            )
        )

        lines = [
            "V5.10.1 CENTER MAP WORKFLOW OWNERSHIP",
            "======================================",
            f"Selected workstream: {snapshot['parent_label']}",
            f"Phase: {snapshot['phase']}",
            (
                f"Child outputs: {snapshot['generated_count']}/{snapshot['child_count']} generated; "
                f"{snapshot['accepted_count']}/{snapshot['child_count']} accepted; "
                f"{snapshot['upward_ready_count']}/{snapshot['child_count']} written upward"
            ),
        ]

        if review_status_line:
            lines.append(review_status_line)

        lines.extend(
            [
                f"Next: {snapshot['next_action']}",
                "",
                "Immediate child workflow cards:",
            ]
        )

        if not snapshot["child_statuses"]:
            lines.append("- No immediate child objectives found.")

        for child in snapshot["child_statuses"]:
            upward_status = "written upward" if child["upward_written"] else "not written"
            output_status = "generated" if child["generated"] else "not generated"

            lines.extend(
                [
                    f"- {child['child_label']}",
                    f"  Output: {output_status}",
                    f"  Quality: {child['quality_status']}",
                    f"  Acceptance: {child['acceptance_status']}",
                    f"  Upward source: {upward_status}",
                    f"  Next: {child['next_action']}",
                ]
            )

            if child["summary"]:
                lines.append(f"  Summary: {child['summary']}")

        return "\n".join(lines)

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.3
    # CENTER MAP PRIMARY WORKFLOW ACTION
    # ============================================================
    #
    # Purpose:
    # - Add one primary action to the center workflow strip.
    # - Keep center map as the operator surface.
    # - Avoid reintroducing side-button clutter.
    #
    # Boundary:
    # - delegates to existing UI action methods
    # - does not create new backend execution semantics
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment
    # - does not add autonomous multi-step approval

    def _v5_10_center_primary_action_descriptor(self) -> dict:
        """
        V5.10.6 Center Map Parent Draft / Attach Loop.

        Chooses the one parent/workflow-level center action from current
        selected workstream state.

        Child-level actions still belong on child cards.
        Parent-level actions belong on the selected parent/workstream strip.

        Boundary:
        - descriptor only
        - does not execute work
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)

        disabled_result = {
            "enabled": False,
            "action_key": "none",
            "button_text": "No Action",
            "message": "No center workflow action is available.",
            "target_child_id": "",
            "target_child_label": "",
            "target_parent_id": snapshot.get("parent_id", ""),
        }

        if not snapshot.get("has_parent", False):
            disabled_result["message"] = "Select a parent/workstream first."
            return disabled_result

        child_statuses = list(snapshot.get("child_statuses", []) or [])
        child_count = int(snapshot.get("child_count", 0) or 0)

        if not child_statuses:
            disabled_result["message"] = (
                "Selected workstream has no immediate child workflow cards."
            )
            return disabled_result

        for child in child_statuses:
            if not child.get("generated", False):
                child_label = child.get("child_label", "") or "child"
                return {
                    "enabled": True,
                    "action_key": "generate_missing_child_output",
                    "button_text": f"Generate: {child_label}",
                    "message": f"Generate child output for {child_label}.",
                    "target_child_id": child.get("child_id", ""),
                    "target_child_label": child_label,
                    "target_parent_id": snapshot.get("parent_id", ""),
                }

        if snapshot.get("accepted_count", 0) < child_count:
            latest_source = getattr(self, "latest_child_output_source", None)

            return {
                "enabled": latest_source is not None,
                "action_key": "open_child_review",
                "button_text": "Open Child Review",
                "message": (
                    "Open latest generated child output for operator review."
                    if latest_source is not None
                    else "No latest generated child output is available to review."
                ),
                "target_child_id": getattr(
                    latest_source,
                    "child_objective_node_id",
                    "",
                ) if latest_source is not None else "",
                "target_child_label": getattr(
                    latest_source,
                    "child_label",
                    "",
                ) if latest_source is not None else "",
                "target_parent_id": snapshot.get("parent_id", ""),
            }

        if snapshot.get("upward_ready_count", 0) < child_count:
            latest_source = getattr(self, "latest_child_output_source", None)

            source_is_accepted = (
                latest_source is not None
                and getattr(latest_source, "acceptance_status", "")
                == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
            )

            return {
                "enabled": source_is_accepted,
                "action_key": "write_accepted_output_upward",
                "button_text": "Write Accepted Upward",
                "message": (
                    "Write latest accepted child output upward."
                    if source_is_accepted
                    else "No latest accepted child output is ready to write upward."
                ),
                "target_child_id": getattr(
                    latest_source,
                    "child_objective_node_id",
                    "",
                ) if latest_source is not None else "",
                "target_child_label": getattr(
                    latest_source,
                    "child_label",
                    "",
                ) if latest_source is not None else "",
                "target_parent_id": snapshot.get("parent_id", ""),
            }

        parent_id = snapshot.get("parent_id", "") or ""
        artifact = getattr(self, "latest_parent_synthesis_artifact", None)
        artifact_owner_id = getattr(artifact, "owner_objective_node_id", "") if artifact is not None else ""

        artifact_matches_parent = (
            artifact is not None
            and (not artifact_owner_id or artifact_owner_id == parent_id)
        )

        attachment_result = getattr(
            self,
            "latest_parent_synthesis_artifact_attachment_result",
            None,
        )
        attachment_node_id = (
            getattr(attachment_result, "objective_node_id", "")
            if attachment_result is not None
            else ""
        )
        artifact_attached = (
            attachment_result is not None
            and bool(getattr(attachment_result, "attached", True))
            and (not attachment_node_id or attachment_node_id == parent_id)
        )

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_parent_node = None

        if (
            tree is not None
            and parent_id
            and parent_id in getattr(tree, "nodes_by_id", {})
        ):
            selected_parent_node = tree.get_node(parent_id)

        selected_parent_metadata = (
            getattr(selected_parent_node, "metadata", {}) or {}
            if selected_parent_node is not None
            else {}
        )

        stored_parent_artifacts = (
            selected_parent_metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])
            if isinstance(selected_parent_metadata, dict)
            else []
        )

        artifact_preserved_on_selected_parent = any(
            isinstance(item, dict)
            and str(item.get("artifact_id", "") or "").strip()
            for item in list(stored_parent_artifacts or [])
        )

        artifact_attached = (
            artifact_attached or artifact_preserved_on_selected_parent
        )

        review_counts = snapshot.get("review_counts", {}) or {}
        review_captured = bool(review_counts.get("captured", False))

        # V5.12.3.1:
        # A registered review capture belongs to this selected parent even
        # when the older latest-artifact slot currently belongs to another
        # parent/workstream. Preserve the review entry point first.
        if review_captured:
            open_review_count = int(review_counts.get("open", 0) or 0)
            total_review_count = int(review_counts.get("total", 0) or 0)

            if open_review_count > 0:
                item_label = "Item" if open_review_count == 1 else "Items"

                return {
                    "enabled": True,
                    "action_key": "open_parent_review",
                    "button_text": f"Review {open_review_count} {item_label}",
                    "message": (
                        f"Open parent review: {total_review_count} captured; "
                        f"{open_review_count} open."
                    ),
                    "target_child_id": "",
                    "target_child_label": "",
                    "target_parent_id": parent_id,
                }

            return {
                "enabled": True,
                "action_key": "open_parent_review",
                "button_text": "Parent Review Ready",
                "message": (
                    f"Parent review captured {total_review_count} item(s). "
                    "Open parent synthesis review details."
                ),
                "target_child_id": "",
                "target_child_label": "",
                "target_parent_id": parent_id,
            }

        if not artifact_matches_parent and not artifact_attached:
            return {
                "enabled": True,
                "action_key": "build_parent_draft",
                "button_text": "Build Parent Draft",
                "message": "Build parent synthesis draft from accepted child outputs.",
                "target_child_id": "",
                "target_child_label": "",
                "target_parent_id": parent_id,
            }

        if artifact_matches_parent and not artifact_attached:
            return {
                "enabled": True,
                "action_key": "attach_parent_draft",
                "button_text": "Attach Parent Draft",
                "message": "Attach the latest parent synthesis artifact to the selected workstream.",
                "target_child_id": "",
                "target_child_label": "",
                "target_parent_id": parent_id,
            }

        if artifact_attached and not review_captured:
            return {
                "enabled": False,
                "action_key": "workstream_artifact_ready_for_higher_synthesis",
                "button_text": "Ready for Higher Synthesis",
                "message": (
                    "Parent artifact preserved as a higher-synthesis input. "
                    "V5.13.3 does not force review-question capture."
                ),
                "target_child_id": "",
                "target_child_label": "",
                "target_parent_id": parent_id,
            }


        return {
            "enabled": True,
            "action_key": "open_parent_review",
            "button_text": "Parent Ready",
            "message": "Parent workflow is ready for operator review or higher-level synthesis.",
            "target_child_id": "",
            "target_child_label": "",
            "target_parent_id": parent_id,
        }

    def _v5_10_select_objective_node_for_primary_action(
        self,
        objective_node_id: str,
        *,
        message: str,
    ) -> bool:
        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if (
            tree is None
            or not objective_node_id
            or objective_node_id not in getattr(tree, "nodes_by_id", {})
        ):
            return False

        self.selected_objective_node_id = objective_node_id
        self.objective_tree_selection_message = message

        return True


    def _v5_10_refresh_after_center_primary_action(self, status_message: str) -> None:
        refresh_views = getattr(self, "refresh_views", None)

        if callable(refresh_views):
            try:
                refresh_views(status_message)
                return
            except Exception:
                pass

        status_var = getattr(self, "status_var", None)

        if status_var is not None and hasattr(status_var, "set"):
            status_var.set(status_message)

        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.7
    # PRESERVE CENTER WORKFLOW FOCUS
    # ============================================================
    #
    # Purpose:
    # - Child-card actions may temporarily select a child node because the
    #   existing V5.8/V5.9 workflow methods are selected-node based.
    # - After the action succeeds or fails, restore the selected parent/workstream
    #   so the center workflow card updates in place instead of visually diving
    #   into the child.
    #
    # Boundary:
    # - UI selection/focus restoration only
    # - does not change generation/review/upward/backend semantics
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment
    # - does not add autonomous approval

    def _v5_10_preserved_parent_focus_for_child_action(self, child: dict) -> str:
        snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)
        parent_id = snapshot.get("parent_id", "") or ""
        child_id = child.get("child_id", "") or ""

        if not parent_id or not child_id:
            return ""

        for child_status in snapshot.get("child_statuses", []) or []:
            if child_status.get("child_id", "") == child_id:
                return parent_id

        return ""


    def _v5_10_restore_center_workflow_focus_after_child_action(
        self,
        parent_id: str,
        *,
        status_message: str,
    ) -> None:
        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if (
            tree is not None
            and parent_id
            and parent_id in getattr(tree, "nodes_by_id", {})
        ):
            self.selected_objective_node_id = parent_id
            self.objective_tree_selection_message = (
                "V5.10.7 preserved center workflow focus after child-card action."
            )

        CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
            self,
            status_message,
        )

    def _v5_10_run_center_primary_workflow_action(self) -> bool:
        """
        V5.10.6 Center Map Parent Draft / Attach Loop.
        V5.10.7 Preserve Center Workflow Focus.

        Runs the one currently-valid parent/workflow-level center action.

        When this parent strip action temporarily selects a child for legacy
        selected-node methods, restore the parent/workstream focus afterward.

        Boundary:
        - delegates to existing UI workflow methods
        - does not create new backend execution semantics
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not route through Judgment
        - does not add autonomous multi-step approval
        """

        descriptor = CrankshaftUIShell._v5_10_center_primary_action_descriptor(self)

        append_line = getattr(self, "_append_drawer_line", None)

        if not descriptor.get("enabled", False):
            message = descriptor.get("message", "Center workflow action is unavailable.")

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                self,
                message,
            )
            return False

        action_key = descriptor.get("action_key", "")

        try:
            if action_key == "generate_missing_child_output":
                child_id = descriptor.get("target_child_id", "")
                child_label = descriptor.get("target_child_label", "") or child_id
                parent_id = descriptor.get("target_parent_id", "") or ""

                selected = CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                    self,
                    child_id,
                    message=(
                        "V5.10.7 center workflow action temporarily selected child "
                        f"for generation: {child_label}"
                    ),
                )

                if not selected:
                    message = (
                        "Center workflow action failed: could not select target child "
                        f"{child_label}."
                    )

                    if callable(append_line):
                        append_line(message)

                    CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                        self,
                        message,
                    )
                    return False

                CrankshaftUIShell.generate_child_output_for_selected_objective_node(
                    self
                )

                message = getattr(
                    self,
                    "latest_child_output_generation_message",
                    descriptor.get("message", "Child output generation attempted."),
                )

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    parent_id,
                    status_message=message,
                )

                return getattr(self, "latest_child_output_source", None) is not None

            if action_key == "open_child_review":
                open_review = getattr(self, "open_child_output_review_window", None)

                if callable(open_review):
                    open_review()

                message = descriptor.get("message", "Opened child output review.")

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                    self,
                    message,
                )
                return True

            if action_key == "write_accepted_output_upward":
                child_id = descriptor.get("target_child_id", "")
                child_label = descriptor.get("target_child_label", "") or child_id
                parent_id = descriptor.get("target_parent_id", "") or ""

                if child_id:
                    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                        self,
                        child_id,
                        message=(
                            "V5.10.7 center workflow action temporarily selected "
                            f"accepted child for upward write: {child_label}"
                        ),
                    )

                CrankshaftUIShell.write_latest_accepted_child_output_to_upward_source_metadata(
                    self
                )

                message = getattr(
                    self,
                    "latest_child_output_upward_source_bridge_message",
                    descriptor.get("message", "Upward write attempted."),
                )

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    parent_id,
                    status_message=message,
                )

                return getattr(
                    self,
                    "latest_child_output_upward_source_bridge_result",
                    None,
                ) is not None

            if action_key == "build_parent_draft":
                parent_id = descriptor.get("target_parent_id", "")

                if parent_id:
                    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                        self,
                        parent_id,
                        message=(
                            "V5.10.7 center workflow action selected parent for draft build."
                        ),
                    )

                CrankshaftUIShell._main_workflow_build_ready_parent_synthesis_draft(
                    self
                )

                message = getattr(
                    self,
                    "latest_accepted_output_parent_synthesis_message",
                    descriptor.get("message", "Parent draft build attempted."),
                )

                CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                    self,
                    message,
                )

                return getattr(self, "latest_parent_synthesis_artifact", None) is not None

            if action_key == "attach_parent_draft":
                parent_id = descriptor.get("target_parent_id", "")

                if parent_id:
                    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                        self,
                        parent_id,
                        message=(
                            "V5.10.7 center workflow action selected parent for artifact attachment."
                        ),
                    )

                CrankshaftUIShell._main_workflow_attach_parent_synthesis_artifact(
                    self
                )

                message = getattr(
                    self,
                    "latest_parent_synthesis_artifact_attachment_message",
                    descriptor.get("message", "Parent artifact attachment attempted."),
                )

                CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                    self,
                    message,
                )

                return getattr(
                    self,
                    "latest_parent_synthesis_artifact_attachment_result",
                    None,
                ) is not None

            if action_key == "capture_parent_review_items":
                parent_id = descriptor.get("target_parent_id", "")

                if parent_id:
                    CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                        self,
                        parent_id,
                        message=(
                            "V5.10.7 center workflow action selected parent for review capture."
                        ),
                    )

                CrankshaftUIShell._main_workflow_capture_parent_synthesis_review_items(
                    self
                )

                message = getattr(
                    self,
                    "latest_parent_synthesis_review_capture_message",
                    descriptor.get("message", "Parent review capture attempted."),
                )

                CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                    self,
                    message,
                )

                return getattr(
                    self,
                    "latest_parent_synthesis_review_capture_result",
                    None,
                ) is not None

            if action_key == "open_parent_review":
                snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)
                review_counts = snapshot.get("review_counts", {}) or {}

                if review_counts.get("captured", False):
                    opened = (
                        CrankshaftUIShell.open_v5_11_review_collaboration_panel_from_center_map(
                            self
                        )
                    )

                    message = descriptor.get(
                        "message",
                        "Opened Review / Collaboration dashboard.",
                    )

                    CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                        self,
                        message,
                    )
                    return bool(opened)

                open_preview = getattr(
                    self,
                    "open_parent_synthesis_packet_preview_window",
                    None,
                )

                if callable(open_preview):
                    open_preview()

                message = descriptor.get("message", "Opened parent synthesis review.")

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                    self,
                    message,
                )
                return True

            message = f"Center workflow action is not implemented: {action_key}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                self,
                message,
            )
            return False

        except Exception as exc:
            message = f"Center workflow action failed: {exc}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_refresh_after_center_primary_action(
                self,
                message,
            )
            return False

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.4
    # CHILD CARD ACTION INTEGRATION
    # ============================================================
    #
    # Purpose:
    # - Put child-specific actions directly on child workflow cards.
    # - Keep the center card map as the operator surface.
    # - Avoid rebuilding the old side-button pile.
    #
    # Boundary:
    # - UI action routing only
    # - delegates to existing generation/review/upward methods where available
    # - does not create new backend execution semantics
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment
    # - does not add autonomous approval

    def _v5_10_child_card_action_descriptor(self, child: dict) -> dict:
        child_id = child.get("child_id", "") or ""
        child_label = child.get("child_label", "") or child_id or "child"

        if not child.get("generated", False):
            return {
                "enabled": True,
                "action_key": "generate_child_output",
                "button_text": "Generate",
                "message": f"Generate child output for {child_label}.",
                "target_child_id": child_id,
                "target_child_label": child_label,
            }

        latest_source = getattr(self, "latest_child_output_source", None)

        latest_source_matches_child = (
            latest_source is not None
            and getattr(latest_source, "child_objective_node_id", "") == child_id
        )

        if child.get("rejected", False):
            return {
                "enabled": True,
                "action_key": "regenerate_child_output",
                "button_text": "Regenerate",
                "message": f"Regenerate child output for {child_label}.",
                "target_child_id": child_id,
                "target_child_label": child_label,
            }

        if not child.get("accepted", False):
            return {
                "enabled": latest_source_matches_child,
                "action_key": "open_child_review",
                "button_text": "Review",
                "message": (
                    f"Review latest generated output for {child_label}."
                    if latest_source_matches_child
                    else (
                        f"{child_label} has generated metadata, but no live latest "
                        "review object is loaded yet."
                    )
                ),
                "target_child_id": child_id,
                "target_child_label": child_label,
            }

        if not child.get("upward_written", False):
            return {
                "enabled": latest_source_matches_child,
                "action_key": "write_accepted_output_upward",
                "button_text": "Write Upward",
                "message": (
                    f"Write accepted output upward for {child_label}."
                    if latest_source_matches_child
                    else (
                        f"{child_label} appears accepted, but no live latest "
                        "accepted output object is loaded yet."
                    )
                ),
                "target_child_id": child_id,
                "target_child_label": child_label,
            }

        return {
            "enabled": False,
            "action_key": "ready",
            "button_text": "Ready",
            "message": f"{child_label} is ready for parent synthesis.",
            "target_child_id": child_id,
            "target_child_label": child_label,
        }


    def _v5_10_run_child_card_workflow_action(self, child: dict) -> bool:
        """
        V5.10.7 Preserve Center Workflow Focus.

        Child-card actions may temporarily select a child for existing selected-node
        workflow methods, but restore the parent/workstream selection afterward
        when the action was launched from a parent/workstream center surface.
        """

        descriptor = CrankshaftUIShell._v5_10_child_card_action_descriptor(
            self,
            child,
        )

        append_line = getattr(self, "_append_drawer_line", None)
        preserved_parent_id = (
            CrankshaftUIShell._v5_10_preserved_parent_focus_for_child_action(
                self,
                child,
            )
        )

        if not descriptor.get("enabled", False):
            message = descriptor.get("message", "Child-card action is unavailable.")

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False

        action_key = descriptor.get("action_key", "")
        child_id = descriptor.get("target_child_id", "")
        child_label = descriptor.get("target_child_label", "") or child_id

        try:
            selected = CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
                self,
                child_id,
                message=(
                    "V5.10.7 child-card workflow action temporarily selected child: "
                    f"{child_label}"
                ),
            )

            if not selected:
                message = (
                    "Child-card workflow action failed: could not select target child "
                    f"{child_label}."
                )

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )
                return False

            if action_key == "generate_child_output":
                CrankshaftUIShell.generate_child_output_for_selected_objective_node(
                    self
                )

                message = getattr(
                    self,
                    "latest_child_output_generation_message",
                    descriptor.get("message", "Child output generation attempted."),
                )

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )

                return getattr(self, "latest_child_output_source", None) is not None

            if action_key == "regenerate_child_output":
                CrankshaftUIShell.regenerate_child_output_for_selected_objective_node(
                    self
                )

                message = getattr(
                    self,
                    "latest_child_output_regeneration_message",
                    descriptor.get("message", "Child output regeneration attempted."),
                )

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )

                return getattr(self, "latest_child_output_source", None) is not None

            if action_key == "open_child_review":
                open_review = getattr(self, "open_child_output_review_window", None)

                if callable(open_review):
                    open_review()

                message = descriptor.get("message", "Opened child output review.")

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )
                return True

            if action_key == "write_accepted_output_upward":
                CrankshaftUIShell.write_latest_accepted_child_output_to_upward_source_metadata(
                    self
                )

                message = getattr(
                    self,
                    "latest_child_output_upward_source_bridge_message",
                    descriptor.get("message", "Upward write attempted."),
                )

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )

                return getattr(
                    self,
                    "latest_child_output_upward_source_bridge_result",
                    None,
                ) is not None

            message = f"Child-card workflow action is not implemented: {action_key}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False

        except Exception as exc:
            message = f"Child-card workflow action failed: {exc}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False

    # ============================================================
    # PROJECT CRANKSHAFT V5.10.5
    # CHILD CARD REVIEW / ACCEPT QUICK ACTIONS
    # ============================================================
    #
    # Purpose:
    # - Keep generated child-output review decisions on the child card.
    # - Add compact Accept / Reject quick actions when the live latest generated
    #   output belongs to that child card.
    # - Preserve the existing full review window as fallback/detail view.
    #
    # Boundary:
    # - UI action routing only
    # - delegates to existing V5.8.3 accept/reject methods
    # - does not write upward metadata
    # - does not create new backend execution semantics
    # - does not create RuntimeTasks
    # - does not mutate RuntimeTopology
    # - does not route through Judgment
    # - does not add autonomous approval

    def _v5_10_child_card_review_action_descriptors(self, child: dict) -> list[dict]:
        child_id = child.get("child_id", "") or ""
        child_label = child.get("child_label", "") or child_id or "child"

        latest_source = getattr(self, "latest_child_output_source", None)

        latest_source_matches_child = (
            latest_source is not None
            and getattr(latest_source, "child_objective_node_id", "") == child_id
        )

        latest_source_is_generated = (
            latest_source_matches_child
            and getattr(latest_source, "acceptance_status", "")
            == CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED
        )

        if not latest_source_is_generated:
            return []

        return [
            {
                "enabled": True,
                "action_key": "accept_child_output",
                "button_text": "Accept",
                "message": f"Accept latest generated output for {child_label}.",
                "target_child_id": child_id,
                "target_child_label": child_label,
            },
            {
                "enabled": True,
                "action_key": "reject_child_output",
                "button_text": "Reject",
                "message": f"Reject latest generated output for {child_label}.",
                "target_child_id": child_id,
                "target_child_label": child_label,
            },
        ]


    def _v5_10_run_child_card_review_action(
        self,
        child: dict,
        action_key: str,
    ) -> bool:
        """
        V5.10.7 Preserve Center Workflow Focus.

        Accept/Reject quick actions temporarily select the child for existing
        review methods, then restore the parent/workstream center workflow focus.
        """

        child_id = child.get("child_id", "") or ""
        child_label = child.get("child_label", "") or child_id or "child"
        append_line = getattr(self, "_append_drawer_line", None)
        preserved_parent_id = (
            CrankshaftUIShell._v5_10_preserved_parent_focus_for_child_action(
                self,
                child,
            )
        )

        selected = CrankshaftUIShell._v5_10_select_objective_node_for_primary_action(
            self,
            child_id,
            message=(
                "V5.10.7 child-card review action temporarily selected child: "
                f"{child_label}"
            ),
        )

        if not selected:
            message = (
                "Child-card review action failed: could not select target child "
                f"{child_label}."
            )

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False

        try:
            if action_key == "accept_child_output":
                result = (
                    CrankshaftUIShell._main_workflow_accept_child_output_for_upward_synthesis(
                        self
                    )
                )

                message = getattr(
                    self,
                    "latest_child_output_review_message",
                    f"Accept child output attempted for {child_label}.",
                )

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )
                return bool(result)

            if action_key == "reject_child_output":
                result = (
                    CrankshaftUIShell._main_workflow_reject_child_output_for_upward_synthesis(
                        self
                    )
                )

                message = getattr(
                    self,
                    "latest_child_output_review_message",
                    f"Reject child output attempted for {child_label}.",
                )

                if callable(append_line):
                    append_line(message)

                CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                    self,
                    preserved_parent_id,
                    status_message=message,
                )
                return bool(result)

            message = f"Child-card review action is not implemented: {action_key}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False

        except Exception as exc:
            message = f"Child-card review action failed: {exc}"

            if callable(append_line):
                append_line(message)

            CrankshaftUIShell._v5_10_restore_center_workflow_focus_after_child_action(
                self,
                preserved_parent_id,
                status_message=message,
            )
            return False
        
    def _render_v5_10_center_workflow_surface(
        self,
        *,
        parent,
        row: int,
        colors: dict[str, str],
    ) -> int:
        """
        V5.10.2.2 Compact Center Workflow Surface.
        V5.10.3 Center Map Primary Workflow Action.
        V5.10.4 Child Card Action Integration.
        V5.10.5 Child Card Review / Accept Quick Actions.
        V5.10.6 Center Map Parent Draft / Attach Loop.
        V5.10.7 Preserve Center Workflow Focus.
        V5.10.8 Parent Review Status / Next-Step Clarity.
        V5.12.3 Node Question Counts / Center-Map Entry Point.
        
        Keeps the V5.10 center-map workflow ownership surface compact, keeps one
        primary parent/workflow action, keeps child-specific action buttons on
        child workflow cards, adds local Accept / Reject quick actions when
        a generated output is ready for operator decision, and advances the
        parent/workstream action through draft, attach, and review capture,
        while preserving parent/workstream focus after child-card actions and
        surfacing parent review counts after review-item capture, and exposing
        display-only active question counts on the parent and child map cards.

        Boundary:
        - UI action routing only
        - delegates to existing action methods
        - does not create new backend execution semantics
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not route through Judgment
        - does not add autonomous approval
        """

        snapshot = CrankshaftUIShell._v5_10_center_workflow_snapshot(self)
        action_descriptor = (
            CrankshaftUIShell._v5_10_center_primary_action_descriptor(self)
        )
        review_status_line = (
            CrankshaftUIShell._v5_10_format_parent_review_status_line(
                self,
                snapshot,
            )
        )

        # V5.12.3 Node Question Counts / Center-Map Entry Point.
        #
        # Display-only map visibility for active collaboration questions.
        parent_question_badge_line = (
            CrankshaftUIShell._v5_12_format_parent_question_badge_line(
                self,
                snapshot.get("node_question_counts", {}) or {},
            )
        )

        workflow_frame = tk.Frame(
            parent,
            bg=colors["bg"],
            padx=8,
            pady=8,
            highlightthickness=1,
            highlightbackground=colors["border"],
        )
        workflow_frame.grid(
            row=row,
            column=0,
            sticky="ew",
            padx=8,
            pady=(8, 10),
        )
        workflow_frame.columnconfigure(0, weight=1)

        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            workflow_frame,
        )

        summary_frame = tk.Frame(
            workflow_frame,
            bg=colors["bg"],
        )
        summary_frame.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        summary_frame.columnconfigure(0, weight=1)
        summary_frame.columnconfigure(1, weight=0)
        summary_frame.columnconfigure(2, weight=0)

        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            summary_frame,
        )

        tk.Label(
            summary_frame,
            text=snapshot["parent_label"],
            bg=colors["bg"],
            fg=colors["text"],
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            wraplength=560,
            justify="left",
        ).grid(row=0, column=0, sticky="ew")

        tk.Label(
            summary_frame,
            text=snapshot["phase"],
            bg=colors["bg"],
            fg=colors["muted"],
            font=("Segoe UI", 8, "bold"),
            anchor="e",
            justify="right",
            wraplength=190,
        ).grid(row=0, column=1, sticky="e", padx=(8, 8))

        action_button = tk.Button(
            summary_frame,
            text=action_descriptor.get("button_text", "Run"),
            command=lambda: CrankshaftUIShell._v5_10_run_center_primary_workflow_action(
                self
            ),
            bg=colors["card"],
            fg=colors["text"],
            activebackground=colors["bg"],
            activeforeground=colors["text"],
            font=("Segoe UI", 8, "bold"),
            relief="ridge",
            bd=1,
            padx=8,
            pady=3,
            cursor="hand2",
            state=(
                tk.NORMAL
                if action_descriptor.get("enabled", False)
                else tk.DISABLED
            ),
        )
        action_button.grid(row=0, column=2, rowspan=2, sticky="e", padx=(4, 0))

        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            action_button,
        )

        tk.Label(
            summary_frame,
            text=(
                f"{snapshot['generated_count']}/{snapshot['child_count']} generated  ·  "
                f"{snapshot['accepted_count']}/{snapshot['child_count']} accepted  ·  "
                f"{snapshot['upward_ready_count']}/{snapshot['child_count']} written upward"
            ),
            bg=colors["bg"],
            fg=colors["muted"],
            font=("Segoe UI", 8),
            anchor="w",
        ).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 0))

        next_summary_row = 2

        if review_status_line:
            tk.Label(
                summary_frame,
                text=review_status_line,
                bg=colors["bg"],
                fg=colors["muted"],
                font=("Segoe UI", 8, "bold"),
                anchor="w",
                wraplength=760,
                justify="left",
            ).grid(
                row=next_summary_row,
                column=0,
                columnspan=3,
                sticky="ew",
                pady=(2, 0),
            )
            next_summary_row += 1

        if parent_question_badge_line:
            tk.Label(
                summary_frame,
                text=parent_question_badge_line,
                bg=colors["bg"],
                fg=colors["text"],
                font=("Segoe UI", 8, "bold"),
                anchor="w",
                wraplength=760,
                justify="left",
            ).grid(
                row=next_summary_row,
                column=0,
                columnspan=3,
                sticky="ew",
                pady=(2, 0),
            )
            next_summary_row += 1

        tk.Label(
            summary_frame,
            text=f"Next: {snapshot['next_action']}",
            bg=colors["bg"],
            fg=colors["text"],
            font=("Segoe UI", 8, "bold"),
            anchor="w",
            wraplength=760,
            justify="left",
        ).grid(
            row=next_summary_row,
            column=0,
            columnspan=3,
            sticky="ew",
            pady=(2, 0),
        )

        child_frame = tk.Frame(
            workflow_frame,
            bg=colors["bg"],
        )
        child_frame.grid(row=1, column=0, sticky="ew")
        child_frame.columnconfigure(0, weight=1)
        child_frame.columnconfigure(1, weight=1)
        child_frame.columnconfigure(2, weight=1)

        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
            self,
            child_frame,
        )

        child_statuses = snapshot["child_statuses"]

        if not child_statuses:
            tk.Label(
                child_frame,
                text="No child-output workflow cards for this selected node.",
                bg=colors["bg"],
                fg=colors["muted"],
                font=("Segoe UI", 8, "italic"),
                anchor="w",
                padx=6,
                pady=4,
            ).grid(row=0, column=0, sticky="ew")
            return row + 1

        max_columns = 3

        for index, child in enumerate(child_statuses):
            card_row = index // max_columns
            card_column = index % max_columns

            child_action_descriptor = (
                CrankshaftUIShell._v5_10_child_card_action_descriptor(
                    self,
                    child,
                )
            )
            review_action_descriptors = (
                CrankshaftUIShell._v5_10_child_card_review_action_descriptors(
                    self,
                    child,
                )
            )

            child_card = tk.Frame(
                child_frame,
                bg=colors["card"],
                padx=7,
                pady=6,
                highlightthickness=1,
                highlightbackground=colors["border"],
                bd=1,
                relief="ridge",
            )
            child_card.grid(
                row=card_row,
                column=card_column,
                sticky="nsew",
                padx=(0, 8),
                pady=(3, 7),
            )

            CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                self,
                child_card,
            )

            output_status = "generated" if child["generated"] else "not generated"
            upward_status = "written" if child["upward_written"] else "not written"
            child_question_badge_line = (
                CrankshaftUIShell._v5_12_format_child_question_badge_line(
                    self,
                    child,
                    snapshot.get("node_question_counts", {}) or {},
                )
            )

            tk.Label(
                child_card,
                text=child["child_label"],
                bg=colors["card"],
                fg=colors["text"],
                font=("Segoe UI", 8, "bold"),
                anchor="center",
                wraplength=200,
                justify="center",
            ).grid(row=0, column=0, sticky="ew")

            tk.Label(
                child_card,
                text=(
                    f"Output: {output_status}\n"
                    f"Quality: {child['quality_status']}\n"
                    f"Accepted: {child['acceptance_status']}\n"
                    f"Upward: {upward_status}"
                ),
                bg=colors["card"],
                fg=colors["muted"],
                font=("Segoe UI", 7),
                anchor="center",
                justify="center",
                wraplength=200,
            ).grid(row=1, column=0, sticky="ew", pady=(4, 0))

            tk.Label(
                child_card,
                text=f"Next: {child['next_action']}",
                bg=colors["card"],
                fg=colors["text"],
                font=("Segoe UI", 7, "bold"),
                anchor="center",
                justify="center",
                wraplength=200,
            ).grid(row=2, column=0, sticky="ew", pady=(4, 0))

            child_action_row = 3

            if child_question_badge_line:
                tk.Label(
                    child_card,
                    text=child_question_badge_line,
                    bg=colors["card"],
                    fg=colors["text"],
                    font=("Segoe UI", 7, "bold"),
                    anchor="center",
                    justify="center",
                    wraplength=200,
                ).grid(row=3, column=0, sticky="ew", pady=(4, 0))
                child_action_row = 4

            child_button = tk.Button(
                child_card,
                text=child_action_descriptor.get("button_text", "Action"),
                command=lambda child_snapshot=child: (
                    CrankshaftUIShell._v5_10_run_child_card_workflow_action(
                        self,
                        child_snapshot,
                    )
                ),
                bg=colors["bg"],
                fg=colors["text"],
                activebackground=colors["card"],
                activeforeground=colors["text"],
                font=("Segoe UI", 7, "bold"),
                relief="ridge",
                bd=1,
                padx=6,
                pady=2,
                cursor="hand2",
                state=(
                    tk.NORMAL
                    if child_action_descriptor.get("enabled", False)
                    else tk.DISABLED
                ),
            )
            child_button.grid(
                row=child_action_row,
                column=0,
                sticky="ew",
                pady=(5, 0),
            )

            CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                self,
                child_button,
            )

            next_row = child_action_row + 1

            if review_action_descriptors:
                review_button_frame = tk.Frame(
                    child_card,
                    bg=colors["card"],
                )
                review_button_frame.grid(row=next_row, column=0, sticky="ew", pady=(4, 0))
                review_button_frame.columnconfigure(0, weight=1)
                review_button_frame.columnconfigure(1, weight=1)

                CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                    self,
                    review_button_frame,
                )

                for button_index, review_descriptor in enumerate(
                    review_action_descriptors
                ):
                    review_button = tk.Button(
                        review_button_frame,
                        text=review_descriptor.get("button_text", "Review"),
                        command=lambda child_snapshot=child, action_key=review_descriptor.get("action_key", ""): (
                            CrankshaftUIShell._v5_10_run_child_card_review_action(
                                self,
                                child_snapshot,
                                action_key,
                            )
                        ),
                        bg=colors["bg"],
                        fg=colors["text"],
                        activebackground=colors["card"],
                        activeforeground=colors["text"],
                        font=("Segoe UI", 7, "bold"),
                        relief="ridge",
                        bd=1,
                        padx=5,
                        pady=2,
                        cursor="hand2",
                        state=(
                            tk.NORMAL
                            if review_descriptor.get("enabled", False)
                            else tk.DISABLED
                        ),
                    )
                    review_button.grid(
                        row=0,
                        column=button_index,
                        sticky="ew",
                        padx=(0, 4 if button_index == 0 else 0),
                    )

                    CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                        self,
                        review_button,
                    )

                next_row += 1

            if child["summary"]:
                tk.Label(
                    child_card,
                    text=child["summary"],
                    bg=colors["card"],
                    fg=colors["muted"],
                    font=("Segoe UI", 7),
                    anchor="center",
                    justify="center",
                    wraplength=200,
                ).grid(row=next_row, column=0, sticky="ew", pady=(4, 0))

        return row + 1
    
    def _render_objective_tree_card_map_surface(self) -> bool:
        """
        V5.6.8 card surface polish.
        V5.10.1 Center Map Workflow Ownership.

        Renders the existing selected-path visual model as real Tk widgets and
        adds the first center-map workflow ownership surface below the map.

        This is the corrected V5.10 direction:
        - center card map becomes the operator workflow surface
        - right Workflow tab remains fallback/debug, not the main cockpit
        - selected parent/workstream exposes child-output workflow state where
          the ObjectiveTree objects live

        Boundary:
        - does not mutate ObjectiveTree
        - does not create ParentOrchestrationUnit
        - does not create ChildWorkAssignment
        - does not create RuntimeTask
        - does not mutate RuntimeTopology
        - does not execute work
        - does not route via Judgment
        - does not add leaf execution semantics
        - does not implement drag/drop or reparenting
        - does not generate/accept/write upward/build synthesis
        """

        frame = getattr(self, "objective_tree_card_map_frame", None)
        canvas = getattr(self, "objective_tree_card_map_canvas", None)

        if frame is None or canvas is None:
            return False

        CrankshaftUIShell._clear_objective_tree_card_map_surface(self)

        colors = CrankshaftUIShell._card_map_colors(self)

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", None)

        model = build_selected_path_visual_map(
            tree=tree,
            selected_objective_node_id=selected_id,
        )

        current_row = 0

        for band_index, band in enumerate(model.bands, start=1):
            band_frame = tk.Frame(
                frame,
                bg=colors["bg"],
                padx=10,
                pady=8,
                highlightthickness=1,
                highlightbackground=colors["border"],
            )
            band_frame.grid(
                row=current_row,
                column=0,
                sticky="ew",
                padx=8,
                pady=(6, 10),
            )
            band_frame.columnconfigure(0, weight=1)

            CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                self,
                band_frame,
            )

            tk.Label(
                band_frame,
                text=f"Band {band_index}/{len(model.bands)} — {band.label}",
                bg=colors["bg"],
                fg=colors["text"],
                font=("Segoe UI", 10, "bold"),
                anchor="w",
            ).grid(row=0, column=0, sticky="ew")

            purpose_text = CrankshaftUIShell._objective_tree_card_band_purpose(
                self,
                band.label,
            )

            tk.Label(
                band_frame,
                text=purpose_text,
                bg=colors["bg"],
                fg=colors["muted"],
                font=("Segoe UI", 8),
                anchor="w",
            ).grid(row=1, column=0, sticky="ew", pady=(2, 8))

            cards_frame = tk.Frame(
                band_frame,
                bg=colors["bg"],
            )
            cards_frame.grid(row=2, column=0, sticky="ew")
            cards_frame.columnconfigure(0, weight=1)

            CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                self,
                cards_frame,
            )

            if not band.nodes:
                tk.Label(
                    cards_frame,
                    text=band.empty_message or "No visible cards in this band.",
                    bg=colors["bg"],
                    fg=colors["muted"],
                    font=("Segoe UI", 9, "italic"),
                    anchor="w",
                    padx=8,
                    pady=6,
                ).grid(row=0, column=0, sticky="ew")
            else:
                for card_index, visual_node in enumerate(band.nodes):
                    card = CrankshaftUIShell._build_objective_tree_visual_card(
                        self,
                        parent=cards_frame,
                        visual_node=visual_node,
                        colors=colors,
                    )
                    card.grid(
                        row=0,
                        column=card_index,
                        sticky="nsew",
                        padx=(0, 8),
                        pady=4,
                    )
                    cards_frame.columnconfigure(card_index, weight=1)

            current_row += 1

        current_row = CrankshaftUIShell._render_v5_10_center_workflow_surface(
            self,
            parent=frame,
            row=current_row,
            colors=colors,
        )

        frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        return True


    def _objective_tree_card_band_purpose(self, label: str) -> str:
        purposes = {
            "Root / Grandparent": "Project-level frame and selected-path anchor.",
            "Parent / Workstream": "Major branch choices around the selected path.",
            "Child Objective": "Coherent sub-objective options below the active branch.",
            "Leaf / One-Shot Candidate": "Bounded candidates; display-only for now.",
        }

        return purposes.get(label, "Selected-path objective band.")


    def _build_objective_tree_visual_card(
        self,
        *,
        parent,
        visual_node,
        colors: dict[str, str],
    ) -> tk.Frame:
        title = str(getattr(visual_node, "label", "") or "Untitled Objective")
        marker = self._card_map_marker_for_visual_node(visual_node)

        structural_level = str(
            getattr(visual_node, "structural_level", "") or "Objective"
        )
        status = str(getattr(visual_node, "status", "") or "unknown")
        child_count = int(getattr(visual_node, "child_count", 0) or 0)
        child_text = "1 child" if child_count == 1 else f"{child_count} children"

        detail_hint = (
            "shown in Selected Detail"
            if getattr(visual_node, "is_selected", False)
            else "click for detail"
        )

        card = tk.Frame(
            parent,
            bg=colors["card"],
            padx=8,
            pady=7,
            highlightthickness=self._card_map_border_width_for_visual_node(visual_node),
            highlightbackground=colors["border"],
            highlightcolor=colors["border"],
            relief=self._card_map_relief_for_visual_node(visual_node),
            bd=1,
            cursor="hand2",
        )

        tk.Label(
            card,
            text=f"{getattr(visual_node, 'visual_token', '○')} {title}",
            bg=colors["card"],
            fg=colors["text"],
            font=("Segoe UI", 9, "bold"),
            anchor="center",
            wraplength=150,
            justify="center",
        ).grid(row=0, column=0, sticky="ew")

        tk.Label(
            card,
            text=f"[{marker}]",
            bg=colors["card"],
            fg=colors["text"],
            font=("Segoe UI", 8, "bold"),
            anchor="center",
        ).grid(row=1, column=0, sticky="ew", pady=(3, 0))

        tk.Label(
            card,
            text=f"{structural_level}\n{status} · {child_text}",
            bg=colors["card"],
            fg=colors["muted"],
            font=("Segoe UI", 8),
            anchor="center",
            justify="center",
            wraplength=150,
        ).grid(row=2, column=0, sticky="ew", pady=(4, 0))

        tk.Label(
            card,
            text=detail_hint,
            bg=colors["card"],
            fg=colors["muted"],
            font=("Segoe UI", 7, "italic"),
            anchor="center",
        ).grid(row=3, column=0, sticky="ew", pady=(4, 0))

        node_id = getattr(visual_node, "objective_node_id", "")

        def _click_card(event=None, objective_node_id=node_id):
            CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
                self,
                objective_node_id,
            )

        card.bind("<Button-1>", _click_card)
        CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(self, card)

        for child in card.winfo_children():
            child.bind("<Button-1>", _click_card)
            CrankshaftUIShell._bind_objective_tree_card_map_mousewheel(
                self,
                child,
            )

        if node_id:
            self.objective_tree_card_map_node_widgets[node_id] = card

        return card

        def _click_card(event=None, objective_node_id=node_id):
            CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
                self,
                objective_node_id,
            )

        card.bind("<Button-1>", _click_card)

        for child in card.winfo_children():
            child.bind("<Button-1>", _click_card)

        if node_id:
            self.objective_tree_card_map_node_widgets[node_id] = card

        return card

    def _format_objective_tree_operator_map_surface(self) -> str:
        """
        V5.5.1 clean operator-facing selected-path map.

        Uses the V5.4 selected-path visual model as the data source, but hides
        dense diagnostic fields. The old dense formatter remains available
        through _format_objective_tree_visual_skeleton_surface and the Debug Map
        tab.

        Boundary:
        - Does not mutate ObjectiveTree.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignment.
        - Does not create RuntimeTask.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not route via Judgment.
        - Does not add leaf execution semantics.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", None)

        model = build_selected_path_visual_map(
            tree=tree,
            selected_objective_node_id=selected_id,
        )

        return format_selected_path_operator_map(model)

    def _format_objective_tree_visual_skeleton_surface(self) -> str:
        """
        V5.4.2 Four-Band Visual Skeleton Surface.

        Builds a display-only selected-path map surface from the V5.4.1
        ObjectiveTree visual skeleton model.

        V5.4.3:
        Adds node/leaf visual language.

        V5.4.5:
        Adds selected-detail / workflow / inspector sync status.

        V5.4.6:
        Integrates the leaf concept as display-only structural language.

        V5.4.7:
        Adds lightweight visual readability / overflow handling for bands with
        approximately 5-8 visible nodes.

        Boundary:
        - Does not mutate ObjectiveTree.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignment.
        - Does not create RuntimeTask.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not route via Judgment.
        - Does not add leaf execution semantics.
        - Does not build a full graph engine.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", None)

        model = build_selected_path_visual_map(
            tree=tree,
            selected_objective_node_id=selected_id,
        )

        lines = [
            "PROJECT CRANKSHAFT — SELECTED-PATH OBJECTIVE MAP",
            "================================================",
            "",
            "V5.4.2 Four-Band Visual Skeleton Surface.",
            "V5.4.3 Node and Leaf Visual Language.",
            "V5.4.5 Selected Detail / Workflow Sync.",
            "V5.4.6 Leaf Concept Integration — Display Only.",
            "V5.4.7 Visual Readability / Overflow Handling.",
            "",
            "Purpose:",
            "- Show the current ObjectiveTree path as a compact visual skeleton.",
            "- Make root / workstream / child / leaf-style structure easier to see.",
            "- Keep the text ObjectiveTree available as fallback / diagnostics.",
            "- Keep bands usable when a selected node has several visible descendants.",
            "",
            "Boundary:",
            "- Display only.",
            "- Does not mutate ObjectiveTree.",
            "- Does not create ParentOrchestrationUnit.",
            "- Does not create ChildWorkAssignment.",
            "- Does not create RuntimeTask.",
            "- Does not mutate RuntimeTopology.",
            "- Does not execute work.",
            "- Does not add leaf execution semantics.",
            "- Does not build a full graph engine.",
            "",
            "SELECTED PATH",
            "-------------",
            f"Tree: {model.tree_label}",
            f"Selected: {model.selected_label}",
            f"Selected Depth: {model.selected_depth}",
            f"Path: {model.selected_path_summary}",
            f"Direct Descendants: {len(model.direct_descendant_node_ids)}",
            "",
            CrankshaftUIShell._format_objective_tree_visual_skeleton_sync_status(self),
            "",
            "VISUAL LANGUAGE",
            "---------------",
            "● selected objective node",
            "◉ objective node in selected path",
            "○ objective node option",
            "▲ selected leaf / one-shot candidate",
            "△ leaf / one-shot candidate option",
            "[OBJECTIVE NODE] stable/coordinating objective structure",
            "[LEAF CANDIDATE] display-only bounded task candidate",
            "",
            format_leaf_concept_display_notes(),
            "",
            format_visual_band_overflow_notes(),
            "",
            "FOUR-BAND VISUAL SKELETON",
            "-------------------------",
            "Legend:",
            "- [SELECTED] current selected node",
            "- [PATH] ancestor/current node in selected path",
            "- [OPTION] sibling or direct descendant option",
            "- [DIRECT CHILD] immediate descendant of selected node",
            "- circle tokens are objective/branch nodes",
            "- triangle tokens are leaf / bounded one-shot candidate markers",
            "- overflow is handled with compact count/index/readability hints",
            "",
        ]

        for band in model.bands:
            lines.extend(
                [
                    f"=== {band.label.upper()} ===",
                    f"Band ID: {band.band_id}",
                    f"Depth: {band.depth}",
                    f"Visible Nodes: {band.node_count}",
                    f"Display Density: {band.display_density}",
                    f"Has Overflow: {band.has_overflow}",
                    f"Overflow Summary: {band.overflow_summary}",
                ]
            )

            if band.empty_message:
                lines.append(f"Empty: {band.empty_message}")

            if not band.nodes:
                lines.append("- none")
            else:
                for index, node in enumerate(band.nodes, start=1):
                    badge_text = " ".join(node.display_badges)

                    lines.extend(
                        [
                            (
                                f"- [{index}/{band.node_count}] "
                                f"{node.visual_token} {node.label} "
                                f"{badge_text}"
                            ),
                            (
                                f"  shape={node.visual_shape}; "
                                f"fill={node.visual_fill}; "
                                f"emphasis={node.visual_emphasis}; "
                                f"visual_language={node.visual_language}; "
                                f"children={node.child_count}"
                            ),
                            f"  role_hint={node.display_role_hint}",
                            (
                                f"  leaf_reason={node.leaf_candidate_reason}; "
                                f"leaf_semantics={node.leaf_display_semantics}"
                            ),
                            f"  leaf_future_notes={node.leaf_future_notes or 'none'}",
                            f"  id={node.compact_id}",
                        ]
                    )

            lines.append("")

        lines.extend(
            [
                "RAW MODEL DEBUG",
                "---------------",
                "The compact formatter below is provided for diagnostics and tests.",
                "",
                format_selected_path_visual_map(model),
            ]
        )

        return "\n".join(lines)


    def _refresh_objective_tree_visual_skeleton_surface(self) -> None:
        """
        V5.6.7 refresh the actual Tk card surface when available.

        Fallback:
        Older headless/fake-widget tests still use objective_tree_visual_skeleton_text.
        If the card surface does not exist, preserve the V5.6 text-card fallback.

        Display/selection refresh only.
        """

        rendered_cards = CrankshaftUIShell._render_objective_tree_card_map_surface(
            self
        )

        if rendered_cards:
            return

        text_widget = getattr(self, "objective_tree_visual_skeleton_text", None)

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_objective_tree_operator_map_surface(self),
        )

        CrankshaftUIShell._bind_objective_tree_visual_skeleton_selection_tags(self)

        text_widget.configure(state="disabled")


    def _safe_refresh_objective_tree_visual_skeleton_surface(self) -> None:
        refresh = getattr(
            self,
            "_refresh_objective_tree_visual_skeleton_surface",
            None,
        )

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_objective_tree_visual_skeleton_surface(self)

    def _refresh_objective_tree_visual_debug_surface(self) -> None:
        """
        V5.5.1 refresh the dense debug selected-path map.

        This preserves the V5.4 report-style visual skeleton output for
        diagnostics/tests while the primary Selected-Path Map tab becomes a
        minimal operator map.
        """

        text_widget = getattr(self, "objective_tree_visual_debug_text", None)

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_objective_tree_visual_skeleton_surface(self),
        )
        text_widget.configure(state="disabled")


    def _safe_refresh_objective_tree_visual_debug_surface(self) -> None:
        refresh = getattr(
            self,
            "_refresh_objective_tree_visual_debug_surface",
            None,
        )

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_objective_tree_visual_debug_surface(self)

    def _format_objective_tree_visual_skeleton_sync_status(self) -> str:
        """
        V5.4.5 Selected Detail / Workflow Sync status block.

        Display only. Shows that the Selected-Path Map, text ObjectiveTree,
        Selected Detail, Workflow State, and Inspector all share the same
        selected_objective_node_id source of truth.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        inspector_target_id = ""
        selected_label = "none"
        inspector_label = "none"
        visual_model_label = "none"
        visual_model_path = "none"

        if tree is not None and getattr(tree, "nodes_by_id", None):
            try:
                inspector_target_id = (
                    CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
                        self,
                        tree,
                    )
                )
            except Exception:
                inspector_target_id = selected_id

            if selected_id in getattr(tree, "nodes_by_id", {}):
                selected_label = tree.get_node(selected_id).label

            if inspector_target_id in getattr(tree, "nodes_by_id", {}):
                inspector_label = tree.get_node(inspector_target_id).label

            try:
                model = build_selected_path_visual_map(
                    tree=tree,
                    selected_objective_node_id=selected_id,
                )
                visual_model_label = model.selected_label
                visual_model_path = model.selected_path_summary
            except Exception:
                visual_model_label = "unavailable"
                visual_model_path = "unavailable"

        sync_ok = (
            bool(selected_id)
            and bool(inspector_target_id)
            and selected_id == inspector_target_id
        )

        lines = [
            "SYNC STATUS",
            "-----------",
            f"Shared Selected Node ID: {selected_id or 'none'}",
            f"Selected Label: {selected_label}",
            f"Inspector Target Node ID: {inspector_target_id or 'none'}",
            f"Inspector Target Label: {inspector_label}",
            f"Visual Map Selected Label: {visual_model_label}",
            f"Visual Map Path: {visual_model_path}",
            f"Selection Sync: {'OK' if sync_ok else 'pending / fallback'}",
            "",
            "Sync Rule:",
            "Selected-Path Map, text ObjectiveTree, Selected Detail, Workflow State, and Inspector use selected_objective_node_id as the shared selection state.",
        ]

        return "\n".join(lines)


    def _sync_objective_tree_visual_skeleton_selection_surfaces(self) -> None:
        """
        V5.4.5 synchronize selected-node display surfaces.

        Refreshes the visual skeleton, text ObjectiveTree, Selected Detail,
        Workflow State, and Inspector after Selected-Path Map selection changes.

        Selection/display sync only:
        - does not mutate ObjectiveTree
        - does not create ParentOrchestrationUnit
        - does not create ChildWorkAssignment
        - does not create RuntimeTask
        - does not mutate RuntimeTopology
        - does not execute work
        - does not route via Judgment
        - does not add leaf execution semantics
        """

        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)
        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )

        if callable(refresh_inspector):
            refresh_inspector()

    def _objective_tree_visual_skeleton_tag_for_node(self, objective_node_id: str) -> str:
        """
        V5.4.4 stable tag name for a visual skeleton node.
        """

        node_id = str(objective_node_id or "missing")
        safe_id = "".join(
            character if character.isalnum() else "_"
            for character in node_id
        )

        return f"objective_tree_visual_skeleton_node_{safe_id}"


    def _objective_tree_visual_skeleton_text_content(self, text_widget) -> str:
        """
        V5.4.4 text-widget content helper.

        Real Tk Text widgets expose get("1.0", "end"). Test fake widgets often
        expose a plain .content string. Support both.
        """

        try:
            return text_widget.get("1.0", "end")
        except Exception:
            return str(getattr(text_widget, "content", "") or "")


    def _handle_objective_tree_visual_skeleton_node_click(
        self,
        objective_node_id: str,
    ) -> bool:
        """
        V5.4.4 click-to-select handler for Selected-Path Map nodes.

        V5.4.5:
        After delegating to the existing ObjectiveTree selection bridge, refresh
        the synchronized display surfaces: Selected-Path Map, text ObjectiveTree,
        Selected Detail, Workflow State, and Inspector.

        Selection only:
        - no drag/drop
        - no reparenting
        - no ObjectiveTree mutation
        - no RuntimeTask creation
        - no RuntimeTopology mutation
        - no execution
        """

        selected = CrankshaftUIShell._handle_objective_tree_main_view_node_click(
            self,
            objective_node_id,
        )

        CrankshaftUIShell._sync_objective_tree_visual_skeleton_selection_surfaces(
            self
        )

        return selected


    def _bind_objective_tree_visual_skeleton_selection_tags(self) -> None:
        """
        V5.4.4 clickable Selected-Path Map tags.

        Tags visible visual skeleton node lines so the operator can click-select
        map nodes without copy/pasting objective_node_id values.

        Selection only. This does not support drag/drop, reparenting, runtime
        routing, Judgment control, leaf execution, or graph editing.
        """

        text_widget = getattr(self, "objective_tree_visual_skeleton_text", None)

        if text_widget is None:
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.objective_tree_visual_skeleton_node_tag_map = {}
            return

        selected_id = getattr(self, "selected_objective_node_id", None)
        model = build_selected_path_visual_map(
            tree=tree,
            selected_objective_node_id=selected_id,
        )

        content = CrankshaftUIShell._objective_tree_visual_skeleton_text_content(
            self,
            text_widget,
        )
        rendered_lines = content.splitlines()

        self.objective_tree_visual_skeleton_node_tag_map = {}

        for band in model.bands:
            for node in band.nodes:
                tag_name = CrankshaftUIShell._objective_tree_visual_skeleton_tag_for_node(
                    self,
                    node.objective_node_id,
                )
                self.objective_tree_visual_skeleton_node_tag_map[
                    tag_name
                ] = node.objective_node_id

                label_line_number = 0

                # Prefer actual visual node lines, not header/debug lines.
                for index, line in enumerate(rendered_lines, start=1):
                    stripped = line.strip()

                    if not stripped.startswith("- "):
                        continue

                    if node.label in line:
                        label_line_number = index
                        break

                # Fallbacks for unusual label formatting.
                if label_line_number == 0:
                    for index, line in enumerate(rendered_lines, start=1):
                        if (
                            node.label in line
                            or node.compact_id in line
                            or node.objective_node_id in line
                        ):
                            label_line_number = index
                            break

                if label_line_number <= 0:
                    continue

                line_start = f"{label_line_number}.0"
                line_end = f"{label_line_number}.end"

                try:
                    text_widget.tag_add(
                        tag_name,
                        line_start,
                        line_end,
                    )

                    text_widget.tag_configure(
                        tag_name,
                        underline=True,
                    )

                    def _click_handler(event, selected_node_id=node.objective_node_id):
                        CrankshaftUIShell._handle_objective_tree_visual_skeleton_node_click(
                            self,
                            selected_node_id,
                        )
                        return "break"

                    def _enter_handler(event):
                        try:
                            text_widget.configure(cursor="hand2")
                        except Exception:
                            pass

                    def _leave_handler(event):
                        try:
                            text_widget.configure(cursor="")
                        except Exception:
                            pass

                    text_widget.tag_bind(
                        tag_name,
                        "<Button-1>",
                        _click_handler,
                    )
                    text_widget.tag_bind(
                        tag_name,
                        "<Enter>",
                        _enter_handler,
                    )
                    text_widget.tag_bind(
                        tag_name,
                        "<Leave>",
                        _leave_handler,
                    )
                except Exception:
                    continue

    # ============================================================
    # V5.2.5 OBJECTIVETREE CLICK SELECTION STABILITY
    # ============================================================

    def _get_objective_tree_main_view_scroll_fraction(self) -> float:
        """
        V5.2.5 capture current ObjectiveTree Main View scroll position.

        Safe for real widgets and test stubs.
        """

        text_widget = getattr(self, "objective_tree_main_view_text", None)

        if text_widget is None or not hasattr(text_widget, "yview"):
            return 0.0

        try:
            yview = text_widget.yview()
        except Exception:
            return 0.0

        try:
            return float(yview[0])
        except Exception:
            return 0.0


    def _restore_objective_tree_main_view_scroll_fraction(self, fraction: float) -> None:
        """
        V5.2.5 restore ObjectiveTree Main View scroll position.

        Safe for real widgets and test stubs.
        """

        text_widget = getattr(self, "objective_tree_main_view_text", None)

        if text_widget is None or not hasattr(text_widget, "yview_moveto"):
            return

        try:
            text_widget.yview_moveto(max(0.0, min(1.0, float(fraction))))
        except Exception:
            return

    def _objective_tree_text_widget_content(self, text_widget) -> str:
        """
        V5.3.5 compatibility helper.

        Real Tk Text widgets expose get("1.0", "end"). Test fake widgets often
        expose a plain .content string. Support both.
        """

        try:
            return text_widget.get("1.0", "end")
        except Exception:
            return str(getattr(text_widget, "content", "") or "")

    def _scroll_objective_tree_main_view_to_node(self, objective_node_id: str) -> bool:
        """
        V5.2.5 scroll ObjectiveTree Main View near a selected node after refresh.

        V5.3.5 compatibility:
        Main view now renders compact secondary IDs, so locate the node by
        scanning rendered text for label, compact ID, or full ID.
        """

        text_widget = getattr(self, "objective_tree_main_view_text", None)
        objective_node_id = str(objective_node_id or "").strip()

        if text_widget is None or not objective_node_id:
            return False

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or objective_node_id not in getattr(tree, "nodes_by_id", {}):
            return False

        node = tree.get_node(objective_node_id)
        compact_id = CrankshaftUIShell._objective_tree_readable_node_id(self, node)
        label = str(getattr(node, "label", "") or "").strip()

        search_terms = [
            term
            for term in [
                label,
                f"id={compact_id}",
                f"id={objective_node_id}",
                compact_id,
                objective_node_id,
            ]
            if term
        ]

        content = CrankshaftUIShell._objective_tree_text_widget_content(
            self,
            text_widget,
        )
        lines = content.splitlines()

        found_line_number = 0

        for index, line in enumerate(lines, start=1):
            if any(term in line for term in search_terms):
                found_line_number = index
                break

        if found_line_number <= 0:
            return False

        target_line = max(1, found_line_number - 2)

        try:
            text_widget.see(f"{target_line}.0")
            return True
        except Exception:
            return False

    def _refresh_objective_tree_main_view(self) -> None:
        """
        Refresh the ObjectiveTree main-view text widget.

        V5.2.5:
        - preserves scroll position on ordinary refresh
        - after click selection, re-scrolls near the selected node instead of
        jumping permanently to the top
        """

        text_widget = getattr(self, "objective_tree_main_view_text", None)

        if text_widget is None:
            return

        previous_scroll = CrankshaftUIShell._get_objective_tree_main_view_scroll_fraction(
            self
        )
        scroll_target_node_id = getattr(
            self,
            "objective_tree_main_view_scroll_target_node_id",
            None,
        )

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_objective_tree_main_view(self),
        )

        CrankshaftUIShell._bind_objective_tree_main_view_selection_tags(self)

        if scroll_target_node_id:
            did_scroll = CrankshaftUIShell._scroll_objective_tree_main_view_to_node(
                self,
                scroll_target_node_id,
            )

            if not did_scroll:
                CrankshaftUIShell._restore_objective_tree_main_view_scroll_fraction(
                    self,
                    previous_scroll,
                )

            self.objective_tree_main_view_scroll_target_node_id = None
        else:
            CrankshaftUIShell._restore_objective_tree_main_view_scroll_fraction(
                self,
                previous_scroll,
            )

        text_widget.configure(state="disabled")

    def _safe_refresh_objective_tree_main_view(self) -> None:
        """
        Safe refresh wrapper for the ObjectiveTree main view.

        Works for both real CrankshaftUIShell instances and SimpleNamespace-style
        smoke-test stubs.
        """

        refresh = getattr(self, "_refresh_objective_tree_main_view", None)

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_objective_tree_main_view(self)

    # ============================================================
    # V5.1.4 OBJECTIVETREE MAIN VIEW CLICK SELECTION
    # ============================================================

    def _objective_tree_main_view_tag_for_node(self, node) -> str:
        """
        Build a safe tkinter Text tag name for one ObjectiveTree node.
        """

        raw_id = str(getattr(node, "objective_node_id", "") or "")
        safe_id = (
            raw_id.replace("-", "_")
            .replace(":", "_")
            .replace(".", "_")
            .replace(" ", "_")
        )

        return f"objective_tree_main_node_{safe_id}"


    def _handle_objective_tree_main_view_node_click(
        self,
        objective_node_id: str,
    ) -> bool:
        """
        V5.1.4 main-view node click handler.

        V5.2.5:
        Stores a temporary scroll target so the main view re-scrolls near the
        selected node after refresh instead of jumping back to the top.

        Selection only:
        - updates selected_objective_node_id through existing V4.13.2 bridge
        - refreshes read-only selected-node displays
        - does not mutate ObjectiveTree structure
        - does not create runtime work
        """

        self.objective_tree_main_view_scroll_target_node_id = objective_node_id

        selected = CrankshaftUIShell.set_selected_objective_node_id(
            self,
            objective_node_id,
        )

        if selected:
            tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)
            node_label = objective_node_id

            if tree is not None and objective_node_id in tree.nodes_by_id:
                node_label = tree.get_node(objective_node_id).label

            append_drawer_line = getattr(self, "_append_drawer_line", None)
            if callable(append_drawer_line):
                append_drawer_line(
                    f"ObjectiveTree main view selected node: {node_label} ({objective_node_id})"
                )

            status_var = getattr(self, "status_var", None)
            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(
                    f"Selected ObjectiveTree node: {node_label}"
                )
        else:
            self.objective_tree_main_view_scroll_target_node_id = None

        return selected


    def _bind_objective_tree_main_view_selection_tags(self) -> None:
        """
        V5.1.4 clickable ObjectiveTree main-view tags.

        V5.3.5 compatibility:
        The rendered tree now uses compact IDs and branch-marker lines. Bind by
        scanning rendered content line-by-line for node labels/IDs instead of
        depending on exact old raw-ID text lines.

        Selection only. No drag/drop, reparenting, runtime routing, or execution.
        """

        text_widget = getattr(self, "objective_tree_main_view_text", None)

        if text_widget is None:
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.objective_tree_main_view_node_tag_map = {}
            return

        nodes = CrankshaftUIShell._objective_tree_main_view_nodes_in_display_order(
            self,
            tree,
        )

        content = CrankshaftUIShell._objective_tree_text_widget_content(
            self,
            text_widget,
        )
        rendered_lines = content.splitlines()

        self.objective_tree_main_view_node_tag_map = {}

        for node in nodes:
            tag_name = CrankshaftUIShell._objective_tree_main_view_tag_for_node(
                self,
                node,
            )
            self.objective_tree_main_view_node_tag_map[tag_name] = node.objective_node_id

            compact_id = CrankshaftUIShell._objective_tree_readable_node_id(
                self,
                node,
            )
            label = str(getattr(node, "label", "") or "").strip()
            full_id = str(getattr(node, "objective_node_id", "") or "").strip()

            search_terms = [
                term
                for term in [
                    label,
                    f"id={compact_id}",
                    f"id={full_id}",
                    compact_id,
                    full_id,
                ]
                if term
            ]

            label_line_number = 0
            id_line_number = 0

            for index, line in enumerate(rendered_lines, start=1):
                if label and label in line and label_line_number == 0:
                    label_line_number = index

                if (
                    (compact_id and f"id={compact_id}" in line)
                    or (full_id and f"id={full_id}" in line)
                ):
                    id_line_number = index

                if label_line_number and id_line_number:
                    break

            if label_line_number == 0:
                for index, line in enumerate(rendered_lines, start=1):
                    if any(term in line for term in search_terms):
                        label_line_number = index
                        break

            if id_line_number == 0:
                id_line_number = label_line_number

            if label_line_number <= 0:
                continue

            label_line_start = f"{label_line_number}.0"
            label_line_end = f"{label_line_number}.end"
            id_line_start = f"{id_line_number}.0"
            id_line_end = f"{id_line_number}.end"

            try:
                text_widget.tag_add(
                    tag_name,
                    label_line_start,
                    label_line_end,
                )

                if id_line_number != label_line_number:
                    text_widget.tag_add(
                        tag_name,
                        id_line_start,
                        id_line_end,
                    )

                text_widget.tag_configure(
                    tag_name,
                    underline=True,
                )

                def _click_handler(event, selected_node_id=node.objective_node_id):
                    CrankshaftUIShell._handle_objective_tree_main_view_node_click(
                        self,
                        selected_node_id,
                    )
                    return "break"

                def _enter_handler(event):
                    try:
                        text_widget.configure(cursor="hand2")
                    except Exception:
                        pass

                def _leave_handler(event):
                    try:
                        text_widget.configure(cursor="")
                    except Exception:
                        pass

                text_widget.tag_bind(
                    tag_name,
                    "<Button-1>",
                    _click_handler,
                )
                text_widget.tag_bind(
                    tag_name,
                    "<Enter>",
                    _enter_handler,
                )
                text_widget.tag_bind(
                    tag_name,
                    "<Leave>",
                    _leave_handler,
                )
            except Exception:
                continue

    def _format_selected_node_synthesis_artifact_status(self) -> str:
        """
        V5.7.5 / V5.7.6 selected-node synthesis artifact status.

        Display only. Reads ObjectiveTreeNode.metadata to show whether the
        selected node has attached parent synthesis artifacts and captured
        review items.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return "SYNTHESIS ARTIFACT STATUS\n-------------------------\nNo ObjectiveTree state."

        target_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
            self,
            tree,
        )

        if not target_id or target_id not in getattr(tree, "nodes_by_id", {}):
            return "SYNTHESIS ARTIFACT STATUS\n-------------------------\nNo selected ObjectiveTree node."

        node = tree.get_node(target_id)
        metadata = getattr(node, "metadata", {}) or {}
        attachments = metadata.get(PARENT_SYNTHESIS_ARTIFACT_METADATA_KEY, [])

        if not isinstance(attachments, list) or not attachments:
            return (
                "SYNTHESIS ARTIFACT STATUS\n"
                "-------------------------\n"
                "No parent synthesis artifact is attached to this node yet."
            )

        latest = attachments[-1] if isinstance(attachments[-1], dict) else {}
        review_capture = latest.get("review_capture", {})

        lines = [
            "SYNTHESIS ARTIFACT STATUS",
            "-------------------------",
            f"Attached artifacts: {len(attachments)}",
            f"Latest artifact: {latest.get('title', latest.get('artifact_id', 'unknown'))}",
            f"Artifact ID: {latest.get('artifact_id', 'unknown')}",
            f"Operator approval: {latest.get('operator_approval_ref', 'unknown')}",
            f"Attached at: {latest.get('attached_at', 'unknown')}",
        ]

        if isinstance(review_capture, dict) and review_capture:
            lines.extend(
                [
                    "",
                    "SYNTHESIS REVIEW CAPTURE",
                    "------------------------",
                    f"Review items: {review_capture.get('review_item_count', 0)}",
                    f"Open review items: {review_capture.get('open_item_count', 0)}",
                    f"Operator capture: {review_capture.get('operator_capture_ref', 'unknown')}",
                    f"Captured at: {review_capture.get('captured_at', 'unknown')}",
                ]
            )
        else:
            lines.extend(
                [
                    "",
                    "SYNTHESIS REVIEW CAPTURE",
                    "------------------------",
                    "No human question / revision request capture has been recorded yet.",
                ]
            )

        return "\n".join(lines)

    # ============================================================
    # V5.1.5 SELECTED OBJECTIVE DETAIL PANEL
    # ============================================================

    def _format_selected_objective_detail_panel(self) -> str:
        """
        V5.2.3 expanded selected ObjectiveTree detail panel.

        Main-UI verification surface for the selected/root objective node. This is
        intentionally more readable and less raw than the full diagnostic inspector.

        Boundary:
        - Does not mutate ObjectiveTree.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignment.
        - Does not create RuntimeTask.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        lines = [
            "SELECTED OBJECTIVE DETAIL",
            "=========================",
            "",
            "V5.2.3 expanded main-screen verification panel.",
            "",
        ]

        if tree is None or not getattr(tree, "nodes_by_id", None):
            lines.extend(
                [
                    "NO OBJECTIVETREE STATE",
                    "----------------------",
                    "No ObjectiveTree state is currently available.",
                    "",
                    "Next step:",
                    "- Create a new objective or refresh ObjectiveTree state.",
                ]
            )
            return "\n".join(lines)

        target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
            self,
            tree,
        )

        if not target_node_id:
            lines.extend(
                [
                    "NO SELECTED / ROOT NODE",
                    "-----------------------",
                    "ObjectiveTree exists, but no selected/root node can be resolved.",
                ]
            )
            return "\n".join(lines)

        try:
            report = inspect_objective_tree_node(
                tree=tree,
                objective_node_id=target_node_id,
                parent_unit=getattr(self, "parent_orchestration_unit", None),
            )
        except Exception as exc:
            lines.extend(
                [
                    "DETAIL ERROR",
                    "------------",
                    f"Failed to inspect selected ObjectiveTree node: {exc}",
                ]
            )
            return "\n".join(lines)

        node = tree.get_node(target_node_id)
        role, role_label, role_source = (
            CrankshaftUIShell._objective_tree_main_view_role_for_node(
                self,
                tree,
                node,
            )
        )

        child_count = len(report.child_node_refs or [])

        linked_assignment_refs = list(report.linked_child_assignment_refs or [])
        linked_assignments = list(report.linked_assignments or [])
        linked_assignment_count = max(
            len(linked_assignment_refs),
            len(linked_assignments),
        )

        linked_artifact_refs = list(report.linked_artifact_refs or [])
        linked_assignment_artifact_refs = [
            assignment.accepted_output_artifact_path
            for assignment in linked_assignments
            if getattr(assignment, "accepted_output_artifact_path", "")
        ]
        linked_artifact_count = max(
            len(linked_artifact_refs),
            len(linked_assignment_artifact_refs),
        )

        lineage = " -> ".join(report.lineage_labels) if report.lineage_labels else "none"

        structural_level = CrankshaftUIShell._objective_tree_structural_depth_label(
            self,
            depth=report.selected_node_depth,
            child_count=child_count,
            role=role,
        )
        structural_role_hint = CrankshaftUIShell._objective_tree_operator_role_hint(
            self,
            structural_level=structural_level,
            depth=report.selected_node_depth,
            child_count=child_count,
            role=role,
        )

        node_position = structural_role_hint

        next_actions: list[str] = []

        if child_count == 0:
            next_actions.append("Propose Subchildren if this objective needs decomposition.")
        else:
            next_actions.append("Select a child node to inspect or continue decomposition.")

        if linked_assignment_count == 0:
            next_actions.append("Form and link parent assignments when ready.")
        else:
            next_actions.append("Review linked child assignment status before runtime work.")

        if linked_artifact_count == 0:
            next_actions.append("No accepted artifact is linked yet.")
        else:
            next_actions.append("Review linked artifact refs for accepted output.")

        lines.extend(
            [
                "AT-A-GLANCE",
                "-----------",
                f"Selected: {report.selected_node_label}",
                f"Role: {role} — {role_label}",
                f"Status: {report.selected_node_status}",
                f"Depth: {report.selected_node_depth}",
                f"Structural Level: {structural_level}",
                f"Position: {node_position}",
                f"Operator Role Hint: {structural_role_hint}",
                f"Children: {child_count}",
                f"Linked Assignments: {linked_assignment_count}",
                f"Linked Artifacts: {linked_artifact_count}",
                "",
                "IDENTITY",
                "--------",
                f"Node ID: {report.selected_node_id}",
                f"Parent: {report.parent_node_label or 'none'}",
                f"Parent Node ID: {report.parent_node_id or 'none'}",
                f"Role Source: {role_source}",
                "",
                "LINEAGE",
                "-------",
                lineage,
                "",
                "NEXT AVAILABLE ACTIONS",
                "----------------------",
            ]
        )

        for action in next_actions:
            lines.append(f"- {action}")

        lines.extend(
            [
                "",
                "CHILDREN",
                "--------",
            ]
        )

        if report.child_node_labels:
            for index, child_label in enumerate(report.child_node_labels, start=1):
                child_ref = (
                    report.child_node_refs[index - 1]
                    if index - 1 < len(report.child_node_refs)
                    else "unknown"
                )
                lines.append(f"{index}. {child_label}")
                lines.append(f"   id={child_ref}")
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "LINKAGE SUMMARY",
                "---------------",
                f"Parent Unit Refs: {report.linked_parent_orchestration_unit_refs or 'none'}",
                f"Child Assignment Refs: {report.linked_child_assignment_refs or 'none'}",
                f"Artifact Refs: {report.linked_artifact_refs or 'none'}",
                "",
                "LINKED ASSIGNMENTS",
                "------------------",
            ]
        )

        if report.linked_assignments:
            for assignment in report.linked_assignments:
                lines.extend(
                    [
                        f"- {assignment.label}",
                        f"  Assignment Ref: {assignment.assignment_ref}",
                        f"  Status: {assignment.status}",
                        f"  Runtime Target: {assignment.runtime_target_ref or 'none'}",
                        f"  Runtime Task: {assignment.runtime_task_ref or 'none'}",
                        f"  Result Summary: {assignment.result_summary_ref or 'none'}",
                        f"  Artifact Path: {assignment.accepted_output_artifact_path or 'none'}",
                    ]
                )
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "FUTURE JUDGMENT READINESS",
                "-------------------------",
                f"Objective Field Ref: {report.future_judgment_objective_field_ref or 'none'}",
                f"Lineage Ref: {report.future_judgment_lineage_ref or 'none'}",
                f"Context Policy Ref: {report.future_judgment_context_policy_ref or 'none'}",
                "Judgment Control: none — display only.",
                "",
                "METADATA HEALTH",
                "---------------",
                f"Metadata Contract Present: {bool(report.metadata_contract)}",
                f"Metadata Contract Valid: {report.metadata_contract_valid}",
                f"Metadata Contract Warnings: {report.metadata_contract_warnings if report.metadata_contract_warnings else 'none'}",
                f"Tree Validation Valid: {report.tree_validation_valid}",
                f"Tree Validation Warnings: {report.tree_validation_warnings if report.tree_validation_warnings else 'none'}",
                "",
                "BOUNDARY",
                "--------",
                "Read-only main-screen detail. Use Open Full Inspector for raw diagnostic output.",
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_selected_node_synthesis_artifact_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_latest_child_output_generation_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_child_output_upward_source_bridge_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_parent_synthesis_readiness_gate_status(
                    self
                ),
            ]
        )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_accepted_output_parent_synthesis_status(
                    self
                ),
            ]
        )
        return "\n".join(lines)

    # ============================================================
    # V5.1.6 BASIC ROLE / STATUS VISUAL CUES
    # ============================================================

    def _objective_tree_role_visual_badge(self, role: str) -> str:
        """
        V5.1.6 lightweight role badge for main ObjectiveTree display.

        Text-only cue. Does not create graphics, mutate tree state, or affect runtime.
        """

        normalized = str(role or "unknown").strip().lower()

        badges = {
            "root": "[ROOT]",
            "integration": "[INTEGRATION]",
            "workstream": "[WORKSTREAM]",
            "leaf": "[LEAF]",
            "unknown": "[UNKNOWN]",
        }

        return badges.get(normalized, "[UNKNOWN]")


    def _objective_tree_status_visual_badge(self, status: str) -> str:
        """
        V5.1.6 lightweight status badge for main ObjectiveTree display.

        Text-only cue. Does not change status or runtime behavior.
        """

        normalized = str(status or "unknown").strip().lower()

        badges = {
            "active": "[ACTIVE]",
            "proposed": "[PROPOSED]",
            "complete": "[COMPLETE]",
            "blocked": "[BLOCKED]",
            "paused": "[PAUSED]",
            "unknown": "[UNKNOWN]",
        }

        return badges.get(normalized, f"[{normalized.upper() or 'UNKNOWN'}]")


    def _objective_tree_main_view_visual_cue(
        self,
        *,
        role: str,
        status: str,
        selected: bool,
        depth: int,
        child_count: int,
    ) -> dict[str, str]:
        """
        V5.1.6 compact cue bundle for one ObjectiveTree main-view row.

        This is display-only metadata for the main UI text view.
        """

        role_badge = CrankshaftUIShell._objective_tree_role_visual_badge(
            self,
            role,
        )
        status_badge = CrankshaftUIShell._objective_tree_status_visual_badge(
            self,
            status,
        )

        if selected:
            selection_cue = "selected"
        else:
            selection_cue = "not_selected"

        if child_count > 0:
            structure_cue = "branch"
        else:
            structure_cue = "terminal"

        return {
            "role_badge": role_badge,
            "status_badge": status_badge,
            "selection_cue": selection_cue,
            "structure_cue": structure_cue,
            "depth_cue": f"depth_{max(0, int(depth))}",
        }

    def _refresh_selected_objective_detail_panel(self) -> None:
        """
        Refresh the V5.1.5 selected-objective detail panel.

        Safe to call before the widget exists.
        """

        text_widget = getattr(self, "objective_tree_selected_detail_text", None)

        if text_widget is None:
            return

        text_widget.configure(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert(
            "1.0",
            CrankshaftUIShell._format_selected_objective_detail_panel(self),
        )
        text_widget.configure(state="disabled")


    def _safe_refresh_selected_objective_detail_panel(self) -> None:
        """
        Safe refresh wrapper for the V5.1.5 selected-objective detail panel.

        Works for both real CrankshaftUIShell instances and SimpleNamespace-style
        smoke-test stubs.
        """

        refresh = getattr(self, "_refresh_selected_objective_detail_panel", None)

        if callable(refresh):
            refresh()
            return

        CrankshaftUIShell._refresh_selected_objective_detail_panel(self)

    def _get_objective_tree_for_inspector(self):
        """
        V4.13.2 safe ObjectiveTree lookup.

        Preferred source:
        - objective_tree_state held by the UI shell.

        Fallback source:
        - build a fresh ObjectiveTree snapshot from the current Microcycle.

        This mutates only UI-held inspector state. It does not mutate the
        ObjectiveTree structure, ParentOrchestration, RuntimeTasks, or
        RuntimeTopology.
        """

        tree = getattr(self, "objective_tree_state", None)

        if tree is not None:
            return tree

        cycle = getattr(self, "cycle", None)

        if cycle is not None:
            try:
                tree = build_objective_tree_from_cycle(cycle)
                self.objective_tree_state = tree
                self.objective_tree_selection_message = (
                    "ObjectiveTree state initialized from current cycle/job."
                )
                return tree
            except Exception:
                pass

        get_tree = getattr(self, "_get_objective_tree_state", None)

        if callable(get_tree):
            try:
                tree = get_tree()
                if tree is not None:
                    self.objective_tree_state = tree
                return tree
            except Exception:
                return None

        return None

    def set_objective_tree_state(
        self,
        tree: Optional[ObjectiveTree],
        *,
        selected_objective_node_id: Optional[str] = None,
        message: str = "",
    ) -> None:
        """
        V4.13.2 ObjectiveTree state bridge.

        Lets the UI hold an ObjectiveTree snapshot and optional selected node.
        This is state/visibility only, not tree editing.

        V5.1.3:
        Also refreshes the main ObjectiveTree view if it exists.
        """

        self.objective_tree_state = tree

        if tree is None:
            self.selected_objective_node_id = None
            self.objective_tree_selection_message = (
                message or "ObjectiveTree state cleared."
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            return

        if (
            selected_objective_node_id
            and selected_objective_node_id in tree.nodes_by_id
        ):
            self.selected_objective_node_id = selected_objective_node_id
            self.objective_tree_selection_message = (
                message
                or f"Selected ObjectiveTree node: {selected_objective_node_id}"
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            return

        self.selected_objective_node_id = None
        self.objective_tree_selection_message = (
            message
            or "ObjectiveTree state set. Inspector will use root until a valid node is selected."
        )
        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)

    def refresh_objective_tree_state(self) -> None:
        """
        V4.13.2 refresh current ObjectiveTree state from the current cycle/job.

        This refreshes the UI-held snapshot only. It does not mutate
        ParentOrchestration, RuntimeTasks, RuntimeTopology, or execute work.
        """

        application_result = getattr(
            self,
            "latest_objective_tree_application_result",
            None,
        )
        existing_tree = getattr(self, "objective_tree_state", None)

        if (
            existing_tree is not None
            and application_result is not None
            and getattr(application_result, "applied", False)
            and getattr(application_result, "tree_id", "") == existing_tree.tree_id
        ):
            self.objective_tree_selection_message = (
                "ObjectiveTree state preserved. Latest UI-applied ObjectiveTree preview "
                "is still active; Refresh Tree State did not rebuild from cycle/job."
            )

            refresh_hierarchy = getattr(self, "_refresh_objective_hierarchy_window", None)
            if callable(refresh_hierarchy):
                refresh_hierarchy()

            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            self._refresh_objective_tree_inspector_window()
            return

        cycle = getattr(self, "cycle", None)

        if cycle is None:
            self.objective_tree_selection_message = (
                "No cycle/job available to refresh ObjectiveTree state."
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            self._refresh_objective_tree_inspector_window()
            return

        try:
            tree = build_objective_tree_from_cycle(cycle)
        except Exception as exc:
            self.objective_tree_selection_message = (
                f"Failed to refresh ObjectiveTree state: {exc}"
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            self._refresh_objective_tree_inspector_window()
            return

        selected_node_id = getattr(self, "selected_objective_node_id", None)

        if selected_node_id and selected_node_id not in tree.nodes_by_id:
            selected_node_id = None

        CrankshaftUIShell.set_objective_tree_state(
            self,
            tree,
            selected_objective_node_id=selected_node_id,
            message="ObjectiveTree state refreshed from current cycle/job.",
        )

        refresh_hierarchy = getattr(self, "_refresh_objective_hierarchy_window", None)
        if callable(refresh_hierarchy):
            refresh_hierarchy()

        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        self._refresh_objective_tree_inspector_window()

    def set_selected_objective_node_id(
        self,
        objective_node_id: Optional[str],
        *,
        message: str = "",
    ) -> bool:
        """
        V4.13.2 ObjectiveTree selected-node bridge.

        Selection only. Does not mutate ObjectiveTree structure.

        V5.1.3:
        Refreshes the main ObjectiveTree view.

        V5.1.5:
        Refreshes the selected-objective detail panel.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            self.selected_objective_node_id = None
            self.objective_tree_selection_message = (
                "No ObjectiveTree state is available for selection."
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            return False

        if not objective_node_id:
            self.selected_objective_node_id = None
            self.objective_tree_selection_message = (
                "ObjectiveTree node selection cleared. Inspector will use root."
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            return True

        if objective_node_id not in tree.nodes_by_id:
            self.objective_tree_selection_message = (
                f"ObjectiveTree node not found: {objective_node_id}. "
                "Selection was not changed."
            )
            CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
            return False

        node = tree.get_node(objective_node_id)
        self.selected_objective_node_id = objective_node_id
        self.objective_tree_selection_message = (
            message
            or f"Selected ObjectiveTree node: {node.label} ({objective_node_id})"
        )

        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)

        refresh = getattr(self, "_refresh_objective_tree_inspector_window", None)
        if callable(refresh):
            refresh()

        return True

    def open_select_objective_tree_node_dialog(self) -> None:
        """
        V4.13.2 simple node selection dialog.

        This is intentionally only a selection bridge, not a tree editor.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            messagebox.showinfo(
                "ObjectiveTree Selection",
                "No ObjectiveTree state is currently available.",
            )
            return

        node_list = CrankshaftUIShell._format_objective_tree_node_selection_list(
            self,
            tree,
        )

        objective_node_id = simpledialog.askstring(
            "Select ObjectiveTree Node",
            (
                "Paste an ObjectiveTree node ID to inspect.\n\n"
                f"{node_list}\n\n"
                "Leave blank to inspect root."
            ),
            parent=self.root,
        )

        if objective_node_id is None:
            return

        selected = CrankshaftUIShell.set_selected_objective_node_id(
            self,
            objective_node_id,
        )

        if not selected:
            messagebox.showwarning(
                "ObjectiveTree Node Not Found",
                self.objective_tree_selection_message,
            )

    def _format_objective_tree_node_selection_list(self, tree) -> str:
        """
        V4.13.2 compact node list for operator selection.

        This is read-only and intended to help the operator copy/paste an
        objective_node_id into the simple selection dialog.
        """

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return "No ObjectiveTree nodes available."

        lines = [
            "AVAILABLE OBJECTIVE NODES",
            "-------------------------",
        ]

        nodes = sorted(
            tree.nodes_by_id.values(),
            key=lambda node: (
                node.depth,
                node.label,
                node.objective_node_id,
            ),
        )

        for node in nodes:
            indent = "  " * max(0, int(getattr(node, "depth", 0)))
            marker = "* " if node.objective_node_id == getattr(
                self,
                "selected_objective_node_id",
                None,
            ) else "- "

            lines.append(
                (
                    f"{indent}{marker}{node.label} "
                    f"[depth={node.depth}, status={node.status}] "
                    f"id={node.objective_node_id}"
                )
            )

        return "\n".join(lines)

    def _format_objective_tree_selection_state(self, tree) -> str:
        selected = getattr(self, "selected_objective_node_id", None)
        message = getattr(
            self,
            "objective_tree_selection_message",
            "No ObjectiveTree selection message.",
        )

        lines = [
            "OBJECTIVETREE UI SELECTION STATE",
            "--------------------------------",
            f"Selection Message: {message}",
            f"Selected Node ID: {selected or 'none'}",
        ]

        if tree is not None:
            root = tree.get_root_node()
            lines.extend(
                [
                    f"Tree ID: {tree.tree_id}",
                    f"Tree Label: {tree.label}",
                    f"Root Node ID: {root.objective_node_id if root else 'none'}",
                    f"Node Count: {len(tree.nodes_by_id)}",
                ]
            )

        return "\n".join(lines)

    # ============================================================
    # V4.13.3 PROPOSAL -> OBJECTIVETREE PREVIEW UI SURFACE
    # ============================================================

    def preview_current_decomposition_proposal_as_objective_tree(self) -> None:
        """
        V4.13.3 proposal-to-ObjectiveTree preview UI action.

        Builds a non-mutating ObjectiveTreePreview from the current
        decomposition proposal and the selected/root ObjectiveTree node.

        Boundary:
        - Does not create ObjectiveTree nodes.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        proposal = getattr(self, "latest_decomposition_proposal", None)

        if proposal is None:
            self.latest_objective_tree_preview = None
            self.latest_objective_tree_preview_message = (
                "No decomposition proposal is available to preview as ObjectiveTree nodes."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            self.latest_objective_tree_preview = None
            self.latest_objective_tree_preview_message = (
                "No ObjectiveTree state is available. Refresh tree state or create/start an objective first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        parent_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
            self,
            tree,
        )

        if not parent_node_id:
            self.latest_objective_tree_preview = None
            self.latest_objective_tree_preview_message = (
                "ObjectiveTree state exists, but no root or selected parent node is available."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        try:
            preview = build_objective_tree_preview_from_decomposition_proposal(
                tree=tree,
                parent_objective_node_id=parent_node_id,
                proposal=proposal,
                creation_method="v4_13_3_ui_proposal_to_tree_preview",
                created_from_edited_proposal=True,
                notes=(
                    "V4.13.3 UI-generated ObjectiveTree preview. "
                    "Preview only; no ObjectiveTree nodes or runtime structures created."
                ),
            )
            validation = validate_objective_tree_preview(preview)
        except Exception as exc:
            self.latest_objective_tree_preview = None
            self.latest_objective_tree_preview_message = (
                f"Failed to build ObjectiveTree preview: {exc}"
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        self.latest_objective_tree_preview = preview
        self.latest_objective_tree_preview_message = (
            f"ObjectiveTree preview built for parent node {parent_node_id}; "
            f"children={len(preview.child_previews)}; valid={validation.is_valid}."
        )

        self.latest_objective_tree_application_result = None
        self.latest_objective_tree_application_message = (
            "ObjectiveTree preview is built but has not been applied."
        )

        self.latest_objective_tree_linkage_result = None
        self.latest_objective_tree_linkage_message = (
            "ObjectiveTree preview is built but no parent-assignment linkage has been performed."
        )

        append_line = getattr(self, "_append_drawer_line", None)
        if callable(append_line):
            append_line(
                (
                    "[objective-tree] Built non-mutating ObjectiveTree preview "
                    f"{preview.preview_id}; children={len(preview.child_previews)}; "
                    f"valid={validation.is_valid}"
                )
            )

        CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
        

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )
        if callable(refresh_inspector):
            refresh_inspector()

    def _safe_refresh_decomposition_proposal_window(self) -> None:
        refresh = getattr(self, "refresh_decomposition_proposal_window", None)

        if callable(refresh):
            try:
                refresh()
            except Exception:
                pass

    def _format_decomposition_objective_tree_preview_status(self) -> str:
        """
        V4.13.3 preview status shown in Decomposition Proposal Review.

        This is the UI surface for V4.12.2 ObjectiveTreePreview.
        """

        preview = getattr(self, "latest_objective_tree_preview", None)
        message = getattr(
            self,
            "latest_objective_tree_preview_message",
            "No ObjectiveTree preview built yet.",
        )

        lines = [
            "OBJECTIVETREE PREVIEW STATUS",
            "----------------------------",
            f"Message: {message}",
            "",
            "BOUNDARY",
            "--------",
            "Preview only. No ObjectiveTree nodes, ParentOrchestrationUnit, ChildWorkAssignment, RuntimeTask, RuntimeTopology, execution, or map redraw is created here.",
        ]

        if preview is None:
            lines.extend(
                [
                    "",
                    "No ObjectiveTree preview is currently available.",
                    "Click Preview ObjectiveTree Nodes after building/saving a decomposition proposal.",
                ]
            )
            return "\n".join(lines)

        validation = validate_objective_tree_preview(preview)

        lines.extend(
            [
                "",
                "PREVIEW VALIDATION",
                "------------------",
                f"Valid: {validation.is_valid}",
                f"Checks Passed: {validation.checks_passed}",
                f"Checks Failed: {validation.checks_failed}",
                f"Warnings: {validation.warning_flags if validation.warning_flags else 'none'}",
                "",
                format_objective_tree_preview(preview),
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # V4.13.4 OBJECTIVETREE PREVIEW APPLICATION UI SURFACE
    # ============================================================

    def apply_current_objective_tree_preview_to_objective_tree(
        self,
        operator_approval_ref: Optional[str] = None,
    ) -> None:
        """
        V4.13.4 Apply Preview to ObjectiveTree.

        Applies the latest ObjectiveTreePreview to the live ObjectiveTree only
        after explicit operator approval/action.

        Boundary:
        - Creates ObjectiveTree nodes only.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        preview = getattr(self, "latest_objective_tree_preview", None)

        if preview is None:
            self.latest_objective_tree_application_result = None
            self.latest_objective_tree_application_message = (
                "No ObjectiveTree preview is available to apply. Build a preview first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            self.latest_objective_tree_application_result = None
            self.latest_objective_tree_application_message = (
                "No ObjectiveTree state is available. Refresh tree state or create/start an objective first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        approval_ref = str(operator_approval_ref or "").strip()

        if not approval_ref:
            root = getattr(self, "root", None)

            if root is None:
                self.latest_objective_tree_application_message = (
                    "ObjectiveTree preview application cancelled. Operator approval reference is required."
                )
                CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
                return

            approval_ref = simpledialog.askstring(
                "Apply Preview to ObjectiveTree",
                (
                    "This will create ObjectiveTree child nodes from the current preview.\n\n"
                    "It will NOT create parent assignments, RuntimeTasks, RuntimeTopology changes, "
                    "execution, or map redraw.\n\n"
                    "Enter an operator approval reference to continue:"
                ),
                initialvalue=f"operator_apply_{preview.preview_id}",
                parent=root,
            )

        approval_ref = str(approval_ref or "").strip()

        if not approval_ref:
            self.latest_objective_tree_application_message = (
                "ObjectiveTree preview application cancelled. Operator approval reference is required."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        try:
            result = apply_objective_tree_preview_to_tree(
                tree=tree,
                preview=preview,
                operator_approval_ref=approval_ref,
                notes=(
                    "V4.13.4 UI-applied ObjectiveTree preview. "
                    "Created ObjectiveTree nodes only; no parent assignments or runtime work."
                ),
            )
        except Exception as exc:
            self.latest_objective_tree_application_message = (
                f"Failed to apply ObjectiveTree preview: {exc}"
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        self.objective_tree_state = tree
        self.latest_objective_tree_application_result = result
        self.latest_objective_tree_application_message = (
            f"Applied ObjectiveTree preview; created {result.created_node_count} ObjectiveTree nodes."
        )

        self.latest_objective_tree_linkage_result = None
        self.latest_objective_tree_linkage_message = (
            "ObjectiveTree nodes were created. Parent-assignment linkage has not been performed yet."
        )

        append_line = getattr(self, "_append_drawer_line", None)
        if callable(append_line):
            append_line(
                (
                    "[objective-tree] Applied ObjectiveTree preview "
                    f"{result.preview_id}; created_nodes={result.created_node_count}"
                )
            )

        CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )
        if callable(refresh_inspector):
            refresh_inspector()

        refresh_hierarchy = getattr(self, "_refresh_objective_hierarchy_window", None)
        if callable(refresh_hierarchy):
            refresh_hierarchy()

    def _format_decomposition_objective_tree_application_status(self) -> str:
        """
        V4.13.4 application status shown in Decomposition Proposal Review.
        """

        result = getattr(self, "latest_objective_tree_application_result", None)
        message = getattr(
            self,
            "latest_objective_tree_application_message",
            "No ObjectiveTree preview application has been performed yet.",
        )

        lines = [
            "OBJECTIVETREE APPLICATION STATUS",
            "--------------------------------",
            f"Message: {message}",
            "",
            "BOUNDARY",
            "--------",
            "Applies ObjectiveTree preview into ObjectiveTree nodes only. No ParentOrchestrationUnit is created. No ChildWorkAssignment is created. No RuntimeTask is created. No RuntimeTopology mutation occurs. No execution or map redraw occurs.",
        ]

        if result is None:
            lines.extend(
                [
                    "",
                    "No ObjectiveTree preview application result is currently available.",
                    "Click Apply Preview to ObjectiveTree after building a valid preview.",
                ]
            )
            return "\n".join(lines)

        lines.extend(
            [
                "",
                format_objective_tree_preview_application_result(result),
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # V4.13.5 OBJECTIVETREE <-> PARENT ASSIGNMENT LINKAGE UI
    # ============================================================

    def link_current_objective_tree_to_parent_assignments(self) -> None:
        """
        V4.13.5 Link ObjectiveTree to Parent Assignments.

        Links existing ObjectiveTree nodes created from the latest applied
        preview to existing ParentOrchestrationUnit / ChildWorkAssignments
        created from the same decomposition proposal.

        Boundary:
        - Does not create ObjectiveTree nodes.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                "No ObjectiveTree state is available. Apply a preview to ObjectiveTree first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        tree_application_result = getattr(
            self,
            "latest_objective_tree_application_result",
            None,
        )

        if tree_application_result is None:
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                "No ObjectiveTree application result is available. Apply Preview to ObjectiveTree first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        parent_approval_result = getattr(
            self,
            "latest_decomposition_parent_approval_result",
            None,
        )

        if parent_approval_result is None:
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                "No parent-assignment approval result is available. Form Parent Assignments first."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        parent_unit = getattr(self, "parent_orchestration_unit", None)

        if parent_unit is None and getattr(parent_approval_result, "parent_unit", None) is not None:
            parent_unit = parent_approval_result.parent_unit
            self.parent_orchestration_unit = parent_unit

        if parent_unit is None:
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                "Parent approval result exists, but no ParentOrchestrationUnit is available to link."
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        try:
            result = link_parent_orchestration_to_objective_tree(
                tree=tree,
                parent_unit=parent_unit,
                tree_application_result=tree_application_result,
                parent_approval_result=parent_approval_result,
                notes=(
                    "V4.13.5 UI-linked ObjectiveTree nodes to parent assignments. "
                    "Linked existing structures only; no runtime work was created."
                ),
            )
        except Exception as exc:
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                f"Failed to link ObjectiveTree to parent assignments: {exc}"
            )
            CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            return

        self.objective_tree_state = tree
        self.parent_orchestration_unit = parent_unit
        self.latest_objective_tree_linkage_result = result
        self.latest_objective_tree_linkage_message = (
            f"Linked ObjectiveTree to parent assignments; linked children={result.linked_child_count}."
        )

        append_line = getattr(self, "_append_drawer_line", None)
        if callable(append_line):
            append_line(
                (
                    "[objective-tree] Linked ObjectiveTree to parent assignments "
                    f"{result.parent_unit_ref}; linked_children={result.linked_child_count}"
                )
            )

        CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
        CrankshaftUIShell._safe_refresh_objective_tree_main_view(self)
        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )
        if callable(refresh_inspector):
            refresh_inspector()

        refresh_parent = getattr(self, "_refresh_parent_orchestration_window", None)
        if callable(refresh_parent):
            refresh_parent()

        refresh_hierarchy = getattr(self, "_refresh_objective_hierarchy_window", None)
        if callable(refresh_hierarchy):
            refresh_hierarchy()

    def _format_decomposition_objective_tree_linkage_status(self) -> str:
        """
        V4.13.5 linkage status shown in Decomposition Proposal Review.
        """

        result = getattr(self, "latest_objective_tree_linkage_result", None)
        message = getattr(
            self,
            "latest_objective_tree_linkage_message",
            "No ObjectiveTree / ParentOrchestration linkage has been performed yet.",
        )

        lines = [
            "OBJECTIVETREE / PARENT ASSIGNMENT LINKAGE STATUS",
            "------------------------------------------------",
            f"Message: {message}",
            "",
            "BOUNDARY",
            "--------",
            "Links existing ObjectiveTree nodes to existing ParentOrchestration child assignments only. No ObjectiveTree nodes are created. No ParentOrchestrationUnit is created. No ChildWorkAssignment is created. No RuntimeTask is created. No RuntimeTopology mutation occurs. No execution or map redraw occurs.",
        ]

        if result is None:
            lines.extend(
                [
                    "",
                    "No ObjectiveTree / ParentOrchestration linkage result is currently available.",
                    "Expected order:",
                    "1. Preview ObjectiveTree Nodes.",
                    "2. Apply Preview to ObjectiveTree.",
                    "3. Form Parent Assignments.",
                    "4. Link ObjectiveTree to Parent Assignments.",
                ]
            )
            return "\n".join(lines)

        lines.extend(
            [
                "",
                format_objective_tree_orchestration_linkage_result(result),
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # V5.8.2 SELECTED CHILD OUTPUT GENERATION PATH
    # ============================================================

    def _get_child_output_generation_provider(self):
        """
        V5.8.2 provider resolver.

        Prefer a dedicated child-output provider when configured. Fall back to
        the existing AI decomposition response provider because it already uses
        the same provider(prompt, schema) callable shape in current UI wiring.

        Boundary:
        - resolver only
        - does not call provider by itself
        - does not mutate ObjectiveTree
        """

        provider = getattr(self, "child_output_generation_provider", None)

        if callable(provider):
            return provider, "child_output_generation_provider"

        fallback_provider = getattr(self, "ai_decomposition_response_provider", None)

        if callable(fallback_provider):
            return fallback_provider, "ai_decomposition_response_provider"

        return None, "none"


    def _extract_json_payload_from_provider_text(self, raw_text: str) -> dict:
        """
        V5.8.2 small JSON extractor for provider output.

        Accepts direct JSON or fenced JSON. Raises ValueError if no object can
        be parsed.
        """

        text = str(raw_text or "").strip()

        if not text:
            raise ValueError("Provider returned empty child output text.")

        if text.startswith("```"):
            lines = text.splitlines()

            if lines and lines[0].strip().startswith("```"):
                lines = lines[1:]

            if lines and lines[-1].strip().startswith("```"):
                lines = lines[:-1]

            text = "\n".join(lines).strip()

        try:
            parsed = json.loads(text)

            if isinstance(parsed, dict):
                return parsed

        except json.JSONDecodeError:
            pass

        start = text.find("{")
        end = text.rfind("}")

        if start >= 0 and end > start:
            parsed = json.loads(text[start : end + 1])

            if isinstance(parsed, dict):
                return parsed

        raise ValueError("Provider output did not contain a valid JSON object.")


    def _child_output_generation_schema(self) -> dict:
        """
        V5.8.2 expected provider response shape.

        Provider should return JSON matching this shape.
        """

        return {
            "type": "object",
            "properties": {
                "objective_answered": {"type": "string"},
                "generated_content": {"type": "string"},
                "parent_ready_summary": {"type": "string"},
                "key_decisions": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "assumptions": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "open_questions": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "conflicts_or_risks": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "reusable_context": {
                    "type": "array",
                    "items": {"type": "string"},
                },
            },
            "required": [
                "objective_answered",
                "generated_content",
                "parent_ready_summary",
                "key_decisions",
                "assumptions",
                "open_questions",
                "conflicts_or_risks",
                "reusable_context",
            ],
        }


    def _build_child_output_generation_prompt(
        self,
        *,
        tree,
        child_node,
        parent_node,
    ) -> str:
        """
        V5.9.1 / V5.9.2 context-grounded child-output generation prompt.

        V5.9.1:
        - builds a compact prompt context containing root, parent, selected
          child, lineage, siblings, and accepted sibling context.

        V5.9.2:
        - formats role-aware generation guidance so child output is useful to
          the parent/workstream instead of generic standalone prose.

        Boundary:
        - does not call provider
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not synthesize parent output
        """

        context = build_child_output_prompt_context(
            tree=tree,
            child_node=child_node,
            parent_node=parent_node,
        )

        self.latest_child_output_prompt_context = context

        return format_child_output_generation_prompt_from_context(context)


    def _build_child_output_source_from_provider_payload(
        self,
        *,
        payload: dict,
        child_node,
        parent_node,
        provider_name: str,
    ) -> ChildOutputSource:
        """
        V5.8.2 convert provider JSON payload into ChildOutputSource.

        The result is generated/unaccepted. V5.8.3 will add review/acceptance.
        """

        return build_child_output_source_from_generated_content(
            child_objective_node_id=child_node.objective_node_id,
            parent_objective_node_id=parent_node.objective_node_id,
            child_label=child_node.label,
            child_structural_role=(
                "child_objective"
                if getattr(child_node, "depth", 0) >= 2
                else "workstream_child"
            ),
            objective_answered=payload.get("objective_answered", ""),
            generated_content=payload.get("generated_content", ""),
            parent_ready_summary=payload.get("parent_ready_summary", ""),
            key_decisions=payload.get("key_decisions", []),
            assumptions=payload.get("assumptions", []),
            open_questions=payload.get("open_questions", []),
            conflicts_or_risks=payload.get("conflicts_or_risks", []),
            reusable_context=payload.get("reusable_context", []),
            provider_name=provider_name,
            provider_run_ref=payload.get(
                "provider_run_ref",
                f"v5_8_2_provider_run_{child_node.objective_node_id}",
            ),
            generation_prompt_ref=payload.get(
                "generation_prompt_ref",
                f"v5_8_2_prompt_{child_node.objective_node_id}",
            ),
            acceptance_status=CHILD_OUTPUT_ACCEPTANCE_STATUS_GENERATED,
            metadata={
                "v5_8_2_generation_path": True,
                "source": "selected_child_provider_generation",
                "provider_payload_keys": sorted(payload.keys()),
                "child_output_source_contract_version": (
                    CHILD_OUTPUT_SOURCE_CONTRACT_VERSION
                ),
            },
        )


    def generate_child_output_for_selected_objective_node(self) -> None:
        """
        V5.8.2 generate real child output for the selected ObjectiveTree node.

        Generation only:
        - requires a configured provider
        - selected node must have an immediate parent
        - stores latest ChildOutputSource in UI state
        - does not accept output
        - does not write upward source metadata
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_child_output_source = None
            self.latest_child_output_generation_message = (
                "Cannot generate child output: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            self.latest_child_output_source = None
            self.latest_child_output_generation_message = (
                "Cannot generate child output: no selected ObjectiveTree node."
            )
            return

        if selected_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_child_output_source = None
            self.latest_child_output_generation_message = (
                "Cannot generate child output: selected ObjectiveTree node is missing."
            )
            return

        child_node = tree.get_node(selected_id)
        parent_id = getattr(child_node, "parent_objective_node_id", None)

        if not parent_id:
            self.latest_child_output_source = None
            self.latest_child_output_generation_message = (
                "Cannot generate child output: selected node is the root and has no parent/workstream."
            )
            return

        if parent_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_child_output_source = None
            self.latest_child_output_generation_message = (
                "Cannot generate child output: selected node parent is missing."
            )
            return

        provider, provider_name = CrankshaftUIShell._get_child_output_generation_provider(
            self
        )

        if provider is None:
            self.latest_child_output_source = None
            self.latest_child_output_generation_raw_text = ""
            self.latest_child_output_generation_message = (
                "Cannot generate child output: no child-output provider is configured."
            )
            return

        parent_node = tree.get_node(parent_id)
        prompt = CrankshaftUIShell._build_child_output_generation_prompt(
            self,
            tree=tree,
            child_node=child_node,
            parent_node=parent_node,
        )
        schema = CrankshaftUIShell._child_output_generation_schema(self)

        try:
            raw_text = provider(prompt, schema)
            self.latest_child_output_generation_raw_text = str(raw_text or "")

            payload = CrankshaftUIShell._extract_json_payload_from_provider_text(
                self,
                self.latest_child_output_generation_raw_text,
            )

            source = CrankshaftUIShell._build_child_output_source_from_provider_payload(
                self,
                payload=payload,
                child_node=child_node,
                parent_node=parent_node,
                provider_name=provider_name,
            )

            validation = validate_child_output_source(source)
            quality_result = validate_child_output_quality(
                source,
                prompt_context=getattr(
                    self,
                    "latest_child_output_prompt_context",
                    None,
                ),
            )
            source = child_output_source_with_quality_validation_metadata(
                source,
                quality_result,
            )

            self.latest_child_output_source = source
            self.latest_child_output_quality_validation_result = quality_result
            self.latest_child_output_quality_validation_message = (
                f"V5.9.3 child output quality validation for {child_node.label}: "
                f"acceptable={quality_result.acceptable_for_operator_review}; "
                f"warnings={quality_result.warning_flags or 'none'}; "
                f"blocking={quality_result.blocking_flags or 'none'}."
            )
            self.latest_child_output_generation_message = (
                f"Generated V5.8.2 child output for {child_node.label}. "
                f"V5.9 quality validation applied. "
                f"valid={validation.is_valid}; "
                f"warnings={validation.warning_flags or 'none'}; "
                f"blocking={validation.blocking_flags or 'none'}; "
                f"quality_acceptable={quality_result.acceptable_for_operator_review}."
            )

        except Exception as exc:
            self.latest_child_output_source = None
            self.latest_child_output_quality_validation_result = None
            self.latest_child_output_quality_validation_message = (
                "No child output quality validation was performed because generation failed."
            )
            self.latest_child_output_generation_message = (
                f"Child output generation failed for {child_node.label}: {exc}"
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_generation_message)


    def _main_workflow_generate_child_output_for_selected_node(self) -> bool:
        """
        V5.8.2 Workflow entry point for selected-node child output generation.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.generate_child_output_for_selected_objective_node(self)

            source = getattr(self, "latest_child_output_source", None)
            message = getattr(
                self,
                "latest_child_output_generation_message",
                "Child output generation failed.",
            )

            status_var = getattr(self, "status_var", None)

            if source is None:
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Child output generated.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Child output generated.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Child output generation failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Child output generation failed: {exc}")

            return False


    def _format_latest_child_output_generation_status(self) -> str:
        """
        V5.8.2 / V5.9.3 / V5.9.4 compact generated child-output status.

        Display-only.
        """

        source = getattr(self, "latest_child_output_source", None)
        message = getattr(
            self,
            "latest_child_output_generation_message",
            "No child output has been generated yet.",
        )

        if source is None:
            return "\n".join(
                [
                    "CHILD OUTPUT GENERATION STATUS",
                    "------------------------------",
                    message,
                    "",
                    CrankshaftUIShell._format_latest_child_output_quality_validation_status(
                        self
                    ),
                    "",
                    CrankshaftUIShell._format_child_output_regeneration_status(
                        self
                    ),
                ]
            )

        return "\n".join(
            [
                "CHILD OUTPUT GENERATION STATUS",
                "------------------------------",
                message,
                "",
                format_child_output_source_summary(source),
                "",
                CrankshaftUIShell._format_latest_child_output_quality_validation_status(
                    self
                ),
                "",
                CrankshaftUIShell._format_child_output_regeneration_status(
                    self
                ),
            ]
        )
    
    def _format_latest_child_output_quality_validation_status(self) -> str:
        """
        V5.9.3 compact child-output quality validation status.

        Display only.
        """

        result = getattr(
            self,
            "latest_child_output_quality_validation_result",
            None,
        )
        message = getattr(
            self,
            "latest_child_output_quality_validation_message",
            "No child output quality validation has been performed yet.",
        )

        if result is None:
            return "\n".join(
                [
                    "CHILD OUTPUT QUALITY VALIDATION STATUS",
                    "--------------------------------------",
                    message,
                ]
            )

        return "\n".join(
            [
                "CHILD OUTPUT QUALITY VALIDATION STATUS",
                "--------------------------------------",
                message,
                "",
                format_child_output_quality_validation_result(result),
            ]
        )
    
    def set_child_output_regeneration_operator_notes(self, notes: str) -> None:
        """
        V5.9.4 store operator notes for selected child output regeneration.

        Notes only:
        - does not regenerate by itself
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        cleaned_notes = str(notes or "").strip()
        self.latest_child_output_regeneration_operator_notes = cleaned_notes

        if cleaned_notes:
            self.latest_child_output_regeneration_message = (
                "Operator regeneration notes set for selected child output."
            )
        else:
            self.latest_child_output_regeneration_message = (
                "Operator regeneration notes cleared."
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_regeneration_message)

        CrankshaftUIShell._refresh_child_output_review_surfaces(self)


    def _main_workflow_set_child_output_regeneration_notes(self) -> bool:
        """
        V5.9.4 prompt operator for regeneration notes.

        SimpleNamespace-safe in tests: tests should call
        set_child_output_regeneration_operator_notes directly.
        """

        try:
            current_notes = getattr(
                self,
                "latest_child_output_regeneration_operator_notes",
                "",
            )

            notes = simpledialog.askstring(
                "Child Output Regeneration Notes",
                (
                    "Enter operator notes for regenerating the selected child output.\n\n"
                    "Example: Make the protagonist older, darker, and more connected to the antagonist."
                ),
                initialvalue=current_notes,
                parent=getattr(self, "root", None),
            )

            if notes is None:
                return False

            CrankshaftUIShell.set_child_output_regeneration_operator_notes(
                self,
                notes,
            )

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Child output regeneration notes updated.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Failed to set regeneration notes: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Failed to set regeneration notes: {exc}")

            return False


    def regenerate_child_output_for_selected_objective_node_with_operator_notes(
        self,
    ) -> None:
        """
        V5.9.4 regenerate selected child output using operator notes.

        Regeneration only:
        - requires selected non-root ObjectiveTree node
        - requires configured child-output provider
        - preserves selected node, parent, lineage, and prompt context
        - regenerated output remains generated/unaccepted
        - does not write upward-source metadata
        - does not mutate ObjectiveTree shape
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        operator_notes = str(
            getattr(
                self,
                "latest_child_output_regeneration_operator_notes",
                "",
            )
            or ""
        ).strip()

        if not operator_notes:
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: no operator regeneration notes are set."
            )
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: no selected ObjectiveTree node."
            )
            return

        if selected_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: selected ObjectiveTree node is missing."
            )
            return

        child_node = tree.get_node(selected_id)
        parent_id = getattr(child_node, "parent_objective_node_id", None)

        if not parent_id:
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: selected node is the root and has no parent/workstream."
            )
            return

        if parent_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: selected node parent is missing."
            )
            return

        provider, provider_name = CrankshaftUIShell._get_child_output_generation_provider(
            self
        )

        if provider is None:
            self.latest_child_output_source = None
            self.latest_child_output_generation_raw_text = ""
            self.latest_child_output_regeneration_message = (
                "Cannot regenerate child output: no child-output provider is configured."
            )
            return

        parent_node = tree.get_node(parent_id)
        previous_source = getattr(self, "latest_child_output_source", None)
        previous_source_id = (
            getattr(previous_source, "source_id", "")
            if previous_source is not None
            else ""
        )

        context = build_child_output_prompt_context(
            tree=tree,
            child_node=child_node,
            parent_node=parent_node,
        )
        self.latest_child_output_prompt_context = context

        prompt = format_child_output_regeneration_prompt_from_context(
            context,
            operator_notes=operator_notes,
            previous_source=previous_source,
        )
        schema = CrankshaftUIShell._child_output_generation_schema(self)

        try:
            raw_text = provider(prompt, schema)
            self.latest_child_output_generation_raw_text = str(raw_text or "")

            payload = CrankshaftUIShell._extract_json_payload_from_provider_text(
                self,
                self.latest_child_output_generation_raw_text,
            )

            source = CrankshaftUIShell._build_child_output_source_from_provider_payload(
                self,
                payload=payload,
                child_node=child_node,
                parent_node=parent_node,
                provider_name=provider_name,
            )

            quality_result = validate_child_output_quality(
                source,
                prompt_context=context,
            )
            source = child_output_source_with_quality_validation_metadata(
                source,
                quality_result,
            )

            regeneration_index = int(
                getattr(self, "latest_child_output_regeneration_count", 0) or 0
            ) + 1

            source = child_output_source_with_regeneration_metadata(
                source,
                operator_notes=operator_notes,
                previous_source_id=previous_source_id,
                regeneration_index=regeneration_index,
            )

            validation = validate_child_output_source(source)

            self.latest_child_output_source = source
            self.latest_child_output_quality_validation_result = quality_result
            self.latest_child_output_quality_validation_message = (
                f"V5.9.3 child output quality validation for {child_node.label}: "
                f"acceptable={quality_result.acceptable_for_operator_review}; "
                f"warnings={quality_result.warning_flags or 'none'}; "
                f"blocking={quality_result.blocking_flags or 'none'}."
            )
            self.latest_child_output_regeneration_count = regeneration_index
            self.latest_child_output_regeneration_message = (
                f"Regenerated V5.9.4 child output for {child_node.label}. "
                f"previous_source={previous_source_id or 'none'}; "
                f"valid={validation.is_valid}; "
                f"quality_acceptable={quality_result.acceptable_for_operator_review}; "
                "output remains unaccepted until operator acceptance."
            )
            self.latest_child_output_generation_message = (
                f"Generated V5.8.2 child output for {child_node.label}. "
                f"V5.9.4 regeneration with operator notes applied. "
                f"valid={validation.is_valid}; "
                f"warnings={validation.warning_flags or 'none'}; "
                f"blocking={validation.blocking_flags or 'none'}; "
                f"quality_acceptable={quality_result.acceptable_for_operator_review}."
            )

            # New regenerated output is unaccepted, so any latest bridge result
            # belongs to older accepted output and should not be presented as
            # applying to this new generated source.
            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = (
                "Regenerated child output is not written upward yet. Accept it first, then write upward source."
            )
            self.latest_child_output_review_message = (
                "Regenerated child output is awaiting operator review and acceptance."
            )

        except Exception as exc:
            self.latest_child_output_source = None
            self.latest_child_output_quality_validation_result = None
            self.latest_child_output_quality_validation_message = (
                "No child output quality validation was performed because regeneration failed."
            )
            self.latest_child_output_regeneration_message = (
                f"Child output regeneration failed for {child_node.label}: {exc}"
            )
            self.latest_child_output_generation_message = (
                self.latest_child_output_regeneration_message
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_regeneration_message)

        CrankshaftUIShell._refresh_child_output_review_surfaces(self)


    def _main_workflow_regenerate_child_output_with_operator_notes(self) -> bool:
        """
        V5.9.4 Workflow entry point for regeneration with operator notes.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.regenerate_child_output_for_selected_objective_node_with_operator_notes(
                self
            )

            source = getattr(self, "latest_child_output_source", None)
            message = getattr(
                self,
                "latest_child_output_regeneration_message",
                "Child output regeneration failed.",
            )

            status_var = getattr(self, "status_var", None)

            if source is None or not message.startswith("Regenerated V5.9.4"):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Child output regenerated.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Child output regenerated.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Child output regeneration failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Child output regeneration failed: {exc}")

            return False


    def _format_child_output_regeneration_status(self) -> str:
        """
        V5.9.4 compact regeneration status.

        Display only.
        """

        notes = str(
            getattr(
                self,
                "latest_child_output_regeneration_operator_notes",
                "",
            )
            or ""
        ).strip()
        message = getattr(
            self,
            "latest_child_output_regeneration_message",
            "No child output regeneration has been requested yet.",
        )
        source = getattr(self, "latest_child_output_source", None)

        lines = [
            "CHILD OUTPUT REGENERATION STATUS",
            "--------------------------------",
            message,
            "",
            "Operator Notes:",
            notes or "(none)",
            "",
            format_child_output_regeneration_metadata(source),
        ]
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_review_item_regeneration_feedback_status(
                    self
                ),
            ]
        )
        return "\n".join(lines)

    def load_review_feedback_for_selected_child_regeneration(self) -> None:
        """
        V5.9.6 convert a matching revision-requested review item into regeneration notes.

        Bridge only:
        - requires a captured review result
        - requires selected child node
        - finds first revision_requested review item matching selected child label
        - writes operator regeneration notes into V5.9.4 state
        - does not regenerate automatically
        - does not accept output
        - does not write upward-source metadata
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if result is None:
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = (
                "Cannot load review feedback: no parent synthesis review capture result is available."
            )
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = (
                "Cannot load review feedback: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id or selected_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = (
                "Cannot load review feedback: no selected child ObjectiveTree node is available."
            )
            return

        selected_node = tree.get_node(selected_id)

        if not getattr(selected_node, "parent_objective_node_id", None):
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = (
                "Cannot load review feedback: selected node is the root. Select the child node that should be regenerated."
            )
            return

        selected_label = getattr(selected_node, "label", "") or selected_id

        item = first_revision_requested_review_item_for_child(
            result,
            child_label=selected_label,
        )

        if item is None:
            self.latest_review_item_regeneration_feedback = None
            self.latest_review_item_regeneration_feedback_message = (
                f"Cannot load review feedback: no revision-requested review item targets selected child {selected_label}."
            )
            return

        feedback = build_regeneration_feedback_from_review_item(
            item,
            target_child_label=selected_label,
            operator_bridge_ref=f"operator_review_to_regeneration_{item.review_item_id}",
        )

        self.latest_review_item_regeneration_feedback = feedback

        if feedback.blocking_flags:
            self.latest_review_item_regeneration_feedback_message = (
                "Cannot load review feedback: "
                f"{feedback.blocking_flags}."
            )
            return

        self.latest_child_output_regeneration_operator_notes = (
            feedback.regeneration_notes
        )
        self.latest_child_output_regeneration_message = (
            f"Loaded review item {feedback.review_item_id} as regeneration notes "
            f"for selected child {selected_label}. Regeneration has not run yet."
        )
        self.latest_review_item_regeneration_feedback_message = (
            f"Loaded review item {feedback.review_item_id} as targeted regeneration feedback for {selected_label}."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_review_item_regeneration_feedback_message)

        try:
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)
        except Exception as exc:
            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(
                    f"[ui refresh skipped] child output review surface was stale: {exc}"
                )

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            try:
                refresh_preview()
            except Exception as exc:
                append_line = getattr(self, "_append_drawer_line", None)

                if callable(append_line):
                    append_line(
                        f"[ui refresh skipped] parent synthesis preview surface was stale: {exc}"
                    )


    def _main_workflow_load_review_feedback_for_selected_child_regeneration(
        self,
    ) -> bool:
        """
        V5.9.6 Workflow entry point for review-to-regeneration feedback.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.load_review_feedback_for_selected_child_regeneration(
                self
            )

            feedback = getattr(
                self,
                "latest_review_item_regeneration_feedback",
                None,
            )
            message = getattr(
                self,
                "latest_review_item_regeneration_feedback_message",
                "Review feedback load failed.",
            )

            status_var = getattr(self, "status_var", None)

            if feedback is None or getattr(feedback, "blocking_flags", []):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Review feedback loaded for regeneration.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Review feedback loaded for regeneration.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Review feedback load failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Review feedback load failed: {exc}")

            return False


    def _format_review_item_regeneration_feedback_status(self) -> str:
        """
        V5.9.6 compact review-to-regeneration feedback status.

        Display only.
        """

        message = getattr(
            self,
            "latest_review_item_regeneration_feedback_message",
            "No review item has been converted into child-output regeneration feedback yet.",
        )
        feedback = getattr(
            self,
            "latest_review_item_regeneration_feedback",
            None,
        )

        return "\n".join(
            [
                "REVIEW → REGENERATION FEEDBACK STATUS",
                "-------------------------------------",
                message,
                "",
                format_parent_synthesis_review_item_regeneration_feedback(
                    feedback
                ),
            ]
        )

    def _refresh_child_output_review_surfaces(self) -> None:
        """
        V5.8.3 refresh review-related display surfaces when available.

        SimpleNamespace-safe for focused tests.
        """

        refresh_review = getattr(self, "refresh_child_output_review_window", None)

        if callable(refresh_review):
            refresh_review()

        if getattr(self, "objective_tree_selected_detail_text", None) is not None:
            CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)

        if getattr(self, "objective_tree_workflow_state_text", None) is not None:
            CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)


    def accept_latest_child_output_for_upward_synthesis(self) -> None:
        """
        V5.8.3 accept latest generated child output.

        Acceptance only:
        - updates latest_child_output_source in UI state
        - does not write ObjectiveTree metadata
        - does not write UPWARD_OUTPUT_SOURCE_METADATA_KEY
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        source = getattr(self, "latest_child_output_source", None)

        if source is None:
            self.latest_child_output_review_message = (
                "Cannot accept child output: no generated child output is available."
            )
            return

        quality_result = getattr(
            self,
            "latest_child_output_quality_validation_result",
            None,
        )

        if (
            quality_result is None
            or getattr(quality_result, "source_id", "") != source.source_id
        ):
            quality_result = validate_child_output_quality(
                source,
                prompt_context=getattr(
                    self,
                    "latest_child_output_prompt_context",
                    None,
                ),
            )
            source = child_output_source_with_quality_validation_metadata(
                source,
                quality_result,
            )
            self.latest_child_output_source = source
            self.latest_child_output_quality_validation_result = quality_result
            self.latest_child_output_quality_validation_message = (
                f"V5.9.3 child output quality validation for {source.child_label}: "
                f"acceptable={quality_result.acceptable_for_operator_review}; "
                f"warnings={quality_result.warning_flags or 'none'}; "
                f"blocking={quality_result.blocking_flags or 'none'}."
            )

        if quality_result.blocking_flags:
            self.latest_child_output_review_message = (
                "Cannot accept child output: quality validation has blocking issues: "
                f"{quality_result.blocking_flags}."
            )
            CrankshaftUIShell._refresh_child_output_review_surfaces(self)
            return

        try:
            accepted_source = accept_child_output_source_for_upward_synthesis(
                source,
                operator_acceptance_ref=f"operator_acceptance_{source.source_id}",
                metadata={
                    "v5_8_3_ui_acceptance": True,
                    "selected_child_label": source.child_label,
                },
            )
        except Exception as exc:
            self.latest_child_output_review_message = (
                f"Cannot accept child output: {exc}"
            )
            return

        validation = validate_child_output_source(accepted_source)

        self.latest_child_output_source = accepted_source
        self.latest_child_output_review_message = (
            f"Accepted V5.8.3 child output for {accepted_source.child_label}. "
            f"synthesis_ready={validation.is_valid and not validation.blocking_flags}; "
            f"warnings={validation.warning_flags or 'none'}; "
            f"blocking={validation.blocking_flags or 'none'}."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_review_message)

        CrankshaftUIShell._refresh_child_output_review_surfaces(self)


    def reject_latest_child_output_for_upward_synthesis(self) -> None:
        """
        V5.8.3 reject latest generated child output.

        Rejection only:
        - updates latest_child_output_source in UI state
        - does not write ObjectiveTree metadata
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        source = getattr(self, "latest_child_output_source", None)

        if source is None:
            self.latest_child_output_review_message = (
                "Cannot reject child output: no generated child output is available."
            )
            return

        try:
            rejected_source = reject_child_output_source_for_upward_synthesis(
                source,
                operator_rejection_ref=f"operator_rejection_{source.source_id}",
                rejection_reason="Operator rejected generated child output in V5.8.3 review UI.",
                metadata={
                    "v5_8_3_ui_rejection": True,
                    "selected_child_label": source.child_label,
                },
            )
        except Exception as exc:
            self.latest_child_output_review_message = (
                f"Cannot reject child output: {exc}"
            )
            return

        validation = validate_child_output_source(rejected_source)

        self.latest_child_output_source = rejected_source
        self.latest_child_output_review_message = (
            f"Rejected V5.8.3 child output for {rejected_source.child_label}. "
            f"synthesis_ready=False; "
            f"warnings={validation.warning_flags or 'none'}; "
            f"blocking={validation.blocking_flags or 'none'}."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_child_output_review_message)

        CrankshaftUIShell._refresh_child_output_review_surfaces(self)


    def _main_workflow_accept_child_output_for_upward_synthesis(self) -> bool:
        """
        V5.8.3 Workflow entry point for accepting latest child output.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.accept_latest_child_output_for_upward_synthesis(self)

            source = getattr(self, "latest_child_output_source", None)
            message = getattr(
                self,
                "latest_child_output_review_message",
                "Child output acceptance failed.",
            )

            status_var = getattr(self, "status_var", None)

            if (
                source is None
                or getattr(source, "acceptance_status", "")
                != CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
            ):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Child output accepted.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Child output accepted.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Child output acceptance failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Child output acceptance failed: {exc}")

            return False


    def _main_workflow_reject_child_output_for_upward_synthesis(self) -> bool:
        """
        V5.8.3 Workflow entry point for rejecting latest child output.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.reject_latest_child_output_for_upward_synthesis(self)

            source = getattr(self, "latest_child_output_source", None)
            message = getattr(
                self,
                "latest_child_output_review_message",
                "Child output rejection failed.",
            )

            status_var = getattr(self, "status_var", None)

            if (
                source is None
                or getattr(source, "acceptance_status", "")
                != CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED
            ):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Child output rejected.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Child output rejected.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Child output rejection failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Child output rejection failed: {exc}")

            return False


    def _format_child_output_review_window_content(self) -> str:
        source = getattr(self, "latest_child_output_source", None)
        generation_message = getattr(
            self,
            "latest_child_output_generation_message",
            "No child output has been generated yet.",
        )
        review_message = getattr(
            self,
            "latest_child_output_review_message",
            "No child output has been reviewed yet.",
        )

        lines = [
            "PROJECT CRANKSHAFT — CHILD OUTPUT REVIEW",
            "========================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "V5.8.3 Child Output Review / Acceptance UI.",
            "Review generated child output before it becomes eligible as an upward synthesis source.",
            "",
            "BOUNDARY",
            "--------",
            "- Review only.",
            "- Does not write upward source metadata yet.",
            "- Does not mutate ObjectiveTree.",
            "- Does not create RuntimeTasks.",
            "- Does not mutate RuntimeTopology.",
            "",
            "GENERATION MESSAGE",
            "------------------",
            generation_message,
            "",
            "REVIEW MESSAGE",
            "--------------",
            review_message,
            "",
        ]

        if source is None:
            lines.extend(
                [
                    "NO CHILD OUTPUT GENERATED YET",
                    "-----------------------------",
                    "Select a child objective and use Generate Child Output first.",
                ]
            )
            return "\n".join(lines)

        if source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED:
            status_label = "ACCEPTED FOR UPWARD SYNTHESIS"
        elif source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_REJECTED:
            status_label = "REJECTED — NOT SYNTHESIS READY"
        else:
            status_label = "GENERATED — AWAITING OPERATOR ACCEPTANCE"

        validation = validate_child_output_source(source)

        bridge_result = getattr(
            self,
            "latest_child_output_upward_source_bridge_result",
            None,
        )
        bridge_message = getattr(
            self,
            "latest_child_output_upward_source_bridge_message",
            "No accepted child output has been bridged into upward-source metadata yet.",
        )

        lines.extend(
            [
                "REVIEW STATUS",
                "-------------",
                status_label,
                f"Acceptance Status: {source.acceptance_status}",
                f"Synthesis Ready: {validation.is_valid and source.acceptance_status == CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED}",
                f"Warnings: {validation.warning_flags or 'none'}",
                f"Blocking: {validation.blocking_flags or 'none'}",
                "",
                format_child_output_source_summary(source),
                "",
                CrankshaftUIShell._format_latest_child_output_quality_validation_status(
                    self
                ),
                "",
                CrankshaftUIShell._format_child_output_regeneration_status(
                    self
                ),
                "",
                "UPWARD SOURCE BRIDGE",
                "--------------------",
                bridge_message,
            ]
        )

        if bridge_result is not None:
            lines.extend(
                [
                    "",
                    format_child_output_upward_source_bridge_result(bridge_result),
                ]
            )

        return "\n".join(lines)


    def open_child_output_review_window(self) -> None:
        """
        V5.8.3 child output review window.

        Opens an operator review surface for the latest generated child output.
        """

        window = getattr(self, "child_output_review_window", None)

        if window is not None and window.winfo_exists():
            window.lift()
            CrankshaftUIShell.refresh_child_output_review_window(self)
            return

        window = tk.Toplevel(self.root)
        window.title("Child Output Review")
        window.geometry("980x720")
        window.configure(bg=self.colors["bg_panel"])

        self.child_output_review_window = window

        frame = ttk.Frame(window, style="Dark.TFrame", padding=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        button_frame.columnconfigure(5, weight=1)

        ttk.Button(
            button_frame,
            text="Generate / Regenerate",
            command=lambda: (
                self._main_workflow_generate_child_output_for_selected_node(),
                self.refresh_child_output_review_window(),
            ),
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Accept Output",
            command=self._main_workflow_accept_child_output_for_upward_synthesis,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Reject Output",
            command=self._main_workflow_reject_child_output_for_upward_synthesis,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Write Upward Source",
            command=self._main_workflow_write_accepted_child_output_upward_source,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Refresh Review",
            command=self.refresh_child_output_review_window,
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Add Regen Note",
            command=self._main_workflow_set_child_output_regeneration_notes,
            style="Dark.TButton",
        ).grid(row=1, column=0, padx=(0, 6), pady=(4, 0), sticky="w")

        ttk.Button(
            button_frame,
            text="Regenerate Output",
            command=self._main_workflow_regenerate_child_output_with_operator_notes,
            style="Dark.TButton",
        ).grid(row=1, column=1, padx=(0, 6), pady=(4, 0), sticky="w")

        ttk.Label(
            button_frame,
            text=(
                "Acceptance marks generated child output eligible for upward synthesis. "
                "V5.8.4 will write accepted output into upward-source metadata."
            ),
            style="Dark.TLabel",
            wraplength=560,
        ).grid(row=0, column=5, sticky="e")

        text = self._make_text_widget(frame, height=28)
        text.grid(row=1, column=0, sticky="nsew")

        self.child_output_review_text = text

        CrankshaftUIShell.refresh_child_output_review_window(self)


    def refresh_child_output_review_window(self) -> None:
        text = getattr(self, "child_output_review_text", None)

        if text is None:
            return

        text.configure(state="normal")
        text.delete("1.0", "end")
        text.insert(
            "1.0",
            CrankshaftUIShell._format_child_output_review_window_content(self),
        )
        text.configure(state="disabled")


    def write_latest_accepted_child_output_to_upward_source_metadata(self) -> None:
        """
        V5.8.4 bridge latest accepted child output into upward-source metadata.

        Bridge only:
        - requires latest_child_output_source to be accepted
        - requires selected node to match the child output source
        - writes to selected child ObjectiveTreeNode.metadata
        - writes UPWARD_OUTPUT_SOURCE_METADATA_KEY for V5.7 synthesis reader
        - does not synthesize parent output
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not create ObjectiveTree nodes
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = (
                "Cannot write upward source: no ObjectiveTree is available."
            )
            return

        source = getattr(self, "latest_child_output_source", None)

        if source is None:
            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = (
                "Cannot write upward source: no child output source is available."
            )
            return

        if (
            getattr(source, "acceptance_status", "")
            != CHILD_OUTPUT_ACCEPTANCE_STATUS_ACCEPTED
        ):
            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = (
                "Cannot write upward source: child output has not been accepted."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = source.child_objective_node_id

        if selected_id != source.child_objective_node_id:
            self.latest_child_output_upward_source_bridge_result = None
            self.latest_child_output_upward_source_bridge_message = (
                "Cannot write upward source: selected node does not match latest child output."
            )
            return

        result = write_child_output_source_to_upward_source_metadata(
            tree=tree,
            child_objective_node_id=selected_id,
            source=source,
            operator_bridge_ref=f"operator_bridge_{source.source_id}",
            notes="V5.8.4 accepted child output bridged for upward synthesis.",
        )

        self.latest_child_output_upward_source_bridge_result = result
        self.latest_child_output_upward_source_bridge_message = result.message

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)

        CrankshaftUIShell._refresh_child_output_review_surfaces(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_write_accepted_child_output_upward_source(self) -> bool:
        """
        V5.8.4 Workflow entry point for accepted-output upward source bridge.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.write_latest_accepted_child_output_to_upward_source_metadata(
                self
            )

            result = getattr(
                self,
                "latest_child_output_upward_source_bridge_result",
                None,
            )
            message = getattr(
                self,
                "latest_child_output_upward_source_bridge_message",
                "Accepted child output upward-source bridge failed.",
            )

            status_var = getattr(self, "status_var", None)

            if result is None or not getattr(result, "bridged", False):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Accepted child output written as upward source.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Accepted child output written as upward source.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Accepted child output upward-source bridge failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Accepted child output upward-source bridge failed: {exc}")

            return False


    def _format_child_output_upward_source_bridge_status(self) -> str:
        """
        V5.8.4 compact upward-source bridge status.

        Display only.
        """

        result = getattr(
            self,
            "latest_child_output_upward_source_bridge_result",
            None,
        )
        message = getattr(
            self,
            "latest_child_output_upward_source_bridge_message",
            "No accepted child output has been bridged into upward-source metadata yet.",
        )

        if result is None:
            return "\n".join(
                [
                    "CHILD OUTPUT UPWARD SOURCE BRIDGE STATUS",
                    "----------------------------------------",
                    message,
                ]
            )

        return "\n".join(
            [
                "CHILD OUTPUT UPWARD SOURCE BRIDGE STATUS",
                "----------------------------------------",
                message,
                "",
                format_child_output_upward_source_bridge_result(result),
            ]
        )


    def evaluate_parent_synthesis_readiness_for_selected_node(self) -> None:
        """
        V5.8.5 evaluate selected parent/workstream synthesis readiness.

        Ready means every immediate child has accepted child output bridged into
        UPWARD_OUTPUT_SOURCE_METADATA_KEY.

        Evaluation only:
        - does not synthesize parent output
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not create ObjectiveTree nodes
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_parent_synthesis_readiness_result = None
            self.latest_parent_synthesis_readiness_message = (
                "Cannot evaluate parent synthesis readiness: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = getattr(tree, "root_objective_node_id", "") or ""

        if not selected_id:
            self.latest_parent_synthesis_readiness_result = None
            self.latest_parent_synthesis_readiness_message = (
                "Cannot evaluate parent synthesis readiness: no selected ObjectiveTree node."
            )
            return

        result = evaluate_parent_synthesis_readiness_gate(
            tree=tree,
            parent_objective_node_id=selected_id,
        )

        self.latest_parent_synthesis_readiness_result = result
        self.latest_parent_synthesis_readiness_message = result.message

        packet = getattr(self, "latest_parent_synthesis_packet", None)

        if packet is not None and isinstance(getattr(packet, "metadata", None), dict):
            packet.metadata[PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY] = (
                result.to_dict()
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_check_parent_synthesis_readiness(self) -> bool:
        """
        V5.8.5 Workflow entry point for parent synthesis readiness gate.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.evaluate_parent_synthesis_readiness_for_selected_node(
                self
            )

            result = getattr(
                self,
                "latest_parent_synthesis_readiness_result",
                None,
            )
            message = getattr(
                self,
                "latest_parent_synthesis_readiness_message",
                "Parent synthesis readiness check failed.",
            )

            status_var = getattr(self, "status_var", None)

            if result is None:
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                if result.ready:
                    status_var.set("Parent synthesis ready.")
                else:
                    status_var.set("Parent synthesis not ready.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(message)

            return bool(result.ready)

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis readiness check failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis readiness check failed: {exc}")

            return False


    def _format_parent_synthesis_readiness_gate_status(self) -> str:
        """
        V5.8.5 compact parent synthesis readiness status.

        Display only.
        """

        result = getattr(
            self,
            "latest_parent_synthesis_readiness_result",
            None,
        )
        message = getattr(
            self,
            "latest_parent_synthesis_readiness_message",
            "Parent synthesis readiness has not been evaluated yet.",
        )

        if result is None:
            return "\n".join(
                [
                    "PARENT SYNTHESIS READINESS STATUS",
                    "---------------------------------",
                    message,
                ]
            )

        return "\n".join(
            [
                "PARENT SYNTHESIS READINESS STATUS",
                "---------------------------------",
                message,
                "",
                format_parent_synthesis_readiness_gate_result(result),
            ]
        )

    def build_ready_parent_synthesis_draft_from_accepted_outputs(self) -> None:
        """
        V5.8.6 build a parent synthesis draft only after readiness passes.

        This is the first parent-draft path intended to use real accepted child
        output sources instead of scaffold ObjectiveTree metadata.

        Draft only:
        - evaluates readiness for selected parent/workstream
        - requires all immediate children to have accepted upward-source metadata
        - builds parent synthesis packet
        - generates draft parent synthesis artifact
        - does not attach artifact
        - does not capture review items
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_accepted_output_parent_synthesis_message = (
                "Cannot build ready parent synthesis draft: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = getattr(tree, "root_objective_node_id", "") or ""

        if not selected_id:
            self.latest_accepted_output_parent_synthesis_message = (
                "Cannot build ready parent synthesis draft: no selected ObjectiveTree node."
            )
            return

        readiness_result = evaluate_parent_synthesis_readiness_gate(
            tree=tree,
            parent_objective_node_id=selected_id,
        )

        self.latest_parent_synthesis_readiness_result = readiness_result
        self.latest_parent_synthesis_readiness_message = readiness_result.message

        if not readiness_result.ready:
            self.latest_accepted_output_parent_synthesis_message = (
                "Cannot build ready parent synthesis draft: readiness gate is not ready. "
                f"{readiness_result.message}"
            )

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(self.latest_accepted_output_parent_synthesis_message)

            return

        CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(
            self
        )

        packet = getattr(self, "latest_parent_synthesis_packet", None)

        if packet is None:
            self.latest_accepted_output_parent_synthesis_message = (
                "Cannot build ready parent synthesis draft: parent synthesis packet was not built."
            )
            return

        if isinstance(getattr(packet, "metadata", None), dict):
            packet.metadata[ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY] = {
                "version": ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION,
                "readiness_ready": True,
                "readiness_gate": readiness_result.to_dict(),
                "selected_parent_node_id": readiness_result.parent_objective_node_id,
                "selected_parent_label": readiness_result.parent_label,
                "accepted_child_labels": list(readiness_result.accepted_child_labels),
                "missing_child_labels": list(readiness_result.missing_child_labels),
                "draft_only": True,
                "artifact_attached": False,
                "review_capture_started": False,
            }

        CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(self)

        artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        if artifact is None:
            self.latest_accepted_output_parent_synthesis_message = (
                "Cannot build ready parent synthesis draft: artifact draft was not generated."
            )
            return

        if isinstance(getattr(artifact, "metadata", None), dict):
            artifact.metadata[ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY] = {
                "version": ACCEPTED_OUTPUT_PARENT_SYNTHESIS_VERSION,
                "readiness_ready": True,
                "source_synthesis_packet_id": packet.synthesis_packet_id,
                "selected_parent_node_id": readiness_result.parent_objective_node_id,
                "selected_parent_label": readiness_result.parent_label,
                "accepted_child_labels": list(readiness_result.accepted_child_labels),
                "missing_child_labels": list(readiness_result.missing_child_labels),
                "draft_only": True,
                "artifact_attached": False,
                "review_capture_started": False,
            }

        self.latest_accepted_output_parent_synthesis_message = (
            f"Built V5.8.6 readiness-gated parent synthesis draft for "
            f"{readiness_result.parent_label} from "
            f"{readiness_result.accepted_child_count}/"
            f"{readiness_result.total_child_count} accepted child output(s)."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_accepted_output_parent_synthesis_message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_build_ready_parent_synthesis_draft(self) -> bool:
        """
        V5.8.6 Workflow entry point for readiness-gated parent draft generation.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.build_ready_parent_synthesis_draft_from_accepted_outputs(
                self
            )

            artifact = getattr(self, "latest_parent_synthesis_artifact", None)
            readiness = getattr(
                self,
                "latest_parent_synthesis_readiness_result",
                None,
            )
            message = getattr(
                self,
                "latest_accepted_output_parent_synthesis_message",
                "Ready parent synthesis draft build failed.",
            )

            status_var = getattr(self, "status_var", None)

            if artifact is None or readiness is None or not getattr(readiness, "ready", False):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Ready parent synthesis draft built.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Ready parent synthesis draft built.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Ready parent synthesis draft build failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Ready parent synthesis draft build failed: {exc}")

            return False

    def rebuild_parent_synthesis_draft_from_revised_outputs(self) -> None:
        """
        V5.9.7 rebuild selected parent synthesis draft from revised accepted outputs.

        Rebuild only:
        - re-evaluates readiness for the selected parent/workstream
        - rebuilds parent synthesis packet from current accepted child upward sources
        - rebuilds draft artifact from the rebuilt packet
        - does not attach artifact automatically
        - does not capture review items automatically
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not create ObjectiveTree nodes
        """

        previous_packet = getattr(self, "latest_parent_synthesis_packet", None)
        previous_artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        previous_rebuild_count = int(
            getattr(self, "latest_parent_synthesis_rebuild_count", 0) or 0
        )

        CrankshaftUIShell.build_ready_parent_synthesis_draft_from_accepted_outputs(
            self
        )

        rebuilt_packet = getattr(self, "latest_parent_synthesis_packet", None)
        rebuilt_artifact = getattr(self, "latest_parent_synthesis_artifact", None)
        readiness_result = getattr(
            self,
            "latest_parent_synthesis_readiness_result",
            None,
        )

        result = build_parent_synthesis_rebuild_result(
            previous_packet=previous_packet,
            previous_artifact=previous_artifact,
            rebuilt_packet=rebuilt_packet,
            rebuilt_artifact=rebuilt_artifact,
            readiness_result=readiness_result,
            rebuild_index=previous_rebuild_count + 1,
        )

        self.latest_parent_synthesis_rebuild_result = result
        self.latest_parent_synthesis_rebuild_message = result.message

        if result.rebuilt:
            self.latest_parent_synthesis_rebuild_count = result.rebuild_index

            if isinstance(getattr(rebuilt_packet, "metadata", None), dict):
                rebuilt_packet.metadata[PARENT_SYNTHESIS_REBUILD_METADATA_KEY] = (
                    result.to_dict()
                )

            if isinstance(getattr(rebuilt_artifact, "metadata", None), dict):
                rebuilt_artifact.metadata[PARENT_SYNTHESIS_REBUILD_METADATA_KEY] = (
                    result.to_dict()
                )
                accepted_metadata = dict(
                    rebuilt_artifact.metadata.get(
                        ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY,
                        {},
                    )
                    or {}
                )
                accepted_metadata.update(
                    {
                        "rebuilt_from_revised_outputs": True,
                        "parent_synthesis_rebuild_ref": result.rebuilt_packet_id,
                        "previous_artifact_id": result.previous_artifact_id,
                        "rebuilt_artifact_id": result.rebuilt_artifact_id,
                    }
                )
                rebuilt_artifact.metadata[
                    ACCEPTED_OUTPUT_PARENT_SYNTHESIS_METADATA_KEY
                ] = accepted_metadata

            self.latest_parent_synthesis_artifact_attachment_result = None
            self.latest_parent_synthesis_artifact_attachment_message = (
                "No parent synthesis artifact has been attached for the rebuilt draft yet."
            )

            rebuilt_parent_id = str(
                getattr(rebuilt_artifact, "owner_objective_node_id", "")
                or getattr(self, "selected_objective_node_id", "")
                or ""
            ).strip()

            # V5.12.3.1:
            # A rebuilt draft invalidates only its own prior captured-question
            # state. Sibling parent/workstream question sets remain registered.
            CrankshaftUIShell._v5_12_3_1_remove_registered_review_capture_for_parent(
                self,
                rebuilt_parent_id,
            )

            self.latest_parent_synthesis_review_capture_result = None
            self.latest_parent_synthesis_review_capture_message = (
                "No parent synthesis review items have been captured for the rebuilt draft yet."
            )
            self.latest_parent_synthesis_review_status_message = (
                "No review item status updates exist for the rebuilt draft yet."
            )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_parent_synthesis_rebuild_message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_rebuild_parent_synthesis_draft_from_revised_outputs(
        self,
    ) -> bool:
        """
        V5.9.7 Workflow entry point for parent synthesis rebuild.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.rebuild_parent_synthesis_draft_from_revised_outputs(
                self
            )

            result = getattr(
                self,
                "latest_parent_synthesis_rebuild_result",
                None,
            )
            message = getattr(
                self,
                "latest_parent_synthesis_rebuild_message",
                "Parent synthesis rebuild failed.",
            )

            status_var = getattr(self, "status_var", None)

            if result is None or not getattr(result, "rebuilt", False):
                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Parent synthesis draft rebuilt.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Parent synthesis draft rebuilt.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis rebuild failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis rebuild failed: {exc}")

            return False


    def _format_parent_synthesis_rebuild_status(self) -> str:
        """
        V5.9.7 compact parent synthesis rebuild status.

        Display only.
        """

        result = getattr(
            self,
            "latest_parent_synthesis_rebuild_result",
            None,
        )
        message = getattr(
            self,
            "latest_parent_synthesis_rebuild_message",
            "No parent synthesis rebuild from revised outputs has been performed yet.",
        )

        if result is None:
            return "\n".join(
                [
                    "PARENT SYNTHESIS REBUILD STATUS",
                    "--------------------------------",
                    message,
                ]
            )

        return "\n".join(
            [
                "PARENT SYNTHESIS REBUILD STATUS",
                "--------------------------------",
                message,
                "",
                format_parent_synthesis_rebuild_result(result),
            ]
        )

    def _format_accepted_output_parent_synthesis_status(self) -> str:
        """
        V5.8.6 compact readiness-gated parent synthesis draft status.

        Display only.
        """

        message = getattr(
            self,
            "latest_accepted_output_parent_synthesis_message",
            "No readiness-gated accepted-output parent synthesis draft has been built yet.",
        )
        artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        lines = [
            "ACCEPTED-OUTPUT PARENT SYNTHESIS STATUS",
            "---------------------------------------",
            message,
        ]

        if artifact is not None:
            lines.extend(
                [
                    "",
                    f"Latest artifact: {artifact.title}",
                    f"Artifact ID: {artifact.artifact_id}",
                    f"Artifact Type: {artifact.artifact_type}",
                    f"Owner Objective Node ID: {artifact.owner_objective_node_id}",
                ]
            )
        lines.extend(
            [
                "",
                CrankshaftUIShell._format_parent_synthesis_rebuild_status(self),
                "",
                CrankshaftUIShell._format_v5_13_3_higher_synthesis_readiness(self),
                "",
                CrankshaftUIShell._format_v5_13_6_higher_synthesis_root_preview(self),
                "",
                CrankshaftUIShell._format_v5_13_8_higher_root_generation_result(self),
                "",
                CrankshaftUIShell._format_v5_13_9_higher_root_draft_attachment_result(self),
                "",
                CrankshaftUIShell._format_v5_13_13_visible_higher_root_artifact(self),
            ]
        )
        return "\n".join(lines)
    # ============================================================
    # V5.7.3 PARENT SYNTHESIS PACKET PREVIEW UI
    # ============================================================

    def _lineage_labels_for_objective_tree_node(
        self,
        tree,
        node,
    ) -> list[str]:
        labels: list[str] = []
        seen: set[str] = set()
        current = node

        while current is not None:
            current_id = getattr(current, "objective_node_id", "")

            if not current_id or current_id in seen:
                break

            seen.add(current_id)
            labels.append(getattr(current, "label", "") or current_id)

            parent_ref = getattr(current, "parent_objective_node_id", None)

            if not parent_ref:
                break

            if parent_ref not in getattr(tree, "nodes_by_id", {}):
                break

            current = tree.get_node(parent_ref)

        labels.reverse()

        return labels

    def _get_v5_7_upward_output_source_metadata(self, child_node) -> dict:
        """
        V5.7.7 meaningful child-output source reader.

        If a child ObjectiveTree node carries operator-provided or accepted
        child-output metadata, prefer that over metadata-only preview scaffolding.

        Expected metadata key:
        - v5_7_upward_output_source

        Boundary:
        - read-only helper
        - does not mutate ObjectiveTree
        - does not execute synthesis
        - does not create RuntimeTasks
        """

        metadata = getattr(child_node, "metadata", {}) or {}

        if not isinstance(metadata, dict):
            return {}

        source = metadata.get(UPWARD_OUTPUT_SOURCE_METADATA_KEY, {})

        if not isinstance(source, dict):
            return {}

        return source

    def _build_preview_upward_packets_for_selected_parent(
        self,
        *,
        tree,
        parent_node,
    ) -> list:
        """
        V5.7.3 / V5.7.7 child upward packets for a selected parent.

        V5.7.3:
        - used immediate child ObjectiveTree metadata/description as preview
          source material when real accepted child outputs were not available.

        V5.7.7:
        - prefers meaningful operator-provided / accepted child output metadata
          when present on child ObjectiveTree nodes.
        - falls back to preview scaffolding only when no meaningful child output
          source is available.

        Boundary:
        - does not run AI
        - does not create RuntimeTasks
        - does not mutate ObjectiveTree
        - does not attach artifacts
        """

        child_nodes = list(tree.get_children(parent_node.objective_node_id))
        packets = []

        for child in child_nodes:
            child_description = getattr(child, "description", "") or ""
            child_notes = getattr(child, "notes", "") or ""
            output_source = (
                CrankshaftUIShell._get_v5_7_upward_output_source_metadata(
                    self,
                    child,
                )
            )

            if output_source:
                objective_answered = (
                    output_source.get("objective_answered")
                    or child_description
                    or child_notes
                    or f"Prepare child output for {child.label}."
                )
                artifact_text = output_source.get("artifact_text") or "\n".join(
                    [
                        f"Child Objective: {child.label}",
                        f"Description: {child_description or 'none'}",
                        f"Notes: {child_notes or 'none'}",
                    ]
                )
                parent_ready_summary = (
                    output_source.get("parent_ready_summary")
                    or f"{child.label}: meaningful child output provided for parent synthesis."
                )
                key_decisions = output_source.get("key_decisions", [])
                assumptions = output_source.get("assumptions", [])
                open_questions = output_source.get("open_questions", [])
                conflicts_or_risks = output_source.get("conflicts_or_risks", [])
                reusable_context = output_source.get("reusable_context", [])
                completeness_status = (
                    output_source.get("completeness_status")
                    or UPWARD_COMPLETENESS_PARENT_READY
                )
                suggested_parent_use = (
                    output_source.get("suggested_parent_use")
                    or f"Use {child.label} as meaningful source material for {parent_node.label}."
                )
                source_run_ref = (
                    output_source.get("source_run_ref")
                    or "v5_7_7_meaningful_child_output_metadata"
                )
                source_kind = "meaningful_child_output_metadata"
            else:
                objective_answered = (
                    child_description
                    or child_notes
                    or f"Prepare child output for {child.label}."
                )

                parent_ready_summary = (
                    f"{child.label}: preview source packet built from current "
                    "ObjectiveTree child metadata. Replace with accepted child "
                    "output when real child artifacts are available."
                )

                artifact_text = "\n".join(
                    [
                        f"Child Objective: {child.label}",
                        f"Description: {child_description or 'none'}",
                        f"Notes: {child_notes or 'none'}",
                    ]
                )

                key_decisions = [
                    f"Use {child.label} as direct child material for selected parent synthesis preview."
                ]
                assumptions = [
                    "This V5.7.3 preview packet is metadata-derived, not a final accepted child artifact."
                ]
                open_questions = [
                    "Replace this preview packet with real accepted child output before final synthesis."
                ]
                conflicts_or_risks = [
                    "Preview packet may be incomplete because accepted child output capture is not wired yet."
                ]
                reusable_context = [
                    f"{child.label} belongs directly under {parent_node.label}."
                ]
                completeness_status = UPWARD_COMPLETENESS_PARTIAL
                suggested_parent_use = (
                    f"Use as source material for the selected parent packet: {parent_node.label}."
                )
                source_run_ref = "v5_7_3_preview_ui_metadata_scaffold"
                source_kind = "objective_tree_child_metadata_preview"

            packet = build_upward_output_packet_from_child_summary(
                packet_id=f"upward_packet_preview_{child.objective_node_id}",
                source_objective_node_id=child.objective_node_id,
                parent_objective_node_id=parent_node.objective_node_id,
                source_label=child.label,
                source_structural_role=(
                    "child_objective"
                    if getattr(child, "depth", 0) >= 2
                    else "workstream_child"
                ),
                objective_answered=objective_answered,
                artifact_text=artifact_text,
                parent_ready_summary=parent_ready_summary,
                key_decisions=key_decisions,
                assumptions=assumptions,
                open_questions=open_questions,
                conflicts_or_risks=conflicts_or_risks,
                reusable_context=reusable_context,
                completeness_status=completeness_status,
                suggested_parent_use=suggested_parent_use,
                source_run_ref=source_run_ref,
                metadata={
                    "v5_7_packet_source": source_kind,
                    "selected_parent_node_id": parent_node.objective_node_id,
                    "selected_parent_label": parent_node.label,
                    "used_meaningful_child_output": bool(output_source),
                },
            )

            packets.append(packet)

        return packets


    def build_parent_synthesis_packet_for_selected_objective_node(self) -> None:
        """
        V5.7.3 selected-node upward synthesis packet builder.

        Builds a previewable ParentSynthesisPacket for the selected node using
        immediate child packet summaries.

        Preview only:
        - does not run synthesis
        - does not call AI
        - does not attach artifacts
        - does not mutate ObjectiveTree
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_parent_synthesis_packet = None
            self.latest_parent_synthesis_packet_message = (
                "Cannot build parent synthesis packet: no ObjectiveTree is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = getattr(tree, "root_objective_node_id", "") or ""

        if selected_id not in getattr(tree, "nodes_by_id", {}):
            self.latest_parent_synthesis_packet = None
            self.latest_parent_synthesis_packet_message = (
                "Cannot build parent synthesis packet: selected ObjectiveTree node is missing."
            )
            return

        selected_node = tree.get_node(selected_id)
        child_packets = CrankshaftUIShell._build_preview_upward_packets_for_selected_parent(
            self,
            tree=tree,
            parent_node=selected_node,
        )

        lineage_labels = CrankshaftUIShell._lineage_labels_for_objective_tree_node(
            self,
            tree,
            selected_node,
        )

        packet = build_parent_synthesis_packet_for_selected_node(
            selected_parent_node_id=selected_node.objective_node_id,
            selected_parent_label=selected_node.label,
            selected_parent_objective=(
                getattr(selected_node, "description", "")
                or getattr(selected_node, "notes", "")
                or selected_node.label
            ),
            parent_lineage=lineage_labels,
            child_packets=child_packets,
            operator_notes=[
                "V5.7.3 preview packet. Operator should review child source material before synthesis."
            ],
            synthesis_instructions=(
                "Preview only: integrate immediate child packet summaries into a "
                "parent-ready synthesis artifact in a later V5.7 slice."
            ),
            recommended_synthesis_artifact_type=f"{selected_node.label} Synthesis Package",
            metadata={
                "v5_7_3_preview_ui": True,
                "source": "selected_objective_node_immediate_children",
                "child_count": len(child_packets),
            },
        )

        validation = validate_parent_synthesis_packet(packet)

        self.latest_parent_synthesis_packet = packet
        readiness_result = evaluate_parent_synthesis_readiness_gate(
            tree=tree,
            parent_objective_node_id=getattr(packet, "selected_parent_node_id", ""),
        )

        self.latest_parent_synthesis_readiness_result = readiness_result
        self.latest_parent_synthesis_readiness_message = readiness_result.message

        if isinstance(getattr(packet, "metadata", None), dict):
            packet.metadata[PARENT_SYNTHESIS_READINESS_GATE_METADATA_KEY] = (
                readiness_result.to_dict()
            )
        self.latest_parent_synthesis_packet_message = (
            f"Built V5.7.3 parent synthesis packet preview for {selected_node.label}. "
            f"Child packets={len(child_packets)}; "
            f"valid={validation.is_valid}; "
            f"warnings={validation.warning_flags or 'none'}; "
            f"blocking={validation.blocking_flags or 'none'}."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_parent_synthesis_packet_message)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_build_parent_synthesis_packet(self) -> bool:
        """
        V5.7.3 main Workflow entry point for selected-node synthesis preview.

        SimpleNamespace-safe:
        older and focused tests often call CrankshaftUIShell methods with a
        fake shell object, so call the class method directly instead of relying
        on getattr(self, action_name).
        """

        try:
            CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(
                self
            )

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Parent synthesis packet preview built.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Parent synthesis packet preview built.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis packet preview failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis packet preview failed: {exc}")

            return False


    def generate_parent_synthesis_artifact_from_latest_packet(self) -> None:
        """
        V5.7.4 generate a draft ParentSynthesisArtifact from the latest packet.

        Draft only:
        - does not attach artifact to ObjectiveTree
        - does not approve artifact
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not call AI
        """

        packet = getattr(self, "latest_parent_synthesis_packet", None)

        if packet is None:
            CrankshaftUIShell.build_parent_synthesis_packet_for_selected_objective_node(
                self
            )
            packet = getattr(self, "latest_parent_synthesis_packet", None)

        if packet is None:
            self.latest_parent_synthesis_artifact = None
            self.latest_parent_synthesis_artifact_message = (
                "Cannot generate parent synthesis artifact: no synthesis packet is available."
            )
            return

        artifact = build_parent_synthesis_artifact_from_packet(
            packet=packet,
            metadata={
                "v5_7_4_ui_generation": True,
                "source": "latest_parent_synthesis_packet",
            },
        )

        validation = validate_parent_synthesis_artifact(artifact)

        self.latest_parent_synthesis_artifact = artifact
        self.latest_parent_synthesis_artifact_message = (
            f"Generated V5.7.4 parent synthesis artifact draft for "
            f"{packet.selected_parent_label}. "
            f"valid={validation.is_valid}; "
            f"warnings={validation.warning_flags or 'none'}; "
            f"blocking={validation.blocking_flags or 'none'}."
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(self.latest_parent_synthesis_artifact_message)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_generate_parent_synthesis_artifact(self) -> bool:
        """
        V5.7.4 Workflow entry point for draft parent synthesis artifact generation.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(
                self
            )

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Parent synthesis artifact draft generated.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Parent synthesis artifact draft generated.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis artifact draft failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis artifact draft failed: {exc}")

            return False


    def approve_and_attach_latest_parent_synthesis_artifact_to_selected_node(
        self,
    ) -> None:
        """
        V5.7.5 attach latest parent synthesis artifact draft to selected node.

        Operator-controlled attachment:
        - builds packet/artifact first if needed
        - requires selected ObjectiveTree node to match artifact owner
        - mutates only selected ObjectiveTreeNode.metadata
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not create ObjectiveTree nodes
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_parent_synthesis_artifact_attachment_result = None
            self.latest_parent_synthesis_artifact_attachment_message = (
                "Cannot attach synthesis artifact: no ObjectiveTree is available."
            )
            return

        artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        if artifact is None:
            CrankshaftUIShell.generate_parent_synthesis_artifact_from_latest_packet(
                self
            )
            artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        if artifact is None:
            self.latest_parent_synthesis_artifact_attachment_result = None
            self.latest_parent_synthesis_artifact_attachment_message = (
                "Cannot attach synthesis artifact: no artifact draft is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = artifact.owner_objective_node_id

        if selected_id != artifact.owner_objective_node_id:
            self.latest_parent_synthesis_artifact_attachment_result = None
            self.latest_parent_synthesis_artifact_attachment_message = (
                "Cannot attach synthesis artifact: selected node does not match artifact owner."
            )
            return

        approval_ref = f"operator_approval_attach_{artifact.artifact_id}"

        result = attach_parent_synthesis_artifact_to_objective_node(
            tree=tree,
            objective_node_id=selected_id,
            artifact=artifact,
            operator_approval_ref=approval_ref,
            notes="V5.7.5 operator-approved synthesis artifact attachment.",
        )

        self.latest_parent_synthesis_artifact_attachment_result = result
        self.latest_parent_synthesis_artifact_attachment_message = result.message

        if result.attached:
            CrankshaftUIShell._v5_13_3_refresh_higher_synthesis_readiness(self)

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)

            if result.attached:
                append_line(self.latest_higher_synthesis_readiness_message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_attach_parent_synthesis_artifact(self) -> bool:
        """
        V5.7.5 Workflow entry point for operator-approved artifact attachment.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.approve_and_attach_latest_parent_synthesis_artifact_to_selected_node(
                self
            )

            result = getattr(
                self,
                "latest_parent_synthesis_artifact_attachment_result",
                None,
            )

            if result is None or not getattr(result, "attached", False):
                message = getattr(
                    self,
                    "latest_parent_synthesis_artifact_attachment_message",
                    "Parent synthesis artifact attachment failed.",
                )
                status_var = getattr(self, "status_var", None)

                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Parent synthesis artifact attached.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Parent synthesis artifact attached.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis artifact attachment failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis artifact attachment failed: {exc}")

            return False


    def capture_review_items_for_latest_parent_synthesis_artifact(self) -> None:
        """
        V5.7.6 capture unresolved questions / revision requests.

        Requires latest synthesis artifact to already be attached. This prevents
        capture from silently becoming an auto-attach or revision-loop action.

        Capture only:
        - does not answer questions
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        - does not start revision loops
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            self.latest_parent_synthesis_review_capture_result = None
            self.latest_parent_synthesis_review_capture_message = (
                "Cannot capture synthesis review items: no ObjectiveTree is available."
            )
            return

        artifact = getattr(self, "latest_parent_synthesis_artifact", None)

        if artifact is None:
            self.latest_parent_synthesis_review_capture_result = None
            self.latest_parent_synthesis_review_capture_message = (
                "Cannot capture synthesis review items: no synthesis artifact draft is available."
            )
            return

        selected_id = getattr(self, "selected_objective_node_id", "") or ""

        if not selected_id:
            selected_id = artifact.owner_objective_node_id

        if selected_id != artifact.owner_objective_node_id:
            self.latest_parent_synthesis_review_capture_result = None
            self.latest_parent_synthesis_review_capture_message = (
                "Cannot capture synthesis review items: selected node does not match artifact owner."
            )
            return

        attachment_result = getattr(
            self,
            "latest_parent_synthesis_artifact_attachment_result",
            None,
        )

        if attachment_result is None or not getattr(attachment_result, "attached", False):
            self.latest_parent_synthesis_review_capture_result = None
            self.latest_parent_synthesis_review_capture_message = (
                "Cannot capture synthesis review items: attach the synthesis artifact first."
            )
            return

        review_items = build_parent_synthesis_review_items_from_artifact(artifact)

        # V5.13.1:
        # Audit whether this synthesis artifact created genuine operator-attention
        # demand or legitimately produced zero active questions.
        calibration_report = build_synthesis_question_calibration_report(
            artifact=artifact,
            review_items=review_items,
        )
        self.latest_synthesis_question_calibration_report = calibration_report
        self.latest_synthesis_question_calibration_message = (
            format_synthesis_question_calibration_summary_line(
                calibration_report
            )
        )

        capture_ref = f"operator_capture_review_{artifact.artifact_id}"

        result = capture_parent_synthesis_review_items_on_attached_artifact(
            tree=tree,
            objective_node_id=selected_id,
            artifact=artifact,
            review_items=review_items,
            operator_capture_ref=capture_ref,
        )

        self.latest_parent_synthesis_review_capture_result = result
        self.latest_parent_synthesis_review_capture_message = result.message

        # V5.12.3.1: preserve this capture by owning parent/workstream so
        # selecting another branch does not erase its map-visible questions.
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(
            self
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(result.message)
            append_line(self.latest_synthesis_question_calibration_message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_visual_skeleton_surface(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_capture_parent_synthesis_review_items(self) -> bool:
        """
        V5.7.6 Workflow entry point for human question / revision capture.

        SimpleNamespace-safe for focused tests.
        """

        try:
            CrankshaftUIShell.capture_review_items_for_latest_parent_synthesis_artifact(
                self
            )

            result = getattr(
                self,
                "latest_parent_synthesis_review_capture_result",
                None,
            )

            if result is None or not getattr(result, "captured", False):
                message = getattr(
                    self,
                    "latest_parent_synthesis_review_capture_message",
                    "Parent synthesis review capture failed.",
                )
                status_var = getattr(self, "status_var", None)

                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set("Parent synthesis review items captured.")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line("Parent synthesis review items captured.")

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Parent synthesis review capture failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Parent synthesis review capture failed: {exc}")

            return False

    def _persist_latest_review_capture_status_to_selected_node(self) -> None:
        """
        V5.9.5 persist latest review capture status payload back to selected node metadata.

        Metadata update only:
        - does not answer review items
        - does not start revision loops
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology

        V5.11.4 note:
        - tolerates lightweight review item fixtures that do not provide to_dict()
        - preserves target metadata for review-item revision targeting
        """

        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if result is None:
            return

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None or not getattr(tree, "nodes_by_id", None):
            return

        node_id = getattr(result, "objective_node_id", "") or getattr(
            self,
            "selected_objective_node_id",
            "",
        )

        if not node_id or node_id not in getattr(tree, "nodes_by_id", {}):
            return

        node = tree.get_node(node_id)

        if not isinstance(getattr(node, "metadata", None), dict):
            node.metadata = {}

        def _review_item_to_payload(item) -> dict:
            if hasattr(item, "to_dict") and callable(item.to_dict):
                return item.to_dict()

            metadata = getattr(item, "metadata", None)

            if not isinstance(metadata, dict):
                metadata = {}

            return {
                "review_item_id": (
                    getattr(item, "review_item_id", "")
                    or getattr(item, "item_id", "")
                    or getattr(item, "id", "")
                    or ""
                ),
                "item_type": getattr(item, "item_type", ""),
                "status": getattr(item, "status", ""),
                "question_or_prompt": (
                    getattr(item, "question_or_prompt", "")
                    or getattr(item, "question", "")
                    or getattr(item, "prompt", "")
                    or ""
                ),
                "source_label": getattr(item, "source_label", ""),
                "source_node_id": getattr(item, "source_node_id", ""),
                "source_artifact_ref": getattr(item, "source_artifact_ref", ""),
                "target_type": (
                    getattr(item, "target_type", "")
                    or metadata.get("target_type", "")
                ),
                "target_label": (
                    getattr(item, "target_label", "")
                    or getattr(item, "target_node_label", "")
                    or metadata.get("target_label", "")
                    or metadata.get("target_node_label", "")
                ),
                "target_node_id": (
                    getattr(item, "target_node_id", "")
                    or metadata.get("target_node_id", "")
                ),
                "metadata": metadata,
            }

        review_summary = {
            "status_model_version": PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
            "review_item_count": result.review_item_count,
            "open_item_count": result.open_item_count,
        }

        capture_payload = {
            "capture_version": "v5_7_6_human_question_revision_request_capture",
            "status_model_version": PARENT_SYNTHESIS_REVIEW_STATUS_MODEL_VERSION,
            "captured": result.captured,
            "message": result.message,
            "objective_node_id": result.objective_node_id,
            "objective_node_label": result.objective_node_label,
            "artifact_id": result.artifact_id,
            "operator_capture_ref": result.operator_capture_ref,
            "review_item_count": result.review_item_count,
            "open_item_count": result.open_item_count,
            "review_items": [
                _review_item_to_payload(item)
                for item in list(getattr(result, "review_items", []) or [])
            ],
            "status_summary": format_parent_synthesis_review_status_summary(
                result.review_items
            ),
            "review_summary": review_summary,
            "automation_allowed": False,
            "revision_loop_started": False,
        }

        node.metadata[PARENT_SYNTHESIS_REVIEW_CAPTURE_METADATA_KEY] = capture_payload

        # V5.12.3.1: targeting/status changes made through the active review
        # panel must remain reflected when the operator returns to this parent.
        CrankshaftUIShell._v5_12_3_1_store_latest_review_capture_for_parent(
            self
        )


    def update_latest_parent_synthesis_review_item_status(
        self,
        *,
        review_item_id: str,
        new_status: str,
        reason: str = "",
    ) -> None:
        """
        V5.9.5 update one captured review item status.

        Status only:
        - does not answer questions
        - does not regenerate output
        - does not start revision loops
        - does not create RuntimeTasks
        - does not mutate RuntimeTopology
        """

        result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )

        if result is None:
            self.latest_parent_synthesis_review_status_message = (
                "Cannot update review item status: no review capture result is available."
            )
            return

        try:
            updated = update_parent_synthesis_review_capture_item_status(
                result,
                review_item_id=review_item_id,
                new_status=new_status,
                operator_status_ref=(
                    f"operator_review_status_{review_item_id}_{new_status}"
                ),
                reason=reason,
            )
        except Exception as exc:
            self.latest_parent_synthesis_review_status_message = (
                f"Cannot update review item status: {exc}"
            )
            return

        self.latest_parent_synthesis_review_capture_result = updated
        self.latest_parent_synthesis_review_capture_message = updated.message
        self.latest_parent_synthesis_review_status_message = updated.message

        CrankshaftUIShell._persist_latest_review_capture_status_to_selected_node(
            self
        )

        append_line = getattr(self, "_append_drawer_line", None)

        if callable(append_line):
            append_line(updated.message)

        CrankshaftUIShell._safe_refresh_selected_objective_detail_panel(self)
        CrankshaftUIShell._safe_refresh_objective_tree_workflow_state_panel(self)

        refresh_preview = getattr(
            self,
            "refresh_parent_synthesis_packet_preview_window",
            None,
        )

        if callable(refresh_preview):
            refresh_preview()


    def _main_workflow_set_first_open_review_item_status(
        self,
        *,
        new_status: str,
        reason: str,
    ) -> bool:
        """
        V5.9.5 Workflow wrapper for first-open review item status updates.

        Simple first-open action only. A full review item selector/editor can come later.
        """

        try:
            result = getattr(
                self,
                "latest_parent_synthesis_review_capture_result",
                None,
            )

            review_item_id = first_parent_synthesis_review_item_id_with_status(
                result,
                status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_OPEN,
            )

            if not review_item_id:
                message = "No open parent synthesis review item is available."
                self.latest_parent_synthesis_review_status_message = message

                status_var = getattr(self, "status_var", None)

                if status_var is not None and hasattr(status_var, "set"):
                    status_var.set(message)

                return False

            CrankshaftUIShell.update_latest_parent_synthesis_review_item_status(
                self,
                review_item_id=review_item_id,
                new_status=new_status,
                reason=reason,
            )

            message = getattr(
                self,
                "latest_parent_synthesis_review_status_message",
                "Review item status updated.",
            )

            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(message)

            return True

        except Exception as exc:
            status_var = getattr(self, "status_var", None)

            if status_var is not None and hasattr(status_var, "set"):
                status_var.set(f"Review item status update failed: {exc}")

            append_line = getattr(self, "_append_drawer_line", None)

            if callable(append_line):
                append_line(f"Review item status update failed: {exc}")

            return False


    def _main_workflow_resolve_first_open_review_item(self) -> bool:
        return CrankshaftUIShell._main_workflow_set_first_open_review_item_status(
            self,
            new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_RESOLVED,
            reason="Operator marked first open review item resolved.",
        )


    def _main_workflow_defer_first_open_review_item(self) -> bool:
        return CrankshaftUIShell._main_workflow_set_first_open_review_item_status(
            self,
            new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_DEFERRED,
            reason="Operator deferred first open review item.",
        )


    def _main_workflow_ignore_first_open_review_item(self) -> bool:
        return CrankshaftUIShell._main_workflow_set_first_open_review_item_status(
            self,
            new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_IGNORED,
            reason="Operator ignored first open review item.",
        )


    def _main_workflow_request_revision_for_first_open_review_item(self) -> bool:
        return CrankshaftUIShell._main_workflow_set_first_open_review_item_status(
            self,
            new_status=PARENT_SYNTHESIS_REVIEW_ITEM_STATUS_REVISION_REQUESTED,
            reason="Operator requested revision from first open review item.",
        )

    def _format_parent_synthesis_packet_preview_window_content(self) -> str:
        packet = getattr(self, "latest_parent_synthesis_packet", None)
        packet_message = getattr(
            self,
            "latest_parent_synthesis_packet_message",
            "No parent synthesis packet has been built yet.",
        )
        readiness_result = getattr(
            self,
            "latest_parent_synthesis_readiness_result",
            None,
        )
        readiness_message = getattr(
            self,
            "latest_parent_synthesis_readiness_message",
            "Parent synthesis readiness has not been evaluated yet.",
        )
        accepted_output_parent_synthesis_message = getattr(
            self,
            "latest_accepted_output_parent_synthesis_message",
            "No readiness-gated accepted-output parent synthesis draft has been built yet.",
        )
        parent_synthesis_rebuild_message = getattr(
            self,
            "latest_parent_synthesis_rebuild_message",
            "No parent synthesis rebuild from revised outputs has been performed yet.",
        )
        parent_synthesis_rebuild_result = getattr(
            self,
            "latest_parent_synthesis_rebuild_result",
            None,
        )
        artifact = getattr(self, "latest_parent_synthesis_artifact", None)
        artifact_message = getattr(
            self,
            "latest_parent_synthesis_artifact_message",
            "No parent synthesis artifact draft has been generated yet.",
        )
        attachment_result = getattr(
            self,
            "latest_parent_synthesis_artifact_attachment_result",
            None,
        )
        attachment_message = getattr(
            self,
            "latest_parent_synthesis_artifact_attachment_message",
            "No parent synthesis artifact has been attached yet.",
        )
        review_capture_result = getattr(
            self,
            "latest_parent_synthesis_review_capture_result",
            None,
        )
        review_capture_message = getattr(
            self,
            "latest_parent_synthesis_review_capture_message",
            "No parent synthesis review items have been captured yet.",
        )
        question_calibration_report = getattr(
            self,
            "latest_synthesis_question_calibration_report",
            None,
        )
        question_calibration_message = getattr(
            self,
            "latest_synthesis_question_calibration_message",
            "No synthesis question calibration report has been built yet.",
        )
        review_status_message = getattr(
            self,
            "latest_parent_synthesis_review_status_message",
            "No parent synthesis review item status update has been performed yet.",
        )
        review_regeneration_feedback_message = getattr(
            self,
            "latest_review_item_regeneration_feedback_message",
            "No review item has been converted into child-output regeneration feedback yet.",
        )
        higher_synthesis_root_preview_block = (
            CrankshaftUIShell._format_v5_13_6_higher_synthesis_root_preview(
                self
            )
        )
        higher_synthesis_generation_block = (
            CrankshaftUIShell._format_v5_13_8_higher_root_generation_result(
                self
            )
        )
        higher_synthesis_attachment_block = (
            CrankshaftUIShell._format_v5_13_9_higher_root_draft_attachment_result(
                self
            )
        )
        lines = [
            "PROJECT CRANKSHAFT — PARENT SYNTHESIS PACKET PREVIEW",
            "====================================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "V5.7.3 / V5.7.4 / V5.7.5 / V5.7.6 upward synthesis preview UI.",
            "This window previews selected-parent packets, draft artifacts, attachment status, and review captures.",
            "",
            "BOUNDARY",
            "--------",
            "- Operator-controlled upward synthesis.",
            "- Does not create RuntimeTasks.",
            "- Does not mutate RuntimeTopology.",
            "- Does not create ObjectiveTree nodes.",
            "- V5.7.5 attachment mutates only selected ObjectiveTreeNode metadata.",
            "- V5.7.6 review capture does not answer questions or start revision loops.",
            "",
            "PACKET MESSAGE",
            "--------------",
            packet_message,
            "",
            "ARTIFACT MESSAGE",
            "----------------",
            artifact_message,
            "",
            "ATTACHMENT MESSAGE",
            "------------------",
            attachment_message,
            "",
            "READINESS MESSAGE",
            "-----------------",
            readiness_message,
            "",
            "ACCEPTED-OUTPUT PARENT SYNTHESIS MESSAGE",
            "----------------------------------------",
            accepted_output_parent_synthesis_message,
            "PARENT SYNTHESIS REBUILD MESSAGE",
            "--------------------------------",
            parent_synthesis_rebuild_message,
            "",
            "REVIEW CAPTURE MESSAGE",
            "----------------------",
            review_capture_message,
            "",
            "V5.13.1 QUESTION CALIBRATION MESSAGE",
            "------------------------------------",
            question_calibration_message,
            "",
            "REVIEW STATUS MESSAGE",
            "---------------------",
            review_status_message,
            "",
            "REVIEW → REGENERATION FEEDBACK MESSAGE",
            "--------------------------------------",
            review_regeneration_feedback_message,
            "",
            "V5.13.6 HIGHER SYNTHESIS ROOT PREVIEW",
            "-------------------------------------",
            higher_synthesis_root_preview_block,
            "",
            "V5.13.8 HIGHER ROOT GENERATION RESULT",
            "-------------------------------------",
            higher_synthesis_generation_block,
            "",
            "V5.13.9 HIGHER ROOT CANDIDATE ATTACHMENT",
            "-----------------------------------------",
            higher_synthesis_attachment_block,
            "",
        ]

        if readiness_result is not None:
            lines.extend(
                [
                    format_parent_synthesis_readiness_gate_result(readiness_result),
                    "",
                ]
            )
        if parent_synthesis_rebuild_result is not None:
            lines.extend(
                [
                    format_parent_synthesis_rebuild_result(
                        parent_synthesis_rebuild_result
                    ),
                    "",
                ]
            )
        if packet is None:
            lines.extend(
                [
                    "NO SYNTHESIS PACKET BUILT YET",
                    "-----------------------------",
                    "Use Workflow → Build Synthesis Packet after selecting a parent/workstream node.",
                ]
            )
            return "\n".join(lines)

        packet_validation = validate_parent_synthesis_packet(packet)

        lines.extend(
            [
                "PACKET VALIDATION",
                "-----------------",
                f"Valid: {packet_validation.is_valid}",
                f"Warnings: {packet_validation.warning_flags or 'none'}",
                f"Blocking: {packet_validation.blocking_flags or 'none'}",
                "",
                format_parent_synthesis_packet_preview(packet),
                "",
            ]
        )

        if artifact is None:
            lines.extend(
                [
                    "NO SYNTHESIS ARTIFACT DRAFT GENERATED YET",
                    "-----------------------------------------",
                    "Use Workflow → Generate Synthesis Draft after reviewing the synthesis packet.",
                ]
            )
            return "\n".join(lines)

        artifact_validation = validate_parent_synthesis_artifact(artifact)

        lines.extend(
            [
                "ARTIFACT VALIDATION",
                "-------------------",
                f"Valid: {artifact_validation.is_valid}",
                f"Warnings: {artifact_validation.warning_flags or 'none'}",
                f"Blocking: {artifact_validation.blocking_flags or 'none'}",
                "",
                format_parent_synthesis_artifact_preview(artifact),
                "",
            ]
        )

        if attachment_result is None:
            lines.extend(
                [
                    "NO SYNTHESIS ARTIFACT ATTACHED YET",
                    "----------------------------------",
                    "Use Workflow → Approve + Attach Synthesis after reviewing the draft artifact.",
                ]
            )
            return "\n".join(lines)

        lines.extend(
            [
                format_parent_synthesis_artifact_attachment_result(attachment_result),
                "",
            ]
        )

        if review_capture_result is None:
            lines.extend(
                [
                    "NO SYNTHESIS REVIEW ITEMS CAPTURED YET",
                    "--------------------------------------",
                    "Use Workflow → Capture Review Items after attaching the synthesis artifact.",
                ]
            )
            return "\n".join(lines)

        lines.append(format_parent_synthesis_review_capture_result(review_capture_result))

        lines.extend(
            [
                "",
                format_synthesis_question_calibration_report(
                    question_calibration_report
                ),
            ]
        )

        return "\n".join(lines)


    def open_parent_synthesis_packet_preview_window(self) -> None:
        """
        V5.7.3 parent synthesis packet preview window.

        Opens a review surface for the latest selected-parent synthesis packet.
        This is a preview/review window only.
        """

        window = getattr(self, "parent_synthesis_packet_preview_window", None)

        if window is not None and window.winfo_exists():
            window.lift()
            CrankshaftUIShell.refresh_parent_synthesis_packet_preview_window(self)
            return

        window = tk.Toplevel(self.root)
        window.title("Parent Synthesis Packet Preview")
        window.geometry("980x720")
        window.configure(bg=self.colors["bg_panel"])

        self.parent_synthesis_packet_preview_window = window

        frame = ttk.Frame(window, style="Dark.TFrame", padding=10)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        button_frame.columnconfigure(5, weight=1)

        ttk.Button(
            button_frame,
            text="Build / Refresh Packet",
            command=self._main_workflow_build_parent_synthesis_packet,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Refresh Preview",
            command=self.refresh_parent_synthesis_packet_preview_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Generate Draft Artifact",
            command=self._main_workflow_generate_parent_synthesis_artifact,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Approve + Attach",
            command=self._main_workflow_attach_parent_synthesis_artifact,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Capture Review Items",
            command=self._main_workflow_capture_parent_synthesis_review_items,
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), sticky="w")

        ttk.Label(
            button_frame,
            text=(
                "Operator-controlled upward synthesis: build packet, generate draft, "
                "approve/attach, then capture human review items. Capture does not "
                "answer questions or start revision loops."
            ),
            style="Dark.TLabel",
            wraplength=620,
        ).grid(row=0, column=5, sticky="e")

        text = self._make_text_widget(frame, height=28)
        text.grid(row=1, column=0, sticky="nsew")

        self.parent_synthesis_packet_preview_text = text

        CrankshaftUIShell.refresh_parent_synthesis_packet_preview_window(self)


    def refresh_parent_synthesis_packet_preview_window(self) -> None:
        text = getattr(self, "parent_synthesis_packet_preview_text", None)

        if text is None:
            return

        text.configure(state="normal")
        text.delete("1.0", "end")
        text.insert(
            "1.0",
            CrankshaftUIShell._format_parent_synthesis_packet_preview_window_content(
                self
            ),
        )
        text.configure(state="disabled")


    # ============================================================
    # V4.13.6 SELECTED-NODE SUB-DECOMPOSITION UI
    # ============================================================

    def _get_selected_node_decomposition_response_provider(self):
        """
        V4.13.6 provider lookup.

        Uses any already-configured AI decomposition provider if one exists.
        If no provider is configured, selected-node decomposition falls back
        visibly through the V4.12.5 deterministic fallback path.
        """

        candidate_names = [
            "ai_decomposition_response_provider",
            "decomposition_response_provider",
            "objective_decomposition_response_provider",
            "selected_node_decomposition_response_provider",
        ]

        for name in candidate_names:
            provider = getattr(self, name, None)
            if callable(provider):
                return provider

        getter_names = [
            "_get_ai_decomposition_response_provider",
            "_get_decomposition_response_provider",
            "_get_objective_decomposition_response_provider",
        ]

        for name in getter_names:
            getter = getattr(self, name, None)
            if callable(getter):
                try:
                    provider = getter()
                except Exception:
                    provider = None

                if callable(provider):
                    return provider

        return None

    def propose_subchildren_for_selected_objective_tree_node(self) -> None:
        """
        V4.13.6 selected-node sub-decomposition UI action.

        Builds a decomposition proposal from the selected/root ObjectiveTree
        node. The proposal then flows through the existing Decomposition
        Proposal Review window, where the operator can preview/apply it.

        Boundary:
        - Does not create ObjectiveTree nodes.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        - Does not recursively decompose the whole tree.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            self.latest_selected_node_decomposition_result = None
            self.latest_selected_node_decomposition_message = (
                "No ObjectiveTree state is available. Refresh tree state or create/start an objective first."
            )
            self._refresh_objective_tree_inspector_window()
            return

        selected_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
            self,
            tree,
        )

        if not selected_node_id:
            self.latest_selected_node_decomposition_result = None
            self.latest_selected_node_decomposition_message = (
                "ObjectiveTree state exists, but no selected/root node is available for sub-decomposition."
            )
            self._refresh_objective_tree_inspector_window()
            return

        provider = CrankshaftUIShell._get_selected_node_decomposition_response_provider(
            self
        )

        try:
            result = request_selected_objective_node_decomposition(
                tree=tree,
                selected_objective_node_id=selected_node_id,
                response_provider=provider,
                allow_deterministic_fallback=True,
                triad_ref="triad_001",
                operator_notes=(
                    "V4.13.6 UI selected-node sub-decomposition. "
                    "Draft immediate subchildren for the selected ObjectiveTree node only."
                ),
                notes=(
                    "Generated from ObjectiveTree Inspector using V4.13.6 selected-node UI bridge."
                ),
            )
        except Exception as exc:
            self.latest_selected_node_decomposition_result = None
            self.latest_selected_node_decomposition_message = (
                f"Failed to generate selected-node sub-decomposition proposal: {exc}"
            )
            self._refresh_objective_tree_inspector_window()
            return

        lineage_labels = list(getattr(result, "lineage_labels", []) or [])
        lineage_text = (
            " -> ".join(lineage_labels)
            if lineage_labels
            else result.selected_objective_label
        )

        self.latest_selected_node_decomposition_result = result
        self.latest_selected_node_decomposition_message = (
            f"Selected-node sub-decomposition generated. "
            f"Subchildren for: {result.selected_objective_label}; "
            f"depth={result.selected_objective_depth}; "
            f"lineage={lineage_text}; "
            f"source={result.source}; usable={result.is_usable()}."
        )

        self.latest_decomposition_proposal_source = result.source
        self.latest_decomposition_proposal_source_message = (
            f"Selected-node proposal generated. "
            f"Subchildren for: {result.selected_objective_label}; "
            f"lineage={lineage_text}; "
            f"source={result.source}."
        )

        if result.proposal is not None:
            self.latest_decomposition_proposal = result.proposal
            self.latest_decomposition_proposal_validation = result.validation

            # A new selected-node proposal invalidates older tree preview/application/linkage
            # state because those belonged to a previous proposal.
            self.latest_objective_tree_preview = None
            self.latest_objective_tree_preview_message = (
                "Selected-node proposal generated. Preview ObjectiveTree nodes before applying."
            )
            self.latest_objective_tree_application_result = None
            self.latest_objective_tree_application_message = (
                "Selected-node proposal generated but no ObjectiveTree preview has been applied."
            )
            self.latest_objective_tree_linkage_result = None
            self.latest_objective_tree_linkage_message = (
                "Selected-node proposal generated but no parent-assignment linkage has been performed."
            )

            record_source = getattr(
                self,
                "_record_decomposition_proposal_source_history",
                None,
            )
            if callable(record_source):
                try:
                    record_source(
                        source=result.source,
                        message=result.message,
                        proposal=result.proposal,
                    )
                except TypeError:
                    try:
                        record_source(result.source, result.message, result.proposal)
                    except Exception:
                        pass
                except Exception:
                    pass

        append_line = getattr(self, "_append_drawer_line", None)
        if callable(append_line):
            append_line(
                (
                    "[objective-tree] Selected-node sub-decomposition generated "
                    f"for {selected_node_id}; source={result.source}; usable={result.is_usable()}"
                )
            )

        CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)

        refresh_inspector = getattr(
            self,
            "_refresh_objective_tree_inspector_window",
            None,
        )
        if callable(refresh_inspector):
            refresh_inspector()

    def _format_selected_node_decomposition_status(self) -> str:
        """
        V5.3.3 selected-node target clarity.

        Shows selected-node sub-decomposition status in a way that makes the
        target node, depth, lineage, and proposed subchildren obvious.
        """

        result = getattr(self, "latest_selected_node_decomposition_result", None)
        message = getattr(
            self,
            "latest_selected_node_decomposition_message",
            "No selected-node sub-decomposition proposal has been generated yet.",
        )

        lines = [
            "SELECTED-NODE SUB-DECOMPOSITION STATUS",
            "--------------------------------------",
            f"Message: {message}",
            "",
            "BOUNDARY",
            "--------",
            "Proposal only. No ObjectiveTree nodes, ParentOrchestrationUnit, ChildWorkAssignment, RuntimeTask, RuntimeTopology, execution, map redraw, or automatic recursion is created here.",
        ]

        if result is None:
            lines.extend(
                [
                    "",
                    "No selected-node sub-decomposition result is currently available.",
                    "Expected flow:",
                    "1. Select an ObjectiveTree node or inspect root.",
                    "2. Click Propose Subchildren.",
                    "3. Open Decomposition Proposal Review.",
                    "4. Preview ObjectiveTree Nodes.",
                    "5. Apply Preview to ObjectiveTree only after explicit approval.",
                ]
            )
            return "\n".join(lines)

        target_label = getattr(result, "selected_objective_label", "") or "unknown"
        target_id = getattr(result, "selected_objective_node_id", "") or "unknown"
        target_depth = getattr(result, "selected_objective_depth", "unknown")
        source = getattr(result, "source", "") or "unknown"
        lineage_labels = list(getattr(result, "lineage_labels", []) or [])
        lineage = " -> ".join(lineage_labels) if lineage_labels else target_label

        lines.extend(
            [
                "",
                "SUBCHILDREN TARGET",
                "------------------",
                f"Subchildren for: {target_label}",
                f"Selected Node ID: {target_id}",
                f"Selected Depth: {target_depth}",
                f"Lineage: {lineage}",
                f"Source: {source}",
                "",
                "Target Rule:",
                "This proposal is for immediate children of the selected node only.",
                "It is not a full-tree decomposition.",
                "",
                format_selected_objective_node_decomposition_result(result),
                "",
                f"PROPOSED SUBCHILDREN FOR: {target_label}",
                "-----------------------------"
                + ("-" * min(len(target_label), 40)),
            ]
        )

        proposal = getattr(result, "proposal", None)
        proposed_children = list(getattr(proposal, "proposed_children", []) or [])

        if not proposed_children:
            lines.append("none")
        else:
            for index, child in enumerate(proposed_children, start=1):
                lines.extend(
                    [
                        f"{index}. {getattr(child, 'label', '')}",
                        f"   Parent Target: {target_label}",
                        f"   Proposed Child ID: {getattr(child, 'proposed_child_id', '')}",
                        f"   Artifact Target: {getattr(child, 'suggested_artifact_target', '') or 'none'}",
                        f"   Dependency Refs: {getattr(child, 'suggested_dependency_refs', []) or 'none'}",
                    ]
                )

        return "\n".join(lines)

    # ============================================================
    # V4.13.7 INSPECTOR DETAIL / ARTIFACT / JUDGMENT READINESS
    # ============================================================

    def _format_objective_tree_inspector_detail_summary(
        self,
        tree,
        target_node_id: str,
    ) -> str:
        """
        V4.13.7 compact inspector detail summary.

        Surfaces artifact refs, linked assignment summaries, and future
        Judgment-ready metadata near the top of the ObjectiveTree Inspector.

        Boundary:
        - Read-only.
        - Does not mutate ObjectiveTree.
        - Does not mutate ParentOrchestration.
        - Does not create RuntimeTasks.
        - Does not mutate RuntimeTopology.
        - Does not execute work.
        - Does not redraw the map.
        """

        if tree is None or not target_node_id:
            return "\n".join(
                [
                    "V4.13.7 INSPECTOR DETAIL SUMMARY",
                    "--------------------------------",
                    "No ObjectiveTree target is available for detail summary.",
                ]
            )

        try:
            report = inspect_objective_tree_node(
                tree=tree,
                objective_node_id=target_node_id,
                parent_unit=getattr(self, "parent_orchestration_unit", None),
            )
        except Exception as exc:
            return "\n".join(
                [
                    "V4.13.7 INSPECTOR DETAIL SUMMARY",
                    "--------------------------------",
                    f"Unable to build inspector detail summary: {exc}",
                    "",
                    "Boundary: read-only error reporting only.",
                ]
            )

        lines = [
            "V4.13.7 INSPECTOR DETAIL SUMMARY",
            "--------------------------------",
            "Read-only detail pass for artifact refs, linked assignments, and future Judgment readiness.",
            "",
            "NODE CONTEXT",
            "------------",
            f"Selected Node: {report.selected_node_label} ({report.selected_node_id})",
            f"Depth: {report.selected_node_depth}",
            f"Status: {report.selected_node_status}",
            f"Parent: {report.parent_node_label or 'none'} ({report.parent_node_id or 'none'})",
            f"Children: {len(report.child_node_refs)}",
            f"Lineage: {' -> '.join(report.lineage_labels) if report.lineage_labels else 'none'}",
            "",
            "LINK / ARTIFACT SUMMARY",
            "-----------------------",
            f"Linked Parent Unit Refs: {report.linked_parent_orchestration_unit_refs or 'none'}",
            f"Linked Child Assignment Refs: {report.linked_child_assignment_refs or 'none'}",
            f"Linked Artifact Refs: {report.linked_artifact_refs or 'none'}",
            "",
            "LINKED ASSIGNMENT SUMMARIES",
            "---------------------------",
        ]

        if not report.linked_assignments:
            lines.append("none")
        else:
            for assignment in report.linked_assignments:
                lines.extend(
                    [
                        f"- {assignment.label} ({assignment.assignment_ref})",
                        f"  Status: {assignment.status}",
                        f"  Runtime Target: {assignment.runtime_target_ref or 'none'}",
                        f"  Runtime Task Ref: {assignment.runtime_task_ref or 'none'}",
                        f"  Result Summary Ref: {assignment.result_summary_ref or 'none'}",
                        f"  Accepted Output Artifact: {assignment.accepted_output_artifact_path or 'none'}",
                        f"  Dependency Objective Node Refs: {assignment.dependency_objective_node_refs or 'none'}",
                    ]
                )

        lines.extend(
            [
                "",
                "FUTURE JUDGMENT READINESS",
                "-------------------------",
                f"Local Objective Node Ref: {report.selected_node_id}",
                f"Parent Objective Node Ref: {report.parent_node_id or 'none'}",
                f"Lineage Refs: {report.lineage_refs or 'none'}",
                f"Objective Field Ref: {report.future_judgment_objective_field_ref or 'none'}",
                f"Lineage Ref: {report.future_judgment_lineage_ref or 'none'}",
                f"Context Policy Ref: {report.future_judgment_context_policy_ref or 'none'}",
                f"Judgment Notes: {report.judgment_metadata_notes or 'none'}",
                "Judgment Control: none — inspector visibility only.",
                "",
                "METADATA HEALTH",
                "---------------",
                f"Metadata Contract Present: {bool(report.metadata_contract)}",
                f"Metadata Contract Valid: {report.metadata_contract_valid}",
                f"Metadata Contract Warnings: {report.metadata_contract_warnings if report.metadata_contract_warnings else 'none'}",
            ]
        )

        return "\n".join(lines)

    def _get_objective_tree_inspector_target_node_id(self, tree) -> str:
        """
        V4.13.1 target-node resolver.

        Uses selected_objective_node_id when present and valid.
        Otherwise falls back to the tree root.
        """

        if tree is None:
            return ""

        selected_node_id = getattr(self, "selected_objective_node_id", None)

        if selected_node_id and selected_node_id in tree.nodes_by_id:
            return selected_node_id

        root = tree.get_root_node()

        if root is None:
            return ""

        return root.objective_node_id

    def _format_objective_tree_inspector_window(self) -> str:
        """
        V4.13.1 read-only ObjectiveTree inspector report.

        Uses objective_tree_inspector.py instead of reimplementing V4.12
        inspector logic in the UI.
        """

        tree = CrankshaftUIShell._get_objective_tree_for_inspector(self)

        if tree is None:
            return "\n".join(
                [
                    "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR",
                    "============================================",
                    "",
                    "EMPTY STATE",
                    "-----------",
                    "No ObjectiveTree state is currently available.",
                    "",
                    "This is safe. V4.13.1 is a read-only inspector surface.",
                    "",
                    "BOUNDARY",
                    "--------",
                    "- Does not mutate ObjectiveTree.",
                    "- Does not create ParentOrchestrationUnit.",
                    "- Does not create ChildWorkAssignments.",
                    "- Does not create RuntimeTasks.",
                    "- Does not mutate RuntimeTopology.",
                    "- Does not execute work.",
                    "- Does not redraw the map.",
                ]
            )

        target_node_id = CrankshaftUIShell._get_objective_tree_inspector_target_node_id(
            self,
            tree,
        )

        if not target_node_id:
            return "\n".join(
                [
                    "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR",
                    "============================================",
                    "",
                    "EMPTY STATE",
                    "-----------",
                    "ObjectiveTree exists, but no root or selected objective node is available.",
                    "",
                    "BOUNDARY",
                    "--------",
                    "- Read-only inspector.",
                    "- No ObjectiveTree mutation.",
                    "- No runtime execution.",
                ]
            )

        try:
            detail = format_objective_tree_node_inspection_with_metadata_detail(
                tree=tree,
                objective_node_id=target_node_id,
                parent_unit=getattr(self, "parent_orchestration_unit", None),
            )
        except Exception as exc:
            return "\n".join(
                [
                    "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR",
                    "============================================",
                    "",
                    "INSPECTOR ERROR",
                    "---------------",
                    f"Failed to inspect ObjectiveTree node: {exc}",
                    "",
                    "BOUNDARY",
                    "--------",
                    "- Error reporting only.",
                    "- No ObjectiveTree mutation.",
                    "- No RuntimeTask creation.",
                    "- No RuntimeTopology mutation.",
                    "- No execution.",
                ]
            )

        return "\n\n".join(
            [
                "PROJECT CRANKSHAFT — OBJECTIVETREE INSPECTOR",
                "============================================",
                "V4.13.2 read-only UI state + selected-node bridge for V4.12 ObjectiveTree structure.",
                "",
                "WINDOW PURPOSE",
                "--------------",
                "Show selected/root ObjectiveTree node identity, lineage, children, metadata/provenance, parent orchestration links, artifact refs, and future Judgment-ready references.",
                "",
                "BOUNDARY",
                "--------",
                "- Does not mutate ObjectiveTree.",
                "- Does not create ParentOrchestrationUnit.",
                "- Does not create ChildWorkAssignments.",
                "- Does not create RuntimeTasks.",
                "- Does not mutate RuntimeTopology.",
                "- Does not execute work.",
                "- Does not redraw the map.",
                "- Does not provide manual tree editing or drag/drop reparenting.",
                "",
                CrankshaftUIShell._format_objective_tree_selection_state(
                    self,
                    tree,
                ),
                "",
                f"Target Objective Node: {target_node_id}",
                "",
                CrankshaftUIShell._format_objective_tree_inspector_detail_summary(
                    self,
                    tree,
                    target_node_id,
                ),
                "",
                CrankshaftUIShell._format_selected_node_decomposition_status(self),
                "",
                detail,
            ]
        )

    # ============================================================
    # V3.3 JUDGMENT DIAGNOSTICS WINDOW
    # ============================================================

    def open_judgment_diagnostics_window(self) -> None:
        """
        V3.3 standalone Judgment Diagnostics window.

        Purpose:
        - keep raw judgment data out of the already-crowded main inspector
        - give the operator/developer a focused tuning view
        - preserve judgment as read-only diagnostics

        This window does not control completion, routing, runtime state,
        objective writing, or context injection.
        """

        if (
            self.judgment_diagnostics_window is not None
            and self.judgment_diagnostics_window.winfo_exists()
        ):
            self.judgment_diagnostics_window.lift()
            self.judgment_diagnostics_window.focus_force()
            self._refresh_judgment_diagnostics_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft - Judgment Diagnostics")
        window.geometry("980x760")
        window.minsize(760, 520)
        window.configure(bg=self.colors["bg_main"])
        window.protocol("WM_DELETE_WINDOW", self._close_judgment_diagnostics_window)

        window.columnconfigure(0, weight=1)
        window.rowconfigure(1, weight=1)

        header_frame = ttk.Frame(window, padding=(10, 8), style="Dark.TFrame")
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.columnconfigure(0, weight=1)

        ttk.Label(
            header_frame,
            text="Artificial Judgment Diagnostics",
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w")

        ttk.Button(
            header_frame,
            text="Refresh",
            command=self._refresh_judgment_diagnostics_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            header_frame,
            text="Close",
            command=self._close_judgment_diagnostics_window,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        body_frame = ttk.Frame(window, padding=(10, 0, 10, 10), style="Dark.TFrame")
        body_frame.grid(row=1, column=0, sticky="nsew")
        body_frame.columnconfigure(0, weight=1)
        body_frame.rowconfigure(0, weight=1)

        text = ScrolledText(
            body_frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=10,
            pady=10,
        )
        text.grid(row=0, column=0, sticky="nsew")

        self.judgment_diagnostics_window = window
        self.judgment_diagnostics_text = text

        self._refresh_judgment_diagnostics_window()

    def _close_judgment_diagnostics_window(self) -> None:
        if (
            self.judgment_diagnostics_window is not None
            and self.judgment_diagnostics_window.winfo_exists()
        ):
            self.judgment_diagnostics_window.destroy()

        self.judgment_diagnostics_window = None
        self.judgment_diagnostics_text = None

    def _refresh_judgment_diagnostics_window(self) -> None:
        if self.judgment_diagnostics_text is None:
            return

        if (
            self.judgment_diagnostics_window is None
            or not self.judgment_diagnostics_window.winfo_exists()
        ):
            self.judgment_diagnostics_window = None
            self.judgment_diagnostics_text = None
            return

        try:
            content = self._format_standalone_judgment_diagnostics_window()
        except Exception as exc:
            import traceback

            content = (
                "PROJECT CRANKSHAFT — JUDGMENT DIAGNOSTICS\n"
                "=========================================\n\n"
                "DIAGNOSTICS FORMATTER ERROR\n"
                "---------------------------\n"
                f"{type(exc).__name__}: {exc}\n\n"
                "TRACEBACK\n"
                "---------\n"
                f"{traceback.format_exc()}"
            )

        if not content:
            content = (
                "PROJECT CRANKSHAFT — JUDGMENT DIAGNOSTICS\n"
                "=========================================\n\n"
                "No diagnostics content was produced."
            )

        self.judgment_diagnostics_text.configure(state="normal")
        self.judgment_diagnostics_text.delete("1.0", "end")
        self.judgment_diagnostics_text.insert("1.0", content)
        self.judgment_diagnostics_text.configure(state="disabled")
        self.judgment_diagnostics_text.see("1.0")

    def _format_objective_integrity_preview(self) -> str:
        """
        V3.4 compact objective integrity preview.

        Shows whether the active objective is flowing correctly through:
        job -> triad -> nodes -> reports -> packets -> judgment field.

        This is read-only inspection.
        It does not decompose objectives, route agents, or change runtime state.
        """

        try:
            snapshot = build_objective_integrity_snapshot(self.cycle)
        except Exception as exc:
            return (
                "OBJECTIVE INTEGRITY\n"
                "-------------------\n"
                f"Objective integrity snapshot failed: {exc}"
            )

        warnings = (
            ", ".join(snapshot.warning_flags)
            if snapshot.warning_flags
            else "none"
        )

        failed_checks = [
            check
            for check in snapshot.checks
            if not check.passed
        ]

        lines = [
            "OBJECTIVE INTEGRITY",
            "-------------------",
            f"Consistent: {snapshot.is_consistent}",
            f"Warnings: {warnings}",
            f"Failed Checks: {len(failed_checks)}",
            "",
            "Active Objective Route:",
            f"  Root Field: {snapshot.root_objective.field_id or 'none'}",
            f"  Root Label: {snapshot.root_objective.label or 'none'}",
            f"  Local Field: {snapshot.local_objective.field_id or 'none'}",
            f"  Local Label: {snapshot.local_objective.label or 'none'}",
            f"  Local Parent: {snapshot.local_objective.parent_field_id or 'none'}",
            f"  Triad Objective Ref: {snapshot.triad_objective_ref or 'none'}",
            f"  Engine Source Ref: {snapshot.engine_objective_field.source_objective_ref or 'none'}",
            f"  Engine Field Size: {snapshot.engine_objective_field.field_size}",
            "",
            "Engine Objective Points:",
        ]

        if not snapshot.engine_objective_field.points:
            lines.append("  none")
        else:
            for point in snapshot.engine_objective_field.points:
                lines.append(f"  - {point.name}: {point.text}")

        if failed_checks:
            lines.extend(
                [
                    "",
                    "Failed Objective Checks:",
                ]
            )

            for check in failed_checks:
                lines.extend(
                    [
                        f"  - {check.check_name}",
                        f"    expected={check.expected_ref or 'none'}",
                        f"    actual={check.actual_ref or 'none'}",
                    ]
                )

        return "\n".join(lines)
    
    def _format_objective_field_details_preview(self) -> str:
        """
        V3.4 full objective field detail preview.

        Purpose:
        - show the full root/local objective formulations
        - help inspect whether the objective is merely connected or actually useful
        - prepare for later objective hierarchy / decomposition work

        This is read-only inspection.
        """

        try:
            snapshot = build_objective_integrity_snapshot(self.cycle)
        except Exception as exc:
            return (
                "OBJECTIVE FIELD DETAILS\n"
                "-----------------------\n"
                f"Objective field detail snapshot failed: {exc}"
            )

        lines = [
            "OBJECTIVE FIELD DETAILS",
            "-----------------------",
            format_objective_field_summary(
                snapshot.root_objective,
                title="ROOT OBJECTIVE FIELD DETAIL",
            ),
            "",
            format_objective_field_summary(
                snapshot.local_objective,
                title="LOCAL OBJECTIVE FIELD DETAIL",
            ),
        ]

        return "\n".join(lines)

    def _format_standalone_judgment_diagnostics_window(self) -> str:
        """
        Standalone Judgment Diagnostics window content.

        V3.4 view order:
        - runtime snapshot
        - objective integrity
        - objective quality
        - objective field details
        - judgment calibration / visual signal preview / raw judgment
        """

        selected_label = self._current_selected_label()

        lines = [
            "PROJECT CRANKSHAFT — JUDGMENT DIAGNOSTICS",
            "=========================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "Read-only Artificial Judgment diagnostics for tuning and inspection.",
            "This view does not control runtime, completion, routing, objectives, or context.",
            "",
            "RUNTIME SNAPSHOT",
            "----------------",
            f"Status: {self.cycle.cycle_state.status}",
            f"Stage: {self.cycle.cycle_state.stage.value}",
            f"Current Cycle: {self.cycle.cycle_state.cycle_id}",
            f"Selected Target: {selected_label}",
            f"Triad: {self.cycle.triad.triad_id}",
            f"Triad Health: {self.cycle.triad.latest_health or 'UNKNOWN'}",
            f"Triad Status: {self.cycle.triad.status}",
            "",
            self._format_objective_integrity_preview(),
            "",
            self._format_objective_quality_preview(),
            "",
            self._format_objective_field_details_preview(),
            "",
            self._format_objective_tree_preview(),
            "",
            self._format_hierarchy_reporting_preview(),
            "",
            self._format_objective_decomposition_draft_preview(),
            "",
            self._format_objective_decomposition_approval_preview(),
            "",
            self._format_hierarchy_stabilization_snapshot(),
            "",
            self._format_judgment_calibration_preview(),
            "",
            "RAW JUDGMENT VIEW",
            "-----------------",
            self._format_latest_judgment_diagnostics_view(),
        ]

        return "\n".join(lines)
    
    def _format_objective_quality_preview(self) -> str:
        """
        V3.4 objective quality preview.

        Shows whether the active objective is specific enough to guide work.

        This is read-only inspection.
        It does not decompose objectives, create sub-objectives, route agents,
        modify runtime state, or affect Completion/Judgment.
        """

        try:
            assessment = build_objective_quality_assessment(self.cycle)
        except Exception as exc:
            return (
                "OBJECTIVE QUALITY PREVIEW\n"
                "-------------------------\n"
                f"Objective quality assessment failed: {exc}"
            )

        return format_objective_quality_assessment(assessment)

        if history is None:
            lines.extend(
                [
                    "JUDGMENT CALIBRATION SNAPSHOT",
                    "-----------------------------",
                    "Judgment history storage is not available.",
                    "",
                    "RAW JUDGMENT VIEW",
                    "-----------------",
                    self._format_latest_judgment_diagnostics_view(),
                ]
            )

            return "\n".join(lines)

        pairwise_recent = history.get_recent_pairwise_observations(limit=8)
        local_recent = history.get_recent_local_structure_observations(limit=8)
        packet_recent = history.get_recent_discrete_packet_temporal_observations(limit=8)

        latest_pairwise = pairwise_recent[-1] if pairwise_recent else None
        latest_local = local_recent[-1] if local_recent else None
        latest_packet = packet_recent[-1] if packet_recent else None

        pairwise_warning_count = sum(
            len(observation.warning_flags)
            for observation in pairwise_recent
        )
        local_warning_count = sum(
            len(observation.warning_flags)
            for observation in local_recent
        )
        packet_warning_count = sum(
            len(observation.warning_flags)
            for observation in packet_recent
        )

        total_recent_warning_count = (
            pairwise_warning_count
            + local_warning_count
            + packet_warning_count
        )

        triad_signal = build_triad_judgment_visual_signal(
            history=history,
            triad_ref=self.cycle.triad.triad_id,
            limit=8,
        )

        node_refs = [
            node.node_id
            for node in self.cycle.nodes
        ]

        node_signals_by_ref = build_node_judgment_visual_signals(
            history=history,
            node_refs=node_refs,
            limit=8,
        )

        node_signals = [
            node_signals_by_ref[node_ref]
            for node_ref in node_refs
            if node_ref in node_signals_by_ref
        ]

        attention_lines = []

        if latest_pairwise is not None and latest_pairwise.warning_flags:
            attention_lines.append(
                "Latest pairwise warnings: "
                + ", ".join(latest_pairwise.warning_flags)
            )

        if latest_local is not None and latest_local.warning_flags:
            attention_lines.append(
                "Latest local structure warnings: "
                + ", ".join(latest_local.warning_flags)
            )

        if latest_packet is not None and latest_packet.warning_flags:
            attention_lines.append(
                "Latest packet temporal warnings: "
                + ", ".join(latest_packet.warning_flags)
            )

        attention_lines.extend(triad_signal.reasons)

        if not attention_lines:
            attention_lines.append("No latest warning flags are active.")

        lines.extend(
            [
                "JUDGMENT CALIBRATION SNAPSHOT",
                "-----------------------------",
                f"Pairwise Observations: {history.count_pairwise_observations()}",
                f"Local Structure Observations: {history.count_local_structure_observations()}",
                (
                    "Discrete Packet Temporal Observations: "
                    f"{history.count_discrete_packet_temporal_observations()}"
                ),
                f"Total Judgment Observations: {history.count_total_observations()}",
                "",
                "RECENT WARNING LOAD",
                "-------------------",
                f"Recent Pairwise Warning Count: {pairwise_warning_count}",
                f"Recent Local Structure Warning Count: {local_warning_count}",
                f"Recent Packet Temporal Warning Count: {packet_warning_count}",
                f"Total Recent Warning Count: {total_recent_warning_count}",
                "",
                "VISUAL SIGNAL PREVIEW",
                "---------------------",
                "These are display-only preview signals. They do not affect runtime behavior.",
                "",
                "Triad Signal:",
                format_judgment_visual_signal_compact(triad_signal),
                "",
                "Node Signals:",
                format_judgment_visual_signals_compact(node_signals),
                "",
                "LATEST SIGNAL SNAPSHOT",
                "----------------------",
            ]
        )

        if latest_pairwise is not None:
            lines.extend(
                [
                    (
                        "Pairwise: "
                        f"{latest_pairwise.source_node_ref} -> "
                        f"{latest_pairwise.target_node_ref}"
                    ),
                    f"  regional_progress={latest_pairwise.regional_progress:.3f}",
                    f"  local_coherence={latest_pairwise.local_coherence:.3f}",
                    f"  field_motion_mag={latest_pairwise.field_motion_mag:.3f}",
                    (
                        "  dominant="
                        f"{latest_pairwise.dominant_field_point_t} -> "
                        f"{latest_pairwise.dominant_field_point_t1}"
                    ),
                ]
            )
        else:
            lines.append("Pairwise: none")

        if latest_local is not None:
            lines.extend(
                [
                    "",
                    f"Local Structure: cycle={latest_local.cycle_id}",
                    f"  internal={latest_local.internal_coherence:.3f}",
                    f"  path={latest_local.path_coherence:.3f}",
                    f"  span={latest_local.span_coherence:.3f}",
                    f"  bend={latest_local.structural_bend:.3f}",
                    f"  turn={latest_local.field_turn_alignment:.3f}",
                    f"  efficiency={latest_local.structural_efficiency:.3f}",
                    f"  net_progress={latest_local.triad_net_progress:.3f}",
                    f"  progress_flip={latest_local.progress_flip}",
                    f"  dominant={latest_local.dominant_sequence}",
                ]
            )
        else:
            lines.extend(["", "Local Structure: none"])

        if latest_packet is not None:
            lines.extend(
                [
                    "",
                    (
                        "Discrete Packet Temporal: "
                        f"{latest_packet.packet_a_cycle_id} -> "
                        f"{latest_packet.packet_b_cycle_id}"
                    ),
                    f"  temporal_index={latest_packet.temporal_index}",
                    f"  delta_net={latest_packet.delta_triad_net_progress:.3f}",
                    f"  delta_internal={latest_packet.delta_internal_coherence:.3f}",
                    f"  delta_path={latest_packet.delta_path_coherence:.3f}",
                    f"  delta_span={latest_packet.delta_span_coherence:.3f}",
                    f"  delta_bend={latest_packet.delta_structural_bend:.3f}",
                    f"  delta_turn={latest_packet.delta_field_turn_alignment:.3f}",
                    f"  delta_efficiency={latest_packet.delta_structural_efficiency:.3f}",
                    f"  directional_flip={latest_packet.directional_flip}",
                    f"  dominant_changed={latest_packet.dominant_sequence_changed}",
                ]
            )
        else:
            lines.extend(["", "Discrete Packet Temporal: none"])

        lines.extend(
            [
                "",
                "TUNING ATTENTION",
                "----------------",
            ]
        )

        for attention_line in attention_lines:
            lines.append(f"- {attention_line}")

        lines.extend(
            [
                "",
                "RAW JUDGMENT VIEW",
                "-----------------",
                self._format_latest_judgment_diagnostics_view(),
            ]
        )

        return "\n".join(lines)
    
    def _format_objective_tree_preview(self) -> str:
        """
        V4.0 objective tree preview.

        Shows the current single-triad runtime objective as a V4 ObjectiveTree.

        This is read-only diagnostic visibility.
        It does not decompose objectives, create child triads, route agents,
        spawn triads, or modify runtime state.
        """

        try:
            tree = build_objective_tree_from_cycle(self.cycle)
            validation = validate_objective_tree(tree)
        except Exception as exc:
            return (
                "OBJECTIVE TREE PREVIEW\n"
                "----------------------\n"
                f"Objective tree preview failed: {exc}"
            )

        return "\n\n".join(
            [
                "OBJECTIVE TREE PREVIEW",
                "----------------------",
                "Read-only V4.0 hierarchy view built from the current runtime objective.",
                "",
                format_objective_tree(tree),
                "",
                format_objective_tree_validation_result(validation),
            ]
        )
    
    def _format_runtime_topology_preview(self, tree=None) -> str:
        """
        V4.8 runtime topology preview.

        Shows the read-only RuntimeTopology snapshot built from the current
        Microcycle. This is the backend structure that future manual structure
        buttons will eventually act on.

        This does not mutate Microcycle, spawn agents, route work, run multiple
        triads, or affect Completion/Judgment.
        """

        try:
            if tree is None:
                tree = self._get_objective_tree_state()
                topology = self._get_runtime_topology_state()
            else:
                topology = self._get_runtime_topology_state()

            validation = validate_runtime_topology(
                topology,
                objective_tree=tree,
            )

            validation = validate_runtime_topology(
                topology,
                objective_tree=tree,
            )

        except Exception as exc:
            return (
                "RUNTIME TOPOLOGY PREVIEW\n"
                "------------------------\n"
                f"Runtime topology preview failed: {exc}"
            )

        return "\n\n".join(
            [
                "RUNTIME TOPOLOGY PREVIEW",
                "------------------------",
                "Read-only V4.8 runtime/node topology snapshot.",
                "This is separate from ObjectiveTree and does not mutate live runtime.",
                "",
                format_runtime_topology(topology),
                "",
                format_runtime_topology_validation_result(validation),
            ]
        )

    def _format_objective_hierarchy_window(self) -> str:
        """
        V4.7 dedicated objective hierarchy view.

        This extracts the hierarchy-facing information that had been piling up
        inside Judgment Diagnostics and presents it as its own read-only view.

        This does not mutate ObjectiveTree, approve proposals, spawn triads,
        route work, or affect Completion/Judgment.
        """

        try:
            tree = self._get_objective_tree_state()
            topology = self._get_runtime_topology_state()

            registry = build_triad_registry_from_cycle(
                self.cycle,
                objective_tree=tree,
            )

            tree_validation = validate_objective_tree(tree)
            registry_validation = validate_triad_registry(
                registry,
                objective_tree=tree,
            )
            topology_validation = validate_runtime_topology(
                topology,
                objective_tree=tree,
            )

            root = tree.get_root_node()
            if root is None:
                raise ValueError("Objective tree has no root node.")

            children = tree.get_children(root.objective_node_id)
            local_node = children[0] if children else None

            root_summary = build_objective_node_progress_summary(
                tree,
                root.objective_node_id,
                triad_registry=registry,
            )

            root_rollup = build_parent_objective_rollup(
                tree,
                root.objective_node_id,
                triad_registry=registry,
            )

            local_summary_text = "No local objective child is available."
            local_path_text = "none"

            if local_node is not None:
                local_summary = build_objective_node_progress_summary(
                    tree,
                    local_node.objective_node_id,
                    triad_registry=registry,
                )
                local_summary_text = format_objective_node_progress_summary(
                    local_summary
                )
                local_path_text = self._format_objective_node_path_for_hierarchy_window(
                    tree,
                    local_node.objective_node_id,
                )

            integrity = build_objective_integrity_snapshot(self.cycle)
            quality = build_objective_quality_assessment(self.cycle)

            proposal = build_objective_decomposition_proposal_from_cycle(
                self.cycle,
                notes="V4.7 hierarchy window proposal preview only.",
            )

            proposal_lines = []
            if proposal.proposed_children:
                for index, child in enumerate(proposal.proposed_children[:5], start=1):
                    proposal_lines.append(
                        f"{index}. {child.label} "
                        f"[priority={child.priority}, artifact={child.suggested_artifact_target or 'none'}]"
                    )
            else:
                proposal_lines.append("No proposed children available.")

        except Exception as exc:
            return (
                "PROJECT CRANKSHAFT — OBJECTIVE HIERARCHY\n"
                "========================================\n\n"
                f"Objective hierarchy view failed: {exc}"
            )

        lines = [
            "PROJECT CRANKSHAFT — OBJECTIVE HIERARCHY",
            "========================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "Read-only hierarchy-facing view for V4.7 UI reflection.",
            "This window separates hierarchy inspection from Judgment diagnostics.",
            "It does not mutate objectives, approve proposals, spawn triads, route work, or affect Completion/Judgment.",
            "",
            "RUNTIME / STRUCTURE STATUS",
            "--------------------------",
            f"Cycle: {self.cycle.cycle_state.cycle_id}",
            f"Stage: {self.cycle.cycle_state.stage.value}",
            f"Triad: {self.cycle.triad.triad_id}",
            f"Tree Valid: {tree_validation.is_valid}",
            f"Registry Valid: {registry_validation.is_valid}",
            f"Runtime Topology Valid: {topology_validation.is_valid}",
            f"Objective Integrity Consistent: {integrity.is_consistent}",
            f"Objective Quality State: {quality.quality_state}",
            "",
            "OBJECTIVE TREE",
            "--------------",
            format_objective_tree(tree),
            "",
            self._format_runtime_topology_preview(tree),
            "",
            "SELECTED / ACTIVE OBJECTIVE PATH",
            "--------------------------------",
            local_path_text,
            "",
            "ROOT OBJECTIVE SUMMARY",
            "----------------------",
            format_objective_node_progress_summary(root_summary),
            "",
            "LOCAL OBJECTIVE SUMMARY",
            "-----------------------",
            local_summary_text,
            "",
            "ROOT ROLLUP",
            "-----------",
            format_parent_objective_rollup(root_rollup),
            "",
            "TRIAD ASSIGNMENTS",
            "-----------------",
        ]

        if registry.triads_by_ref:
            for triad_ref, registration in registry.triads_by_ref.items():
                lines.append(
                    f"- {triad_ref}: "
                    f"label={registration.label}, "
                    f"status={registration.status}, "
                    f"assigned_objective_node={registration.assigned_objective_node_id or 'none'}"
                )
        else:
            lines.append("No triads are registered.")

        lines.extend(
            [
                "",
                "OBJECTIVE INTEGRITY / QUALITY",
                "-----------------------------",
                f"Integrity Consistent: {integrity.is_consistent}",
                f"Integrity Warnings: {', '.join(integrity.warning_flags) if integrity.warning_flags else 'none'}",
                f"Quality State: {quality.quality_state}",
                f"Quality Issues: {', '.join(quality.issue_flags) if quality.issue_flags else 'none'}",
                "",
                "DECOMPOSITION DRAFT SUMMARY",
                "---------------------------",
                "Draft proposal is shown as a summary only. Approval still belongs to the operator-approved workflow.",
            ]
        )

        lines.extend(proposal_lines)

        lines.extend(
            [
                "",
                "BOUNDARY NOTE",
                "-------------",
                "Objective hierarchy is structure, not autonomous routing.",
                "Judgment remains read-only.",
                "Completion retains stop/continue authority.",
                "No live multi-triad runtime is started from this view.",
            ]
        )

        return "\n".join(lines)

    def _format_objective_node_path_for_hierarchy_window(
        self,
        tree,
        objective_node_id: str,
    ) -> str:
        """
        Small V4.7 UI helper for formatting a selected/local objective path
        without adding new ObjectiveTree behavior.
        """

        try:
            path_nodes = tree.get_path_from_root(objective_node_id)
        except Exception as exc:
            return f"Path unavailable: {exc}"

        if not path_nodes:
            return "none"

        return " > ".join(node.label for node in path_nodes)

    def _format_hierarchy_reporting_preview(self) -> str:
        """
        V4.3 hierarchy reporting preview.

        Shows parent/child reporting and upward summary information built from:
        current cycle -> ObjectiveTree -> TriadRegistry -> hierarchy reports.

        This is read-only diagnostic visibility.
        It does not run parent triads, route work, spawn triads, mutate the tree,
        inject context, or affect Completion/Judgment.
        """

        try:
            tree = build_objective_tree_from_cycle(self.cycle)
            registry = build_triad_registry_from_cycle(
                self.cycle,
                objective_tree=tree,
            )

            root = tree.get_root_node()
            if root is None:
                raise ValueError("Objective tree has no root node.")

            root_summary = build_objective_node_progress_summary(
                tree,
                root.objective_node_id,
                triad_registry=registry,
            )

            root_rollup = build_parent_objective_rollup(
                tree,
                root.objective_node_id,
                triad_registry=registry,
            )

            children = tree.get_children(root.objective_node_id)
            local_summary_text = "No local objective child is available."

            if children:
                local_summary = build_objective_node_progress_summary(
                    tree,
                    children[0].objective_node_id,
                    triad_registry=registry,
                )
                local_summary_text = format_objective_node_progress_summary(
                    local_summary
                )

        except Exception as exc:
            return (
                "HIERARCHY REPORTING PREVIEW\n"
                "---------------------------\n"
                f"Hierarchy reporting preview failed: {exc}"
            )

        return "\n\n".join(
            [
                "HIERARCHY REPORTING PREVIEW",
                "---------------------------",
                "Read-only V4.3 upward-summary view built from the current runtime objective.",
                "",
                "ROOT OBJECTIVE SUMMARY",
                "----------------------",
                format_objective_node_progress_summary(root_summary),
                "",
                "LOCAL OBJECTIVE SUMMARY",
                "-----------------------",
                local_summary_text,
                "",
                "ROOT PARENT ROLLUP",
                "------------------",
                format_parent_objective_rollup(root_rollup),
            ]
        )

    def _format_objective_decomposition_draft_preview(self) -> str:
        """
        V4.4 objective decomposition draft preview.

        Shows an AI-assisted draft decomposition proposal generated from the
        current runtime objective.

        This is read-only diagnostic visibility.
        It does not mutate ObjectiveTree, create triads, route work, approve
        proposals, rewrite objectives, or affect Completion/Judgment.
        """

        try:
            proposal = build_objective_decomposition_proposal_from_cycle(
                self.cycle,
                notes=(
                    "UI diagnostic preview only. This proposal has not been "
                    "approved and has not mutated the live ObjectiveTree."
                ),
            )
        except Exception as exc:
            return (
                "OBJECTIVE DECOMPOSITION DRAFT PREVIEW\n"
                "-------------------------------------\n"
                f"Decomposition draft preview failed: {exc}"
            )

        return "\n\n".join(
            [
                "OBJECTIVE DECOMPOSITION DRAFT PREVIEW",
                "-------------------------------------",
                "Read-only V4.4 proposal view built from the current runtime objective.",
                "This draft does not mutate the live ObjectiveTree.",
                "",
                format_objective_decomposition_proposal(proposal),
            ]
        )

    def _format_objective_decomposition_approval_preview(self) -> str:
        """
        V4.5 operator-approved decomposition workflow preview.

        Builds a disposable ObjectiveTree from the current cycle, creates a
        draft decomposition proposal, applies one explicit sample operator
        approval decision to the disposable tree, and displays the resulting
        mutation record.

        This is read-only diagnostic visibility.
        It does not mutate a persistent live ObjectiveTree, create triads,
        route work, perform recursive expansion, or affect Completion/Judgment.
        """

        try:
            preview_tree = build_objective_tree_from_cycle(self.cycle)

            root = preview_tree.get_root_node()
            if root is None:
                raise ValueError("Preview ObjectiveTree has no root node.")

            proposal = build_objective_decomposition_proposal_from_cycle(
                self.cycle,
                notes=(
                    "V4.5 UI approval preview only. This proposal is being used "
                    "against a disposable preview tree."
                ),
            )

            if not proposal.proposed_children:
                raise ValueError("No proposed children are available for approval preview.")

            preview_child = proposal.proposed_children[0]

            decision = build_objective_decomposition_decision(
                proposal_id=proposal.proposal_id,
                proposed_child_id=preview_child.proposed_child_id,
                decision_type=DECOMPOSITION_DECISION_APPROVE,
                operator_note=(
                    "Sample UI preview approval. This demonstrates the V4.5 "
                    "approval gate without mutating live runtime structure."
                ),
            )

            mutation = apply_decomposition_decision_to_tree(
                tree=preview_tree,
                parent_objective_node_id=root.objective_node_id,
                proposal=proposal,
                decision=decision,
            )

        except Exception as exc:
            return (
                "OBJECTIVE DECOMPOSITION APPROVAL PREVIEW\n"
                "----------------------------------------\n"
                f"Approval preview failed: {exc}"
            )

        return "\n\n".join(
            [
                "OBJECTIVE DECOMPOSITION APPROVAL PREVIEW",
                "----------------------------------------",
                "Read-only V4.5 approval workflow preview.",
                "This uses a disposable preview tree and does not mutate live runtime structure.",
                "",
                "DRAFT PROPOSAL",
                "--------------",
                format_objective_decomposition_proposal(proposal),
                "",
                "SAMPLE OPERATOR DECISION",
                "------------------------",
                format_objective_decomposition_decision(decision),
                "",
                "APPROVAL MUTATION RECORD",
                "------------------------",
                format_approved_objective_tree_mutation(mutation),
                "",
                "RESULTING PREVIEW TREE",
                "----------------------",
                format_objective_tree(preview_tree),
            ]
        )

    def _format_hierarchy_stabilization_snapshot(self) -> str:
        """
        V4.6 hierarchy stabilization snapshot.

        Compact read-only review of whether the V4 hierarchy stack composes:
        ObjectiveTree, TriadRegistry, hierarchy reporting, decomposition draft,
        approval workflow preview, objective integrity, objective quality, and
        Judgment/Completion boundary preservation.

        This does not mutate live runtime state, spawn triads, route work, or
        change Completion/Judgment authority.
        """

        try:
            tree = build_objective_tree_from_cycle(self.cycle)
            registry = build_triad_registry_from_cycle(
                self.cycle,
                objective_tree=tree,
            )

            tree_validation = validate_objective_tree(tree)
            registry_validation = validate_triad_registry(
                registry,
                objective_tree=tree,
            )

            root = tree.get_root_node()
            if root is None:
                raise ValueError("Objective tree has no root node.")

            root_rollup = build_parent_objective_rollup(
                tree,
                root.objective_node_id,
                triad_registry=registry,
            )

            proposal = build_objective_decomposition_proposal_from_cycle(
                self.cycle,
                notes="V4.6 stabilization snapshot proposal availability check.",
            )

            proposal_available = bool(proposal.proposed_children)

            approval_preview_status = "not_available"
            if proposal_available:
                preview_tree = build_objective_tree_from_cycle(self.cycle)
                preview_root = preview_tree.get_root_node()

                if preview_root is not None:
                    preview_child = proposal.proposed_children[0]
                    preview_decision = build_objective_decomposition_decision(
                        proposal_id=proposal.proposal_id,
                        proposed_child_id=preview_child.proposed_child_id,
                        decision_type=DECOMPOSITION_DECISION_APPROVE,
                        operator_note=(
                            "V4.6 stabilization snapshot approval preview. "
                            "Disposable tree only."
                        ),
                    )
                    preview_mutation = apply_decomposition_decision_to_tree(
                        tree=preview_tree,
                        parent_objective_node_id=preview_root.objective_node_id,
                        proposal=proposal,
                        decision=preview_decision,
                    )
                    approval_preview_status = preview_mutation.mutation_status

            integrity = build_objective_integrity_snapshot(self.cycle)
            quality = build_objective_quality_assessment(self.cycle)

            pairwise_count = 0
            local_structure_count = 0
            packet_temporal_count = 0

            if hasattr(self.cycle, "judgment_history"):
                pairwise_count = len(self.cycle.judgment_history.pairwise_observations)
                local_structure_count = len(
                    self.cycle.judgment_history.local_structure_observations
                )
                packet_temporal_count = len(
                    self.cycle.judgment_history.discrete_packet_temporal_observations
                )

            completion_count = 0
            if hasattr(self.cycle, "completion_decisions"):
                completion_count = len(self.cycle.completion_decisions)

        except Exception as exc:
            return (
                "HIERARCHY STABILIZATION SNAPSHOT\n"
                "--------------------------------\n"
                f"Hierarchy stabilization snapshot failed: {exc}"
            )

        lines = [
            "HIERARCHY STABILIZATION SNAPSHOT",
            "--------------------------------",
            "Read-only V4.6 structural review checkpoint.",
            "This snapshot does not mutate live runtime state.",
            "",
            "STACK STATUS",
            "------------",
            f"ObjectiveTree Valid: {tree_validation.is_valid}",
            f"TriadRegistry Valid: {registry_validation.is_valid}",
            f"Objective Integrity Consistent: {integrity.is_consistent}",
            f"Objective Quality State: {quality.quality_state}",
            f"Hierarchy Rollup Child Count: {root_rollup.total_child_count}",
            f"Decomposition Proposal Available: {proposal_available}",
            f"Approval Preview Status: {approval_preview_status}",
            "",
            "BOUNDARY CHECK",
            "--------------",
            "Judgment remains read-only.",
            "Completion retains stop/continue authority.",
            "Hierarchy preview does not spawn triads.",
            "Hierarchy preview does not route work.",
            "Hierarchy preview does not mutate persistent live structure.",
            "",
            "CURRENT COUNTS",
            "--------------",
            f"ObjectiveTree Nodes: {len(tree.nodes_by_id)}",
            f"Registered Triads: {len(registry.triads_by_ref)}",
            f"Completion Decisions: {completion_count}",
            f"Pairwise Judgment Observations: {pairwise_count}",
            f"Local-Structure Judgment Observations: {local_structure_count}",
            f"Packet-Temporal Judgment Observations: {packet_temporal_count}",
            "",
            "OBJECTIVE TREE VALIDATION",
            "-------------------------",
            format_objective_tree_validation_result(tree_validation),
            "",
            "TRIAD REGISTRY VALIDATION",
            "-------------------------",
            format_triad_registry_validation_result(registry_validation),
            "",
            "ROOT HIERARCHY ROLLUP",
            "---------------------",
            format_parent_objective_rollup(root_rollup),
            "",
            "OBJECTIVE INTEGRITY STATUS",
            "--------------------------",
            f"Consistent: {integrity.is_consistent}",
            f"Warnings: {', '.join(integrity.warning_flags) if integrity.warning_flags else 'none'}",
            "",
            "OBJECTIVE QUALITY STATUS",
            "------------------------",
            f"Quality State: {quality.quality_state}",
            f"Issue Flags: {', '.join(quality.issue_flags) if quality.issue_flags else 'none'}",
        ]

        return "\n".join(lines)

    def _format_judgment_calibration_preview(self) -> str:
        """
        V3.3/V3.4 compact judgment calibration and visual signal preview.

        This is display-only. It does not affect runtime behavior.
        """

        history = getattr(self.cycle, "judgment_history", None)

        if history is None:
            return (
                "JUDGMENT CALIBRATION SNAPSHOT\n"
                "-----------------------------\n"
                "Judgment history storage is not available."
            )

        pairwise_recent = history.get_recent_pairwise_observations(limit=8)
        local_recent = history.get_recent_local_structure_observations(limit=8)
        packet_recent = history.get_recent_discrete_packet_temporal_observations(limit=8)

        latest_pairwise = pairwise_recent[-1] if pairwise_recent else None
        latest_local = local_recent[-1] if local_recent else None
        latest_packet = packet_recent[-1] if packet_recent else None

        pairwise_warning_count = sum(
            len(observation.warning_flags)
            for observation in pairwise_recent
        )
        local_warning_count = sum(
            len(observation.warning_flags)
            for observation in local_recent
        )
        packet_warning_count = sum(
            len(observation.warning_flags)
            for observation in packet_recent
        )

        total_recent_warning_count = (
            pairwise_warning_count
            + local_warning_count
            + packet_warning_count
        )

        triad_signal = build_triad_judgment_visual_signal(
            history=history,
            triad_ref=self.cycle.triad.triad_id,
            limit=8,
        )

        node_refs = [
            node.node_id
            for node in self.cycle.nodes
        ]

        node_signals_by_ref = build_node_judgment_visual_signals(
            history=history,
            node_refs=node_refs,
            limit=8,
        )

        node_signals = [
            node_signals_by_ref[node_ref]
            for node_ref in node_refs
            if node_ref in node_signals_by_ref
        ]

        attention_lines = []

        if latest_pairwise is not None and latest_pairwise.warning_flags:
            attention_lines.append(
                "Latest pairwise warnings: "
                + ", ".join(latest_pairwise.warning_flags)
            )

        if latest_local is not None and latest_local.warning_flags:
            attention_lines.append(
                "Latest local structure warnings: "
                + ", ".join(latest_local.warning_flags)
            )

        if latest_packet is not None and latest_packet.warning_flags:
            attention_lines.append(
                "Latest packet temporal warnings: "
                + ", ".join(latest_packet.warning_flags)
            )

        attention_lines.extend(triad_signal.reasons)

        if not attention_lines:
            attention_lines.append("No latest warning flags are active.")

        lines = [
            "JUDGMENT CALIBRATION SNAPSHOT",
            "-----------------------------",
            f"Pairwise Observations: {history.count_pairwise_observations()}",
            f"Local Structure Observations: {history.count_local_structure_observations()}",
            (
                "Discrete Packet Temporal Observations: "
                f"{history.count_discrete_packet_temporal_observations()}"
            ),
            f"Total Judgment Observations: {history.count_total_observations()}",
            "",
            "RECENT WARNING LOAD",
            "-------------------",
            f"Recent Pairwise Warning Count: {pairwise_warning_count}",
            f"Recent Local Structure Warning Count: {local_warning_count}",
            f"Recent Packet Temporal Warning Count: {packet_warning_count}",
            f"Total Recent Warning Count: {total_recent_warning_count}",
            "",
            "VISUAL SIGNAL PREVIEW",
            "---------------------",
            "These are display-only preview signals. They do not affect runtime behavior.",
            "",
            "Triad Signal:",
            format_judgment_visual_signal_compact(triad_signal),
            "",
            "Node Signals:",
            format_judgment_visual_signals_compact(node_signals),
            "",
            "LATEST SIGNAL SNAPSHOT",
            "----------------------",
        ]

        if latest_pairwise is not None:
            lines.extend(
                [
                    (
                        "Pairwise: "
                        f"{latest_pairwise.source_node_ref} -> "
                        f"{latest_pairwise.target_node_ref}"
                    ),
                    f"  regional_progress={latest_pairwise.regional_progress:.3f}",
                    f"  local_coherence={latest_pairwise.local_coherence:.3f}",
                    f"  field_motion_mag={latest_pairwise.field_motion_mag:.3f}",
                    (
                        "  dominant="
                        f"{latest_pairwise.dominant_field_point_t} -> "
                        f"{latest_pairwise.dominant_field_point_t1}"
                    ),
                ]
            )
        else:
            lines.append("Pairwise: none")

        if latest_local is not None:
            lines.extend(
                [
                    "",
                    f"Local Structure: cycle={latest_local.cycle_id}",
                    f"  internal={latest_local.internal_coherence:.3f}",
                    f"  path={latest_local.path_coherence:.3f}",
                    f"  span={latest_local.span_coherence:.3f}",
                    f"  bend={latest_local.structural_bend:.3f}",
                    f"  turn={latest_local.field_turn_alignment:.3f}",
                    f"  efficiency={latest_local.structural_efficiency:.3f}",
                    f"  net_progress={latest_local.triad_net_progress:.3f}",
                    f"  progress_flip={latest_local.progress_flip}",
                    f"  dominant={latest_local.dominant_sequence}",
                ]
            )
        else:
            lines.extend(["", "Local Structure: none"])

        if latest_packet is not None:
            lines.extend(
                [
                    "",
                    (
                        "Discrete Packet Temporal: "
                        f"{latest_packet.packet_a_cycle_id} -> "
                        f"{latest_packet.packet_b_cycle_id}"
                    ),
                    f"  temporal_index={latest_packet.temporal_index}",
                    f"  delta_net={latest_packet.delta_triad_net_progress:.3f}",
                    f"  delta_internal={latest_packet.delta_internal_coherence:.3f}",
                    f"  delta_path={latest_packet.delta_path_coherence:.3f}",
                    f"  delta_span={latest_packet.delta_span_coherence:.3f}",
                    f"  delta_bend={latest_packet.delta_structural_bend:.3f}",
                    f"  delta_turn={latest_packet.delta_field_turn_alignment:.3f}",
                    f"  delta_efficiency={latest_packet.delta_structural_efficiency:.3f}",
                    f"  directional_flip={latest_packet.directional_flip}",
                    f"  dominant_changed={latest_packet.dominant_sequence_changed}",
                ]
            )
        else:
            lines.extend(["", "Discrete Packet Temporal: none"])

        lines.extend(
            [
                "",
                "TUNING ATTENTION",
                "----------------",
            ]
        )

        for attention_line in attention_lines:
            lines.append(f"- {attention_line}")

        return "\n".join(lines)
    

    def _get_active_context_role_name(self) -> tuple[Optional[str], Optional[str]]:
        active_node = self.cycle.get_active_node()
        active_node_id = active_node.node_id if active_node is not None else None

        active_role_name = None
        if active_node_id is not None:
            try:
                assignment = get_assignment_for_node(self.cycle.job, active_node_id)
                active_role_name = assignment.role_name
            except ValueError:
                active_role_name = None

        return active_node_id, active_role_name

    def _format_current_context_view(self) -> str:
        active_node_id, active_role_name = self._get_active_context_role_name()

        return build_operator_context_view(
            self.cycle.job,
            self.cycle.reports,
            active_node_id=active_node_id,
            active_role_name=active_role_name,
        )

    def _format_latest_completion_decision_view(self) -> str:
        if not hasattr(self.cycle, "completion_decisions"):
            return "Completion decision storage is not available."

        if not self.cycle.completion_decisions:
            return "No completion decisions have been created yet."

        latest_decision = self.cycle.completion_decisions[-1]
        return format_completion_decision_for_operator(latest_decision)
    
    def _format_latest_judgment_diagnostics_view(self) -> str:
        """
        V3.2 read-only Artificial Judgment diagnostics.

        Compact UI view:
        - summary first
        - latest pairwise signal
        - latest local A/B/C structure signal
        - latest discrete packet temporal signal
        - recent pairwise flow rows
        - recent local triad structure rows
        - recent discrete packet temporal rows

        This displays judgment observations only.
        It does not affect completion, routing, runtime state, context, or operator authority.
        """

        if not hasattr(self.cycle, "judgment_history"):
            return "Judgment history storage is not available."

        history = self.cycle.judgment_history

        recent_pairwise = history.get_recent_pairwise_observations(limit=8)
        recent_local = history.get_recent_local_structure_observations(limit=8)
        recent_packet_temporal = (
            history.get_recent_discrete_packet_temporal_observations(limit=8)
        )

        if not recent_pairwise and not recent_local and not recent_packet_temporal:
            return "No Artificial Judgment observations are available yet."

        lines = [
            "JUDGMENT HISTORY SUMMARY",
            "========================",
            f"Total Pairwise Observations: {history.count_pairwise_observations()}",
            f"Total Local Structure Observations: {history.count_local_structure_observations()}",
            (
                "Total Discrete Packet Temporal Observations: "
                f"{history.count_discrete_packet_temporal_observations()}"
            ),
            f"Total Judgment Observations: {history.count_total_observations()}",
            "",
        ]

        if recent_pairwise:
            latest_pairwise = recent_pairwise[-1]

            latest_pairwise_warnings = (
                ", ".join(latest_pairwise.warning_flags)
                if latest_pairwise.warning_flags
                else "none"
            )

            lines.extend(
                [
                    "LATEST PAIRWISE SIGNAL",
                    "----------------------",
                    (
                        "Latest Pair: "
                        f"{latest_pairwise.source_node_ref} -> "
                        f"{latest_pairwise.target_node_ref}"
                    ),
                    f"Cycle: {latest_pairwise.cycle_id}",
                    f"Regional Progress: {latest_pairwise.regional_progress:.3f}",
                    f"Local Coherence: {latest_pairwise.local_coherence:.3f}",
                    f"Field Motion Magnitude: {latest_pairwise.field_motion_mag:.3f}",
                    (
                        "Dominant Field: "
                        f"{latest_pairwise.dominant_field_point_t} "
                        f"-> {latest_pairwise.dominant_field_point_t1}"
                    ),
                    f"Warnings: {latest_pairwise_warnings}",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "LATEST PAIRWISE SIGNAL",
                    "----------------------",
                    "No pairwise judgment observations are available yet.",
                    "",
                ]
            )

        if recent_local:
            latest_local = recent_local[-1]

            latest_local_warnings = (
                ", ".join(latest_local.warning_flags)
                if latest_local.warning_flags
                else "none"
            )

            lines.extend(
                [
                    "LATEST LOCAL TRIAD STRUCTURE",
                    "----------------------------",
                    f"Cycle: {latest_local.cycle_id}",
                    f"Internal Coherence: {latest_local.internal_coherence:.3f}",
                    f"Path Coherence: {latest_local.path_coherence:.3f}",
                    f"Span Coherence: {latest_local.span_coherence:.3f}",
                    f"Structural Bend: {latest_local.structural_bend:.3f}",
                    f"Field Turn Alignment: {latest_local.field_turn_alignment:.3f}",
                    f"Structural Efficiency: {latest_local.structural_efficiency:.3f}",
                    f"Triad Net Progress: {latest_local.triad_net_progress:.3f}",
                    f"Progress Flip: {latest_local.progress_flip}",
                    f"Dominant Sequence: {latest_local.dominant_sequence}",
                    f"Warnings: {latest_local_warnings}",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "LATEST LOCAL TRIAD STRUCTURE",
                    "----------------------------",
                    "No local structure judgment observations are available yet.",
                    "",
                ]
            )

        if recent_packet_temporal:
            latest_packet = recent_packet_temporal[-1]

            latest_packet_warnings = (
                ", ".join(latest_packet.warning_flags)
                if latest_packet.warning_flags
                else "none"
            )

            lines.extend(
                [
                    "LATEST DISCRETE PACKET TEMPORAL",
                    "-------------------------------",
                    (
                        "Latest Packet Pair: "
                        f"{latest_packet.packet_a_cycle_id} -> "
                        f"{latest_packet.packet_b_cycle_id}"
                    ),
                    f"Temporal Index: {latest_packet.temporal_index}",
                    f"Delta Triad Net Progress: {latest_packet.delta_triad_net_progress:.3f}",
                    f"Delta Internal Coherence: {latest_packet.delta_internal_coherence:.3f}",
                    f"Delta Path Coherence: {latest_packet.delta_path_coherence:.3f}",
                    f"Delta Span Coherence: {latest_packet.delta_span_coherence:.3f}",
                    f"Delta Structural Bend: {latest_packet.delta_structural_bend:.3f}",
                    f"Delta Field Turn Alignment: {latest_packet.delta_field_turn_alignment:.3f}",
                    f"Delta Structural Efficiency: {latest_packet.delta_structural_efficiency:.3f}",
                    f"Directional Consistency: {latest_packet.directional_consistency}",
                    f"Directional Flip: {latest_packet.directional_flip}",
                    f"Dominant Sequence Changed: {latest_packet.dominant_sequence_changed}",
                    f"Warnings: {latest_packet_warnings}",
                    "",
                ]
            )
        else:
            lines.extend(
                [
                    "LATEST DISCRETE PACKET TEMPORAL",
                    "-------------------------------",
                    "No discrete packet temporal observations are available yet.",
                    "",
                ]
            )

        lines.extend(
            [
                "RECENT PAIRWISE FLOW",
                "--------------------",
            ]
        )

        if recent_pairwise:
            for observation in recent_pairwise:
                warnings = (
                    ", ".join(observation.warning_flags)
                    if observation.warning_flags
                    else "none"
                )

                lines.extend(
                    [
                        (
                            f"- {observation.source_node_ref} -> "
                            f"{observation.target_node_ref} | "
                            f"cycle={observation.cycle_id}"
                        ),
                        (
                            f"  reg={observation.regional_progress:.3f} | "
                            f"coh={observation.local_coherence:.3f} | "
                            f"motion={observation.field_motion_mag:.3f}"
                        ),
                        (
                            f"  dominant={observation.dominant_field_point_t} "
                            f"-> {observation.dominant_field_point_t1}"
                        ),
                        f"  warnings={warnings}",
                        "",
                    ]
                )
        else:
            lines.extend(["No recent pairwise flow observations.", ""])

        lines.extend(
            [
                "RECENT LOCAL TRIAD STRUCTURE",
                "---------------------------",
            ]
        )

        if recent_local:
            for observation in recent_local:
                warnings = (
                    ", ".join(observation.warning_flags)
                    if observation.warning_flags
                    else "none"
                )

                lines.extend(
                    [
                        f"- cycle={observation.cycle_id}",
                        (
                            f"  internal={observation.internal_coherence:.3f} | "
                            f"path={observation.path_coherence:.3f} | "
                            f"span={observation.span_coherence:.3f}"
                        ),
                        (
                            f"  bend={observation.structural_bend:.3f} | "
                            f"turn={observation.field_turn_alignment:.3f} | "
                            f"eff={observation.structural_efficiency:.3f} | "
                            f"net={observation.triad_net_progress:.3f}"
                        ),
                        f"  flip={observation.progress_flip}",
                        f"  dominant={observation.dominant_sequence}",
                        f"  warnings={warnings}",
                        "",
                    ]
                )
        else:
            lines.extend(["No recent local triad structure observations.", ""])

        lines.extend(
            [
                "RECENT DISCRETE PACKET TEMPORAL",
                "-------------------------------",
            ]
        )

        if recent_packet_temporal:
            for observation in recent_packet_temporal:
                warnings = (
                    ", ".join(observation.warning_flags)
                    if observation.warning_flags
                    else "none"
                )

                lines.extend(
                    [
                        (
                            f"- {observation.packet_a_cycle_id} -> "
                            f"{observation.packet_b_cycle_id}"
                        ),
                        (
                            f"  dNet={observation.delta_triad_net_progress:.3f} | "
                            f"dInternal={observation.delta_internal_coherence:.3f} | "
                            f"dPath={observation.delta_path_coherence:.3f} | "
                            f"dSpan={observation.delta_span_coherence:.3f}"
                        ),
                        (
                            f"  dBend={observation.delta_structural_bend:.3f} | "
                            f"dTurn={observation.delta_field_turn_alignment:.3f} | "
                            f"dEff={observation.delta_structural_efficiency:.3f}"
                        ),
                        (
                            f"  directional_flip={observation.directional_flip} | "
                            f"dominant_changed={observation.dominant_sequence_changed}"
                        ),
                        f"  warnings={warnings}",
                        "",
                    ]
                )
        else:
            lines.append("No recent discrete packet temporal observations.")

        return "\n".join(lines).rstrip()

    # ============================================================
    # FORMATTERS
    # ============================================================

    def _format_node_artifact_panel(self, node_workspace) -> str:
        latest_report = self._latest_report_for_node(node_workspace.selected_node_id)

        readiness_vote = "none"
        readiness_confidence = "none"
        readiness_reason = "No readiness vote is available yet."

        if latest_report is not None:
            readiness_vote = latest_report.readiness_vote
            readiness_confidence = f"{latest_report.readiness_confidence:.2f}"
            readiness_reason = latest_report.readiness_reason

        lines = [
            "NODE OUTPUT",
            "===========",
            "",
            f"Selected Node: {node_workspace.selected_node_label}",
            f"Role: {node_workspace.latest_report_role or node_workspace.role_type}",
            f"Latest Report ID: {node_workspace.latest_report_id or 'none'}",
            "",
            "READINESS VOTE",
            "--------------",
            f"Vote: {readiness_vote}",
            f"Confidence: {readiness_confidence}",
            f"Reason: {readiness_reason}",
            "",
            "PRIMARY CONTRIBUTION",
            "--------------------",
            "",
            node_workspace.latest_turn_contribution or "No node output is available yet.",
            "",
            "",
            "HANDOFF / NEXT ACTION",
            "---------------------",
            "",
            node_workspace.latest_handoff_to_next or "No handoff is available yet.",
        ]
        return "\n".join(lines)

    def _format_triad_artifact_panel(self, triad_workspace) -> str:
        planner_report = None
        producer_report = None
        reviewer_report = None

        if hasattr(self.cycle, "reports"):
            for report in reversed(self.cycle.reports):
                if planner_report is None and report.node_ref == "node_a":
                    planner_report = report
                if producer_report is None and report.node_ref == "node_b":
                    producer_report = report
                if reviewer_report is None and report.node_ref == "node_c":
                    reviewer_report = report
                if planner_report is not None and producer_report is not None and reviewer_report is not None:
                    break

        lines = [
            "TRIAD ARTIFACT",
            "==============",
            "",
            f"Triad: {triad_workspace.triad_label}",
            f"Cycle: {triad_workspace.current_cycle_id or 'none'}",
            f"Status: {triad_workspace.current_status}",
            f"Health: {triad_workspace.current_health or 'UNKNOWN'}",
            "",
            "READINESS SNAPSHOT",
            "------------------",
        ]

        for label, report in [
            ("Agent A / Planner", planner_report),
            ("Agent B / Producer", producer_report),
            ("Agent C / Reviewer", reviewer_report),
        ]:
            if report is None:
                lines.append(f"{label}: no vote yet")
            else:
                lines.append(
                    f"{label}: {report.readiness_vote} "
                    f"({report.readiness_confidence:.2f}) — {report.readiness_reason}"
                )

        lines.extend(
            [
                "",
                "",
                "LATEST PRODUCED OUTPUT",
                "----------------------",
                "",
            ]
        )

        if producer_report is None:
            lines.append("No produced artifact is available yet. Run the triad to generate output.")
        else:
            lines.append(producer_report.turn_contribution.strip())

        lines.extend(
            [
                "",
                "",
                "REVIEW / NEXT STEP",
                "------------------",
                "",
            ]
        )

        if reviewer_report is None:
            lines.append("No reviewer output is available yet.")
        else:
            lines.append(f"Reviewer vote: {reviewer_report.readiness_vote}")
            lines.append(f"Confidence: {reviewer_report.readiness_confidence:.2f}")
            lines.append(f"Reason: {reviewer_report.readiness_reason}")
            lines.append("")

            if reviewer_report.state_update:
                lines.append("Reviewer state:")
                lines.append(reviewer_report.state_update.strip())
                lines.append("")

            if reviewer_report.handoff_to_next_node:
                lines.append("Recommended next pass:")
                lines.append(reviewer_report.handoff_to_next_node.strip())
                lines.append("")

            if reviewer_report.risks_uncertainties:
                lines.append("Risks / watch items:")
                lines.append(reviewer_report.risks_uncertainties.strip())

        return "\n".join(lines)

    def _format_node_metadata_panel(self, node_workspace) -> str:
        lines = [
            "=== NODE METADATA ===",
            "",
            "SELECTED TARGET",
            "---------------",
            f"Type: Node",
            f"Node ID: {node_workspace.selected_node_id}",
            f"Label: {node_workspace.selected_node_label}",
            f"Role: {node_workspace.role_type}",
            "",
            "CURRENT STATE",
            "-------------",
            f"Status: {node_workspace.current_status}",
            f"Health: {node_workspace.current_health}",
            f"Stage: {node_workspace.current_stage}",
            f"Objective Ref: {node_workspace.objective_ref}",
            f"Parent Ref: {node_workspace.parent_ref}",
            f"Siblings: {', '.join(node_workspace.sibling_refs) if node_workspace.sibling_refs else 'none'}",
            f"Warnings: {', '.join(node_workspace.warning_flags) if node_workspace.warning_flags else 'none'}",
            "",
            "PACKETS / REFERENCES",
            "--------------------",
            f"Last Packet Ref: {node_workspace.last_packet_ref}",
            f"Artifact Ref: {node_workspace.artifact_ref}",
            f"Recent Packets: {', '.join(node_workspace.recent_packets) if node_workspace.recent_packets else 'none'}",
            "",
            "STRUCTURED FIELDS",
            "-----------------",
            f"Current Task Interpretation:\n{node_workspace.latest_task_interpretation or 'none'}",
            "",
            f"State Update:\n{node_workspace.latest_state_update or 'none'}",
            "",
            f"Handoff To Next Node:\n{node_workspace.latest_handoff_to_next or 'none'}",
            "",
            f"Risks / Uncertainties:\n{node_workspace.latest_risks_uncertainties or 'none'}",
            "",
            f"Self-Assessment:\n{node_workspace.latest_self_assessment or 'none'}",
            "",
            "RECENT EVENTS",
            "-------------",
        ]

        if node_workspace.recent_events:
            lines.extend([f"- {event}" for event in node_workspace.recent_events])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "MAINTENANCE",
                "-----------",
                f"Session ID: {node_workspace.maintenance_session_id}",
                f"Session Status: {node_workspace.maintenance_session_status}",
                f"Node Intervention Count: {node_workspace.node_intervention_count}",
                f"Last Node Intervention Action: {node_workspace.last_node_intervention_action}",
                "Recent Interventions:",
            ]
        )

        if node_workspace.recent_interventions:
            lines.extend([f"- {item}" for item in node_workspace.recent_interventions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "SUMMARY",
                "-------",
                node_workspace.summary,
            ]
        )

        return "\n".join(lines)

    def _format_triad_metadata_panel(self, triad_workspace) -> str:
        completion_view = self._format_latest_completion_decision_view()
        judgment_view = self._format_latest_judgment_diagnostics_view()
        context_view = self._format_current_context_view()

        lines = [
            "=== TRIAD METADATA ===",
            "",
            "SELECTED TARGET",
            "---------------",
            "Type: Triad",
            f"Triad ID: {triad_workspace.triad_id}",
            f"Label: {triad_workspace.triad_label}",
            "",
            "CURRENT STATE",
            "-------------",
            f"Status: {triad_workspace.current_status}",
            f"Health: {triad_workspace.current_health}",
            f"Active Cycle ID: {triad_workspace.current_cycle_id}",
            f"Last Completed Cycle ID: {triad_workspace.last_completed_cycle_id}",
            f"Current Turn: {triad_workspace.current_turn}",
            f"Objective Ref: {triad_workspace.objective_ref}",
            f"Node Refs: {', '.join(triad_workspace.node_refs) if triad_workspace.node_refs else 'none'}",
            f"Warnings: {', '.join(triad_workspace.warning_flags) if triad_workspace.warning_flags else 'none'}",
            "",
            "VALIDATION / TRIAD STATE",
            "------------------------",
            f"Last Validation Ref: {triad_workspace.last_validation_ref}",
            f"Latest Validation Health: {triad_workspace.latest_validation_health}",
            f"Latest Recommended Action: {triad_workspace.latest_recommended_action}",
            f"Recent Validation IDs: {', '.join(triad_workspace.recent_validation_ids) if triad_workspace.recent_validation_ids else 'none'}",
            "",
            "COMPLETION LAYER",
            "----------------",
            completion_view,
            "",
            "ARTIFICIAL JUDGMENT LAYER",
            "--------------------------",
            judgment_view,
            "",
            "CONTEXT LAYER",
            "-------------",
            context_view,
            "",
            "RECENT EVENTS",
            "-------------",
        ]

        if triad_workspace.recent_events:
            lines.extend([f"- {event}" for event in triad_workspace.recent_events])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "MAINTENANCE",
                "-----------",
                f"Session ID: {triad_workspace.maintenance_session_id}",
                f"Session Status: {triad_workspace.maintenance_session_status}",
                f"Maintenance Intervention Count: {triad_workspace.maintenance_intervention_count}",
                f"Last Intervention Action: {triad_workspace.last_intervention_action}",
                f"Triad Intervention Count: {triad_workspace.triad_intervention_count}",
                f"Node Intervention Count: {triad_workspace.node_intervention_count}",
                f"Intervened Nodes: {', '.join(triad_workspace.intervened_nodes) if triad_workspace.intervened_nodes else 'none'}",
                "Recent Interventions:",
            ]
        )

        if triad_workspace.recent_interventions:
            lines.extend([f"- {item}" for item in triad_workspace.recent_interventions])
        else:
            lines.append("none")

        lines.extend(
            [
                "",
                "SUMMARY",
                "-------",
                triad_workspace.summary,
            ]
        )

        return "\n".join(lines)

    # ============================================================
    # CANVAS / MAP
    # ============================================================

    def _on_canvas_resize(self, event=None) -> None:
        self._draw_triad_map()

    def _node_role_label(self, node_id: str) -> str:
        try:
            assignment = get_assignment_for_node(self.cycle.job, node_id)
            return assignment.role_name
        except ValueError:
            return "Unknown role"

    def _draw_triad_map(self) -> None:
        """
        V3.3 judgment-colored triad map.

        Node fill color now comes from JudgmentVisualSignal severity:
        - CLEAR
        - WATCH
        - CAUTION
        - ALERT

        Selection and active-node rings still use outlines only.
        This is display-only and does not affect Completion, routing, runtime,
        objective writing, or context.
        """

        if self.map_canvas is None:
            return

        canvas = self.map_canvas
        canvas.delete("all")
        self.node_canvas_refs.clear()

        width = max(canvas.winfo_width(), 720)
        height = max(canvas.winfo_height(), 420)

        ax, ay = width // 2, 90
        bx, by = width // 2 - 160, height - 150
        cx, cy = width // 2 + 160, height - 150

        positions = {
            "node_a": (ax, ay),
            "node_b": (bx, by),
            "node_c": (cx, cy),
        }

        canvas.create_line(ax, ay, bx, by, fill=self.colors["map_line"], width=3)
        canvas.create_line(ax, ay, cx, cy, fill=self.colors["map_line"], width=3)
        canvas.create_line(bx, by, cx, cy, fill=self.colors["map_line"], width=3)

        history = getattr(self.cycle, "judgment_history", None)
        triad_signal = None
        node_signals_by_ref = {}

        if history is not None:
            try:
                triad_signal = build_triad_judgment_visual_signal(
                    history=history,
                    triad_ref=self.cycle.triad.triad_id,
                    limit=8,
                )

                node_signals_by_ref = build_node_judgment_visual_signals(
                    history=history,
                    node_refs=[node.node_id for node in self.cycle.nodes],
                    limit=8,
                )
            except Exception:
                triad_signal = None
                node_signals_by_ref = {}

        triad_status = self.cycle.triad.status
        triad_health = self.cycle.triad.latest_health or "UNKNOWN"

        triad_judgment_label = (
            triad_signal.severity
            if triad_signal is not None
            else "NO_SIGNAL"
        )

        banner_fill = (
            self._judgment_fill_color_for_severity(triad_signal.severity)
            if triad_signal is not None
            else "#6d7d8c"
        )

        banner_text = (
            f"Triad: {self.cycle.triad.label} | "
            f"Status: {triad_status} | "
            f"Completion Health: {triad_health} | "
            f"Judgment: {triad_judgment_label}"
        )

        if self.cycle.cycle_state.stage.value == "PAUSED":
            banner_fill = "#7a7a7a"
            banner_text = f"{banner_text} | MAINTENANCE ACTIVE / PAUSED"
        elif self.cycle.maintenance.state.requested:
            banner_fill = "#b27918"
            banner_text = f"{banner_text} | MAINTENANCE REQUESTED"

        canvas.create_rectangle(
            14,
            14,
            width - 14,
            48,
            fill=banner_fill,
            outline=banner_fill,
        )
        canvas.create_text(
            width // 2,
            31,
            text=banner_text,
            fill=self._judgment_text_color_for_fill(banner_fill),
            font=("Segoe UI", 12, "bold"),
        )

        active_node_id = self.cycle.cycle_state.active_node_ref
        selected_node_id = (
            None
            if self.selection_mode == "triad"
            else self._current_selected_node_id()
        )

        for node in self.cycle.nodes:
            x, y = positions[node.node_id]
            self.node_canvas_refs[node.node_id] = (x, y)

            signal = node_signals_by_ref.get(node.node_id)
            judgment_severity = signal.severity if signal is not None else "CLEAR"
            judgment_warning_count = signal.warning_count if signal is not None else 0

            fill = self._judgment_fill_color_for_severity(judgment_severity)
            text_fill = self._judgment_text_color_for_fill(fill)

            outer_ring = (
                self.colors["selected_ring"]
                if node.node_id == selected_node_id
                else self.colors["border"]
            )
            ring_width = 4 if node.node_id == selected_node_id else 2

            if (
                node.node_id == active_node_id
                and self.cycle.cycle_state.stage.value != "PAUSED"
            ):
                outer_ring = self.colors["active_ring"]
                ring_width = 5

            oval_id = canvas.create_oval(
                x - 40,
                y - 40,
                x + 40,
                y + 40,
                fill=fill,
                outline=outer_ring,
                width=ring_width,
            )
            text_id = canvas.create_text(
                x,
                y,
                text=node.label[-1].upper() if node.label else node.node_id[-1].upper(),
                fill=text_fill,
                font=("Segoe UI", 16, "bold"),
            )

            status_text = node.status or "idle"
            role_label = self._node_role_label(node.node_id)

            canvas.create_text(
                x,
                y + 58,
                text=node.label,
                fill="#f5f7fa",
                font=("Segoe UI", 11, "bold"),
            )

            canvas.create_text(
                x,
                y + 76,
                text=role_label,
                fill="#c3ccd8",
                font=("Segoe UI", 9),
            )

            canvas.create_text(
                x,
                y + 94,
                text=(
                    f"Judgment {judgment_severity} "
                    f"({judgment_warning_count}) / {status_text}"
                ),
                fill="#d7dde6",
                font=("Consolas", 9),
            )

            canvas.tag_bind(
                oval_id,
                "<Button-1>",
                lambda event, nid=node.node_id: self.select_node(nid),
            )
            canvas.tag_bind(
                text_id,
                "<Button-1>",
                lambda event, nid=node.node_id: self.select_node(nid),
            )

        footer = (
            "Node fill = Judgment visual signal | "
            "Outline = selected/active | "
            "Judgment remains display-only"
        )
        canvas.create_text(
            width // 2,
            height - 20,
            text=footer,
            fill="#c3ccd8",
            font=("Segoe UI", 10),
        )

    def _judgment_fill_color_for_severity(self, severity: Optional[str]) -> str:
        mapping = {
            "CLEAR": "#37d16a",
            "WATCH": "#58a6ff",
            "CAUTION": "#e5c14b",
            "ALERT": "#e15a5a",
        }

        return mapping.get(severity, "#98a4ad")

    def _judgment_text_color_for_fill(self, fill_color: str) -> str:
        dark_text_fills = {
            "#37d16a",
            "#58a6ff",
            "#e5c14b",
            "#98a4ad",
            "#6d7d8c",
            "#b27918",
        }

        if fill_color in dark_text_fills:
            return "#08101c"

        return "#f5f7fa"

    def _node_fill_color(self, health: Optional[str]) -> str:
        """
        Legacy health-color fallback.

        V3.3 triad-map fill colors now come from JudgmentVisualSignal severity.
        This helper is kept for compatibility with any older UI code path.
        """

        mapping = {
            "GREEN": "#37d16a",
            "YELLOW": "#e5c14b",
            "PINK": "#f08ac0",
            "RED": "#e15a5a",
            "PAUSED": "#7a8696",
            "BLOCKED": "#8a5fd1",
            "HANDOFF_READY": "#37d16a",
            None: "#98a4ad",
        }
        return mapping.get(health, "#98a4ad")

    # ============================================================
    # SELECTION
    # ============================================================

    def select_node(self, node_id: str) -> None:
        self.selection.select_node(node_id)
        self.selection_mode = "node"
        self.refresh_views(f"Selected {node_id}.")

    def select_triad(self) -> None:
        self.selection.select_triad(self.cycle.triad.triad_id)
        self.selection_mode = "triad"
        self.refresh_views(f"Selected triad {self.cycle.triad.triad_id}.")

    def _current_selected_node_id(self) -> str:
        return self.selection.get_selected_node_id(self.cycle)

    def _current_selected_label(self) -> str:
        if self.selection_mode == "triad":
            return self.cycle.triad.label

        node_id = self._current_selected_node_id()
        for node in self.cycle.nodes:
            if node.node_id == node_id:
                return node.label
        return node_id

    def _latest_report_overall(self):
        if not hasattr(self.cycle, "reports") or not self.cycle.reports:
            return None
        return self.cycle.reports[-1]

    def _latest_report_for_node(self, node_id: str):
        if not hasattr(self.cycle, "reports") or not self.cycle.reports:
            return None

        for report in reversed(self.cycle.reports):
            if report.node_ref == node_id:
                return report

        return None

    # ============================================================
    # RUNTIME ACTIONS
    # ============================================================


    def start_new_job_from_ui(self) -> None:
        """
        Backward-compatible entry point.

        The old left-rail objective form is being retired in V4.7.
        New objectives now start through File > New Objective / Job.
        """

        self.open_new_objective_dialog()

    @staticmethod
    def _build_humanized_objective_context_package(
        *,
        constraints: str = "",
        avoid: str = "",
        operator_notes: str = "",
    ) -> str:
        """
        V4.11.1 humanized intake helper.

        The current TriadJob model has objective_label, objective_description,
        artifact_target, and constraints. V4.11.1 keeps the backend stable by
        preserving avoid-rules and operator notes inside a clearly labeled
        constraints/context package.

        Later V4.11 proposal records can promote these into first-class fields.
        """

        def _clean(value: str | None) -> str:
            return str(value or "").strip()

        sections: list[str] = []

        cleaned_constraints = _clean(constraints)
        cleaned_avoid = _clean(avoid)
        cleaned_notes = _clean(operator_notes)

        if cleaned_constraints:
            sections.extend(
                [
                    "Constraints / must-haves / scope limits:",
                    cleaned_constraints,
                ]
            )

        if cleaned_avoid:
            if sections:
                sections.append("")
            sections.extend(
                [
                    "Avoid / exclusions:",
                    cleaned_avoid,
                ]
            )

        if cleaned_notes:
            if sections:
                sections.append("")
            sections.extend(
                [
                    "Operator notes / audience / intended use:",
                    cleaned_notes,
                ]
            )

        return "\n".join(sections).strip()

    def open_new_objective_dialog(self) -> None:
        """
        V4.11.1 Humanized New Objective / Job intake.

        This is the first input surface for the future decomposition proposal
        engine. It should collect the operator's actual objective without
        injecting the old Project Crankshaft concept-brief default.

        Boundary:
        - Starts the current single-triad job only.
        - Does not decompose objectives.
        - Does not create parent child assignments.
        - Does not mutate ObjectiveTree.
        - Does not spawn triads.
        - Does not route work autonomously.
        """

        window = tk.Toplevel(self.root)
        window.title("New Objective / Job")
        window.geometry("900x840")
        window.minsize(760, 700)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=14, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)

        # Text rows get resize weight.
        frame.rowconfigure(4, weight=1)
        frame.rowconfigure(8, weight=1)
        frame.rowconfigure(10, weight=1)
        frame.rowconfigure(12, weight=1)

        ttk.Label(
            frame,
            text="Create a New Objective / Job",
            style="Dark.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        ttk.Label(
            frame,
            text=(
                "Describe what you actually want the system to work on. "
                "V4.11.1 starts a new job only; decomposition proposals come next."
            ),
            style="Dark.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(0, 12))

        ttk.Label(
            frame,
            text="Objective",
            style="Dark.TLabel",
        ).grid(row=2, column=0, sticky="w")

        objective_entry = ttk.Entry(frame, style="Dark.TEntry")
        objective_entry.grid(row=3, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(
            frame,
            text="Description",
            style="Dark.TLabel",
        ).grid(row=4, column=0, sticky="w")

        description_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=6,
        )
        description_text.grid(row=5, column=0, sticky="nsew", pady=(0, 10))

        ttk.Label(
            frame,
            text="Output",
            style="Dark.TLabel",
        ).grid(row=6, column=0, sticky="w")

        artifact_entry = ttk.Entry(frame, style="Dark.TEntry")
        artifact_entry.grid(row=7, column=0, sticky="ew", pady=(0, 10))

        ttk.Label(
            frame,
            text="Audience",
            style="Dark.TLabel",
        ).grid(row=8, column=0, sticky="w")

        operator_notes_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=5,
        )
        operator_notes_text.grid(row=9, column=0, sticky="nsew", pady=(0, 10))

        ttk.Label(
            frame,
            text="Avoid",
            style="Dark.TLabel",
        ).grid(row=10, column=0, sticky="w")

        avoid_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=5,
        )
        avoid_text.grid(row=11, column=0, sticky="nsew", pady=(0, 10))

        ttk.Label(
            frame,
            text="Constraints",
            style="Dark.TLabel",
        ).grid(row=12, column=0, sticky="w")

        constraints_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=5,
        )
        constraints_text.grid(row=13, column=0, sticky="nsew", pady=(0, 12))

        # V4.11.1 rule:
        # Do not pre-fill from the current job. The default job may still be the
        # old Project Crankshaft concept brief, and this dialog should not leak
        # that old scenario into unrelated operator-created objectives.
        objective_entry.insert(0, "")
        artifact_entry.insert(0, "")

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=14, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def start_job() -> None:
            objective = objective_entry.get().strip()
            description = description_text.get("1.0", "end").strip()
            artifact = artifact_entry.get().strip()
            operator_notes = operator_notes_text.get("1.0", "end").strip()
            avoid = avoid_text.get("1.0", "end").strip()
            constraints = constraints_text.get("1.0", "end").strip()

            if not objective:
                messagebox.showinfo(
                    "Objective Required",
                    "Please describe what you are trying to make before starting a new job.",
                )
                return

            if not description:
                messagebox.showinfo(
                    "Description Recommended",
                    (
                        "Please add a plain-language job description. "
                        "This will become important for V4.11 decomposition proposals."
                    ),
                )
                return

            self._start_new_job_from_values(
                objective=objective,
                description=description,
                artifact=artifact or "Usable artifact",
                constraints=constraints,
                avoid=avoid,
                operator_notes=operator_notes,
            )

            window.destroy()

        ttk.Button(
            button_frame,
            text="Start New Job",
            command=start_job,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        objective_entry.focus_set()

    def _start_new_job_from_values(
        self,
        *,
        objective: str,
        description: str,
        artifact: str,
        constraints: str,
        avoid: str = "",
        operator_notes: str = "",
    ) -> None:
        """
        Shared job-start helper used by the New Objective / Job dialog.

        V4.11.1 keeps the current single-triad start_new_job behavior but
        preserves the richer humanized intake fields inside a clearly labeled
        constraints/context package.

        Boundary:
        - Does not decompose.
        - Does not create parent child assignments.
        - Does not mutate ObjectiveTree.
        - Does not create RuntimeTasks.
        """

        context_package = self._build_humanized_objective_context_package(
            constraints=constraints,
            avoid=avoid,
            operator_notes=operator_notes,
        )

        self.cycle.start_new_job(
            objective_label=objective,
            objective_description=description,
            artifact_target=artifact or "Usable artifact",
            constraints=context_package or None,
        )

        self._reset_manual_structure_state_from_cycle()

        self.selection.select_node("node_a")
        self.selection_mode = "node"
        self.drawer_lines = [
            f"[system] New job started: {objective}",
            f"[system] Artifact target: {artifact or 'Usable artifact'}",
            "[system] V4.11.1 humanized objective intake captured.",
        ]

        if operator_notes:
            self.drawer_lines.append("[system] Operator notes preserved in job context.")

        if avoid:
            self.drawer_lines.append("[system] Avoid/exclusion notes preserved in job context.")

        self.maintenance_session_id = None

        self.refresh_views("Started new operator-defined job.")
    
    def set_ai_decomposition_response_provider_for_tests(
        self,
        provider: Optional[Callable[[str, dict], str]],
    ) -> None:
        """
        V4.11.14 test seam.

        Allows smoke tests to inject a fake/scripted AI decomposition provider
        without requiring a live local model.
        """

        self.ai_decomposition_response_provider = provider

    def open_ollama_ai_decomposition_provider_dialog(self) -> None:
        """
        V4.11.15 live provider manual calibration.

        Lets the operator configure a local Ollama-compatible decomposition
        provider from the UI. This only affects proposal generation.

        Boundary:
        - Does not generate a proposal by itself.
        - Does not create parent assignments.
        - Does not create RuntimeTasks.
        - Does not mutate ObjectiveTree or RuntimeTopology.
        """

        model = simpledialog.askstring(
            "Ollama AI Decomposition Provider",
            "Ollama model name:",
            initialvalue="qwen3",
            parent=self.root,
        )

        if not model:
            return

        base_url = simpledialog.askstring(
            "Ollama AI Decomposition Provider",
            "Ollama base URL:",
            initialvalue="http://127.0.0.1:11434",
            parent=self.root,
        )

        if not base_url:
            return

        timeout_text = simpledialog.askstring(
            "Ollama AI Decomposition Provider",
            "Timeout seconds:",
            initialvalue="180",
            parent=self.root,
        )

        try:
            timeout_seconds = int(timeout_text or "180")
        except ValueError:
            timeout_seconds = 180

        self.configure_ollama_ai_decomposition_provider(
            model=model.strip(),
            base_url=base_url.strip(),
            timeout_seconds=timeout_seconds,
        )

        messagebox.showinfo(
            "AI Decomposition Provider Configured",
            (
                "Ollama AI decomposition provider configured.\n\n"
                f"Model: {model.strip()}\n"
                f"Base URL: {base_url.strip()}\n"
                f"Timeout: {timeout_seconds}s\n\n"
                "Next: File -> Propose Child Assignments"
            ),
        )

        self.refresh_views(
            "Configured Ollama AI decomposition provider."
        )

    def configure_ollama_ai_decomposition_provider(
        self,
        *,
        model: str = "qwen3",
        base_url: str = "http://127.0.0.1:11434",
        timeout_seconds: int = 180,
    ) -> None:
        """
        Optional manual/local provider seam.

        This is intentionally not required by smoke tests. It simply gives the
        UI a contained path to use the existing Ollama-compatible decomposition
        client for manual experiments.
        """

        self.ai_decomposition_response_provider = OllamaAIDecompositionClient(
            model=model,
            base_url=base_url,
            timeout_seconds=timeout_seconds,
        )

        self._append_drawer_line(
            (
                "[decomposition] Configured Ollama AI decomposition provider "
                f"model={model}."
            )
        )

    def clear_ai_decomposition_response_provider(self) -> None:
        self.ai_decomposition_response_provider = None
        self.latest_decomposition_proposal_source_message = (
            "No AI decomposition provider configured. Using deterministic fallback proposal."
        )

        self._append_drawer_line(
            "[decomposition] Cleared AI decomposition provider; deterministic fallback will be used."
        )

        self.refresh_views(
            "Cleared AI decomposition provider."
        )

    def _deterministic_decomposition_fallback_for_current_job(
        self,
        *,
        reason: str,
    ):
        proposal = build_objective_decomposition_proposal_from_cycle(
            self.cycle,
            notes=(
                "V4.11.14 deterministic fallback proposal. "
                f"Reason: {reason}"
            ),
        )

        validation = validate_decomposition_proposal_model(proposal)

        self.latest_ai_decomposition_adapter_result = None
        self.latest_decomposition_proposal_source = "deterministic_fallback"
        self.latest_decomposition_proposal_source_message = (
            "No AI decomposition provider configured. Using deterministic fallback proposal."
            if reason == "no_provider_configured"
            else f"AI decomposition unavailable or invalid. Using deterministic fallback proposal. Reason: {reason}"
        )

        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                self.latest_decomposition_proposal_source_message,
            ]
            if part
        )

        return proposal, validation

    def _build_ai_or_fallback_decomposition_proposal_for_current_job(self):
        """
        V4.11.14 UI proposal-generation seam.

        Primary path:
        current job -> AI decomposition adapter -> proposal -> editable review.

        Fallback path:
        deterministic proposal generator, clearly labeled.

        Boundary:
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate ObjectiveTree.
        - Does not mutate RuntimeTopology.
        """

        provider = getattr(
            self,
            "ai_decomposition_response_provider",
            None,
        )

        if provider is None:
            return CrankshaftUIShell._deterministic_decomposition_fallback_for_current_job(
                self,
                reason="no_provider_configured",
            )

        input_bundle = build_ai_decomposition_input_from_cycle(
            self.cycle,
        )

        ai_result = request_ai_decomposition_proposal(
            input_bundle=input_bundle,
            response_provider=provider,
            allow_deterministic_fallback=getattr(
                self,
                "ai_decomposition_allow_deterministic_fallback",
                True,
            ),
            notes=(
                "V4.11.14 UI-generated AI decomposition proposal. "
                "Operator review/editing is required before parent assignment formation."
            ),
        )

        self.latest_ai_decomposition_adapter_result = ai_result

        if ai_result.proposal is None:
            return CrankshaftUIShell._deterministic_decomposition_fallback_for_current_job(
                self,
                reason=ai_result.raw_result.error_message or "ai_result_missing_proposal",
            )

        proposal = ai_result.proposal
        validation = ai_result.validation or validate_decomposition_proposal_model(
            proposal
        )

        if ai_result.used_fallback:
            self.latest_decomposition_proposal_source = "ai_adapter_deterministic_fallback"
            self.latest_decomposition_proposal_source_message = (
                "AI decomposition unavailable or invalid. Using deterministic fallback proposal."
            )
        elif ai_result.repair_report is not None and (
            ai_result.repair_report.filled_missing_fields
            or ai_result.repair_report.removed_unknown_dependency_refs
            or ai_result.repair_report.removed_self_dependency_refs
            or ai_result.repair_report.removed_duplicate_dependency_refs
            or ai_result.repair_report.removed_cycle_edges
        ):
            self.latest_decomposition_proposal_source = "ai_adapter_repaired"
            self.latest_decomposition_proposal_source_message = (
                "AI proposal generated with repairs. Review before forming assignments."
            )
        elif validation.is_valid:
            self.latest_decomposition_proposal_source = "ai_adapter"
            self.latest_decomposition_proposal_source_message = (
                "AI decomposition proposal generated."
            )
        else:
            self.latest_decomposition_proposal_source = "ai_adapter_invalid"
            self.latest_decomposition_proposal_source_message = (
                "AI proposal generated but validation failed. Review before forming assignments."
            )

        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                self.latest_decomposition_proposal_source_message,
            ]
            if part
        )

        return proposal, validation

    def _record_decomposition_proposal_source_history(
        self,
        *,
        event: str,
        proposal=None,
        validation=None,
        note: str = "",
    ) -> None:
        """
        V4.11.16 source/history visibility helper.

        Records a compact operator-facing history of proposal lifecycle events:
        generated, edited, preview-reviewed, rejected, formed into parent
        assignments.

        Boundary:
        - Does not mutate proposal semantics.
        - Does not create ParentOrchestrationUnit.
        - Does not create RuntimeTasks.
        - Does not mutate ObjectiveTree or RuntimeTopology.
        """

        if not hasattr(self, "decomposition_proposal_source_history"):
            self.decomposition_proposal_source_history = []

        entry = {
            "event": str(event or "unknown"),
            "proposal_id": str(getattr(proposal, "proposal_id", "none") or "none"),
            "proposal_status": str(getattr(proposal, "proposal_status", "none") or "none"),
            "source": str(
                getattr(
                    self,
                    "latest_decomposition_proposal_source",
                    "none",
                )
            ),
            "message": str(
                getattr(
                    self,
                    "latest_decomposition_proposal_source_message",
                    "",
                )
            ),
            "valid": (
                str(getattr(validation, "is_valid", "unknown"))
                if validation is not None
                else "unknown"
            ),
            "note": str(note or ""),
        }

        self.decomposition_proposal_source_history.append(entry)
        self.decomposition_proposal_source_history = (
            self.decomposition_proposal_source_history[-12:]
        )

    def _format_decomposition_proposal_source_banner(self) -> str:
        """
        V4.11.16 compact source/status banner.

        This is shown near the top of Decomposition Proposal Review so the
        operator can immediately see whether the proposal is AI-generated,
        repaired, invalid, or deterministic fallback.
        """

        proposal = getattr(self, "latest_decomposition_proposal", None)
        validation = getattr(
            self,
            "latest_decomposition_proposal_validation",
            None,
        )
        source = getattr(
            self,
            "latest_decomposition_proposal_source",
            "none",
        )
        message = getattr(
            self,
            "latest_decomposition_proposal_source_message",
            "No decomposition proposal generated yet.",
        )
        ai_result = getattr(
            self,
            "latest_ai_decomposition_adapter_result",
            None,
        )

        lines = [
            "PROPOSAL SOURCE SNAPSHOT",
            "------------------------",
            f"Source: {source}",
            f"Message: {message}",
        ]

        if proposal is not None:
            lines.extend(
                [
                    f"Proposal ID: {proposal.proposal_id}",
                    f"Proposal Status: {proposal.proposal_status}",
                    f"Children: {len(proposal.proposed_children)}",
                ]
            )
        else:
            lines.append("Proposal ID: none")

        if validation is not None:
            lines.append(f"Validation: {validation.is_valid}")
        else:
            lines.append("Validation: none")

        if ai_result is not None:
            lines.extend(
                [
                    f"AI Usable: {ai_result.is_usable()}",
                    f"AI Used Fallback: {ai_result.used_fallback}",
                    f"AI Fallback Reason: {ai_result.fallback_reason or 'none'}",
                ]
            )

            if ai_result.repair_report is not None:
                repaired = bool(
                    ai_result.repair_report.filled_missing_fields
                    or ai_result.repair_report.removed_unknown_dependency_refs
                    or ai_result.repair_report.removed_self_dependency_refs
                    or ai_result.repair_report.removed_duplicate_dependency_refs
                    or ai_result.repair_report.removed_cycle_edges
                )

                lines.append(f"AI Repaired: {repaired}")

                if ai_result.repair_report.stale_demo_leakage_terms:
                    lines.append(
                        "Stale Leakage: "
                        + ", ".join(ai_result.repair_report.stale_demo_leakage_terms)
                    )
                else:
                    lines.append("Stale Leakage: none")
        else:
            lines.append("AI Result: none")

        history = getattr(
            self,
            "decomposition_proposal_source_history",
            [],
        )

        if history:
            lines.extend(
                [
                    "",
                    "RECENT PROPOSAL EVENTS",
                    "----------------------",
                ]
            )

            for entry in history[-5:]:
                note = entry.get("note", "")
                suffix = f" | {note}" if note else ""

                lines.append(
                    (
                        f"- {entry.get('event', 'unknown')}: "
                        f"{entry.get('source', 'none')} / "
                        f"{entry.get('proposal_status', 'none')} / "
                        f"valid={entry.get('valid', 'unknown')}"
                        f"{suffix}"
                    )
                )

        return "\n".join(lines)

    def _selected_node_target_summary_line(self) -> str:
        """
        V5.3.3 compact selected-node target summary.

        Display only. Makes selected-node sub-decomposition target obvious in
        Workflow State, Proposal Review, and inspector text.
        """

        result = getattr(self, "latest_selected_node_decomposition_result", None)

        if result is not None:
            label = getattr(result, "selected_objective_label", "") or "unknown"
            depth = getattr(result, "selected_objective_depth", "unknown")
            lineage_labels = list(getattr(result, "lineage_labels", []) or [])
            lineage = " -> ".join(lineage_labels) if lineage_labels else label

            return f"target={label}; depth={depth}; lineage={lineage}"

        selected_label = CrankshaftUIShell._workflow_state_target_node_label(self)

        if selected_label and selected_label != "none":
            return f"target={selected_label}"

        return "target=none"


    def _format_selected_node_target_clarity_block(self) -> str:
        """
        V5.3.3 selected-node target clarity block.

        Shown in Proposal Review source/status text so generic fallback labels
        like "Audience and Purpose Framing" are clearly framed as subchildren
        of the selected ObjectiveTree node.
        """

        result = getattr(self, "latest_selected_node_decomposition_result", None)
        proposal = getattr(self, "latest_decomposition_proposal", None)

        if result is None:
            return ""

        result_proposal = getattr(result, "proposal", None)

        if proposal is not None and result_proposal is not None:
            proposal_id = getattr(proposal, "proposal_id", "")
            result_proposal_id = getattr(result_proposal, "proposal_id", "")

            if proposal_id and result_proposal_id and proposal_id != result_proposal_id:
                return ""

        label = getattr(result, "selected_objective_label", "") or getattr(
            proposal,
            "source_objective_label",
            "",
        )

        if not label:
            return ""

        selected_id = getattr(result, "selected_objective_node_id", "") or "unknown"
        depth = getattr(result, "selected_objective_depth", "unknown")
        parent_id = getattr(result, "parent_objective_node_id", "") or "none"
        source = getattr(result, "source", "") or "unknown"
        message = getattr(result, "message", "") or "none"
        lineage_labels = list(getattr(result, "lineage_labels", []) or [])
        lineage = " -> ".join(lineage_labels) if lineage_labels else label

        child_count = CrankshaftUIShell._workflow_state_count(
            self,
            getattr(proposal, "proposed_children", [])
            if proposal is not None
            else [],
        )

        lines = [
            "SELECTED-NODE TARGET",
            "--------------------",
            f"Subchildren for: {label}",
            f"Selected Node ID: {selected_id}",
            f"Selected Depth: {depth}",
            f"Parent Node ID: {parent_id}",
            f"Lineage: {lineage}",
            f"Proposal Source: {source}",
            f"Proposal Message: {message}",
            f"Proposed Subchildren: {child_count}",
            "",
            "Target Rule:",
            "This proposal targets only the selected ObjectiveTree node.",
            "It does not decompose the full project tree.",
            "Preview/apply will create immediate child nodes under this selected node only.",
        ]

        return "\n".join(lines)

    def _format_decomposition_proposal_source_status(self) -> str:
        source = getattr(
            self,
            "latest_decomposition_proposal_source",
            "none",
        )
        message = getattr(
            self,
            "latest_decomposition_proposal_source_message",
            "No decomposition proposal generated yet.",
        )
        ai_result = getattr(
            self,
            "latest_ai_decomposition_adapter_result",
            None,
        )

        lines = [
            "PROPOSAL SOURCE",
            "---------------",
            f"Source: {source}",
            f"Message: {message}",
        ]

        selected_target_block = (
            CrankshaftUIShell._format_selected_node_target_clarity_block(self)
        )

        if selected_target_block:
            lines.extend(
                [
                    "",
                    selected_target_block,
                ]
            )

        if ai_result is not None:
            lines.extend(
                [
                    f"AI Adapter Usable: {ai_result.is_usable()}",
                    f"AI Used Fallback: {ai_result.used_fallback}",
                    f"AI Fallback Reason: {ai_result.fallback_reason or 'none'}",
                ]
            )

            if ai_result.repair_report is not None:
                lines.extend(
                    [
                        (
                            "Repair Filled Missing Fields: "
                            f"{ai_result.repair_report.filled_missing_fields if ai_result.repair_report.filled_missing_fields else 'none'}"
                        ),
                        (
                            "Repair Removed Dependency Issues: "
                            f"{bool(ai_result.repair_report.removed_unknown_dependency_refs or ai_result.repair_report.removed_self_dependency_refs or ai_result.repair_report.removed_duplicate_dependency_refs or ai_result.repair_report.removed_cycle_edges)}"
                        ),
                        (
                            "Repair Stale Leakage Terms: "
                            f"{ai_result.repair_report.stale_demo_leakage_terms if ai_result.repair_report.stale_demo_leakage_terms else 'none'}"
                        ),
                    ]
                )

        return "\n".join(lines)

    def build_decomposition_proposal_for_current_job(self) -> None:
        """
        V4.11.14 AI Decomposition UI Wiring / Live Adapter Preview.

        Build a draft decomposition proposal from the current job and show it
        to the operator for review.

        Primary path:
        - AI decomposition adapter, when a provider is configured.

        Fallback path:
        - Deterministic proposal generator, clearly labeled.

        Boundary:
        - Does not approve the proposal into live parent assignments.
        - Does not create ParentOrchestrationUnit.
        - Does not create ChildWorkAssignments.
        - Does not create RuntimeTasks.
        - Does not mutate ObjectiveTree or RuntimeTopology.
        """

        try:
            proposal, validation = (
                CrankshaftUIShell._build_ai_or_fallback_decomposition_proposal_for_current_job(
                    self
                )
            )

            self.latest_decomposition_proposal = proposal
            self.latest_decomposition_proposal_validation = validation
            self.latest_decomposition_parent_approval_result = None

            CrankshaftUIShell._record_decomposition_proposal_source_history(
                self,
                event="generated",
                proposal=proposal,
                validation=validation,
                note=getattr(
                    self,
                    "latest_decomposition_proposal_source_message",
                    "",
                ),
            )

            if hasattr(self, "decomposition_child_editor_widgets"):
                self.decomposition_child_editor_widgets = {}

            source = getattr(
                self,
                "latest_decomposition_proposal_source",
                "unknown",
            )
            message = getattr(
                self,
                "latest_decomposition_proposal_source_message",
                "",
            )

            self._append_drawer_line(
                (
                    "[decomposition] Built child-assignment proposal "
                    f"{proposal.proposal_id}; valid={validation.is_valid}; "
                    f"source={source}; {message}"
                )
            )

            self.open_decomposition_proposal_window()
            self.refresh_views("Built decomposition proposal preview.")

        except Exception as exc:
            messagebox.showerror(
                "Decomposition Proposal Error",
                f"Failed to build decomposition proposal:\n\n{exc}",
            )

    def reject_current_decomposition_proposal(self) -> None:
        """
        V4.11.4 proposal decision control.

        Rejects the current preview proposal without mutating live structures.
        """

        proposal = self.latest_decomposition_proposal

        if proposal is None:
            messagebox.showinfo(
                "No Proposal",
                "Build a decomposition proposal first.",
            )
            return

        proposal.proposal_status = "rejected"
        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                "Operator rejected proposal in V4.11.4 preview UI.",
            ]
            if part
        )

        self._append_drawer_line(
            f"[decomposition] Rejected proposal {proposal.proposal_id}; no live mutation."
        )

        CrankshaftUIShell._record_decomposition_proposal_source_history(
            self,
            event="rejected",
            proposal=proposal,
            validation=self.latest_decomposition_proposal_validation,
            note="Proposal rejected by operator.",
        )

        self.refresh_decomposition_proposal_window()
        self.refresh_views("Rejected decomposition proposal preview.")

    def approve_current_decomposition_proposal_preview(self) -> None:
        """
        V4.11.4 proposal decision control.

        Marks the proposal as operator-reviewed/approved for preview purposes
        only. V4.11.5 will implement the bridge that converts approved proposed
        children into live ParentOrchestration child assignments.

        Boundary:
        - No ParentOrchestrationUnit creation.
        - No ChildWorkAssignment creation.
        - No RuntimeTask creation.
        """

        proposal = self.latest_decomposition_proposal

        if self.decomposition_child_editor_widgets:
            self._sync_decomposition_proposal_edits_from_widgets()
            proposal = self.latest_decomposition_proposal

        if proposal is None:
            messagebox.showinfo(
                "No Proposal",
                "Build a decomposition proposal first.",
            )
            return

        validation = validate_decomposition_proposal_model(proposal)

        if not validation.is_valid:
            self.latest_decomposition_proposal_validation = validation
            messagebox.showinfo(
                "Proposal Has Warnings",
                (
                    "The current proposal is not structurally valid yet:\n\n"
                    + ", ".join(validation.warning_flags)
                ),
            )
            self.refresh_decomposition_proposal_window()
            return

        proposal.proposal_status = "approved_preview_only"
        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                (
                    "Operator marked proposal preview reviewed. "
                    "No live parent/child mutation performed."
                ),
            ]
            if part
        )

        self.latest_decomposition_proposal_validation = validation

        self._append_drawer_line(
            (
                f"[decomposition] Marked proposal preview reviewed {proposal.proposal_id}; "
                "no live parent/child mutation performed."
            )
        )

        CrankshaftUIShell._record_decomposition_proposal_source_history(
            self,
            event="preview_reviewed",
            proposal=proposal,
            validation=self.latest_decomposition_proposal_validation,
            note="No live parent/child mutation performed.",
        )

        self.refresh_decomposition_proposal_window()
        self.refresh_views("Approved decomposition proposal preview.")

    def _safe_sync_decomposition_proposal_edits_from_widgets(self) -> bool:
        """
        V5.2.11 stale proposal-review widget guard.

        The Proposal Review window can be closed/refreshed/rebuilt while
        decomposition_child_editor_widgets still contains old Tkinter widget
        references. Reading those stale widgets raises TclError like
        "invalid command name ...entry".

        This helper preserves the latest already-saved proposal state and clears
        stale editor widget refs instead of crashing workflow actions.

        Returns True if widget edits were synced, False if no sync happened.
        """

        widgets = getattr(self, "decomposition_child_editor_widgets", None)

        if not widgets:
            return False

        try:
            self._sync_decomposition_proposal_edits_from_widgets()
            return True
        except Exception as exc:
            append_line = getattr(self, "_append_drawer_line", None)
            if callable(append_line):
                append_line(
                    (
                        "[decomposition] Skipped stale proposal editor widget sync; "
                        f"using latest saved proposal state. error={exc}"
                    )
                )

            try:
                widgets.clear()
            except Exception:
                self.decomposition_child_editor_widgets = []

            return False

    def approve_current_decomposition_proposal_into_parent_assignments(self) -> None:
        """
        V4.11.5 approval bridge.

        V5.2.11:
        Guards against stale Proposal Review editor widgets before forming
        parent assignments. If the editor widgets are stale/dead, the action
        uses the latest already-saved decomposition proposal instead of crashing.

        Converts the current approved/reviewed decomposition proposal into a live
        ParentOrchestrationUnit with ChildWorkAssignments.

        Boundary:
        - Does not execute child assignments.
        - Does not create RuntimeTasks.
        - Does not mutate ObjectiveTree.
        - Does not mutate RuntimeTopology.
        - Does not redraw the center map.
        """

        proposal = self.latest_decomposition_proposal

        CrankshaftUIShell._safe_sync_decomposition_proposal_edits_from_widgets(self)
        proposal = self.latest_decomposition_proposal

        if proposal is None:
            messagebox.showinfo(
                "No Proposal",
                "Build a decomposition proposal first.",
            )
            return

        if proposal.proposal_status == "rejected":
            messagebox.showinfo(
                "Proposal Rejected",
                "Rejected proposals cannot be approved into parent assignments.",
            )
            return

        if self.parent_orchestration_unit is not None:
            messagebox.showinfo(
                "Parent Already Exists",
                (
                    "A parent orchestration unit already exists in this session.\n\n"
                    "For this first V4.11.5 pass, start from a fresh objective/job "
                    "or clear the current parent before approving a new proposal."
                ),
            )
            return

        try:
            result = approve_decomposition_proposal_into_parent_assignments(
                proposal=proposal,
                runtime_target_ref="triad_001",
                operator_note=(
                    "Approved from V4.11.5 Decomposition Proposal Review UI."
                ),
            )

            self.parent_orchestration_unit = result.parent_unit
            self.latest_decomposition_parent_approval_result = result

            CrankshaftUIShell._record_decomposition_proposal_source_history(
                self,
                event="formed_parent_assignments",
                proposal=proposal,
                validation=self.latest_decomposition_proposal_validation,
                note=(
                    f"Created parent assignments: "
                    f"{result.created_child_count if result else 'unknown'}"
                ),
            )

            self.latest_parent_rollup = build_parent_orchestration_rollup(
                result.parent_unit
            )
            self.latest_parent_dependency_plan = build_parent_dependency_plan(
                result.parent_unit
            )

            next_assignment = select_next_dependency_ready_child_assignment(
                parent_unit=result.parent_unit
            )

            if next_assignment is not None:
                self.selected_child_assignment_ref = next_assignment.assignment_id

            self._append_drawer_line(
                (
                    "[decomposition] Approved proposal into parent assignments: "
                    f"parent={result.parent_unit_ref}; children={result.created_child_count}; "
                    f"ready={result.ready_child_count}"
                )
            )

            try:
                CrankshaftUIShell._safe_refresh_decomposition_proposal_window(self)
            except Exception as refresh_exc:
                self._append_drawer_line(
                    (
                        "[decomposition] Skipped stale proposal review refresh after "
                        f"parent assignment approval. error={refresh_exc}"
                    )
                )

            try:
                self.open_parent_orchestration_window()
            except Exception as parent_window_exc:
                self._append_drawer_line(
                    (
                        "[decomposition] Parent assignments were created, but Parent "
                        f"Orchestration window failed to open. error={parent_window_exc}"
                    )
                )

            self.refresh_views("Approved proposal into parent assignments.")

        except Exception as exc:
            messagebox.showinfo(
                "Approve Proposal Into Parent Assignments Failed",
                str(exc),
            )

            append_line = getattr(self, "_append_drawer_line", None)
            if callable(append_line):
                append_line(
                    (
                        "[decomposition] Approve proposal into parent assignments "
                        f"failed before completion. error={exc}"
                    )
                )

            self.refresh_views("Approve proposal into parent assignments failed.")

    def open_decomposition_proposal_window(self) -> None:
        """
        V4.11.10 editable proposal review surface.

        Shows proposed children as editable review blocks before they become
        live parent orchestration assignments.

        Boundary:
        - Does not apply edits until operator review/sync actions run.
        - Does not create ParentOrchestrationUnit by opening the window.
        - Does not create ChildWorkAssignments by opening the window.
        - Does not create RuntimeTasks.
        """

        if (
            self.decomposition_proposal_window is not None
            and self.decomposition_proposal_window.winfo_exists()
        ):
            self.decomposition_proposal_window.lift()
            self.refresh_decomposition_proposal_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Decomposition Proposal Review")
        window.geometry("1260x900")
        window.minsize(980, 700)
        window.configure(bg=self.colors["bg_main"])

        self.decomposition_proposal_window = window

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=0)
        frame.rowconfigure(2, weight=4)
        frame.rowconfigure(3, weight=2)

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        button_frame.columnconfigure(5, weight=1)

        # V5.3.2 Proposal Review role cleanup.
        #
        # Proposal Review is now framed primarily as an editor/review surface.
        # Main Workflow owns lifecycle actions. Any lifecycle shortcuts shown
        # here route through the same safe wrapper methods used by the main
        # Workflow tab, instead of directly calling fragile/stale window paths.
        #
        # Boundary:
        # - opening/reviewing this window does not create RuntimeTasks
        # - opening/reviewing this window does not mutate RuntimeTopology
        # - Save Proposal Edits / Mark Reviewed / Reject remain operator actions
        # - Preview / Apply / Form / Link shortcuts delegate through main workflow wrappers

        ttk.Button(
            button_frame,
            text="Regenerate Proposal",
            command=self.build_decomposition_proposal_for_current_job,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Save Proposal Edits",
            command=self.save_decomposition_proposal_editor_edits,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Mark Reviewed",
            command=self.approve_current_decomposition_proposal_preview,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Reject Proposal",
            command=self.reject_current_decomposition_proposal,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        ttk.Button(
            button_frame,
            text="Refresh",
            command=lambda: self.refresh_decomposition_proposal_window(),
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), sticky="w")

        ttk.Label(
            button_frame,
            text=(
                "Proposal Review is an editor/review surface. "
                "Use the main Workflow tab for lifecycle actions."
            ),
            style="Dark.TLabel",
            wraplength=520,
        ).grid(row=0, column=5, sticky="w", padx=(12, 0))

        workflow_shortcut_frame = ttk.LabelFrame(
            button_frame,
            text="Workflow Shortcuts — same handlers as main Workflow tab",
            padding=6,
            style="DarkAlt.TLabelframe",
        )
        workflow_shortcut_frame.grid(
            row=1,
            column=0,
            columnspan=6,
            sticky="ew",
            pady=(8, 0),
        )

        ttk.Button(
            workflow_shortcut_frame,
            text="Preview ObjectiveTree Nodes",
            command=self._main_workflow_preview_objective_tree_nodes,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), sticky="w")

        ttk.Button(
            workflow_shortcut_frame,
            text="Apply Preview to ObjectiveTree",
            command=self._main_workflow_apply_preview_to_objective_tree,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), sticky="w")

        ttk.Button(
            workflow_shortcut_frame,
            text="Form Parent Assignments",
            command=self._main_workflow_form_parent_assignments,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), sticky="w")

        ttk.Button(
            workflow_shortcut_frame,
            text="Link ObjectiveTree to Parent Assignments",
            command=self._main_workflow_link_objective_tree_to_parent_assignments,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), sticky="w")

        source_outer = ttk.LabelFrame(
            frame,
            text="Proposal Source / Status",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        source_outer.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        source_outer.columnconfigure(0, weight=1)

        source_text = self._make_text_widget(source_outer, height=6)
        source_text.grid(row=0, column=0, sticky="ew")
        self.decomposition_proposal_source_text = source_text

        editor_outer = ttk.LabelFrame(
            frame,
            text="Editable Proposed Children",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        editor_outer.grid(row=2, column=0, sticky="nsew", pady=(0, 8))
        editor_outer.columnconfigure(0, weight=1)
        editor_outer.rowconfigure(0, weight=1)

        canvas = tk.Canvas(
            editor_outer,
            bg=self.colors["bg_panel_alt"],
            highlightthickness=0,
        )
        canvas.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            editor_outer,
            orient="vertical",
            command=canvas.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")

        canvas.configure(yscrollcommand=scrollbar.set)

        editor_frame = ttk.Frame(canvas, style="Dark.TFrame")
        canvas.create_window((0, 0), window=editor_frame, anchor="nw")

        def _update_scroll_region(event=None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        editor_frame.bind("<Configure>", _update_scroll_region)

        self.decomposition_proposal_editor_canvas = canvas
        self.decomposition_proposal_editor_frame = editor_frame

        detail_outer = ttk.LabelFrame(
            frame,
            text="Proposal Detail / Validation",
            padding=8,
            style="DarkAlt.TLabelframe",
        )
        detail_outer.grid(row=3, column=0, sticky="nsew")
        detail_outer.columnconfigure(0, weight=1)
        detail_outer.rowconfigure(0, weight=1)

        text = self._make_text_widget(detail_outer, height=14)
        text.grid(row=0, column=0, sticky="nsew")

        self.decomposition_proposal_text = text
        self.refresh_decomposition_proposal_window()

    def refresh_decomposition_proposal_window(self) -> None:
        CrankshaftUIShell._safe_sync_decomposition_proposal_edits_from_widgets(self)

        if self.decomposition_proposal_editor_frame is not None:
            self._render_decomposition_proposal_editor()

        if self.decomposition_proposal_source_text is not None:
            self.decomposition_proposal_source_text.configure(state="normal")
            self.decomposition_proposal_source_text.delete("1.0", "end")
            self.decomposition_proposal_source_text.insert(
                "1.0",
                self._format_decomposition_proposal_source_banner(),
            )
            self.decomposition_proposal_source_text.configure(state="disabled")

        if self.decomposition_proposal_text is None:
            return

        self.decomposition_proposal_text.configure(state="normal")
        self.decomposition_proposal_text.delete("1.0", "end")
        self.decomposition_proposal_text.insert(
            "1.0",
            self._format_decomposition_proposal_window_content(),
        )
        self.decomposition_proposal_text.configure(state="disabled")

    def _read_decomposition_editor_widget(self, widget: object) -> str:
        try:
            return str(widget.get("1.0", "end")).strip()
        except TypeError:
            return str(widget.get()).strip()
        except AttributeError:
            return ""

    def _dependency_text_for_child(self, child, proposal) -> str:
        if not child.suggested_dependency_refs:
            return ""

        label_by_ref = {
            candidate.proposed_child_id: candidate.label
            for candidate in proposal.proposed_children
        }

        labels = [
            label_by_ref.get(dependency_ref, dependency_ref)
            for dependency_ref in child.suggested_dependency_refs
        ]

        return ", ".join(labels)

    def _split_dependency_editor_text(self, value: str) -> list[str]:
        parts = []

        for chunk in str(value or "").replace("\n", ",").split(","):
            cleaned = " ".join(chunk.strip().split())

            if cleaned:
                parts.append(cleaned)

        return parts

    def _apply_decomposition_proposal_editor_values(
        self,
        editor_values: dict[str, dict[str, str]],
    ) -> None:
        """
        V4.11.10 editable proposal review helper.

        Applies editable child-box values back into the in-memory proposal draft.
        This is still proposal state only. It does not create parent assignments,
        RuntimeTasks, ObjectiveTree nodes, or RuntimeTopology changes.
        """

        proposal = self.latest_decomposition_proposal

        if proposal is None:
            return

        children_by_id = {
            child.proposed_child_id: child
            for child in proposal.proposed_children
        }

        # First update normal fields.
        for proposed_child_id, values in editor_values.items():
            child = children_by_id.get(proposed_child_id)

            if child is None:
                continue

            label = values.get("label", "").strip()
            description = values.get("description", "").strip()
            instructions = values.get("instructions", "").strip()
            artifact_target = values.get("artifact_target", "").strip()
            scope_notes = values.get("scope_notes", "").strip()
            context_policy_notes = values.get("context_policy_notes", "").strip()

            if label:
                child.label = label

            if description:
                child.description = description

            if instructions:
                child.instructions = instructions

            if artifact_target:
                child.suggested_artifact_target = artifact_target

            if scope_notes:
                child.scope_notes = scope_notes

            if context_policy_notes:
                child.context_policy_notes = context_policy_notes

        child_id_by_normalized_label = {
            " ".join(child.label.lower().split()): child.proposed_child_id
            for child in proposal.proposed_children
        }

        child_id_by_id = {
            child.proposed_child_id: child.proposed_child_id
            for child in proposal.proposed_children
        }

        unresolved_dependency_refs: list[str] = []

        # Then resolve dependencies after labels have been updated.
        for proposed_child_id, values in editor_values.items():
            child = children_by_id.get(proposed_child_id)

            if child is None:
                continue

            dependency_text = values.get("dependencies", "")
            dependency_tokens = self._split_dependency_editor_text(dependency_text)

            dependency_refs: list[str] = []

            for token in dependency_tokens:
                normalized_token = " ".join(token.lower().split())
                dependency_ref = (
                    child_id_by_id.get(token)
                    or child_id_by_normalized_label.get(normalized_token)
                )

                if dependency_ref and dependency_ref != child.proposed_child_id:
                    dependency_refs.append(dependency_ref)
                elif token:
                    unresolved_dependency_refs.append(f"{child.label} -> {token}")

            # Preserve unique order.
            seen = set()
            child.suggested_dependency_refs = [
                dependency_ref
                for dependency_ref in dependency_refs
                if not (dependency_ref in seen or seen.add(dependency_ref))
            ]

        proposal.dependency_plan.records = [
            DecompositionDependencyRecord(
                dependent_child_ref=child.proposed_child_id,
                depends_on_child_refs=list(child.suggested_dependency_refs),
                dependency_notes=(
                    "V4.11.10 editable proposal review dependencies. "
                    "Dependency labels were resolved to proposed child IDs."
                ),
                is_hard_dependency=bool(child.suggested_dependency_refs),
            )
            for child in proposal.proposed_children
        ]

        if unresolved_dependency_refs:
            proposal.notes = "\n".join(
                part
                for part in [
                    proposal.notes,
                    (
                        "V4.11.10 unresolved edited dependency labels were omitted: "
                        + "; ".join(unresolved_dependency_refs)
                    ),
                ]
                if part
            )

        if proposal.proposal_status in {"approved_preview_only", "rejected"}:
            proposal.proposal_status = "draft"

        proposal.notes = "\n".join(
            part
            for part in [
                proposal.notes,
                "V4.11.10 editable proposal fields were synced into the in-memory draft.",
            ]
            if part
        )

        self.latest_decomposition_proposal_validation = (
            validate_decomposition_proposal_model(proposal)
        )

    def _sync_decomposition_proposal_edits_from_widgets(self) -> None:
        editor_values: dict[str, dict[str, str]] = {}

        for proposed_child_id, widgets in self.decomposition_child_editor_widgets.items():
            editor_values[proposed_child_id] = {
                key: self._read_decomposition_editor_widget(widget)
                for key, widget in widgets.items()
            }

        self._apply_decomposition_proposal_editor_values(editor_values)

    def save_decomposition_proposal_editor_edits(self) -> None:
        if self.latest_decomposition_proposal is None:
            messagebox.showinfo(
                "No Proposal",
                "Build a decomposition proposal first.",
            )
            return

        self._sync_decomposition_proposal_edits_from_widgets()

        proposal = self.latest_decomposition_proposal
        validation = self.latest_decomposition_proposal_validation

        self._append_drawer_line(
            (
                "[decomposition] Saved editable proposal review fields "
                f"for {proposal.proposal_id}; valid={validation.is_valid if validation else 'unknown'}"
            )
        )

        CrankshaftUIShell._record_decomposition_proposal_source_history(
            self,
            event="edited",
            proposal=proposal,
            validation=validation,
            note="Saved editable proposal review fields.",
        )

        self.refresh_decomposition_proposal_window()
        self.refresh_views("Saved decomposition proposal edits.")

    def _render_decomposition_proposal_editor(self) -> None:
        frame = self.decomposition_proposal_editor_frame

        if frame is None:
            return

        for child_widget in frame.winfo_children():
            child_widget.destroy()

        self.decomposition_child_editor_widgets = {}

        proposal = self.latest_decomposition_proposal

        if proposal is None:
            ttk.Label(
                frame,
                text="No proposal built yet. Click Regenerate Proposal.",
                style="Dark.TLabel",
            ).grid(row=0, column=0, sticky="w", padx=6, pady=6)
            return

        frame.columnconfigure(0, weight=1)

        for index, child in enumerate(proposal.proposed_children, start=1):
            card = ttk.LabelFrame(
                frame,
                text=f"Child {index}: {child.label}",
                padding=8,
                style="DarkAlt.TLabelframe",
            )
            card.grid(row=index - 1, column=0, sticky="ew", padx=6, pady=(0, 10))
            card.columnconfigure(1, weight=1)

            ttk.Label(card, text="Label", style="Dark.TLabel").grid(
                row=0,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            label_entry = ttk.Entry(card, style="Dark.TEntry")
            label_entry.insert(0, child.label)
            label_entry.grid(row=0, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Artifact Target", style="Dark.TLabel").grid(
                row=1,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            artifact_entry = ttk.Entry(card, style="Dark.TEntry")
            artifact_entry.insert(0, child.suggested_artifact_target)
            artifact_entry.grid(row=1, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Dependencies", style="Dark.TLabel").grid(
                row=2,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            dependency_entry = ttk.Entry(card, style="Dark.TEntry")
            dependency_entry.insert(0, self._dependency_text_for_child(child, proposal))
            dependency_entry.grid(row=2, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Description", style="Dark.TLabel").grid(
                row=3,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            description_text = ScrolledText(
                card,
                wrap="word",
                bg="#07111c",
                fg=self.colors["fg_main"],
                insertbackground=self.colors["fg_main"],
                relief="flat",
                borderwidth=0,
                font=("Consolas", 10),
                padx=8,
                pady=8,
                height=4,
            )
            description_text.insert("1.0", child.description)
            description_text.grid(row=3, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Instructions", style="Dark.TLabel").grid(
                row=4,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            instructions_text = ScrolledText(
                card,
                wrap="word",
                bg="#07111c",
                fg=self.colors["fg_main"],
                insertbackground=self.colors["fg_main"],
                relief="flat",
                borderwidth=0,
                font=("Consolas", 10),
                padx=8,
                pady=8,
                height=5,
            )
            instructions_text.insert("1.0", child.instructions)
            instructions_text.grid(row=4, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Scope Notes", style="Dark.TLabel").grid(
                row=5,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            scope_text = ScrolledText(
                card,
                wrap="word",
                bg="#07111c",
                fg=self.colors["fg_main"],
                insertbackground=self.colors["fg_main"],
                relief="flat",
                borderwidth=0,
                font=("Consolas", 10),
                padx=8,
                pady=8,
                height=4,
            )
            scope_text.insert("1.0", child.scope_notes)
            scope_text.grid(row=5, column=1, sticky="ew", pady=3)

            ttk.Label(card, text="Context Notes", style="Dark.TLabel").grid(
                row=6,
                column=0,
                sticky="nw",
                padx=(0, 8),
                pady=3,
            )
            context_text = ScrolledText(
                card,
                wrap="word",
                bg="#07111c",
                fg=self.colors["fg_main"],
                insertbackground=self.colors["fg_main"],
                relief="flat",
                borderwidth=0,
                font=("Consolas", 10),
                padx=8,
                pady=8,
                height=3,
            )
            context_text.insert("1.0", child.context_policy_notes)
            context_text.grid(row=6, column=1, sticky="ew", pady=3)

            self.decomposition_child_editor_widgets[child.proposed_child_id] = {
                "label": label_entry,
                "artifact_target": artifact_entry,
                "dependencies": dependency_entry,
                "description": description_text,
                "instructions": instructions_text,
                "scope_notes": scope_text,
                "context_policy_notes": context_text,
            }

    def _format_decomposition_proposal_window_content(self) -> str:
        proposal = self.latest_decomposition_proposal
        validation = self.latest_decomposition_proposal_validation
        parent_approval_result = self.latest_decomposition_parent_approval_result

        lines = [
            "PROJECT CRANKSHAFT — DECOMPOSITION PROPOSAL REVIEW",
            "===================================================",
            "",
            "WINDOW PURPOSE",
            "--------------",
            "V5.3.2 Proposal Review role cleanup.",
            "This window is primarily a proposal editor/review surface.",
            "It shows proposal source/status, validation, editable proposed child cards, and proposal detail.",
            "",
            "CONTROL OWNERSHIP",
            "-----------------",
            "Main Workflow tab owns lifecycle actions:",
            "- Preview Tree Nodes",
            "- Apply Preview",
            "- Form Parent Assignments",
            "- Link Tree + Assignments",
            "- Propose Subchildren",
            "",
            "Proposal Review may expose workflow shortcuts, but those shortcuts route through the same safe main Workflow wrapper methods.",
            "",
            "BOUNDARY",
            "--------",
            "- Does not create RuntimeTasks.",
            "- Does not mutate RuntimeTopology.",
            "- Does not execute proposed children.",
            "- Does not redraw the center map.",
            "- Does not approve child outputs.",
            "- Save Proposal Edits updates the in-memory proposal draft.",
            "- Mark Reviewed records operator review status only.",
            "",
            "OPERATOR FLOW",
            "-------------",
            "1. Start or confirm the current objective/job.",
            "2. Build / refresh a decomposition proposal.",
            "3. Review and edit proposed child labels, descriptions, instructions, artifact targets, scope notes, and dependencies.",
            "4. Use Save Proposal Edits, Mark Reviewed, or Reject Proposal from this editor surface.",
            "5. Use the main Workflow tab for Preview, Apply, Form Parent Assignments, Link Tree + Assignments, and Propose Subchildren.",
            "",
        ]

        if proposal is None:
            lines.extend(
                [
                    "NO PROPOSAL BUILT YET",
                    "---------------------",
                    "Click Build / Refresh Proposal to generate a draft decomposition proposal from the current job.",
                ]
            )
            return "\n".join(lines)

        if validation is None:
            validation = validate_decomposition_proposal_model(proposal)
            self.latest_decomposition_proposal_validation = validation

        lines.extend(
            [
                "PROPOSAL STATUS",
                "---------------",
                f"Proposal ID: {proposal.proposal_id}",
                f"Status: {proposal.proposal_status}",
                f"Source Objective: {proposal.source_objective_label}",
                f"Proposed Children: {len(proposal.proposed_children)}",
                "",
                CrankshaftUIShell._format_decomposition_proposal_source_status(self),
                "",
                format_decomposition_proposal_validation_result(validation),
                "",
            ]
        )

        lines.extend(
            [
                "",
                CrankshaftUIShell._format_decomposition_objective_tree_preview_status(
                    self
                ),
                "",
            ]
        )

        lines.extend(
            [
                "",
                CrankshaftUIShell._format_decomposition_objective_tree_application_status(
                    self
                ),
                "",
            ]
        )

        lines.extend(
            [
                "",
                CrankshaftUIShell._format_decomposition_objective_tree_linkage_status(
                    self
                ),
                "",
            ]
        )

        if parent_approval_result is not None:
            lines.extend(
                [
                    format_decomposition_parent_approval_result(
                        parent_approval_result
                    ),
                    "",
                ]
            )

        lines.extend(
            [
                format_objective_decomposition_proposal(proposal),
            ]
        )

        return "\n".join(lines)

    def run_full_cycle(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "System Paused",
                "The system is paused. Use Resume instead.",
            )
            return

        def worker() -> dict:
            self._run_progressive_cycle(
                drawer_prefix="[run]",
                status_prefix="Running",
            )
            return {
                "status_message": "Ran until pause or cycle completion.",
            }

        self._start_runtime_task("Running cycle...", worker)

    def request_maintenance(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "Already Paused",
                "Maintenance is already active.",
            )
            return

        def worker() -> dict:
            self.cycle.request_maintenance_mode()

            self._run_progressive_cycle(
                drawer_prefix="[maintenance-request]",
                status_prefix="Requesting maintenance",
            )

            paused = self.cycle.cycle_state.stage.value == "PAUSED"

            extra_lines = []
            if paused:
                extra_lines.append("[system] Maintenance requested and session started.")

            return {
                "status_message": (
                    "Maintenance requested and session started."
                    if paused
                    else "Maintenance requested."
                ),
                "start_maintenance_session": paused,
                "extra_lines": extra_lines,
            }

        self._start_runtime_task("Requesting maintenance...", worker)

    def resume_system(self) -> None:
        if self.cycle.cycle_state.stage.value != "PAUSED":
            messagebox.showinfo(
                "System Not Paused",
                "The system is not paused.",
            )
            return

        def worker() -> dict:
            if self.intervention_log.active_session_id is not None:
                self.intervention_log.add_record(
                    maintenance_session_id=self.intervention_log.active_session_id,
                    cycle_id=self.cycle.cycle_state.cycle_id,
                    triad_ref=self.cycle.triad.triad_id,
                    target_ref=self.cycle.triad.triad_id,
                    target_type="triad",
                    action_type="resume_system",
                    human_note="Resuming system after maintenance review.",
                )

            resume_message = self.cycle.resume()
            self._queue_drawer_progress(f"[resume] {resume_message}", resume_message)

            self._run_progressive_cycle(
                drawer_prefix="[run]",
                status_prefix="Running",
            )

            return {
                "status_message": resume_message,
                "end_maintenance_session": True,
            }

        self._start_runtime_task("Resuming runtime...", worker)

    def step_once(self) -> None:
        if self.cycle.cycle_state.stage.value == "PAUSED":
            messagebox.showinfo(
                "System Paused",
                "The system is paused. Resume or inspect maintenance state.",
            )
            return

        def worker() -> dict:
            current_stage = self.cycle.cycle_state.stage.value
            self._queue_status_refresh(f"Stepping {current_stage}...")

            message = self.cycle.step()
            self._queue_drawer_progress(f"[step] {message}", "Executed one step.")

            return {
                "status_message": "Executed one step.",
            }

        self._start_runtime_task("Executing one step...", worker)

    # ============================================================
    # V4.9 SCOPED RUNTIME TASK / CHECKPOINT UI
    # ============================================================

    def open_runtime_task_window(self) -> None:
        """
        V4.9 Runtime Task / Checkpoint window.

        Operator-facing visibility for scoped runtime tasks.
        This does not overhaul the center map and does not create autonomous routing.
        """

        if (
            self.runtime_task_window is not None
            and self.runtime_task_window.winfo_exists()
        ):
            self.runtime_task_window.lift()
            self._refresh_runtime_task_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft — Runtime Task / Checkpoint")
        window.geometry("1180x860")
        window.minsize(900, 650)
        window.configure(bg=self.colors["bg_main"])

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        # V4.10.12 simplified checkpoint controls.
        #
        # This window is now mostly diagnostic. Main parent/child flows should
        # be driven from the Parent Orchestration window.
        ttk.Button(
            button_frame,
            text="Run Active Task",
            command=self.run_active_scoped_runtime_task,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6))

        ttk.Button(
            button_frame,
            text="Approve Standalone Task",
            command=self.approve_active_task_from_runtime_checkpoint_window,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6))

        ttk.Button(
            button_frame,
            text="Save Output",
            command=self.save_active_runtime_task_output,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6))

        ttk.Button(
            button_frame,
            text="Refresh",
            command=lambda: self.refresh_views("Runtime task window refreshed."),
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6))

        text = self._make_text_widget(frame, height=34)
        text.grid(row=1, column=0, sticky="nsew")

        self.runtime_task_window = window
        self.runtime_task_text = text

        def _on_close() -> None:
            self.runtime_task_window = None
            self.runtime_task_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", _on_close)

        self._refresh_runtime_task_window()

    def _find_parent_child_assignment_for_runtime_task(
        self,
        task: RuntimeTask,
    ) -> Optional[ChildWorkAssignment]:
        parent = self.parent_orchestration_unit

        if parent is None or task is None:
            return None

        for assignment in parent.child_assignments:
            if assignment.runtime_task_ref == task.task_id:
                return assignment

        return None

    def _format_runtime_task_operator_header(self) -> str:
        """
        V4.11.7.2 runtime/checkpoint clarity header.

        This puts the operator's useful information first:
        - what kind of task this is
        - child number/name when applicable
        - task state
        - next recommended action
        """

        task = self.active_runtime_task

        lines = [
            "ACTIVE TASK OPERATOR HEADER",
            "===========================",
        ]

        if task is None:
            lines.extend(
                [
                    "No active RuntimeTask.",
                    "",
                    "Next Action:",
                    "Open Parent Orchestration and run a ready child, build parent synthesis, or create a scoped task.",
                ]
            )
            return "\n".join(lines)

        parent = self.parent_orchestration_unit
        assignment = self._find_parent_child_assignment_for_runtime_task(task)
        is_parent_synthesis = is_parent_synthesis_runtime_task(task)

        if is_parent_synthesis:
            lines.extend(
                [
                    "Task Type: Parent Synthesis RuntimeTask",
                    f"Task: {task.label}",
                    f"Task State: {task.state}",
                ]
            )

            if parent is not None:
                lines.append(f"Parent: {parent.label}")

            lines.extend(
                [
                    "",
                    "Next Action:",
                    self._runtime_task_next_action_text(
                        task=task,
                        assignment=assignment,
                        is_parent_synthesis=True,
                    ),
                ]
            )

            return "\n".join(lines)

        if assignment is not None and parent is not None:
            try:
                child_index = parent.child_assignments.index(assignment) + 1
            except ValueError:
                child_index = 0

            total_children = len(parent.child_assignments)

            lines.extend(
                [
                    "Task Type: Parent Child RuntimeTask",
                    (
                        f"Child: {child_index} / {total_children} — {assignment.label}"
                        if child_index
                        else f"Child: {assignment.label}"
                    ),
                    f"Child Status: {assignment.status}",
                    f"Task State: {task.state}",
                    f"Parent: {parent.label}",
                    "",
                    "Next Action:",
                    self._runtime_task_next_action_text(
                        task=task,
                        assignment=assignment,
                        is_parent_synthesis=False,
                    ),
                ]
            )

            return "\n".join(lines)

        lines.extend(
            [
                "Task Type: Standalone Scoped RuntimeTask",
                f"Task: {task.label}",
                f"Task State: {task.state}",
                f"Runtime Target: {task.runtime_target_ref}",
                "",
                "Next Action:",
                self._runtime_task_next_action_text(
                    task=task,
                    assignment=None,
                    is_parent_synthesis=False,
                ),
            ]
        )

        return "\n".join(lines)

    def _runtime_task_next_action_text(
        self,
        *,
        task: RuntimeTask,
        assignment: Optional[ChildWorkAssignment],
        is_parent_synthesis: bool,
    ) -> str:
        state = getattr(task, "state", "")

        if is_parent_synthesis:
            if state == "idle":
                return "Return to Parent Orchestration and click Run Parent Synthesis."
            if state == "active":
                return "Wait for parent synthesis to finish. Refresh if the checkpoint window does not update."
            if state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                return "Return to Parent Orchestration and click Approve + Save Parent Artifact."
            if state == RUNTIME_TASK_STATE_COMPLETE:
                parent = self.parent_orchestration_unit
                artifact_path = ""

                if parent is not None:
                    artifact_path = parent.metadata.get(
                        "latest_parent_synthesis_artifact_path",
                        "",
                    )

                if artifact_path:
                    return f"Parent artifact saved and attached: {artifact_path}"

                return "Return to Parent Orchestration and click Approve + Save Parent Artifact to attach the saved artifact."

            return "Inspect task state or return to Parent Orchestration."

        if assignment is not None:
            if state == "idle":
                return "This child task is built but idle. Return to Parent Orchestration and click Run Next Ready Child."
            if state == "active":
                return "Child is running. Wait for review_pending, then use Approve + Complete Child in Parent Orchestration."
            if state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                return "Return to Parent Orchestration and click Approve + Complete Child."
            if state == RUNTIME_TASK_STATE_COMPLETE:
                if assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE:
                    return "Child has already been completed upward into the parent."
                return "Return to Parent Orchestration and click Approve + Complete Child."
            return "Return to Parent Orchestration and inspect the child status."

        if state == "idle":
            return "Click Run Active Task to execute this standalone scoped task."
        if state == "active":
            return "Task is running. Wait for review_pending."
        if state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                        return "Use Approve Standalone Task only for standalone scoped tasks. Parent work should be approved from Parent Orchestration."
        if state == RUNTIME_TASK_STATE_COMPLETE:
            return "Task is complete. Save Output if the artifact has not been saved."

        return "Inspect task state."

    def _refresh_runtime_task_window(self) -> None:
        if (
            self.runtime_task_window is None
            or not self.runtime_task_window.winfo_exists()
            or self.runtime_task_text is None
        ):
            return

        task = self.active_runtime_task

        if task is None:
            self.runtime_task_window.title(
                "Project Crankshaft — Runtime Task / Checkpoint"
            )
        else:
            self.runtime_task_window.title(
                f"Project Crankshaft — Runtime Task / Checkpoint — {task.label}"
            )

        self._set_text(
            self.runtime_task_text,
            self._format_runtime_task_window_content(),
        )

    def _format_runtime_task_window_content(self) -> str:
        lines = [
            "PROJECT CRANKSHAFT — RUNTIME TASK / CHECKPOINT",
            "================================================",
            "",
            "V4.11.7.2 checkpoint clarity view.",
            "This window is a task detail / diagnostic view. Parent child and parent synthesis approval should happen in Parent Orchestration.",
            "",
            self._format_runtime_task_operator_header(),
            "",
            "LIVE RUNTIME",
            "------------",
            f"Cycle: {self.cycle.cycle_state.cycle_id}",
            f"Stage: {self.cycle.cycle_state.stage.value}",
            f"Triad: {self.cycle.triad.triad_id}",
            f"Runtime Status: {self.cycle.cycle_state.status}",
            "",
            "TASK SUMMARY",
            "------------",
            f"Task Count: {len(self.runtime_tasks)}",
            f"Active Task: {self.active_runtime_task.task_id if self.active_runtime_task else 'none'}",
            f"Active Task State: {self.active_runtime_task.state if self.active_runtime_task else 'none'}",
            "",
        ]

        if self.active_runtime_task is None:
            lines.extend(
                [
                    "NO ACTIVE RUNTIME TASK",
                    "----------------------",
                    "No RuntimeTask is active.",
                    "",
                    "Recommended actions:",
                    "- Use Parent Orchestration for proposal-generated child work.",
                    "- Use Build Parent Synthesis / Run Parent Synthesis for parent synthesis.",
                    "- Use New Scoped Task only for standalone scoped task experiments.",
                ]
            )
            return "\n".join(lines)

        task = self.active_runtime_task

        try:
            topology = self._get_runtime_topology_state()
            validation = validate_runtime_task(
                task,
                runtime_topology=topology,
            )
            validation_text = format_runtime_task_validation_result(validation)
        except Exception as exc:
            validation_text = f"Runtime task validation failed: {exc}"

        lines.extend(
            [
                "ACTIVE TASK DETAIL",
                "------------------",
                format_runtime_task(task),
                "",
                validation_text,
                "",
                "LATEST BRIDGE RESULT",
                "--------------------",
            ]
        )

        if self.latest_runtime_bridge_result is None:
            lines.append("No bridge execution result has been captured yet.")
        else:
            lines.append(format_runtime_execution_bridge_result(self.latest_runtime_bridge_result))

        lines.extend(
            [
                "",
                "OUTPUT PERSISTENCE",
                "------------------",
            ]
        )

        if self.latest_runtime_task_output_save_result is None:
            saved_path = task.metadata.get("latest_output_artifact_file_path", "")
            if saved_path:
                lines.append(f"Latest Saved Output: {saved_path}")
            else:
                lines.append("No accepted output file has been saved yet.")
        else:
            lines.append(
                format_runtime_task_output_save_result(
                    self.latest_runtime_task_output_save_result
                )
            )

        lines.extend(
            [
                "",
                "RECENT TASKS",
                "------------",
            ]
        )

        for task_item in self.runtime_tasks[-6:]:
            marker = "*" if self.active_runtime_task is task_item else "-"
            lines.append(
                f"{marker} {task_item.task_id} | state={task_item.state} | "
                f"target={task_item.runtime_target_ref} | label={task_item.label}"
            )

        return "\n".join(lines)

    def open_new_scoped_runtime_task_dialog(self) -> None:
        """
        V4.9 New Scoped Task dialog.

        Creates a RuntimeTask only. It does not execute until the operator clicks
        Run Active Task.
        """

        topology = self._get_runtime_topology_state()

        window = tk.Toplevel(self.root)
        window.title("New Scoped Runtime Task")
        window.geometry("760x720")
        window.minsize(640, 560)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(11, weight=1)
        frame.rowconfigure(13, weight=1)

        ttk.Label(frame, text="Task Label", style="Dark.TLabel").grid(
            row=0,
            column=0,
            sticky="w",
        )
        label_entry = ttk.Entry(frame, style="Dark.TEntry")
        label_entry.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        label_entry.insert(0, "Draft one scoped runtime artifact")

        target_options = self._get_runtime_topology_object_options_for_dialog()
        target_display_values = [display for display, value in target_options]
        target_lookup = dict(target_options)

        ttk.Label(frame, text="Runtime Target", style="Dark.TLabel").grid(
            row=2,
            column=0,
            sticky="w",
        )
        target_combo = ttk.Combobox(
            frame,
            values=target_display_values,
            state="readonly",
        )
        target_combo.grid(row=3, column=0, sticky="ew", pady=(0, 8))

        live_triad_ref = self.cycle.triad.triad_id
        default_target_display = ""

        for display, value in target_options:
            if value == live_triad_ref:
                default_target_display = display
                break

        if default_target_display:
            target_combo.set(default_target_display)
        elif target_display_values:
            target_combo.set(target_display_values[0])

        ttk.Label(frame, text="Objective Ref", style="Dark.TLabel").grid(
            row=4,
            column=0,
            sticky="w",
        )
        objective_entry = ttk.Entry(frame, style="Dark.TEntry")
        objective_entry.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        objective_entry.insert(0, self.cycle.job.local_objective_field.field_id)

        ttk.Label(frame, text="Instructions", style="Dark.TLabel").grid(
            row=6,
            column=0,
            sticky="w",
        )
        instructions_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=10,
        )
        instructions_text.grid(row=7, column=0, sticky="nsew", pady=(0, 8))
        instructions_text.insert(
            "1.0",
            (
                "Run one bounded scoped task through the current live triad. "
                "Produce a compact output that can be reviewed at an operator checkpoint. "
                "Do not expand into broad autonomous orchestration."
            ),
        )

        ttk.Label(frame, text="Scope Notes", style="Dark.TLabel").grid(
            row=8,
            column=0,
            sticky="w",
        )
        scope_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=8,
        )
        scope_text.grid(row=9, column=0, sticky="nsew", pady=(0, 12))
        scope_text.insert(
            "1.0",
            (
                "V4.9 manual scope rule: keep this small. "
                "Example: draft one scene outline, one character profile, one brief, "
                "or one review pass."
            ),
        )

        boundary_label = ttk.Label(
            frame,
            text=(
                "Boundary: creating this task does not run it. "
                "Only the live triad can execute in V4.9 bridge mode."
            ),
            style="Dark.TLabel",
        )
        boundary_label.grid(row=10, column=0, sticky="w", pady=(0, 8))

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=14, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def create_task_from_dialog() -> None:
            label = label_entry.get().strip()
            selected_target_display = target_combo.get().strip()
            runtime_target_ref = target_lookup.get(selected_target_display, "").strip()
            objective_ref = objective_entry.get().strip()
            instructions = instructions_text.get("1.0", "end").strip()
            scope_notes = scope_text.get("1.0", "end").strip()

            if not runtime_target_ref:
                messagebox.showinfo(
                    "Runtime Target Required",
                    "Please select a runtime target.",
                )
                return

            try:
                task = create_runtime_task(
                    label=label,
                    runtime_target_ref=runtime_target_ref,
                    objective_ref=objective_ref,
                    instructions=instructions,
                    scope_notes=scope_notes,
                    created_by="operator_ui",
                    metadata={
                        "source": "v4_9_ui_new_scoped_runtime_task_dialog",
                    },
                )

                validation = validate_runtime_task(
                    task,
                    runtime_topology=topology,
                )

                if not validation.is_valid:
                    messagebox.showinfo(
                        "Task Created With Validation Warnings",
                        (
                            "Task was created, but validation reported warnings: "
                            f"{validation.warning_flags}"
                        ),
                    )

                self.runtime_tasks.append(task)
                self.active_runtime_task = task
                self.latest_runtime_bridge_result = None
                self.latest_runtime_task_output_save_result = None

                self._append_drawer_line(
                    f"[runtime-task] Created scoped task {task.task_id}: {task.label}"
                )

                self.open_runtime_task_window()
                self.refresh_views(f"Created scoped runtime task: {task.label}")
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Create Scoped Task Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Create Scoped Task",
            command=create_task_from_dialog,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        label_entry.focus_set()

    def run_active_scoped_runtime_task(self) -> None:
        """
        Execute the active RuntimeTask through the current live Microcycle bridge.

        V4.9 cleanup:
        - No operator-note popup by default.
        - The task/checkpoint window already records and displays the result.
        """

        if self.active_runtime_task is None:
            messagebox.showinfo(
                "No Active Scoped Task",
                "Create a scoped runtime task first.",
            )
            return

        task = self.active_runtime_task
        operator_note = ""

        def worker() -> dict:
            result = execute_runtime_task_with_microcycle(
                task=task,
                cycle=self.cycle,
                runtime_topology=self._get_runtime_topology_state(),
                operator_note=operator_note,
                create_checkpoint=True,
            )

            self.latest_runtime_bridge_result = result
            self.latest_runtime_task_output_save_result = None

            self._queue_drawer_progress(
                (
                    f"[runtime-task] Captured attempt {result.attempt_ref} "
                    f"for task {task.task_id}; checkpoint={result.checkpoint_ref}"
                ),
                "Scoped runtime task captured and checkpointed.",
            )

            return {
                "status_message": "Scoped runtime task captured; operator checkpoint review pending.",
            }

        self.open_runtime_task_window()
        self._start_runtime_task("Running scoped runtime task...", worker)

    def _get_active_parent_synthesis_task(
        self,
        *,
        popup_title: str = "No Active Parent Synthesis Task",
    ) -> Optional[RuntimeTask]:
        task = self.active_runtime_task

        if task is None:
            messagebox.showinfo(
                popup_title,
                (
                    "Build a parent synthesis RuntimeTask first, then use the "
                    "parent synthesis run/approve/save actions."
                ),
            )
            return None

        if not is_parent_synthesis_runtime_task(task):
            messagebox.showinfo(
                "Active Task Is Not Parent Synthesis",
                (
                    "The active RuntimeTask is not a parent synthesis task.\n\n"
                    f"Active task: {task.task_id}\n"
                    f"Created by: {task.created_by}\n\n"
                    "Use the normal scoped task controls for ordinary RuntimeTasks, "
                    "or build a parent synthesis task from the Parent Orchestration window."
                ),
            )
            return None

        parent = self.parent_orchestration_unit
        parent_ref = (task.metadata or {}).get("parent_unit_ref", "")

        if parent is not None and parent_ref and parent_ref != parent.parent_unit_id:
            messagebox.showinfo(
                "Parent Synthesis Parent Mismatch",
                (
                    "The active parent synthesis task belongs to a different parent unit.\n\n"
                    f"Task parent ref: {parent_ref}\n"
                    f"Open parent ref: {parent.parent_unit_id}"
                ),
            )
            return None

        return task

    def _attach_parent_synthesis_artifact_result(
        self,
        *,
        task: RuntimeTask,
        save_result: RuntimeTaskOutputSaveResult,
    ) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            return

        attach_parent_synthesis_artifact_to_parent(
            parent_unit=parent,
            runtime_task=task,
            artifact_path=save_result.file_path,
            artifact_id=save_result.artifact_id,
            metadata={
                "source": "ui_shell_v4_10_11_parent_synthesis_operator_flow",
            },
        )

        self._append_drawer_line(
            (
                "[parent-synthesis] Attached saved parent artifact to parent unit: "
                f"{save_result.file_path}"
            )
        )

    def run_parent_synthesis_runtime_task(self) -> None:
        """
        V4.10.11 parent synthesis operator flow.

        Runs the active parent synthesis RuntimeTask through the existing
        scoped RuntimeTask execution path.
        """

        task = self._get_active_parent_synthesis_task(
            popup_title="No Parent Synthesis Task To Run",
        )

        if task is None:
            return

        self.run_active_scoped_runtime_task()

    def approve_parent_synthesis_runtime_task(self) -> None:
        """
        V4.10.11 parent synthesis operator flow.

        Approves the active parent synthesis RuntimeTask through the existing
        RuntimeTask checkpoint review path.
        """

        task = self._get_active_parent_synthesis_task(
            popup_title="No Parent Synthesis Task To Approve",
        )

        if task is None:
            return

        self.review_active_scoped_runtime_task(OPERATOR_REVIEW_APPROVE)

        if task.state == "complete":
            file_path = (task.metadata or {}).get("latest_output_artifact_file_path", "")
            artifact_id = (task.metadata or {}).get("latest_output_artifact_id", "")

            if file_path:
                self._attach_parent_synthesis_artifact_result(
                    task=task,
                    save_result=RuntimeTaskOutputSaveResult(
                        saved=True,
                        file_path=file_path,
                        artifact_id=artifact_id,
                        task_ref=task.task_id,
                        message="Attached auto-saved parent synthesis artifact.",
                    ),
                )

    def save_parent_synthesis_artifact(self) -> None:
        """
        V4.10.11 parent synthesis operator flow.

        Saves the approved parent synthesis RuntimeTask output and attaches the
        saved artifact reference back to the parent orchestration unit.
        """

        task = self._get_active_parent_synthesis_task(
            popup_title="No Parent Synthesis Task To Save",
        )

        if task is None:
            return

        if task.state != "complete":
            messagebox.showinfo(
                "Parent Synthesis Task Not Approved",
                (
                    "Run and approve the parent synthesis RuntimeTask before saving "
                    "the parent synthesis artifact."
                ),
            )
            return

        try:
            save_result = self._save_runtime_task_output(task)
            self._attach_parent_synthesis_artifact_result(
                task=task,
                save_result=save_result,
            )

            messagebox.showinfo(
                "Parent Synthesis Artifact Saved",
                (
                    "Saved and attached parent synthesis artifact:\n\n"
                    f"{save_result.file_path}"
                ),
            )

            self.open_parent_orchestration_window()
            self.open_runtime_task_window()
            self.refresh_views("Parent synthesis artifact saved and attached.")

        except Exception as exc:
            messagebox.showinfo(
                "Save Parent Synthesis Artifact Failed",
                str(exc),
            )
            self.refresh_views("Save parent synthesis artifact failed.")

    def save_active_runtime_task_output(self) -> None:
        """
        V4.9.1: Save the accepted output from the active scoped RuntimeTask.

        This saves only the accepted scoped task output as a markdown artifact.
        It does not save the full project, topology, objective tree, or runtime history.
        """

        if self.active_runtime_task is None:
            messagebox.showinfo(
                "No Active Scoped Task",
                "Create and approve a scoped runtime task before saving output.",
            )
            return

        try:
            result = self._save_runtime_task_output(self.active_runtime_task)

            messagebox.showinfo(
                "Scoped Task Output Saved",
                f"Saved accepted scoped task output:\n\n{result.file_path}",
            )

            self.open_runtime_task_window()
            self.refresh_views("Accepted scoped task output saved.")

        except Exception as exc:
            messagebox.showinfo(
                "Save Scoped Task Output Failed",
                str(exc),
            )
            self.refresh_views("Save scoped task output failed.")

    def _auto_save_runtime_task_output_if_complete(
        self,
        task: RuntimeTask,
    ) -> None:
        """
        Quiet auto-save helper used after approve/follow-up decisions.

        Failure is shown in the drawer, not as a blocking popup.
        """

        try:
            result = self._save_runtime_task_output(task)
            self._append_drawer_line(
                f"[runtime-task-output] Saved accepted output: {result.file_path}"
            )
        except Exception as exc:
            self._append_drawer_line(
                f"[runtime-task-output] Auto-save skipped/failed: {exc}"
            )

    def _save_runtime_task_output(
        self,
        task: RuntimeTask,
    ) -> RuntimeTaskOutputSaveResult:
        result = save_accepted_runtime_task_output(
            task,
            output_dir=self.runtime_task_output_dir,
            overwrite=True,
            metadata={
                "source": "ui_shell_v4_9_1",
                "cycle_id": self.cycle.cycle_state.cycle_id,
                "triad_ref": self.cycle.triad.triad_id,
            },
        )

        self.latest_runtime_task_output_save_result = result
        task.metadata["latest_output_artifact_file_path"] = result.file_path
        task.metadata["latest_output_artifact_id"] = result.artifact_id

        return result

    def approve_active_task_from_runtime_checkpoint_window(self) -> None:
        """
        V4.11.7.3 runtime checkpoint safety guard.

        The Runtime Task / Checkpoint window is a diagnostic/detail view.
        Parent-child work and parent synthesis should be approved from the
        Parent Orchestration window because those approval actions also complete
        or attach parent-level state.

        This wrapper only allows direct approval for standalone scoped tasks.
        """

        task = self.active_runtime_task

        if task is None:
            messagebox.showinfo(
                "No Active RuntimeTask",
                "There is no active RuntimeTask to approve.",
            )
            return

        assignment = self._find_parent_child_assignment_for_runtime_task(task)

        if assignment is not None:
            messagebox.showinfo(
                "Use Parent Orchestration",
                (
                    "This is a parent child RuntimeTask.\n\n"
                    f"Child: {assignment.label}\n"
                    f"Task State: {task.state}\n\n"
                    "Return to Parent Orchestration and click:\n"
                    "Approve + Complete Child"
                ),
            )
            self.open_parent_orchestration_window()
            self.refresh_views(
                "Runtime checkpoint approval redirected to Parent Orchestration."
            )
            return

        if is_parent_synthesis_runtime_task(task):
            messagebox.showinfo(
                "Use Parent Orchestration",
                (
                    "This is a parent synthesis RuntimeTask.\n\n"
                    f"Task: {task.label}\n"
                    f"Task State: {task.state}\n\n"
                    "Return to Parent Orchestration and click:\n"
                    "Approve + Save Parent Artifact"
                ),
            )
            self.open_parent_orchestration_window()
            self.refresh_views(
                "Parent synthesis approval redirected to Parent Orchestration."
            )
            return

        self.review_active_scoped_runtime_task(OPERATOR_REVIEW_APPROVE)

    def review_active_scoped_runtime_task(self, decision_type: str) -> None:
        """
        Apply an operator review decision to the active RuntimeTask checkpoint.
        """

        if self.active_runtime_task is None:
            messagebox.showinfo(
                "No Active Scoped Task",
                "Create or select a scoped runtime task first.",
            )
            return

        task = self.active_runtime_task

        if not task.latest_checkpoint_ref:
            messagebox.showinfo(
                "No Runtime Checkpoint",
                "Run the active scoped task before applying a review decision.",
            )
            return

        note = ""
        follow_up_label = ""
        follow_up_instructions = ""

        if decision_type == OPERATOR_REVIEW_BLOCK:
            note = simpledialog.askstring(
                "Block Scoped Task",
                "Optional reason for blocking this task:",
                parent=self.root,
            ) or ""

        elif decision_type == OPERATOR_REVIEW_REVISE:
            note = simpledialog.askstring(
                "Revise Scoped Task",
                "Optional revision note:",
                parent=self.root,
            ) or ""

        if decision_type == OPERATOR_REVIEW_FOLLOW_UP:
            follow_up_label = simpledialog.askstring(
                "Follow-Up Task Label",
                "Enter a manual follow-up task label:",
                parent=self.root,
            ) or ""

            follow_up_instructions = simpledialog.askstring(
                "Follow-Up Instructions",
                "Enter follow-up instructions:",
                parent=self.root,
            ) or ""

        try:
            decision = apply_operator_review_decision(
                task,
                decision_type=decision_type,
                operator_note=note,
                follow_up_label=follow_up_label,
                follow_up_instructions=follow_up_instructions,
                metadata={
                    "source": "v4_9_ui_runtime_task_review",
                },
            )

            self._append_drawer_line(
                (
                    f"[runtime-task] Review decision={decision.decision_type} "
                    f"task={task.task_id} state={decision.state_before}->{decision.state_after}"
                )
            )

            if decision_type in {OPERATOR_REVIEW_APPROVE, OPERATOR_REVIEW_FOLLOW_UP}:
                self._auto_save_runtime_task_output_if_complete(task)

            if decision_type == OPERATOR_REVIEW_FOLLOW_UP:
                self._append_drawer_line(
                    (
                        "[runtime-task] Follow-up recorded manually: "
                        f"{decision.follow_up_label or 'no label'}"
                    )
                )

            self.open_runtime_task_window()
            self.refresh_views(
                f"Runtime task review applied: {decision.decision_type}"
            )

        except Exception as exc:
            messagebox.showinfo(
                "Runtime Task Review Failed",
                str(exc),
            )
            self.refresh_views("Runtime task review failed.")

    # ============================================================
    # V4.10.4 PARENT ORCHESTRATION UI PREVIEW
    # ============================================================

    def open_parent_orchestration_window(self) -> None:
        """
        V4.10.4 Parent Orchestration UI preview.

        This is an operator/developer-facing text window.
        It does not redraw the center map and does not create multi-triad execution.
        """

        if (
            self.parent_orchestration_window is not None
            and self.parent_orchestration_window.winfo_exists()
        ):
            self.parent_orchestration_window.lift()
            self._refresh_parent_orchestration_window()
            return

        window = tk.Toplevel(self.root)
        window.title("Project Crankshaft — Parent Orchestration")
        window.geometry("1220x880")
        window.minsize(920, 680)
        window.configure(bg=self.colors["bg_main"])

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=10, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        # V4.11.7.1 status-first operator controls.
        #
        # Keep normal operator path visible.
        # Move stale/dev helpers out of the main button row.
        ttk.Button(
            button_frame,
            text="Run Next Ready Child",
            command=self.run_selected_parent_child_assignment,
            style="Dark.TButton",
        ).grid(row=0, column=0, padx=(0, 6), pady=(0, 4), sticky="w")

        ttk.Button(
            button_frame,
            text="Approve + Complete Child",
            command=self.approve_and_complete_selected_parent_child,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(0, 6), pady=(0, 4), sticky="w")

        ttk.Button(
            button_frame,
            text="Build Parent Synthesis",
            command=self.build_parent_synthesis_runtime_task,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(0, 6), pady=(0, 4), sticky="w")

        ttk.Button(
            button_frame,
            text="Run Parent Synthesis",
            command=self.run_parent_synthesis_runtime_task,
            style="Dark.TButton",
        ).grid(row=0, column=3, padx=(0, 6), pady=(0, 4), sticky="w")

        ttk.Button(
            button_frame,
            text="Approve + Save Parent Artifact",
            command=self.approve_and_save_parent_synthesis_artifact,
            style="Dark.TButton",
        ).grid(row=0, column=4, padx=(0, 6), pady=(0, 4), sticky="w")

        text = self._make_text_widget(frame, height=36)
        text.grid(row=1, column=0, sticky="nsew")

        self.parent_orchestration_window = window
        self.parent_orchestration_text = text

        def _on_close() -> None:
            self.parent_orchestration_window = None
            self.parent_orchestration_text = None
            window.destroy()

        window.protocol("WM_DELETE_WINDOW", _on_close)

        self._refresh_parent_orchestration_window()

    def _format_parent_child_status_snapshot(self) -> str:
        parent = self.parent_orchestration_unit

        if parent is None:
            return "No parent orchestration unit is active."

        assignments = list(parent.child_assignments)

        if not assignments:
            return "No child assignments have been created yet."

        status_order = [
            CHILD_ASSIGNMENT_STATUS_COMPLETE,
            CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
            CHILD_ASSIGNMENT_STATUS_ACTIVE,
            CHILD_ASSIGNMENT_STATUS_READY,
            CHILD_ASSIGNMENT_STATUS_PROPOSED,
            CHILD_ASSIGNMENT_STATUS_BLOCKED,
        ]

        counts = {
            status: 0
            for status in status_order
        }

        for assignment in assignments:
            counts[assignment.status] = counts.get(assignment.status, 0) + 1

        lines = [
            "CHILD STATUS SNAPSHOT",
            "---------------------",
            (
                f"Total: {len(assignments)} | "
                f"complete={counts.get(CHILD_ASSIGNMENT_STATUS_COMPLETE, 0)} | "
                f"review_pending={counts.get(CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING, 0)} | "
                f"active={counts.get(CHILD_ASSIGNMENT_STATUS_ACTIVE, 0)} | "
                f"ready={counts.get(CHILD_ASSIGNMENT_STATUS_READY, 0)} | "
                f"proposed={counts.get(CHILD_ASSIGNMENT_STATUS_PROPOSED, 0)} | "
                f"blocked={counts.get(CHILD_ASSIGNMENT_STATUS_BLOCKED, 0)}"
            ),
            "",
            "Children:",
        ]

        for index, assignment in enumerate(assignments, start=1):
            marker = " "

            if assignment.assignment_id == self.selected_child_assignment_ref:
                marker = "*"

            lines.append(
                (
                    f"{marker} {index}. {assignment.label} "
                    f"[{assignment.status}]"
                )
            )

        next_assignment = select_next_dependency_ready_child_assignment(
            parent_unit=parent
        )

        lines.extend(
            [
                "",
                "NEXT CHILD ACTION",
                "-----------------",
            ]
        )

        if next_assignment is not None:
            lines.append(
                (
                    f"Run Next Ready Child -> {next_assignment.label} "
                    f"({next_assignment.assignment_id})"
                )
            )
        else:
            review_pending = [
                assignment
                for assignment in assignments
                if assignment.status == CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING
            ]

            if review_pending:
                lines.append(
                    (
                        "Approve + Complete Child -> "
                        f"{review_pending[0].label} ({review_pending[0].assignment_id})"
                    )
                )
            elif all(
                assignment.status == CHILD_ASSIGNMENT_STATUS_COMPLETE
                for assignment in assignments
            ):
                lines.append(
                    "All children are complete. Build or run parent synthesis next."
                )
            else:
                lines.append(
                    "No dependency-ready child is available. Check dependency plan or blocked/proposed children."
                )

        return "\n".join(lines)

    def _format_parent_synthesis_status_snapshot(self) -> str:
        parent = self.parent_orchestration_unit
        task = self.active_runtime_task

        lines = [
            "PARENT SYNTHESIS STATUS",
            "-----------------------",
        ]

        if parent is None:
            lines.append("No parent orchestration unit is active.")
            return "\n".join(lines)

        latest_task_ref = parent.metadata.get("latest_parent_synthesis_task_ref", "")
        latest_artifact_path = parent.metadata.get(
            "latest_parent_synthesis_artifact_path",
            "",
        )

        if task is not None and is_parent_synthesis_runtime_task(task):
            lines.extend(
                [
                    f"Active Synthesis Task: {task.label}",
                    f"Task Ref: {task.task_id}",
                    f"State: {task.state}",
                ]
            )

            if task.state == "idle":
                lines.append("Next Action: Run Parent Synthesis.")
            elif task.state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                lines.append("Next Action: Approve + Save Parent Artifact.")
            elif task.state == RUNTIME_TASK_STATE_COMPLETE:
                if latest_artifact_path:
                    lines.append("Next Action: Parent artifact is saved/attached.")
                else:
                    lines.append("Next Action: Save/attach parent artifact.")
            else:
                lines.append("Next Action: Wait for task state update or refresh.")

            return "\n".join(lines)

        if latest_artifact_path:
            lines.extend(
                [
                    "Saved Parent Artifact: yes",
                    f"Artifact Path: {latest_artifact_path}",
                ]
            )
            return "\n".join(lines)

        if latest_task_ref:
            lines.extend(
                [
                    f"Latest Synthesis Task Ref: {latest_task_ref}",
                    "No active parent synthesis task is selected.",
                    "Next Action: Rebuild or reselect parent synthesis task if needed.",
                ]
            )
            return "\n".join(lines)

        lines.append("No parent synthesis task has been built yet.")
        lines.append("Next Action: Build Parent Synthesis after enough children are complete.")

        return "\n".join(lines)

    def _refresh_parent_orchestration_window(self) -> None:
        if (
            self.parent_orchestration_window is None
            or not self.parent_orchestration_window.winfo_exists()
            or self.parent_orchestration_text is None
        ):
            return

        self._set_text(
            self.parent_orchestration_text,
            self._format_parent_orchestration_window_content(),
        )

    def _format_parent_orchestration_window_content(self) -> str:
        parent = self.parent_orchestration_unit

        lines = [
            "PROJECT CRANKSHAFT — PARENT ORCHESTRATION",
            "==========================================",
            "",
            "V4.11.7.1 status-first parent operator flow.",
            "",
            "MAIN FLOW",
            "---------",
            "Child work: Run Next Ready Child -> Approve + Complete Child.",
            "Parent synthesis: Build Parent Synthesis -> Run Parent Synthesis -> Approve + Save Parent Artifact.",
            "",
            "LIVE RUNTIME",
            "------------",
            f"Cycle: {self.cycle.cycle_state.cycle_id}",
            f"Stage: {self.cycle.cycle_state.stage.value}",
            f"Live Triad: {self.cycle.triad.triad_id}",
            f"Runtime Status: {self.cycle.cycle_state.status}",
            "",
            self._format_parent_child_status_snapshot(),
            "",
            self._format_parent_synthesis_status_snapshot(),
            "",
        ]


        if parent is None:
            lines.extend(
                [
                    "NO PARENT ORCHESTRATION UNIT",
                    "----------------------------",
                    "No parent orchestration unit is active yet.",
                    "",
                    "Recommended V4.11 flow:",
                    "1. File -> New Objective / Job...",
                    "2. File -> Propose Child Assignments...",
                    "3. View -> Decomposition Proposal",
                    "4. Form Parent Assignments",
                    "5. Return here and run the parent/child workflow.",
                    "",
                    "After parent assignments exist:",
                    "- Run Next Ready Child",
                    "- Approve + Complete Child",
                    "- Repeat until enough child outputs are complete",
                    "- Build Parent Synthesis",
                    "- Run Parent Synthesis",
                    "- Approve + Save Parent Artifact",
                ]
            )
            return "\n".join(lines)

        try:
            validation = validate_parent_orchestration_unit(parent)
            validation_text = format_parent_orchestration_validation_result(validation)
        except Exception as exc:
            validation_text = f"Parent orchestration validation failed: {exc}"

        try:
            rollup = build_parent_orchestration_rollup(parent)
            self.latest_parent_rollup = rollup
            rollup_text = format_parent_orchestration_rollup(rollup)
        except Exception as exc:
            rollup_text = f"Parent rollup failed: {exc}"

        lines.extend(
            [
                "PARENT UNIT",
                "-----------",
                format_parent_orchestration_unit(parent),
                "",
                validation_text,
                "",
                "SELECTED CHILD",
                "--------------",
                f"Selected Child Assignment Ref: {self.selected_child_assignment_ref or 'none'}",
            ]
        )

        selected_child = self._get_selected_parent_child_assignment()

        if selected_child is None:
            lines.append("No selected child assignment.")
        else:
            lines.extend(
                [
                    f"Label: {selected_child.label}",
                    f"Status: {selected_child.status}",
                    f"Objective Ref: {selected_child.objective_ref}",
                    f"Runtime Target Ref: {selected_child.runtime_target_ref}",
                    f"Runtime Task Ref: {selected_child.runtime_task_ref or 'none'}",
                    f"Accepted Output Artifact: {selected_child.accepted_output_artifact_path or 'none'}",
                    f"Result Summary Ref: {selected_child.result_summary_ref or 'none'}",
                ]
            )

        lines.extend(
            [
                "",
                "DEPENDENCY PLAN",
                "---------------",
            ]
        )

        try:
            dependency_plan = build_parent_dependency_plan(parent)
            self.latest_parent_dependency_plan = dependency_plan
            lines.append(format_parent_dependency_plan(dependency_plan))
        except Exception as exc:
            lines.append(f"Dependency plan unavailable: {exc}")

        lines.extend(
            [
                "",
                "FAMILY-SCOPED CONTEXT FOR SELECTED CHILD",
                "----------------------------------------",
            ]
        )

        if selected_child is None:
            lines.append("No selected child assignment.")
        else:
            try:
                context_packet = build_family_scoped_child_context_packet(
                    parent_unit=parent,
                    target_assignment_id=selected_child.assignment_id,
                )
                lines.append(format_family_scoped_child_context_packet(context_packet))
            except Exception as exc:
                lines.append(f"Family-scoped context unavailable: {exc}")

        lines.extend(
            [
                "",
                "PARENT CANON STATE",
                "------------------",
            ]
        )

        try:
            canon_state = get_parent_canon_state(parent)

            if canon_state is None:
                lines.append(build_parent_canon_context_block(parent_unit=parent))
            else:
                lines.append(format_parent_canon_state(canon_state))
        except Exception as exc:
            lines.append(f"Parent canon unavailable: {exc}")

        lines.extend(
            [
                "",
                "PARENT SYNTHESIS BUNDLE PREVIEW",
                "-------------------------------",
            ]
        )

        try:
            synthesis_bundle = build_parent_synthesis_bundle(
                parent_unit=parent,
                synthesis_goal=(
                    "Synthesize accepted child outputs into one coherent parent-level artifact."
                ),
            )
            lines.append(format_parent_synthesis_bundle(synthesis_bundle))
        except Exception as exc:
            lines.append(f"Parent synthesis bundle unavailable: {exc}")

        lines.extend(
            [
                "",
                "LATEST PARENT SYNTHESIS TASK BUILD RESULT",
                "-----------------------------------------",
            ]
        )

        if self.latest_parent_synthesis_task_build_result is None:
            lines.append("No parent synthesis RuntimeTask has been built yet.")
        else:
            lines.append(
                format_parent_synthesis_runtime_task_build_result(
                    self.latest_parent_synthesis_task_build_result
                )
            )

        lines.extend(
            [
                "",
                "LATEST CHILD EXECUTION RESULT",
                "-----------------------------",
            ]
        )

        if self.latest_child_execution_result is None:
            lines.append("No child assignment has been executed through the live triad yet.")
        else:
            lines.append(
                format_child_assignment_runtime_execution_result(
                    self.latest_child_execution_result
                )
            )

        lines.extend(
            [
                "",
                "PARENT ROLLUP",
                "-------------",
                rollup_text,
                "",
                "OPERATOR FLOW",
                "-------------",
                "Child flow: Run Next Ready Child -> Approve + Complete Child.",
                "Parent flow: Build Parent Synthesis -> Run Parent Synthesis -> Approve + Save Parent Artifact.",
                "RuntimeTask details remain inspectable in the Runtime Task / Checkpoint window.",
            ]
        )

        return "\n".join(lines)

    def create_demo_parent_orchestration_unit(self) -> None:
        """
        Create a demo parent orchestration unit using the book-writing scenario.

        The current live triad remains the only execution target.
        """

        parent = create_parent_orchestration_unit(
            label="Novel Concept Parent Unit",
            parent_objective_ref="objective_write_short_fantasy_novel_concept_package",
            notes=(
                "Demo V4.10 parent unit. This parent coordinates child assignments; "
                "the existing live triad executes one child assignment at a time."
            ),
            metadata={
                "source": "ui_shell_v4_10_4_demo_parent",
            },
        )

        child_specs = [
            (
                "Create premise and genre definition",
                "objective_premise_genre",
                "Define the premise, genre, audience promise, and tonal lane.",
            ),
            (
                "Create protagonist profile",
                "objective_protagonist_profile",
                "Create one protagonist profile with motivation, weakness, external goal, internal need, and arc seed.",
            ),
            (
                "Create antagonist profile",
                "objective_antagonist_profile",
                "Create one antagonist profile with pressure, goal, and thematic opposition.",
            ),
            (
                "Create setting seed",
                "objective_setting_seed",
                "Create a compact world/setting seed with constraints and story pressure.",
            ),
            (
                "Create act structure",
                "objective_act_structure",
                "Outline the major act movements without drafting the whole book.",
            ),
            (
                "Draft first scene outline",
                "objective_first_scene_outline",
                "Draft one first-scene outline with goal, conflict, and handoff notes.",
            ),
            (
                "Review continuity across accepted outputs",
                "objective_continuity_review",
                "Review accepted child outputs for consistency and contradictions.",
            ),
        ]

        first_assignment_ref = None

        for label, objective_ref, instructions in child_specs:
            assignment = add_child_work_assignment(
                parent,
                label=label,
                objective_ref=objective_ref,
                runtime_target_ref=self.cycle.triad.triad_id,
                instructions=instructions,
                scope_notes=(
                    "V4.10.4 demo child assignment. Execute only through the current live triad. "
                    "Do not expand into autonomous multi-triad orchestration."
                ),
                metadata={
                    "source": "ui_shell_v4_10_4_demo_child",
                },
            )

            if first_assignment_ref is None:
                first_assignment_ref = assignment.assignment_id

        self._apply_demo_parent_dependencies(parent)
        self.seed_demo_parent_canon_state(parent_unit=parent, quiet=True)

        self.parent_orchestration_unit = parent
        self.selected_child_assignment_ref = first_assignment_ref
        self.latest_parent_rollup = build_parent_orchestration_rollup(parent)
        self.latest_child_execution_result = None

        self._append_drawer_line(
            f"[parent-orchestration] Created demo parent unit {parent.parent_unit_id} with {len(parent.child_assignments)} child assignments."
        )

        self.open_parent_orchestration_window()
        self.refresh_views("Created demo parent orchestration unit.")

    def open_new_parent_child_assignment_dialog(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        window = tk.Toplevel(self.root)
        window.title("New Parent Child Assignment")
        window.geometry("760x700")
        window.minsize(640, 560)
        window.configure(bg=self.colors["bg_main"])
        window.transient(self.root)
        window.grab_set()

        window.columnconfigure(0, weight=1)
        window.rowconfigure(0, weight=1)

        frame = ttk.Frame(window, padding=12, style="Dark.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(7, weight=1)
        frame.rowconfigure(9, weight=1)

        ttk.Label(frame, text="Child Assignment Label", style="Dark.TLabel").grid(
            row=0,
            column=0,
            sticky="w",
        )
        label_entry = ttk.Entry(frame, style="Dark.TEntry")
        label_entry.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        label_entry.insert(0, "Create one child artifact")

        ttk.Label(frame, text="Objective Ref", style="Dark.TLabel").grid(
            row=2,
            column=0,
            sticky="w",
        )
        objective_entry = ttk.Entry(frame, style="Dark.TEntry")
        objective_entry.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        objective_entry.insert(0, self.cycle.job.local_objective_field.field_id)

        ttk.Label(frame, text="Runtime Target Ref", style="Dark.TLabel").grid(
            row=4,
            column=0,
            sticky="w",
        )
        target_entry = ttk.Entry(frame, style="Dark.TEntry")
        target_entry.grid(row=5, column=0, sticky="ew", pady=(0, 8))
        target_entry.insert(0, self.cycle.triad.triad_id)

        ttk.Label(frame, text="Instructions", style="Dark.TLabel").grid(
            row=6,
            column=0,
            sticky="w",
        )
        instructions_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=10,
        )
        instructions_text.grid(row=7, column=0, sticky="nsew", pady=(0, 8))
        instructions_text.insert(
            "1.0",
            "Create one compact child assignment output that can roll up to the parent objective.",
        )

        ttk.Label(frame, text="Scope Notes", style="Dark.TLabel").grid(
            row=8,
            column=0,
            sticky="w",
        )
        scope_text = ScrolledText(
            frame,
            wrap="word",
            bg="#07111c",
            fg=self.colors["fg_main"],
            insertbackground=self.colors["fg_main"],
            relief="flat",
            borderwidth=0,
            font=("Consolas", 10),
            padx=8,
            pady=8,
            height=8,
        )
        scope_text.grid(row=9, column=0, sticky="nsew", pady=(0, 12))
        scope_text.insert(
            "1.0",
            "Keep this child assignment small. V4.10.4 still executes only through the current live triad.",
        )

        button_frame = ttk.Frame(frame, style="Dark.TFrame")
        button_frame.grid(row=10, column=0, sticky="ew")
        button_frame.columnconfigure(0, weight=1)

        def create_child_from_dialog() -> None:
            try:
                assignment = add_child_work_assignment(
                    parent,
                    label=label_entry.get().strip(),
                    objective_ref=objective_entry.get().strip(),
                    runtime_target_ref=target_entry.get().strip(),
                    instructions=instructions_text.get("1.0", "end").strip(),
                    scope_notes=scope_text.get("1.0", "end").strip(),
                    metadata={
                        "source": "ui_shell_v4_10_4_new_child_dialog",
                    },
                )

                self.selected_child_assignment_ref = assignment.assignment_id
                self.latest_parent_rollup = build_parent_orchestration_rollup(parent)

                self._append_drawer_line(
                    f"[parent-orchestration] Created child assignment {assignment.assignment_id}: {assignment.label}"
                )

                self.open_parent_orchestration_window()
                self.refresh_views(f"Created child assignment: {assignment.label}")
                window.destroy()

            except Exception as exc:
                messagebox.showinfo(
                    "Create Child Assignment Failed",
                    str(exc),
                )

        ttk.Button(
            button_frame,
            text="Create Child Assignment",
            command=create_child_from_dialog,
            style="Dark.TButton",
        ).grid(row=0, column=1, padx=(8, 0), sticky="e")

        ttk.Button(
            button_frame,
            text="Cancel",
            command=window.destroy,
            style="Dark.TButton",
        ).grid(row=0, column=2, padx=(8, 0), sticky="e")

        label_entry.focus_set()

    def _get_selected_parent_child_assignment(self) -> Optional[ChildWorkAssignment]:
        parent = self.parent_orchestration_unit

        if parent is None or not self.selected_child_assignment_ref:
            return None

        return get_child_assignment(
            parent,
            self.selected_child_assignment_ref,
        )

    def _select_next_parent_child_assignment(
        self,
        *,
        allowed_statuses: Optional[set[str]] = None,
    ) -> Optional[ChildWorkAssignment]:
        parent = self.parent_orchestration_unit

        if parent is None:
            return None

        selected = self._get_selected_parent_child_assignment()

        if selected is not None:
            if allowed_statuses is None or selected.status in allowed_statuses:
                return selected

        for assignment in parent.child_assignments:
            if allowed_statuses is None or assignment.status in allowed_statuses:
                self.selected_child_assignment_ref = assignment.assignment_id
                return assignment

        return None

    def build_runtime_task_for_selected_parent_child(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        assignment = self._select_next_dependency_ready_parent_child_assignment()

        if assignment is None:
            messagebox.showinfo(
                "No Buildable Child Assignment",
                "No dependency-ready child assignment is available.",
            )
            return

        try:
            task, bridge_result = build_runtime_task_from_child_assignment(
                parent_unit=parent,
                assignment_id=assignment.assignment_id,
                runtime_topology=self._get_runtime_topology_state(),
                metadata={
                    "source": "ui_shell_v4_10_4_build_runtime_task",
                },
            )

            self.active_runtime_task = task
            self.latest_runtime_bridge_result = None
            self.latest_runtime_task_output_save_result = None
            self.selected_child_assignment_ref = assignment.assignment_id
            self.latest_parent_rollup = build_parent_orchestration_rollup(parent)

            self._append_drawer_line(
                f"[parent-orchestration] Built RuntimeTask {task.task_id} for child assignment {assignment.assignment_id}."
            )

            self.open_parent_orchestration_window()
            self.open_runtime_task_window()
            self.refresh_views("Built RuntimeTask from parent child assignment.")

        except Exception as exc:
            messagebox.showinfo(
                "Build RuntimeTask Failed",
                str(exc),
            )
            self.refresh_views("Build RuntimeTask from child assignment failed.")

    def run_selected_parent_child_assignment(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        assignment = self._select_next_dependency_ready_parent_child_assignment()

        if assignment is None:
            messagebox.showinfo(
                "No Runnable Child Assignment",
                "No dependency-ready child assignment is available.",
            )
            return

        runtime_task = None

        if (
            assignment.runtime_task_ref
            and self.active_runtime_task is not None
            and self.active_runtime_task.task_id == assignment.runtime_task_ref
        ):
            runtime_task = self.active_runtime_task

        elif assignment.runtime_task_ref:
            messagebox.showinfo(
                "RuntimeTask Object Not Active",
                (
                    "This child assignment already has a runtime_task_ref, but the matching "
                    "RuntimeTask object is not the active in-memory task. Build or run a different "
                    "child assignment for this first UI pass."
                ),
            )
            return

        def worker() -> dict:
            task, execution_result = execute_child_assignment_with_microcycle(
                parent_unit=parent,
                assignment_id=assignment.assignment_id,
                cycle=self.cycle,
                runtime_topology=self._get_runtime_topology_state(),
                runtime_task=runtime_task,
                operator_note="V4.10.4 parent orchestration UI child execution.",
                create_checkpoint=True,
            )

            self.active_runtime_task = task
            self.latest_runtime_bridge_result = None
            self.latest_runtime_task_output_save_result = None
            self.latest_child_execution_result = execution_result
            self.latest_parent_rollup = build_parent_orchestration_rollup(parent)
            self.selected_child_assignment_ref = assignment.assignment_id

            self._queue_drawer_progress(
                (
                    f"[parent-orchestration] Ran child assignment {assignment.assignment_id}; "
                    f"RuntimeTask={task.task_id}; checkpoint={execution_result.runtime_checkpoint_ref}"
                ),
                "Parent child assignment captured; approve RuntimeTask next.",
            )

            return {
                "status_message": "Parent child assignment captured; approve RuntimeTask next.",
            }

        self.open_parent_orchestration_window()
        self.open_runtime_task_window()
        self._start_runtime_task("Running parent child assignment...", worker)

    def approve_and_complete_selected_parent_child(self) -> None:
        """
        V4.10.12 simplified child operator flow.

        One operator button:
            Approve + Complete Child

        This combines:
        - approve the active RuntimeTask checkpoint if it is review_pending
        - save the accepted output if needed
        - complete the selected child upward into the parent rollup

        Boundary:
        - Still requires an existing review-pending child RuntimeTask.
        - Does not auto-run child work.
        - Does not bypass checkpoint review.
        - Does not mutate ObjectiveTree or RuntimeTopology.
        """

        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        assignment = self._select_next_parent_child_assignment(
            allowed_statuses={
                CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
            }
        )

        if assignment is None:
            messagebox.showinfo(
                "No Review-Pending Child Assignment",
                "Run a child assignment first. Then approve and complete it upward.",
            )
            return

        task = self.active_runtime_task

        if task is None:
            messagebox.showinfo(
                "No Active RuntimeTask",
                "The selected child assignment needs its matching RuntimeTask active in memory.",
            )
            return

        if assignment.runtime_task_ref != task.task_id:
            messagebox.showinfo(
                "RuntimeTask Mismatch",
                (
                    "The active RuntimeTask does not match the selected child assignment.\n\n"
                    f"Child runtime_task_ref: {assignment.runtime_task_ref}\n"
                    f"Active RuntimeTask: {task.task_id}"
                ),
            )
            return

        try:
            if task.state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                decision = apply_operator_review_decision(
                    task,
                    decision_type=OPERATOR_REVIEW_APPROVE,
                    operator_note=(
                        "Approved through V4.10.12 simplified parent child flow."
                    ),
                    metadata={
                        "source": "ui_shell_v4_10_12_approve_and_complete_child",
                    },
                )

                self._append_drawer_line(
                    (
                        f"[parent-orchestration] Approved child RuntimeTask "
                        f"{task.task_id}; state={decision.state_before}->{decision.state_after}"
                    )
                )

            if task.state != RUNTIME_TASK_STATE_COMPLETE:
                messagebox.showinfo(
                    "RuntimeTask Not Complete",
                    (
                        "The child RuntimeTask is not complete. Run the child assignment "
                        "and wait for a review checkpoint before approving/completing it."
                    ),
                )
                return

            artifact_path = task.metadata.get("latest_output_artifact_file_path", "")

            if not artifact_path:
                save_result = self._save_runtime_task_output(task)
                artifact_path = save_result.file_path

                self._append_drawer_line(
                    f"[runtime-task-output] Saved child output: {artifact_path}"
                )

            summary = complete_child_assignment_from_approved_runtime_task(
                parent_unit=parent,
                assignment_id=assignment.assignment_id,
                runtime_task=task,
                artifact_path=artifact_path,
                metadata={
                    "source": "ui_shell_v4_10_12_approve_and_complete_child",
                },
            )

            self.latest_parent_rollup = build_parent_orchestration_rollup(parent)

            self._append_drawer_line(
                (
                    f"[parent-orchestration] Approved + completed child "
                    f"{assignment.assignment_id}; summary={summary.result_summary_id}"
                )
            )

            self.open_parent_orchestration_window()
            self.refresh_views("Approved and completed child assignment.")

        except Exception as exc:
            messagebox.showinfo(
                "Approve + Complete Child Failed",
                str(exc),
            )
            self.refresh_views("Approve + complete child failed.")

    def approve_and_save_parent_synthesis_artifact(self) -> None:
        """
        V4.10.12 simplified parent synthesis operator flow.

        One operator button:
            Approve + Save Parent Artifact

        This combines:
        - approve the active parent synthesis RuntimeTask checkpoint if review_pending
        - save the accepted parent synthesis output
        - attach the saved artifact path back to the parent unit

        Boundary:
        - Still requires an existing parent synthesis RuntimeTask checkpoint.
        - Does not auto-run parent synthesis.
        - Does not bypass checkpoint review.
        - Does not complete child assignments.
        """

        task = self._get_active_parent_synthesis_task(
            popup_title="No Parent Synthesis Task To Approve",
        )

        if task is None:
            return

        try:
            if task.state == RUNTIME_TASK_STATE_REVIEW_PENDING:
                decision = apply_operator_review_decision(
                    task,
                    decision_type=OPERATOR_REVIEW_APPROVE,
                    operator_note=(
                        "Approved through V4.10.12 simplified parent synthesis flow."
                    ),
                    metadata={
                        "source": "ui_shell_v4_10_12_approve_and_save_parent_synthesis",
                    },
                )

                self._append_drawer_line(
                    (
                        f"[parent-synthesis] Approved parent synthesis RuntimeTask "
                        f"{task.task_id}; state={decision.state_before}->{decision.state_after}"
                    )
                )

            if task.state != RUNTIME_TASK_STATE_COMPLETE:
                messagebox.showinfo(
                    "Parent Synthesis Task Not Complete",
                    (
                        "Run the parent synthesis task and wait for a review checkpoint "
                        "before approving/saving it."
                    ),
                )
                return

            save_result = self._save_runtime_task_output(task)

            self._attach_parent_synthesis_artifact_result(
                task=task,
                save_result=save_result,
            )

            messagebox.showinfo(
                "Parent Artifact Saved",
                (
                    "Approved, saved, and attached parent synthesis artifact:\n\n"
                    f"{save_result.file_path}"
                ),
            )

            self.open_parent_orchestration_window()
            self.open_runtime_task_window()
            self.refresh_views("Approved and saved parent synthesis artifact.")

        except Exception as exc:
            messagebox.showinfo(
                "Approve + Save Parent Artifact Failed",
                str(exc),
            )
            self.refresh_views("Approve + save parent artifact failed.")

    def complete_selected_parent_child_from_approved_task(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        assignment = self._select_next_parent_child_assignment(
            allowed_statuses={
                CHILD_ASSIGNMENT_STATUS_REVIEW_PENDING,
            }
        )

        if assignment is None:
            messagebox.showinfo(
                "No Review-Pending Child Assignment",
                "Run a child assignment and approve its RuntimeTask before completing it upward.",
            )
            return

        task = self.active_runtime_task

        if task is None:
            messagebox.showinfo(
                "No Active RuntimeTask",
                "The selected child assignment needs its approved RuntimeTask to be active in memory.",
            )
            return

        if assignment.runtime_task_ref != task.task_id:
            messagebox.showinfo(
                "RuntimeTask Mismatch",
                (
                    "The active RuntimeTask does not match the selected child assignment.\n\n"
                    f"Child runtime_task_ref: {assignment.runtime_task_ref}\n"
                    f"Active RuntimeTask: {task.task_id}"
                ),
            )
            return

        if task.state != "complete":
            messagebox.showinfo(
                "RuntimeTask Not Approved",
                (
                    "Approve the RuntimeTask in the Runtime Task / Checkpoint window first. "
                    "Then complete the child assignment upward into the parent rollup."
                ),
            )
            return

        try:
            artifact_path = task.metadata.get("latest_output_artifact_file_path", "")

            if not artifact_path:
                save_result = self._save_runtime_task_output(task)
                artifact_path = save_result.file_path

            summary = complete_child_assignment_from_approved_runtime_task(
                parent_unit=parent,
                assignment_id=assignment.assignment_id,
                runtime_task=task,
                artifact_path=artifact_path,
                metadata={
                    "source": "ui_shell_v4_10_4_complete_child",
                },
            )

            self.latest_parent_rollup = build_parent_orchestration_rollup(parent)

            promoted = promote_dependency_ready_child_assignments(
                parent_unit=parent,
            )
            self.latest_parent_dependency_plan = build_parent_dependency_plan(parent)

            if promoted:
                self._append_drawer_line(
                    (
                        "[parent-orchestration] Dependency-ready children promoted: "
                        + ", ".join(assignment.label for assignment in promoted)
                    )
                )

            self._append_drawer_line(
                (
                    f"[parent-orchestration] Completed child assignment {assignment.assignment_id}; "
                    f"summary={summary.result_summary_id}"
                )
            )

            self.open_parent_orchestration_window()
            self.refresh_views("Completed parent child assignment from approved RuntimeTask.")

        except Exception as exc:
            messagebox.showinfo(
                "Complete Parent Child Failed",
                str(exc),
            )
            self.refresh_views("Complete parent child assignment failed.")

    # ============================================================
    # V4.10.9 PARENT ORCHESTRATION INTEGRATION PREVIEW
    # ============================================================

    def _find_parent_child_assignment_by_label(
        self,
        parent: ParentOrchestrationUnit,
        label: str,
    ) -> Optional[ChildWorkAssignment]:
        for assignment in parent.child_assignments:
            if assignment.label == label:
                return assignment

        return None

    def _apply_demo_parent_dependencies(
        self,
        parent: ParentOrchestrationUnit,
    ) -> None:
        """
        Add dependency ordering to the V4.10 demo parent.

        This moves the demo away from a flat seven-child list and toward a
        natural objective-tree flow.
        """

        premise = self._find_parent_child_assignment_by_label(
            parent,
            "Create premise and genre definition",
        )
        protagonist = self._find_parent_child_assignment_by_label(
            parent,
            "Create protagonist profile",
        )
        antagonist = self._find_parent_child_assignment_by_label(
            parent,
            "Create antagonist profile",
        )
        setting = self._find_parent_child_assignment_by_label(
            parent,
            "Create setting seed",
        )
        act_structure = self._find_parent_child_assignment_by_label(
            parent,
            "Create act structure",
        )
        first_scene = self._find_parent_child_assignment_by_label(
            parent,
            "Draft first scene outline",
        )
        continuity = self._find_parent_child_assignment_by_label(
            parent,
            "Review continuity across accepted outputs",
        )

        required = [
            premise,
            protagonist,
            antagonist,
            setting,
            act_structure,
            first_scene,
            continuity,
        ]

        if any(item is None for item in required):
            self._append_drawer_line(
                "[parent-orchestration] Demo dependency setup skipped; expected child labels were not found."
            )
            return

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=protagonist.assignment_id,
            depends_on_assignment_refs=[premise.assignment_id],
            dependency_notes="Protagonist should use accepted premise.",
        )

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=antagonist.assignment_id,
            depends_on_assignment_refs=[
                premise.assignment_id,
                protagonist.assignment_id,
            ],
            dependency_notes="Antagonist should know premise and protagonist.",
        )

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=setting.assignment_id,
            depends_on_assignment_refs=[premise.assignment_id],
            dependency_notes="Setting should use accepted premise.",
        )

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=act_structure.assignment_id,
            depends_on_assignment_refs=[
                premise.assignment_id,
                protagonist.assignment_id,
                antagonist.assignment_id,
                setting.assignment_id,
            ],
            dependency_notes=(
                "Act structure needs story foundation, character system, and setting."
            ),
        )

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=first_scene.assignment_id,
            depends_on_assignment_refs=[
                act_structure.assignment_id,
                protagonist.assignment_id,
                setting.assignment_id,
            ],
            dependency_notes="First scene needs act structure, protagonist, and setting.",
        )

        set_child_assignment_dependencies(
            parent_unit=parent,
            assignment_id=continuity.assignment_id,
            depends_on_assignment_refs=[
                premise.assignment_id,
                protagonist.assignment_id,
                antagonist.assignment_id,
                setting.assignment_id,
                act_structure.assignment_id,
                first_scene.assignment_id,
            ],
            dependency_notes="Continuity review needs all accepted child outputs.",
        )

        self.latest_parent_dependency_plan = build_parent_dependency_plan(parent)

        self._append_drawer_line(
            "[parent-orchestration] Applied demo dependency order to parent child assignments."
        )

    def seed_demo_parent_canon_state(
        self,
        parent_unit: Optional[ParentOrchestrationUnit] = None,
        quiet: bool = False,
    ) -> None:
        """
        V4.10.10 neutral demo canon seed.

        This intentionally avoids story-specific motifs, names, relics, factions,
        locations, and lore. The seed should provide neutral parent-level
        structure derived from the active job/objective when available.

        Boundary:
        - Does not extract canon from artifacts.
        - Does not load raw artifact bodies.
        - Does not share canon globally.
        - Does not mutate ObjectiveTree or RuntimeTopology.
        """

        parent = parent_unit or self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        def _clean_text(value) -> str:
            return " ".join(str(value or "").strip().split())

        def _field_attr(field_obj, attr_name: str) -> str:
            if field_obj is None:
                return ""
            return _clean_text(getattr(field_obj, attr_name, ""))

        def _first_formulation(field_obj) -> str:
            if field_obj is None:
                return ""

            formulations = getattr(field_obj, "formulations", None) or []

            try:
                for formulation in formulations:
                    cleaned = _clean_text(formulation)
                    if cleaned:
                        return cleaned
            except TypeError:
                return _clean_text(formulations)

            return ""

        try:
            job = getattr(getattr(self, "cycle", None), "job", None)

            root_field = getattr(job, "root_objective_field", None)
            local_field = getattr(job, "local_objective_field", None)

            root_label = _field_attr(root_field, "label")
            root_description = _field_attr(root_field, "description")
            root_success_notes = _field_attr(root_field, "success_notes")
            root_first_formulation = _first_formulation(root_field)

            local_label = _field_attr(local_field, "label")
            local_description = _field_attr(local_field, "description")
            local_success_notes = _field_attr(local_field, "success_notes")
            local_first_formulation = _first_formulation(local_field)

            parent_label = _clean_text(getattr(parent, "label", ""))
            parent_notes = _clean_text(getattr(parent, "notes", ""))

            project_domain = (
                local_label
                or root_label
                or parent_label
                or "Current parent orchestration objective"
            )

            artifact_goal = (
                local_success_notes
                or root_success_notes
                or local_description
                or root_description
                or local_first_formulation
                or root_first_formulation
                or parent_notes
                or "Produce a parent-level synthesis artifact from accepted child outputs."
            )

            coordination_scope = (
                f"Coordinate accepted child outputs for parent objective: "
                f"{parent_label or project_domain}."
            )

            context_policy = (
                "Use only family-scoped parent canon, accepted child summaries, "
                "and operator-approved artifacts. Do not treat this canon as "
                "global memory."
            )

            add_or_update_parent_canon_fact(
                parent_unit=parent,
                key="project_domain",
                value=project_domain,
                category="scope",
                notes=(
                    "V4.10.10 neutral seed derived from the active objective/job "
                    "or parent label."
                ),
                metadata={
                    "seed_source": "v4_10_10_neutral_demo_canon",
                    "derived_from_active_objective": bool(job is not None),
                },
            )

            add_or_update_parent_canon_fact(
                parent_unit=parent,
                key="artifact_goal",
                value=artifact_goal,
                category="scope",
                notes=(
                    "Neutral parent-level artifact goal. This should guide synthesis "
                    "without injecting story-specific content."
                ),
                metadata={
                    "seed_source": "v4_10_10_neutral_demo_canon",
                    "derived_from_active_objective": bool(job is not None),
                },
            )

            add_or_update_parent_canon_fact(
                parent_unit=parent,
                key="coordination_scope",
                value=coordination_scope,
                category="coordination",
                notes=(
                    "Defines how child outputs should roll upward into the parent "
                    "without expanding scope."
                ),
                metadata={
                    "seed_source": "v4_10_10_neutral_demo_canon",
                },
            )

            add_or_update_parent_canon_fact(
                parent_unit=parent,
                key="context_policy",
                value=context_policy,
                category="context",
                notes=(
                    "Protects the chain-mail context boundary: family-scoped, "
                    "selective, and operator-approved."
                ),
                metadata={
                    "seed_source": "v4_10_10_neutral_demo_canon",
                },
            )

            add_parent_canon_open_question(
                parent_unit=parent,
                question=(
                    "Which accepted child-output facts should be promoted into "
                    "stable parent canon before final synthesis?"
                ),
            )

            if not quiet:
                self._append_drawer_line(
                    "[parent-orchestration] Seeded neutral parent canon state."
                )
                self.open_parent_orchestration_window()
                self.refresh_views("Seeded neutral parent canon state.")

        except Exception as exc:
            if quiet:
                self._append_drawer_line(
                    f"[parent-orchestration] Neutral canon seed failed: {exc}"
                )
            else:
                messagebox.showinfo(
                    "Seed Neutral Canon Failed",
                    str(exc),
                )

    def promote_dependency_ready_parent_children(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        try:
            promoted = promote_dependency_ready_child_assignments(
                parent_unit=parent,
            )
            self.latest_parent_dependency_plan = build_parent_dependency_plan(parent)

            if promoted:
                labels = ", ".join(
                    assignment.label
                    for assignment in promoted
                )
                message = f"Promoted dependency-ready children: {labels}"
            else:
                message = "No proposed dependency-ready children needed promotion."

            self._append_drawer_line(f"[parent-orchestration] {message}")

            self.open_parent_orchestration_window()
            self.refresh_views(message)

        except Exception as exc:
            messagebox.showinfo(
                "Promote Dependency-Ready Children Failed",
                str(exc),
            )

    def _select_next_dependency_ready_parent_child_assignment(
        self,
    ) -> Optional[ChildWorkAssignment]:
        parent = self.parent_orchestration_unit

        if parent is None:
            return None

        dependency_plan = build_parent_dependency_plan(parent)
        self.latest_parent_dependency_plan = dependency_plan

        selected = self._get_selected_parent_child_assignment()

        if selected is not None:
            for state in dependency_plan.child_states:
                if (
                    state.assignment_ref == selected.assignment_id
                    and state.is_ready_to_run
                ):
                    return selected

        next_assignment = select_next_dependency_ready_child_assignment(
            parent_unit=parent,
        )

        if next_assignment is not None:
            self.selected_child_assignment_ref = next_assignment.assignment_id

        return next_assignment

    def build_parent_synthesis_runtime_task(self) -> None:
        parent = self.parent_orchestration_unit

        if parent is None:
            messagebox.showinfo(
                "No Parent Orchestration Unit",
                "Create a parent orchestration unit first.",
            )
            return

        try:
            task, result = build_runtime_task_from_parent_synthesis(
                parent_unit=parent,
                runtime_target_ref=self.cycle.triad.triad_id,
                runtime_topology=self._get_runtime_topology_state(),
                synthesis_goal=(
                    "Synthesize accepted child outputs into one coherent parent-level artifact."
                ),
                metadata={
                    "source": "ui_shell_v4_10_9_parent_synthesis_task",
                },
            )

            self.active_runtime_task = task
            self.latest_parent_synthesis_task_build_result = result
            self.latest_runtime_bridge_result = None
            self.latest_runtime_task_output_save_result = None

            self._append_drawer_line(
                (
                    "[parent-synthesis] Built parent synthesis RuntimeTask "
                    f"{task.task_id}; bundle={result.bundle_ref}. "
                    "Status: idle. Next: click Run Parent Synthesis, then Approve + Save Parent Artifact."
                )
            )

            self.open_parent_orchestration_window()
            self.open_runtime_task_window()
            self.refresh_views("Built parent synthesis RuntimeTask.")

        except Exception as exc:
            messagebox.showinfo(
                "Build Parent Synthesis Task Failed",
                str(exc),
            )
            self.refresh_views("Build parent synthesis RuntimeTask failed.")

    # ============================================================
    # MAINTENANCE ACTIONS
    # ============================================================

    def inspect_selected_node(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        node_id = self._current_selected_node_id()
        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=node_id,
            target_type="node",
            action_type="inspect_node",
            human_note=f"Inspected {node_id}.",
        )

        self._append_drawer_line(f"[maintenance] Inspected node {node_id}.")
        self.refresh_views(f"Inspected {node_id}.")

    def inspect_triad(self) -> None:
        self.select_triad()

        if self.intervention_log.active_session_id is None:
            self._append_drawer_line("[system] Switched to triad view.")
            self.refresh_views(f"Selected triad {self.cycle.triad.triad_id}.")
            return

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=self.cycle.triad.triad_id,
            target_type="triad",
            action_type="inspect_triad",
            human_note="Inspected triad during maintenance.",
        )

        self._append_drawer_line("[maintenance] Inspected triad view.")
        self.refresh_views(f"Inspected triad {self.cycle.triad.triad_id}.")

    def run_selected_agent(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        node_id = self._current_selected_node_id()
        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=node_id,
            target_type="node",
            action_type="run_agent_direct",
            human_note=f"Simulated direct maintenance run for {node_id}.",
        )

        self._append_drawer_line(f"[maintenance] Simulated direct run for {node_id}.")
        self.refresh_views(f"Recorded simulated run for {node_id}.")

    def add_note_to_selected_node(self) -> None:
        if self.intervention_log.active_session_id is None:
            messagebox.showinfo(
                "No Active Maintenance Session",
                "Request maintenance first.",
            )
            return

        target_label = self._current_selected_label()
        target_ref = (
            self.cycle.triad.triad_id
            if self.selection_mode == "triad"
            else self._current_selected_node_id()
        )
        target_type = "triad" if self.selection_mode == "triad" else "node"

        note = simpledialog.askstring(
            "Maintenance Note",
            f"Enter a note for {target_label}:",
            parent=self.root,
        )

        if note is None:
            self.refresh_views("Note entry cancelled.")
            return

        note = note.strip()
        if not note:
            note = f"No note entered for {target_label}."

        self.intervention_log.add_record(
            maintenance_session_id=self.intervention_log.active_session_id,
            cycle_id=self.cycle.cycle_state.cycle_id,
            triad_ref=self.cycle.triad.triad_id,
            target_ref=target_ref,
            target_type=target_type,
            action_type="note_added",
            human_note=note,
        )

        if hasattr(self.cycle, "job") and self.cycle.job is not None:
            self.cycle.job.last_operator_guidance = note

        self._append_drawer_line(f"[note] {target_label}: {note}")
        self.refresh_views(f"Recorded note for {target_label}.")

    # ============================================================
    # DRAWER / COMMAND INPUT
    # ============================================================

    def _on_command_enter(self, event=None):
        """
        V5.2.8 launch fix.

        Tkinter Return-key handler for the compact command/report drawer.
        Delegates to the existing drawer message behavior.
        """

        self.send_drawer_message()
        return "break"

    def add_guidance_from_entry(self) -> None:
        """
        V5.2.8 launch fix.

        Button handler for the compact command/report drawer.
        Delegates to the existing drawer message behavior.
        """

        self.send_drawer_message()

    def send_drawer_message(self) -> None:
        if self.command_entry is None:
            return

        message = self.command_entry.get().strip()
        if not message:
            self.refresh_views("No drawer message entered.")
            return

        target_label = self._current_selected_label()
        self._append_drawer_line(f"[operator -> {target_label}] {message}")

        if self.intervention_log.active_session_id is not None:
            target_ref = (
                self.cycle.triad.triad_id
                if self.selection_mode == "triad"
                else self._current_selected_node_id()
            )
            target_type = "triad" if self.selection_mode == "triad" else "node"

            self.intervention_log.add_record(
                maintenance_session_id=self.intervention_log.active_session_id,
                cycle_id=self.cycle.cycle_state.cycle_id,
                triad_ref=self.cycle.triad.triad_id,
                target_ref=target_ref,
                target_type=target_type,
                action_type="note_added",
                human_note=message,
            )

            if hasattr(self.cycle, "job") and self.cycle.job is not None:
                self.cycle.job.last_operator_guidance = message

        self.command_entry.delete(0, tk.END)
        self.refresh_views(f"Sent drawer message to {target_label}.")

    def clear_drawer(self) -> None:
        self.drawer_lines = ["[system] Drawer cleared."]
        self.refresh_views("Drawer cleared.")

def main() -> None:
    root = tk.Tk()
    app = CrankshaftUIShell(root)
    root.mainloop()


if __name__ == "__main__":
    main()