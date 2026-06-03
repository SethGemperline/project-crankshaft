from __future__ import annotations

import subprocess
import sys
from pathlib import Path


SMOKE_TESTS = [
    ("V2.1 completion/context", "v2_1_smoke_tests.py"),
    ("V3.0 pairwise judgment", "v3_0_judgment_smoke_tests.py"),
    ("V3.1 local structure", "v3_1_local_structure_smoke_tests.py"),
    ("V3.2 packet temporal", "v3_2_discrete_packet_temporal_smoke_tests.py"),
    ("V3.3 visual signals", "v3_3_judgment_visual_signals_smoke_tests.py"),
    ("V3.4 objective integrity", "v3_4_objective_integrity_smoke_tests.py"),
    ("V3.4 objective quality", "v3_4_objective_quality_smoke_tests.py"),
    ("V4.0 objective tree", "v4_0_objective_tree_smoke_tests.py"),
    ("V4.0 objective tree bridge", "v4_0_objective_tree_bridge_smoke_tests.py"),
    ("V4.1 manual objective assignment", "v4_1_manual_objective_assignment_smoke_tests.py"),
    ("V4.2 triad registry", "v4_2_triad_registry_smoke_tests.py"),
    ("V4.2 triad registry bridge", "v4_2_triad_registry_bridge_smoke_tests.py"),
    ("V4.3 hierarchy reporting", "v4_3_hierarchy_reporting_smoke_tests.py"),
    ("V4.3 hierarchy reporting bridge", "v4_3_hierarchy_reporting_bridge_smoke_tests.py"),
    ("V4.4 decomposition draft", "v4_4_decomposition_draft_smoke_tests.py"),
    ("V4.4 decomposition draft bridge", "v4_4_decomposition_draft_bridge_smoke_tests.py"),
    ("V4.5 operator-approved decomposition", "v4_5_operator_approved_decomposition_tests.py"),
    ("V4.5 operator-approved decomposition bridge", "v4_5_operator_approved_decomposition_bridge_tests.py"),
    ("V4.6 hierarchy stabilization", "v4_6_hierarchy_stabilization_tests.py"),
    ("V4.8 runtime topology", "v4_8_runtime_topology_smoke_tests.py"),
    ("V4.8 runtime topology bridge", "v4_8_runtime_topology_bridge_tests.py"),
    ("V4.8 project workspace persistence plan", "v4_8_project_workspace_plan_smoke_tests.py"),
    ("V4.9 runtime task", "v4_9_runtime_task_smoke_tests.py"),
    ("V4.9 runtime execution bridge", "v4_9_runtime_execution_bridge_tests.py"),
    ("V4.9.1 runtime task output persistence", "v4_9_1_runtime_task_output_persistence_tests.py"),
    ("V4.10 parent orchestration skeleton", "v4_10_parent_orchestration_smoke_tests.py"),
    ("V4.10.1 parent orchestration rollup", "v4_10_1_parent_rollup_smoke_tests.py"),
    ("V4.10.2 child assignment runtime task bridge", "v4_10_2_child_assignment_runtime_task_bridge_tests.py"),
    ("V4.10.3 child assignment live triad execution", "v4_10_3_child_assignment_live_triad_execution_tests.py"),
    ("V4.10.4.1 scoped runtime context override", "v4_10_4_1_scoped_runtime_context_override_tests.py"),
    ("V4.10.5 family-scoped child context carryforward", "v4_10_5_family_scoped_child_context_carryforward_tests.py"),
    ("V4.10.6 parent synthesis runtime task", "v4_10_6_parent_synthesis_runtime_task_tests.py"),
    ("V4.10.7 parent canon state", "v4_10_7_parent_canon_state_tests.py"),
    ("V4.10.8 dependency-aware child execution", "v4_10_8_dependency_aware_child_execution_tests.py"),
    ("V4.10.9 parent orchestration integration preview", "v4_10_9_parent_orchestration_integration_preview_tests.py"),
    ("V4.10.10 neutral demo canon", "v4_10_10_neutral_demo_canon_tests.py"),
    ("V4.10.11 parent synthesis operator flow", "v4_10_11_parent_synthesis_operator_flow_tests.py"),
    ("V4.10.12 parent UI flow simplification", "v4_10_12_parent_ui_flow_simplification_tests.py"),
    ("V4.11.1 humanized objective intake", "v4_11_1_humanized_objective_intake_tests.py"),
    ("V4.11.2 decomposition proposal model", "v4_11_2_decomposition_proposal_model_tests.py"),
    ("V4.11.3 first proposal generator", "v4_11_3_first_proposal_generator_tests.py"),
    ("V4.11.4 proposal review UI preview", "v4_11_4_proposal_review_ui_preview_tests.py"),
    ("V4.11.5 approve proposal into parent assignments", "v4_11_5_approve_proposal_into_parent_assignments_tests.py"),
    ("V4.11.6 end-to-end V4.10 integration", "v4_11_6_end_to_end_v4_10_integration_tests.py"),
    ("V4.11.7 parent operator status cleanup", "v4_11_7_parent_operator_status_cleanup_tests.py"),
    ("V4.11.7.2 runtime checkpoint clarity", "v4_11_7_2_runtime_checkpoint_clarity_tests.py"),
    ("V4.11.7.3 runtime checkpoint parent-flow safety", "v4_11_7_3_runtime_checkpoint_parent_flow_safety_tests.py"),
    ("V4.11.7.4 parent empty-state and proposal button clarity", "v4_11_7_4_parent_empty_state_and_proposal_button_clarity_tests.py"),
    ("V4.11.9 AI decomposition adapter", "v4_11_9_ai_decomposition_adapter_tests.py"),
    ("V4.11.10 editable proposal review surface", "v4_11_10_editable_proposal_review_surface_tests.py"),
    ("V4.11.11 edited proposal approval bridge", "v4_11_11_edited_proposal_approval_bridge_tests.py"),
    ("V4.11.12 AI proposal validation repair", "v4_11_12_ai_proposal_validation_repair_tests.py"),
    ("V4.11.13 end-to-end AI decomposition checkpoint", "v4_11_13_end_to_end_ai_decomposition_checkpoint_tests.py"),
    ("V4.11.14 AI decomposition UI wiring", "v4_11_14_ai_decomposition_ui_wiring_tests.py"),
    ("V4.11.15 live provider manual calibration", "v4_11_15_live_provider_manual_calibration_tests.py"),
    ("V4.11.16 proposal source history clarity", "v4_11_16_proposal_source_history_clarity_tests.py"),
    ("V4.12.1 objective tree metadata contract", "v4_12_1_objective_tree_metadata_contract_tests.py"),
    ("V4.12.2 proposal to tree preview", "v4_12_2_proposal_to_tree_preview_tests.py"),
    ("V4.12.3 operator-approved tree node creation", "v4_12_3_operator_approved_tree_node_creation_tests.py"),
    ("V4.12.4 parent orchestration objective tree linkage", "v4_12_4_parent_orchestration_objective_tree_linkage_tests.py"),
    ("V4.12.5 selected-node sub-decomposition", "v4_12_5_selected_node_subdecomposition_tests.py"),
    ("V4.12.6 objective tree inspector judgment metadata", "v4_12_6_objective_tree_inspector_judgment_metadata_tests.py"),
    ("V4.12.7 tree integration validation scale", "v4_12_7_tree_integration_validation_scale_tests.py"),
    ("V4.13.1 objective tree inspector UI", "v4_13_1_objective_tree_inspector_ui_tests.py"),
    ("V4.13.2 objective tree UI state selection bridge", "v4_13_2_objective_tree_state_selection_bridge_tests.py"),
    ("V4.13.3 proposal to tree preview UI", "v4_13_3_proposal_to_tree_preview_ui_tests.py"),
    ("V4.13.4 apply preview to objective tree UI", "v4_13_4_apply_preview_to_objective_tree_ui_tests.py"),
    ("V4.13.5 parent assignment linkage UI", "v4_13_5_parent_assignment_linkage_ui_tests.py"),
    ("V4.13.6 selected-node sub-decomposition UI", "v4_13_6_selected_node_subdecomposition_ui_tests.py"),
    ("V4.13.7 inspector detail artifact judgment UI", "v4_13_7_inspector_detail_artifact_judgment_ui_tests.py"),
    ("V5.1.1 objective structural role contract", "v5_1_1_objective_structural_role_contract_tests.py"),
    ("V5.1.2 role inference assignment helpers", "v5_1_2_role_inference_assignment_helpers_tests.py"),
    ("V5.1.3 objective tree main view skeleton", "v5_1_3_objective_tree_main_view_skeleton_tests.py"),
    ("V5.1.4 click to select objective nodes", "v5_1_4_click_to_select_objective_nodes_tests.py"),
    ("V5.1.5 selected objective detail panel", "v5_1_5_selected_objective_detail_panel_tests.py"),
    ("V5.1.6 basic role status visual cues", "v5_1_6_basic_role_status_visual_cues_tests.py"),
    ("V5.1.7 main UI workflow entry points", "v5_1_7_main_ui_workflow_entry_points_tests.py"),
    ("V5.2.1 main UI mode system", "v5_2_1_main_ui_mode_system_tests.py"),
    ("V5.2.2 objective tree mode layout rebuild", "v5_2_2_objective_tree_mode_layout_rebuild_tests.py"),
    ("V5.2.3 selected objective detail expansion", "v5_2_3_selected_objective_detail_expansion_tests.py"),
    ("V5.2.4 workflow state clarity panel", "v5_2_4_workflow_state_clarity_panel_tests.py"),
    ("V5.2.5 click selection stability", "v5_2_5_click_selection_stability_tests.py"),
    ("V5.2.6 demote obsolete prototype controls", "v5_2_6_demote_obsolete_prototype_controls_tests.py"),
    ("V5.2.7 title version label cleanup", "v5_2_7_title_version_label_cleanup_tests.py"),
    ("V5.2.9 tabbed layout consolidation", "v5_2_9_tabbed_layout_consolidation_tests.py"),
    ("V5.2.10 workflow button wiring state evidence", "v5_2_10_workflow_button_wiring_state_evidence_tests.py"),
    ("V5.3.1 workflow state source cleanup", "v5_3_1_workflow_state_source_cleanup_tests.py"),
    ("V5.3.2 proposal review role cleanup", "v5_3_2_proposal_review_role_cleanup_tests.py"),
    ("V5.3.3 selected-node target clarity", "v5_3_3_selected_node_target_clarity_tests.py"),
    ("V5.3.4 structural role depth UX", "v5_3_4_structural_role_depth_ux_tests.py"),
    ("V5.3.5 multi-level tree readability cleanup", "v5_3_5_multi_level_tree_readability_cleanup_tests.py"),
    ("V5.4.1 selected-path visual map model", "v5_4_1_selected_path_visual_map_model_tests.py"),
    ("V5.4.2 four-band visual skeleton surface", "v5_4_2_four_band_visual_skeleton_surface_tests.py"),
    ("V5.4.3 node and leaf visual language", "v5_4_3_node_leaf_visual_language_tests.py"),
    ("V5.4.4 click-to-select visual map", "v5_4_4_click_to_select_visual_map_tests.py"),
    ("V5.4.5 visual skeleton selection sync", "v5_4_5_visual_skeleton_selection_sync_tests.py"),
    ("V5.4.6 leaf concept display only", "v5_4_6_leaf_concept_display_only_tests.py"),
    ("V5.4.7 visual readability overflow handling", "v5_4_7_visual_readability_overflow_tests.py"),
    ("V5.5.1 operator map debug split", "v5_5_1_operator_map_debug_split_tests.py"),
    ("V5.5.2 simplified selected-path rendering", "v5_5_2_simplified_selected_path_rendering_tests.py"),
    ("V5.5.3 default multi-level novel template", "v5_5_3_default_multi_level_novel_template_tests.py"),
    ("V5.5.4 node labels minimal card language", "v5_5_4_node_labels_minimal_card_language_tests.py"),
    ("V5.5.5 selection path descendant reveal", "v5_5_5_selection_path_descendant_reveal_tests.py"),
    ("V5.5.6 leaf undecomposed branch wording", "v5_5_6_leaf_undecomposed_branch_wording_tests.py"),
    ("V5.5.7 workflow selected detail sync", "v5_5_7_workflow_selected_detail_sync_tests.py"),
    ("V5.6.1 operator map card renderer", "v5_6_1_operator_map_card_renderer_tests.py"),
    ("V5.6.2 four-band card layout spacing", "v5_6_2_four_band_card_layout_spacing_tests.py"),
    ("V5.6.3 node card content rules", "v5_6_3_node_card_content_rules_tests.py"),
    ("V5.6.4 selection emphasis click behavior", "v5_6_4_selection_emphasis_click_behavior_tests.py"),
    ("V5.6.5 detail on demand sync", "v5_6_5_detail_on_demand_sync_tests.py"),
    ("V5.6.6 demo tree visual validation", "v5_6_6_demo_tree_visual_validation_tests.py"),
    ("V5.6.7 actual Tk card surface", "v5_6_7_actual_tk_card_surface_tests.py"),
    ("V5.6.8 card surface polish", "v5_6_8_card_surface_polish_tests.py"),
    ("V5.6.9 card surface mousewheel final polish", "v5_6_9_card_surface_mousewheel_final_polish_tests.py"),
    ("V5.7.1 upward output packet contract", "v5_7_1_upward_output_packet_contract_tests.py"),
    ("V5.7.2 selected parent synthesis packet builder", "v5_7_2_selected_parent_synthesis_packet_builder_tests.py"),
    ("V5.7.3 synthesis packet preview UI", "v5_7_3_synthesis_packet_preview_ui_tests.py"),
    ("V5.7.4 parent synthesis artifact generation", "v5_7_4_parent_synthesis_artifact_generation_tests.py"),
    ("V5.7.5 attach synthesis artifact to objective node", "v5_7_5_attach_synthesis_artifact_to_objective_node_tests.py"),
    ("V5.7.6 human question revision request capture", "v5_7_6_human_question_revision_request_capture_tests.py"),
    ("V5.7.7 end-to-end workstream synthesis demo", "v5_7_7_end_to_end_workstream_synthesis_demo_tests.py"),
    ("V5.8.1 accepted child output source contract", "v5_8_1_accepted_child_output_source_contract_tests.py"),
    ("V5.8.2 child output generation path", "v5_8_2_child_output_generation_path_tests.py"),
    ("V5.8.3 child output review acceptance UI", "v5_8_3_child_output_review_acceptance_ui_tests.py"),
    ("V5.8.4 accepted output upward source bridge", "v5_8_4_accepted_output_upward_source_bridge_tests.py"),
    ("V5.8.5 parent synthesis readiness gate", "v5_8_5_parent_synthesis_readiness_gate_tests.py"),
    ("V5.8.6 readiness-gated parent synthesis draft", "v5_8_6_readiness_gated_parent_synthesis_draft_tests.py"),
    ("V5.8.8 review capture cleanup", "v5_8_8_review_capture_cleanup_tests.py"),
    ("V5.8.9 workflow button grouping UI", "v5_8_9_workflow_button_grouping_ui_tests.py"),
    ("V5.9.1/V5.9.2 child output prompt context role prompting", "v5_9_1_2_child_output_prompt_context_role_prompting_tests.py"),
    ("V5.9.3 child output quality validation", "v5_9_3_child_output_quality_validation_tests.py"),
    ("V5.9.4 regeneration with operator notes", "v5_9_4_regeneration_with_operator_notes_tests.py"),
    ("V5.9.5 review item status model", "v5_9_5_review_item_status_model_tests.py"),
    ("V5.9.6 review to regeneration bridge", "v5_9_6_review_to_regeneration_bridge_tests.py"),
    ("V5.9.7 parent synthesis rebuild from revised outputs", "v5_9_7_parent_synthesis_rebuild_from_revised_outputs_tests.py"),
    ("V5.10.1 center map workflow ownership", "v5_10_1_center_map_workflow_ownership_tests.py"),
    ("V5.10.2 right workflow panel demotion", "v5_10_2_right_workflow_panel_demotion_tests.py"),
    ("V5.10.2.1 expand center map surface", "v5_10_2_1_expand_center_map_surface_tests.py"),
    ("V5.10.2.2 compact center workflow surface", "v5_10_2_2_compact_center_workflow_surface_tests.py"),
    ("V5.10.3 center map primary workflow action", "v5_10_3_center_map_primary_workflow_action_tests.py"),
    ("V5.10.4 child card action integration", "v5_10_4_child_card_action_integration_tests.py"),
    ("V5.10.5 child card review accept quick actions", "v5_10_5_child_card_review_accept_quick_actions_tests.py"),
    ("V5.10.6 center map parent draft attach loop", "v5_10_6_center_map_parent_draft_attach_loop_tests.py"),
    ("V5.10.7 preserve center workflow focus", "v5_10_7_preserve_center_workflow_focus_tests.py"),
    ("V5.10.8 parent review status next-step clarity", "v5_10_8_parent_review_status_next_step_clarity_tests.py"),
    ("V5.11.1 review item dashboard center entry", "v5_11_1_review_item_dashboard_center_entry_tests.py"),
    ("V5.11.2 review item context panel", "v5_11_2_review_item_context_panel_tests.py"),
    ("V5.11.3 review item lifecycle actions", "v5_11_3_review_item_lifecycle_actions_tests.py"),
    ("V5.11.4 review item revision targeting", "v5_11_4_review_item_revision_targeting_tests.py"),
    ("V5.11.5 review item targeted feedback bridge", "v5_11_5_review_item_targeted_feedback_bridge_tests.py"),
    ("V5.11.6 targeted feedback regeneration", "v5_11_6_targeted_feedback_regeneration_tests.py"),
    ("V5.11.7 regenerated child output review", "v5_11_7_regenerated_child_output_review_tests.py"),
    ("V5.11.8 accepted regenerated output upward write", "v5_11_8_accepted_regenerated_output_upward_write_tests.py"),
    ("V5.11.9 review-driven parent rebuild", "v5_11_9_review_driven_parent_rebuild_tests.py"),
    ("V5.12.1 collaboration workspace reclamation", "v5_12_1_collaboration_workspace_reclamation_tests.py"),
    ("V5.12.2 maintenance collaboration contract", "v5_12_2_maintenance_collaboration_contract_tests.py"),
    ("V5.12.3 node question counts center map", "v5_12_3_node_question_counts_center_map_tests.py"),
    ("V5.12.3.1 per-parent collaboration issue registry", "v5_12_3_1_per_parent_collaboration_issue_registry_tests.py"),
    ("V5.12.4 selected-node collaboration context package", "v5_12_4_selected_node_collaboration_context_package_tests.py"),
    ("V5.12.5 first grounded live AI collaboration panel", "v5_12_5_first_grounded_live_ai_collaboration_panel_tests.py"),
    ("V5.12.6 node collaboration conversation surface", "v5_12_6_node_collaboration_conversation_surface_tests.py"),
    ("V5.12.7 conversation-to-guidance capture", "v5_12_7_conversation_to_guidance_capture_tests.py"),
    ("V5.12.8 approved guidance addressed-issue integration", "v5_12_8_approved_guidance_addressed_issue_integration_tests.py"),
    ("V5.12.9 approved guidance consumption preview", "v5_12_9_approved_guidance_consumption_preview_tests.py"),
    ("V5.13.1 synthesis question calibration path", "v5_13_1_synthesis_question_calibration_path_tests.py"),
    ("V5.13.2 applied guidance consumption contract", "v5_13_2_applied_guidance_consumption_contract_tests.py"),
    ("V5.13.3 zero-interruption multi-workstream production foundation", "v5_13_3_zero_interruption_multi_workstream_production_foundation_tests.py"),
    ("V5.13.4 higher-level synthesis packet contract", "v5_13_4_higher_level_synthesis_packet_contract_tests.py"),
    ("V5.13.5 higher-level root draft preview", "v5_13_5_higher_level_root_draft_preview_tests.py"),
    ("V5.13.6 higher synthesis UI visibility", "v5_13_6_higher_synthesis_ui_visibility_tests.py"),
    ("V5.13.7 provider-based higher root draft generation", "v5_13_7_provider_based_higher_root_draft_generation_tests.py"),
    ("V5.13.8 higher root generation operator bridge", "v5_13_8_higher_root_generation_operator_bridge_tests.py"),
    ("V5.13.9 higher root candidate attachment", "v5_13_9_higher_root_candidate_attachment_tests.py"),
    ("V5.13.10 real demo multi-level validation freeze", "v5_13_10_real_demo_multi_level_validation_freeze_tests.py"),
    ("V5.13.11 higher root generation manual trigger", "v5_13_11_higher_root_generation_manual_trigger_tests.py"),
    ("V5.13.12 higher root attachment manual trigger", "v5_13_12_higher_root_attachment_manual_trigger_tests.py"),
    ("V5.13.13 visible generated root artifact", "v5_13_13_visible_generated_root_artifact_tests.py"),
    ("V5.14.1 level synthesis readiness", "v5_14_1_level_synthesis_readiness_contract_tests.py"),
    ("V5.14.2 immediate child source gatherer", "v5_14_2_immediate_child_source_gatherer_tests.py"),
    ("V5.14.3 parent workstream synthesis artifact", "v5_14_3_parent_workstream_synthesis_artifact_builder_tests.py"),
    ("V5.14.4 workstream synthesis UI actions", "v5_14_4_workstream_synthesis_ui_actions_tests.py"),
    ("V5.14.5 parent synthesis readiness display", "v5_14_5_parent_synthesis_readiness_staleness_display_tests.py"),
    ("V5.14.6 root higher synthesis gate", "v5_14_6_root_higher_synthesis_gate_tests.py"),
    ("V5.14.7 higher synthesis packet uses root gate", "v5_14_7_higher_synthesis_packet_uses_root_gate_tests.py"),
    ("V5.14.8 demo validation three parent artifacts", "v5_14_8_demo_validation_three_parent_artifacts_tests.py"),
    ("V5.14.9 full five workstream root preview", "v5_14_9_full_five_workstream_root_preview_validation_tests.py"),
    ("V5.15.1 map card action model", "v5_15_1_map_card_action_model_tests.py"),
    ("V5.15.2 map card action buttons", "v5_15_2_map_card_action_buttons_tests.py"),
    ("V5.15.3 one-click generate accept write upward", "v5_15_3_one_click_generate_accept_write_upward_tests.py"),
    ("V5.15.4 parent root progress counters", "v5_15_4_parent_root_progress_counters_tests.py"),
    ("V5.15.5 one-click generate attach parent artifact", "v5_15_5_one_click_generate_attach_parent_artifact_tests.py"),
    ("V5.15.6 root card gated root draft preview", "v5_15_6_root_card_gated_root_draft_preview_tests.py"),
    ("V5.15.7 root preview display surface", "v5_15_7_root_preview_display_surface_tests.py"),
    ("V5.15.8 demote bottom workflow card", "v5_15_8_demote_bottom_workflow_card_tests.py"),
    ("V5.15.9 map owned production flow freeze", "v5_15_9_map_owned_production_flow_freeze_tests.py"),
    ("V5.15.10 restore selected parent child cards", "v5_15_10_restore_selected_parent_child_cards_tests.py"),
    ("V5.15.10.1 direct band 3 render repair", "v5_15_10_1_direct_band3_render_repair_tests.py"),
    ("V5.15.10.2 map selection band diagnostic", "v5_15_10_2_map_selection_band_diagnostic_tests.py"),
    ("V5.15.10.3 card map render surface replacement", "v5_15_10_3_card_map_render_surface_replacement_tests.py"),
    ("V5.15.10.4 selected card color key", "v5_15_10_4_selected_card_color_key_tests.py"),
    ("V5.15.11 objective agent map language cleanup", "v5_15_11_objective_agent_map_language_cleanup_tests.py"),
    ("V5.15.12 objective agent map card text simplification", "v5_15_12_objective_agent_map_card_text_simplification_tests.py"),
    ("V5.15.13 smoke suite label compatibility", "v5_15_13_smoke_suite_label_compatibility_tests.py"),
    ("V5.15.16 right panel collaboration placeholder", "v5_15_16_right_panel_collaboration_placeholder_tests.py"),
    ("V5.15.17 future runtime placeholder visual polish", "v5_15_17_future_runtime_placeholder_visual_polish_tests.py"),
    ("V5.15.18 hide legacy workflow toggle", "v5_15_18_hide_legacy_workflow_toggle_tests.py"),
]


def run_smoke_test(label: str, filename: str) -> None:
    path = Path(filename)

    if not path.exists():
        raise FileNotFoundError(f"Missing smoke test file: {filename}")

    print()
    print("=" * 80)
    print(f"RUNNING: {label}")
    print(f"FILE: {filename}")
    print("=" * 80)

    result = subprocess.run(
        [sys.executable, filename],
        check=False,
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"FAILED: {label} exited with code {result.returncode}"
        )

    print()
    print(f"PASS: {label}")


def main() -> None:
    print("=" * 80)
    print("PROJECT CRANKSHAFT — FULL SMOKE TEST PASS")
    print("=" * 80)

    for label, filename in SMOKE_TESTS:
        run_smoke_test(label, filename)

    print()
    print("=" * 80)
    print("ALL SMOKE TESTS PASSED")
    print("=" * 80)


if __name__ == "__main__":
    main()