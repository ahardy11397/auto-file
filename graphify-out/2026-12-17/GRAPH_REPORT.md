# Graph Report - auto-file  (2026-12-17)

## Corpus Check
- 45 files · ~52,408 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .lock 1)

## Summary
- 1157 nodes · 2628 edges · 52 communities (41 shown, 11 thin omitted)
- Extraction: 79% EXTRACTED · 21% INFERRED · 0% AMBIGUOUS · INFERRED: 546 edges (avg confidence: 0.89)
- Token cost: 4,254 input · 2,800 output

## Graph Freshness
- Built from commit: `983683f4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AuditLedger
- executor.py
- taxonomy.py
- resolve_target_filename
- TaxonomyRouter
- test_watcher.py
- Six-Stage Processing Pipeline
- test_cli.py
- CLI Interface (typer/rich)
- AuditLedger
- auto_file
- config.py
- FilePipelineExecutor
- LayaDispatcher
- Taxonomy
- test_graphing.py
- GraphifyUpdater
- sort
- test_stop_during_running_update_neither_joins_nor_raises
- test_deep_rescan_poll_surrenders_too
- _StubLLMServer
- PipelineResult
- LlamaServerManager
- test_taxonomy.py
- auto-file
- test_update_timer_fires_in_background_thread
- _content
- FilePipelineExecutor
- understander.py
- GemmaUnderstander
- FolderWatcher
- _load_transformer_model
- cli.py
- watch
- _InboxEventHandler
- .mark_dirty
- understand_content
- .stop
- .stop
- child_key
- Design: Graphify document graph managed by auto-file
- subprocess
- test_understander.py
- _create_onnx_session
- test_watch_passes_the_executor_server_manager_to_the_factory
- _MockNdarray
- test_escalation_requires_a_dispatch_signal_and_manifest
- test_router_scanned_document_files_by_filename
- test_watcher_context_manager

## God Nodes (most connected - your core abstractions)
1. `AuditLedger` - 67 edges
2. `GraphifyUpdater` - 56 edges
3. `FilePipelineExecutor` - 54 edges
4. `GemmaUnderstander` - 53 edges
5. `TaxonomyRouter` - 49 edges
6. `LlamaServerManager` - 44 edges
7. `FolderWatcher` - 35 edges
8. `detect_file_metadata()` - 33 edges
9. `FileMetadata` - 31 edges
10. `load_taxonomy()` - 31 edges

## Surprising Connections (you probably didn't know these)
- `Decisions made by the designer (Aaron can veto)` --references--> `GraphifyUpdater`  [INFERRED]
  docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md → src/auto_file/core/graphing.py
- `Task 3: CLI commands `graph update` and `graph status`` --references--> `get_config_value()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/config.py
- `Decisions` --references--> `sort()`  [INFERRED]
  docs/superpowers/specs/2026-10-18-config-driven-taxonomy-design.md → src/auto_file/cli.py
- `Left to the builder` --references--> `_on_file_processed()`  [INFERRED]
  docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md → src/auto_file/cli.py
- `Decisions` --references--> `setup()`  [INFERRED]
  docs/superpowers/specs/2026-10-18-config-driven-taxonomy-design.md → src/auto_file/cli.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Laya Used Twice: Dispatch + Route** — idea_laya_decision_model, docs_superpowers_specs_2026_10_09_auto_file_system_design_dispatch_stage, docs_superpowers_specs_2026_10_09_auto_file_system_design_route_stage [EXTRACTED 1.00]
- **Reversibility Guarantee (hash + ledger + undo)** — docs_superpowers_specs_2026_10_09_auto_file_system_design_sqlite_audit_ledger, docs_superpowers_plans_2026_10_12_auto_file_system_rollback_safety, docs_superpowers_specs_2026_10_09_auto_file_system_design_execute_audit_stage [EXTRACTED 1.00]

## Communities (52 total, 11 thin omitted)

### Community 0 - "AuditLedger"
Cohesion: 0.07
Nodes (19): AuditError, RollbackCollisionError, RollbackError, RollbackMissingFileError, RollbackVerificationError, _mock_understander(), _sha256(), test_audit_lifecycle_and_rollback() (+11 more)

### Community 1 - "executor.py"
Cohesion: 0.11
Nodes (9): FileMetadata, AudioExtractor, _get_tag_value(), BaseExtractor, ExtractedContent, FallbackExtractor, ImageExtractor, PDFExtractor (+1 more)

### Community 2 - "taxonomy.py"
Cohesion: 0.19
Nodes (5): resolve_destination(), route_destination(), first_entity(), sanitize_folder_name(), test_sanitize_folder_name_rejects_dot_and_dotdot()

### Community 3 - "resolve_target_filename"
Cohesion: 0.05
Nodes (43): detect_file_metadata(), get_extractor_for_tool(), compute_file_sha256(), resolve_target_filename(), ResolvedDestination, sanitize_slug(), test_detect_exact_sha256(), test_detect_extensionless_file() (+35 more)

### Community 4 - "TaxonomyRouter"
Cohesion: 0.12
Nodes (21): TaxonomyRouter, test_dispatch_standalone_function(), test_route_all_people(), test_route_exact_structure_spelling(), test_route_financial_bank_statement(), test_route_financial_bills(), test_route_financial_documents_by_entity(), test_route_financial_misc() (+13 more)

### Community 5 - "test_watcher.py"
Cohesion: 0.10
Nodes (15): test_cli_watch_clean_interrupt(), test_cli_watch_inbox_not_a_directory(), test_cli_watch_invalid_inbox(), test_cli_watch_missing_dest(), test_watcher_debounce_waits_for_file_stability(), test_watcher_detects_and_sorts_file(), test_watcher_ignores_do_not_move_placeholder(), test_watcher_ignores_hidden_files() (+7 more)

### Community 6 - "Six-Stage Processing Pipeline"
Cohesion: 0.16
Nodes (11): Graphify Project Rules, Implementation Plan (10 TDD Tasks), Auto-File System Design Spec, Detect Stage, Dispatch Stage (Laya tool choice), Execute & Audit Stage, Extract Stage (PDF/Image/Text/Audio/Fallback), Route Stage (hierarchical taxonomy) (+3 more)

### Community 7 - "test_cli.py"
Cohesion: 0.06
Nodes (22): _free_port(), _install_fake_llama_server(), _port_is_free(), test_cli_config_commands(), test_cli_dry_run_sort(), test_cli_help(), test_cli_history_empty_and_populated(), test_cli_no_args() (+14 more)

### Community 9 - "AuditLedger"
Cohesion: 0.10
Nodes (8): AuditLedger, test_finish_run_and_get_history(), test_cli_history_with_run_id(), test_cli_live_sort_single_file(), test_cli_undo_by_run_id(), test_pipeline_duplicate_file_skipped(), test_pipeline_needs_review_leaves_unreadable_file_in_inbox(), test_pipeline_post_move_verification_failure_records_target_path()

### Community 12 - "config.py"
Cohesion: 0.15
Nodes (12): setup(), get_config_value(), get_default_config_path(), get_default_dest(), get_default_source(), get_structure_path(), load_config(), save_config() (+4 more)

### Community 13 - "FilePipelineExecutor"
Cohesion: 0.12
Nodes (16): _make_executor(), _RoutingStubUnderstander, test_llm_routing_invalid_folder_gates_to_needs_review(), test_llm_routing_moves_to_chosen_folder(), test_llm_routing_none_gates_to_needs_review(), test_llm_routing_unreachable_falls_back_to_keyword_router(), test_pipeline_batch_process_directory_recursive(), test_pipeline_collision_different_content() (+8 more)

### Community 14 - "LayaDispatcher"
Cohesion: 0.13
Nodes (12): _create_onnx_session(), dispatch_tool(), LayaDispatcher, _make_metadata(), test_dispatch_audio_files(), test_dispatch_fallback_extractor(), test_dispatch_images(), test_dispatch_pdf_by_mime_and_extension() (+4 more)

### Community 15 - "Taxonomy"
Cohesion: 0.09
Nodes (4): _matches(), _norm(), Taxonomy, test_custom_taxonomy_is_valid_folder_unknown_root()

### Community 16 - "test_graphing.py"
Cohesion: 0.13
Nodes (13): _graphify_updater_from_config(), test_callback_swallows_updater_errors(), test_duplicate_result_never_marks_graph_dirty(), test_factory_default_excludes_xml_and_honors_config(), test_factory_schedules_update_when_graph_was_never_built(), test_factory_uses_the_provided_server_instance(), test_graph_status_is_read_only(), test_graphify_disabled_config_returns_no_updater() (+5 more)

### Community 17 - "GraphifyUpdater"
Cohesion: 0.13
Nodes (3): Amendment 2026-12-03 — automatic staleness checks, GraphifyUpdater, test_graph_status_reports_dirty_and_last_updated()

### Community 18 - "sort"
Cohesion: 0.13
Nodes (8): config(), graph_status(), graph_update(), history(), main(), sort(), undo(), get_audit_db_path()

### Community 19 - "test_stop_during_running_update_neither_joins_nor_raises"
Cohesion: 0.20
Nodes (3): test_stop_during_running_update_neither_joins_nor_raises(), test_update_now_single_flight(), slow_run()

### Community 20 - "test_deep_rescan_poll_surrenders_too"
Cohesion: 0.09
Nodes (7): _failed_run(), test_deep_rescan_poll_surrenders_too(), fake_run(), test_fresh_filing_attempts_update_even_when_surrendered(), slow_run(), test_poll_surrenders_after_max_consecutive_failures(), test_update_failures_are_counted_and_reset()

### Community 21 - "_StubLLMServer"
Cohesion: 0.22
Nodes (6): stub_llm_server(), _make(), _StubLLMServer, do_GET(), do_POST(), _send()

### Community 22 - "PipelineResult"
Cohesion: 0.22
Nodes (4): PipelineResult, test_pipeline_dry_run_does_not_move_file(), test_pipeline_live_move(), test_pipeline_result_dataclass_coercion()

### Community 23 - "LlamaServerManager"
Cohesion: 0.06
Nodes (11): Task 1: LlamaServerManager context-size parameter, LlamaServerManager, test_atexit_shutdown_spares_an_adopted_server(), test_atexit_shutdown_still_kills_a_server_we_spawned(), test_llama_server_manager_spawns_single_slot_by_default(), test_llm_settings_server_honors_llm_ctx_config(), test_llm_settings_server_uses_16k_ctx_default(), _write_fake_llama_server() (+3 more)

### Community 24 - "test_taxonomy.py"
Cohesion: 0.09
Nodes (27): default_taxonomy(), load_taxonomy(), test_all_paths_covers_roots_children_grandchildren_and_people(), test_all_paths_uses_custom_people(), test_cli_setup_noninteractive_generates_structure(), test_default_taxonomy_exact_spelling(), test_default_taxonomy_matches_builtin_constants(), test_dynamic_paths_empty_for_default_taxonomy() (+19 more)

### Community 25 - "auto-file"
Cohesion: 0.11
Nodes (17): auto-file, CLI Usage, Design docs, Development & Testing, Document graph, Folder structure file, How it works, Installation (+9 more)

### Community 26 - "test_update_timer_fires_in_background_thread"
Cohesion: 0.12
Nodes (5): test_update_now_force_sets_graphify_force(), test_update_now_passes_configured_excludes(), test_update_now_success_clears_marker_and_sets_env(), fake_run(), test_update_now_without_server_keeps_marker()

### Community 27 - "_content"
Cohesion: 0.10
Nodes (10): _content(), _FakeResponse, test_deterministic_rich_generic_text_is_understood(), test_deterministic_scan_without_text_is_not_understood(), test_deterministic_specific_category_is_understood(), test_llama_server_generic_category_still_counts_as_understood(), test_llama_server_path_parses_understanding(), test_llama_server_unreachable_falls_back_to_deterministic() (+2 more)

### Community 28 - "FilePipelineExecutor"
Cohesion: 0.17
Nodes (7): FilePipelineExecutor, test_pipeline_audit_rollback_restores_files(), test_pipeline_batch_process_directory(), test_pipeline_batch_process_directory_dry_run(), test_pipeline_batch_skips_do_not_move_placeholder(), test_pipeline_needs_review_counts_as_handled_in_the_ledger(), test_pipeline_process_directory_missing_source()

### Community 30 - "understander.py"
Cohesion: 0.09
Nodes (12): _clean_json_string(), _extract_category_hint_from_text(), _extract_date_from_text(), _extract_entities_from_text(), _has_structured_json(), _is_informative(), normalize_date_string(), parse_llm_json_response() (+4 more)

### Community 31 - "GemmaUnderstander"
Cohesion: 0.06
Nodes (14): GemmaUnderstander, test_understander_exposes_its_server_manager(), test_has_llm_routing_is_false_without_an_llm(), test_understander_callable_interface(), test_understander_deterministic_audio_metadata(), test_understander_deterministic_image_with_exif(), test_understander_deterministic_markdown_header_slug(), test_understander_deterministic_medical_record() (+6 more)

### Community 32 - "FolderWatcher"
Cohesion: 0.14
Nodes (3): Watcher loop guard (directional), FolderWatcher, test_watcher_boundary_checks_and_nested_target_root()

### Community 33 - "_load_transformer_model"
Cohesion: 0.12
Nodes (3): _load_transformer_model(), test_understander_model_loading_and_cuda_oom_fallback(), test_understander_model_loading_passes_local_files_only()

### Community 34 - "cli.py"
Cohesion: 0.12
Nodes (4): _default_llm_binary(), _guess_mmproj(), _llm_settings(), _resolved_structure()

### Community 35 - "watch"
Cohesion: 0.14
Nodes (11): Task 4: Watcher integration, Config-Driven Folder Structure — Design (2026-10-18), Decisions, Intent, Personal deployment (Kirby), YAML schema, watch(), _on_file_processed() (+3 more)

### Community 38 - ".mark_dirty"
Cohesion: 0.10
Nodes (7): test_mark_dirty_writes_marker_and_stop_cancels(), test_poll_backs_off_after_a_failed_update(), test_poll_does_not_stack_timers_while_an_update_is_pending(), test_update_now_nonzero_exit_keeps_marker(), test_update_now_server_wont_start_keeps_marker(), test_update_now_without_graphify_binary_keeps_marker(), test_update_timer_fires_in_background_thread()

### Community 40 - ".stop"
Cohesion: 0.19
Nodes (8): _make_graph(), _stamped_manifest(), test_escalates_repeatedly_failing_files(), test_needs_update_false_when_graph_is_at_least_as_new_as_corpus(), test_needs_update_ignores_files_inside_graphify_out(), test_needs_update_true_when_a_file_is_newer_than_the_graph(), test_needs_update_true_when_graph_missing(), test_poll_marks_dirty_when_a_file_arrives_from_outside_the_watcher()

### Community 41 - ".stop"
Cohesion: 0.22
Nodes (6): Global Constraints, Graphify Document Graph Implementation Plan, Review Focus, Task 2: GraphifyUpdater core, Task 3: CLI commands `graph update` and `graph status`, Task 5: Docs, graph refresh, restart, end-to-end verification

### Community 42 - "child_key"
Cohesion: 0.20
Nodes (4): child_key(), _parse_folder_spec(), taxonomy_to_yaml(), test_taxonomy_to_yaml_emits_dynamic_flag()

### Community 43 - "Design: Graphify document graph managed by auto-file"
Cohesion: 0.22
Nodes (8): Constraints, Decisions already made (by Aaron), Decisions made by the designer (Aaron can veto), Design: Graphify document graph managed by auto-file, Goals, Intent, Left to the builder, Non-goals

### Community 44 - "subprocess"
Cohesion: 0.15
Nodes (5): test_manager_kills_the_orphan_it_started(), test_manager_never_kills_a_foreign_pid_from_the_pidfile(), test_understander_shutdown_server_stops_the_manager(), _wait_for_execve(), _write_fake_llama_server()

### Community 45 - "test_understander.py"
Cohesion: 0.05
Nodes (23): _free_port(), _route(), test_parse_conversational_wrapped_json(), test_parse_date_normalization_formats(), test_parse_empty_and_garbage_input_safety(), test_parse_entities_normalization(), test_parse_json_with_trailing_commas(), test_parse_llm_json_response_with_comments_before_brace_in_code_fence() (+15 more)

### Community 47 - "test_watch_passes_the_executor_server_manager_to_the_factory"
Cohesion: 0.11
Nodes (4): test_watch_command_wires_graph_updater_end_to_end(), fake_sleep(), test_watch_loop_polls_the_graph_updater(), test_watch_passes_the_executor_server_manager_to_the_factory()

### Community 50 - "test_router_scanned_document_files_by_filename"
Cohesion: 0.40
Nodes (3): test_router_insurance_letter_routes_to_insurance_child(), test_router_root_keywords_route_traffic(), test_router_scanned_document_files_by_filename()

## Knowledge Gaps
- **6 isolated node(s):** `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)`, `Graphify Project Rules`, `CLI Interface (typer/rich)` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 522 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GraphifyUpdater` connect `GraphifyUpdater` to `cli.py`, `.mark_dirty`, `.stop`, `Design: Graphify document graph managed by auto-file`, `subprocess`, `test_watch_passes_the_executor_server_manager_to_the_factory`, `test_graphing.py`, `test_escalation_requires_a_dispatch_signal_and_manifest`, `test_stop_during_running_update_neither_joins_nor_raises`, `test_deep_rescan_poll_surrenders_too`, `LlamaServerManager`, `test_update_timer_fires_in_background_thread`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `AuditLedger` (e.g. with `FilePipelineExecutor` and `test_audit_lifecycle_and_rollback()`) actually correct?**
  _`AuditLedger` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AuditLedger` be split into smaller, more focused modules?**
  _Cohesion score 0.07062146892655367 - nodes in this community are weakly interconnected._
- **Why does `LlamaServerManager` connect `LlamaServerManager` to `cli.py`, `.stop`, `subprocess`, `test_understander.py`, `test_watch_passes_the_executor_server_manager_to_the_factory`, `test_graphing.py`, `GraphifyUpdater`, `understander.py`, `GemmaUnderstander`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Are the 32 inferred relationships involving `GraphifyUpdater` (e.g. with `Amendment 2026-12-03 — automatic staleness checks` and `Decisions made by the designer (Aaron can veto)`) actually correct?**
  _`GraphifyUpdater` has 32 INFERRED edges - model-reasoned connections that need verification._
- **Should `executor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11008325624421832 - nodes in this community are weakly interconnected._