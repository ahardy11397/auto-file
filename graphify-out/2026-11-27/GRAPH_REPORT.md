# Graph Report - auto-file  (2026-11-27)

## Corpus Check
- 45 files · ~47,843 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 2 file(s) not represented in the graph (top: (none) 1, .lock 1)

## Summary
- 1052 nodes · 2352 edges · 74 communities (41 shown, 33 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 427 edges (avg confidence: 0.89)
- Token cost: 4,254 input · 2,800 output

## Graph Freshness
- Built from commit: `84dbd681`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AuditLedger
- ExtractedContent
- taxonomy.py
- resolve_target_filename
- TaxonomyRouter
- test_watcher.py
- Six-Stage Processing Pipeline
- Path
- CLI Interface (typer/rich)
- LayaDispatcher
- auto_file
- cli.py
- FilePipelineExecutor
- .understand
- Taxonomy
- test_graphing.py
- GraphifyUpdater
- test_cli_undo_by_run_id
- test_stop_during_running_update_neither_joins_nor_raises
- resolve_target_filename
- _StubLLMServer
- cli.py
- LlamaServerManager
- test_taxonomy.py
- auto-file
- test_update_timer_fires_in_background_thread
- _content
- load_taxonomy
- test_understander.py
- GemmaUnderstander
- test_update_now_server_wont_start_keeps_marker
- _load_transformer_model
- test_update_now_without_graphify_binary_keeps_marker
- status_dirties_graph
- child_key
- _InboxEventHandler
- FolderWatcher
- sort
- UnderstandingResult
- audit.py
- .stop
- PipelineResult
- subprocess
- _route
- Config-Driven Folder Structure — Design (2026-10-18)
- test_watch_command_wires_graph_updater_end_to_end
- _MockNdarray
- router.py
- test_update_now_force_sets_graphify_force
- test_cli.py
- main
- dispatch_tool
- test_watcher_context_manager
- _FakeResponse
- core/__init__.py
- os
- _install_fake_llama_server
- test_route_with_llama_unreachable_when_server_is_down
- test_cli_sort_missing_file_errors
- test_cli_sort_missing_dest_errors
- test_cli_history_empty_and_populated
- test_cli_help
- test_cli_sort_uses_configured_dest
- test_cli_undo_nonexistent_audit_db
- test_cli_history_with_run_id
- test_cli_sort_failure_displays_dash_in_table
- test_cli_live_sort_single_file
- test_cli_sort_warns_when_llama_server_is_missing
- test_cli_sort_recursive_directory
- test_has_llm_routing_is_false_without_an_llm

## God Nodes (most connected - your core abstractions)
1. `AuditLedger` - 67 edges
2. `FilePipelineExecutor` - 54 edges
3. `GemmaUnderstander` - 51 edges
4. `TaxonomyRouter` - 49 edges
5. `LlamaServerManager` - 36 edges
6. `FolderWatcher` - 36 edges
7. `detect_file_metadata()` - 33 edges
8. `FileMetadata` - 31 edges
9. `load_taxonomy()` - 31 edges
10. `ExtractedContent` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Task 3: CLI commands `graph update` and `graph status`` --references--> `get_config_value()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/config.py
- `Task 2: GraphifyUpdater core` --references--> `LlamaServerManager`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/core/understander.py
- `Task 4: Watcher integration` --references--> `FolderWatcher`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/core/watcher.py
- `Task 4: Watcher integration` --references--> `watch()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/cli.py
- `Decisions` --references--> `watch()`  [INFERRED]
  docs/superpowers/specs/2026-10-18-config-driven-taxonomy-design.md → src/auto_file/cli.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Laya Used Twice: Dispatch + Route** — idea_laya_decision_model, docs_superpowers_specs_2026_10_09_auto_file_system_design_dispatch_stage, docs_superpowers_specs_2026_10_09_auto_file_system_design_route_stage [EXTRACTED 1.00]
- **Reversibility Guarantee (hash + ledger + undo)** — docs_superpowers_specs_2026_10_09_auto_file_system_design_sqlite_audit_ledger, docs_superpowers_plans_2026_10_12_auto_file_system_rollback_safety, docs_superpowers_specs_2026_10_09_auto_file_system_design_execute_audit_stage [EXTRACTED 1.00]

## Communities (74 total, 33 thin omitted)

### Community 0 - "AuditLedger"
Cohesion: 0.09
Nodes (15): AuditLedger, _sha256(), test_audit_lifecycle_and_rollback(), test_context_manager_support(), test_empty_database_rollback(), test_finish_run_and_get_history(), test_finish_run_auto_aggregates_counts(), test_rollback_collision_raises_strict() (+7 more)

### Community 1 - "ExtractedContent"
Cohesion: 0.11
Nodes (9): FileMetadata, AudioExtractor, _get_tag_value(), BaseExtractor, ExtractedContent, FallbackExtractor, ImageExtractor, PDFExtractor (+1 more)

### Community 2 - "taxonomy.py"
Cohesion: 0.16
Nodes (5): first_entity(), child_key(), _parse_folder_spec(), sanitize_folder_name(), test_sanitize_folder_name_rejects_dot_and_dotdot()

### Community 3 - "resolve_target_filename"
Cohesion: 0.12
Nodes (26): detect_file_metadata(), get_extractor_for_tool(), test_detect_exact_sha256(), test_detect_extensionless_file(), test_detect_fallback_mimetype(), test_detect_misnamed_file(), test_detect_nonexistent_file(), test_detect_text_file() (+18 more)

### Community 4 - "TaxonomyRouter"
Cohesion: 0.10
Nodes (20): TaxonomyRouter, test_route_all_people(), test_route_exact_structure_spelling(), test_route_financial_bank_statement(), test_route_financial_bills(), test_route_financial_documents_by_entity(), test_route_financial_misc(), test_route_financial_receipts_by_entity() (+12 more)

### Community 5 - "test_watcher.py"
Cohesion: 0.11
Nodes (14): test_cli_watch_clean_interrupt(), test_cli_watch_inbox_not_a_directory(), test_cli_watch_invalid_inbox(), test_cli_watch_missing_dest(), test_watcher_debounce_waits_for_file_stability(), test_watcher_detects_and_sorts_file(), test_watcher_ignores_do_not_move_placeholder(), test_watcher_ignores_hidden_files() (+6 more)

### Community 6 - "Six-Stage Processing Pipeline"
Cohesion: 0.16
Nodes (11): Graphify Project Rules, Implementation Plan (10 TDD Tasks), Auto-File System Design Spec, Detect Stage, Dispatch Stage (Laya tool choice), Execute & Audit Stage, Extract Stage (PDF/Image/Text/Audio/Fallback), Route Stage (hierarchical taxonomy) (+3 more)

### Community 7 - "Path"
Cohesion: 0.15
Nodes (6): test_cli_config_commands(), test_cli_dry_run_sort(), test_cli_sort_directory(), test_cli_undo_both_run_id_and_last_guidance(), test_cli_undo_last_run(), test_cli_undo_no_files_to_undo()

### Community 9 - "LayaDispatcher"
Cohesion: 0.18
Nodes (11): LayaDispatcher, _make_metadata(), test_dispatch_audio_files(), test_dispatch_fallback_extractor(), test_dispatch_images(), test_dispatch_pdf_by_mime_and_extension(), test_dispatch_standalone_function(), test_dispatch_text_files() (+3 more)

### Community 12 - "cli.py"
Cohesion: 0.13
Nodes (14): Decisions, config(), setup(), sort(), get_audit_db_path(), get_config_value(), get_default_config_path(), get_default_dest() (+6 more)

### Community 13 - "FilePipelineExecutor"
Cohesion: 0.06
Nodes (30): FilePipelineExecutor, compute_file_sha256(), _make_executor(), _RoutingStubUnderstander, test_llm_routing_invalid_folder_gates_to_needs_review(), test_llm_routing_moves_to_chosen_folder(), test_llm_routing_none_gates_to_needs_review(), test_llm_routing_unreachable_falls_back_to_keyword_router() (+22 more)

### Community 14 - ".understand"
Cohesion: 0.16
Nodes (8): sanitize_slug(), _clean_json_string(), _extract_category_hint_from_text(), _extract_date_from_text(), _extract_entities_from_text(), _has_structured_json(), normalize_date_string(), parse_llm_json_response()

### Community 15 - "Taxonomy"
Cohesion: 0.09
Nodes (4): _matches(), _norm(), Taxonomy, test_custom_taxonomy_is_valid_folder_unknown_root()

### Community 16 - "test_graphing.py"
Cohesion: 0.20
Nodes (4): test_graphify_disabled_config_returns_no_updater(), test_graphify_factory_schedules_catchup_for_leftover_marker(), test_llama_server_manager_ctx_is_configurable(), test_llama_server_manager_defaults_to_8k_context()

### Community 17 - "GraphifyUpdater"
Cohesion: 0.17
Nodes (4): GraphifyUpdater, test_graph_status_reports_dirty_and_last_updated(), test_mark_dirty_writes_marker_and_stop_cancels(), test_update_now_without_server_keeps_marker()

### Community 19 - "test_stop_during_running_update_neither_joins_nor_raises"
Cohesion: 0.20
Nodes (3): test_stop_during_running_update_neither_joins_nor_raises(), test_update_now_single_flight(), slow_run()

### Community 20 - "resolve_target_filename"
Cohesion: 0.09
Nodes (14): resolve_target_filename(), test_compute_file_sha256(), test_resolve_case_insensitive_collision(), test_resolve_collision_different_hash(), test_resolve_collision_identical_hash(), test_resolve_destination_dir_does_not_exist(), test_resolve_duplicate_found_at_numbered_suffix(), test_resolve_empty_slug_with_date_defaults_to_document() (+6 more)

### Community 21 - "_StubLLMServer"
Cohesion: 0.22
Nodes (6): stub_llm_server(), _make(), _StubLLMServer, do_GET(), do_POST(), _send()

### Community 23 - "LlamaServerManager"
Cohesion: 0.06
Nodes (13): Task 1: LlamaServerManager context-size parameter, Constraints, Decisions already made (by Aaron), Decisions made by the designer (Aaron can veto), Design: Graphify document graph managed by auto-file, Goals, Intent, Left to the builder (+5 more)

### Community 24 - "test_taxonomy.py"
Cohesion: 0.10
Nodes (21): default_taxonomy(), test_all_paths_covers_roots_children_grandchildren_and_people(), test_all_paths_uses_custom_people(), test_cli_sort_rejects_invalid_structure_file(), test_cli_sort_uses_configured_structure(), test_default_taxonomy_exact_spelling(), test_default_taxonomy_matches_builtin_constants(), test_dynamic_paths_empty_for_default_taxonomy() (+13 more)

### Community 25 - "auto-file"
Cohesion: 0.11
Nodes (17): auto-file, CLI Usage, Design docs, Development & Testing, Document graph, Folder structure file, How it works, Installation (+9 more)

### Community 26 - "test_update_timer_fires_in_background_thread"
Cohesion: 0.20
Nodes (3): test_update_now_success_clears_marker_and_sets_env(), fake_run(), test_update_timer_fires_in_background_thread()

### Community 27 - "_content"
Cohesion: 0.15
Nodes (7): _content(), test_deterministic_rich_generic_text_is_understood(), test_deterministic_scan_without_text_is_not_understood(), test_deterministic_specific_category_is_understood(), test_llama_server_unreachable_falls_back_to_deterministic(), test_neural_empty_output_is_not_understood(), test_understander_ondemand_spawn_failure_uses_deterministic_gate()

### Community 28 - "load_taxonomy"
Cohesion: 0.12
Nodes (13): load_taxonomy(), test_cli_setup_noninteractive_generates_structure(), test_dynamic_paths_lists_dynamic_folders(), test_dynamic_taxonomy_grandchildren_still_win_over_dynamic_component(), test_every_listed_path_is_accepted_by_the_validator(), test_is_valid_folder_accepts_dynamic_component(), test_is_valid_folder_rejects_dot_component_in_dynamic_folder(), test_load_taxonomy_missing_file() (+5 more)

### Community 30 - "test_understander.py"
Cohesion: 0.08
Nodes (11): test_parse_conversational_wrapped_json(), test_parse_date_normalization_formats(), test_parse_empty_and_garbage_input_safety(), test_parse_entities_normalization(), test_parse_json_with_trailing_commas(), test_parse_llm_json_response_with_comments_before_brace_in_code_fence(), test_parse_malformed_json_fallback(), test_parse_raw_json_without_fences() (+3 more)

### Community 31 - "GemmaUnderstander"
Cohesion: 0.07
Nodes (14): GemmaUnderstander, test_understander_callable_interface(), test_understander_custom_mock_response(), test_understander_deterministic_audio_metadata(), test_understander_deterministic_image_with_exif(), test_understander_deterministic_markdown_header_slug(), test_understander_deterministic_medical_record(), test_understander_deterministic_text_bank_statement() (+6 more)

### Community 33 - "_load_transformer_model"
Cohesion: 0.22
Nodes (3): _load_transformer_model(), test_understander_model_loading_and_cuda_oom_fallback(), test_understander_model_loading_passes_local_files_only()

### Community 35 - "status_dirties_graph"
Cohesion: 0.40
Nodes (4): _on_file_processed(), status_dirties_graph(), test_status_dirties_graph_only_on_moved(), _on_processed()

### Community 36 - "child_key"
Cohesion: 0.40
Nodes (3): taxonomy_to_yaml(), test_taxonomy_to_yaml_emits_dynamic_flag(), test_taxonomy_to_yaml_round_trip()

### Community 38 - "FolderWatcher"
Cohesion: 0.14
Nodes (3): Watcher loop guard (directional), FolderWatcher, test_watcher_boundary_checks_and_nested_target_root()

### Community 39 - "sort"
Cohesion: 0.16
Nodes (8): graph_status(), graph_update(), _graphify_updater_from_config(), history(), _llm_settings(), _resolved_structure(), undo(), watch()

### Community 40 - "UnderstandingResult"
Cohesion: 0.14
Nodes (3): _is_informative(), understand_content(), UnderstandingResult

### Community 41 - "audit.py"
Cohesion: 0.17
Nodes (5): AuditError, RollbackCollisionError, RollbackError, RollbackMissingFileError, RollbackVerificationError

### Community 42 - ".stop"
Cohesion: 0.13
Nodes (8): Global Constraints, Graphify Document Graph Implementation Plan, Review Focus, Task 2: GraphifyUpdater core, Task 3: CLI commands `graph update` and `graph status`, Task 4: Watcher integration, Task 5: Docs, graph refresh, restart, end-to-end verification, test_watcher_processes_files_when_inbox_inside_target_root()

### Community 43 - "PipelineResult"
Cohesion: 0.22
Nodes (7): PipelineResult, _run_one_file_through_watcher(), process_file(), test_callback_swallows_updater_errors(), test_duplicate_result_never_marks_graph_dirty(), test_moved_result_marks_graph_dirty_via_callback(), _wired_callback()

### Community 44 - "subprocess"
Cohesion: 0.22
Nodes (5): test_manager_kills_the_orphan_it_started(), test_manager_never_kills_a_foreign_pid_from_the_pidfile(), test_understander_shutdown_server_stops_the_manager(), _wait_for_execve(), _write_fake_llama_server()

### Community 45 - "_route"
Cohesion: 0.13
Nodes (9): _route(), test_route_with_llama_counts_as_in_flight_request(), test_route_with_llama_parses_fenced_json(), test_route_with_llama_parses_plain_json(), test_route_with_llama_prompt_advertises_dynamic_folders(), test_route_with_llama_prompt_lists_the_real_tree(), test_route_with_llama_reports_none_when_model_declines(), test_route_with_llama_uses_manager_url() (+1 more)

### Community 46 - "Config-Driven Folder Structure — Design (2026-10-18)"
Cohesion: 0.40
Nodes (4): Config-Driven Folder Structure — Design (2026-10-18), Intent, Personal deployment (Kirby), YAML schema

### Community 49 - "router.py"
Cohesion: 0.20
Nodes (3): _create_onnx_session(), resolve_destination(), route_destination()

### Community 51 - "test_cli.py"
Cohesion: 0.21
Nodes (5): _free_port(), _port_is_free(), test_cli_no_args(), test_cli_sort_leaves_no_llama_server_running(), test_cli_version()

### Community 56 - "_FakeResponse"
Cohesion: 0.22
Nodes (3): _FakeResponse, test_llama_server_generic_category_still_counts_as_understood(), test_llama_server_path_parses_understanding()

## Knowledge Gaps
- **6 isolated node(s):** `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)`, `Graphify Project Rules`, `CLI Interface (typer/rich)` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 467 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TaxonomyRouter` connect `TaxonomyRouter` to `FilePipelineExecutor`, `Taxonomy`, `_MockNdarray`, `router.py`, `cli.py`, `test_taxonomy.py`, `core/__init__.py`, `load_taxonomy`, `Path`?**
  _High betweenness centrality (0.092) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `AuditLedger` (e.g. with `FilePipelineExecutor` and `test_audit_lifecycle_and_rollback()`) actually correct?**
  _`AuditLedger` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AuditLedger` be split into smaller, more focused modules?**
  _Cohesion score 0.08956228956228957 - nodes in this community are weakly interconnected._
- **Why does `FilePipelineExecutor` connect `FilePipelineExecutor` to `AuditLedger`, `TaxonomyRouter`, `test_watcher.py`, `FolderWatcher`, `sort`, `LayaDispatcher`, `.stop`, `cli.py`, `cli.py`, `test_watcher_context_manager`, `test_taxonomy.py`, `core/__init__.py`, `GemmaUnderstander`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 41 inferred relationships involving `FilePipelineExecutor` (e.g. with `LayaDispatcher` and `TaxonomyRouter`) actually correct?**
  _`FilePipelineExecutor` has 41 INFERRED edges - model-reasoned connections that need verification._
- **Should `ExtractedContent` be split into smaller, more focused modules?**
  _Cohesion score 0.11304347826086956 - nodes in this community are weakly interconnected._