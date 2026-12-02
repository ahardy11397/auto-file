# Graph Report - auto-file  (2026-11-30)

## Corpus Check
- 45 files · ~48,662 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .lock 1)

## Summary
- 1075 nodes · 2395 edges · 52 communities (34 shown, 18 thin omitted)
- Extraction: 81% EXTRACTED · 19% INFERRED · 0% AMBIGUOUS · INFERRED: 446 edges (avg confidence: 0.89)
- Token cost: 4,254 input · 2,800 output

## Graph Freshness
- Built from commit: `c48093a6`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AuditLedger
- executor.py
- taxonomy.py
- resolve_target_filename
- TaxonomyRouter
- FolderWatcher
- Six-Stage Processing Pipeline
- test_cli.py
- CLI Interface (typer/rich)
- AuditLedger
- auto_file
- cli.py
- FilePipelineExecutor
- UnderstandingResult
- Taxonomy
- test_graphing.py
- GraphifyUpdater
- sort
- test_stop_during_running_update_neither_joins_nor_raises
- core/__init__.py
- _StubLLMServer
- PipelineResult
- LlamaServerManager
- test_taxonomy.py
- auto-file
- test_update_timer_fires_in_background_thread
- _content
- .process_directory
- Path
- test_understander.py
- GemmaUnderstander
- _extract_category_hint_from_text
- _load_transformer_model
- test_update_now_without_graphify_binary_keeps_marker
- understander.py
- _InboxEventHandler
- test_update_timer_fires_in_background_thread
- understand_content
- test_update_now_nonzero_exit_keeps_marker
- test_update_now_server_wont_start_keeps_marker
- test_has_llm_routing_is_false_without_an_llm
- subprocess
- _route
- test_understander_deterministic_markdown_header_slug
- test_watch_passes_the_executor_server_manager_to_the_factory
- _MockNdarray
- test_understander_long_text_truncation_in_prompt
- _FakeResponse
- test_route_with_llama_unreachable_when_server_is_down

## God Nodes (most connected - your core abstractions)
1. `AuditLedger` - 67 edges
2. `FilePipelineExecutor` - 54 edges
3. `GemmaUnderstander` - 53 edges
4. `TaxonomyRouter` - 49 edges
5. `LlamaServerManager` - 43 edges
6. `FolderWatcher` - 35 edges
7. `detect_file_metadata()` - 33 edges
8. `FileMetadata` - 31 edges
9. `load_taxonomy()` - 31 edges
10. `ExtractedContent` - 28 edges

## Surprising Connections (you probably didn't know these)
- `Task 2: GraphifyUpdater core` --references--> `LlamaServerManager`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/core/understander.py
- `Decisions` --references--> `watch()`  [INFERRED]
  docs/superpowers/specs/2026-10-18-config-driven-taxonomy-design.md → src/auto_file/cli.py
- `Left to the builder` --references--> `_on_file_processed()`  [INFERRED]
  docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md → src/auto_file/cli.py
- `Task 3: CLI commands `graph update` and `graph status`` --references--> `get_config_value()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/config.py
- `Task 1: LlamaServerManager context-size parameter` --references--> `LlamaServerManager`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/core/understander.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Laya Used Twice: Dispatch + Route** — idea_laya_decision_model, docs_superpowers_specs_2026_10_09_auto_file_system_design_dispatch_stage, docs_superpowers_specs_2026_10_09_auto_file_system_design_route_stage [EXTRACTED 1.00]
- **Reversibility Guarantee (hash + ledger + undo)** — docs_superpowers_specs_2026_10_09_auto_file_system_design_sqlite_audit_ledger, docs_superpowers_plans_2026_10_12_auto_file_system_rollback_safety, docs_superpowers_specs_2026_10_09_auto_file_system_design_execute_audit_stage [EXTRACTED 1.00]

## Communities (52 total, 18 thin omitted)

### Community 0 - "AuditLedger"
Cohesion: 0.07
Nodes (19): AuditError, RollbackCollisionError, RollbackError, RollbackMissingFileError, RollbackVerificationError, _sha256(), test_audit_lifecycle_and_rollback(), test_context_manager_support() (+11 more)

### Community 1 - "executor.py"
Cohesion: 0.06
Nodes (22): FileMetadata, _create_onnx_session(), dispatch_tool(), LayaDispatcher, AudioExtractor, _get_tag_value(), BaseExtractor, ExtractedContent (+14 more)

### Community 2 - "taxonomy.py"
Cohesion: 0.15
Nodes (6): resolve_destination(), route_destination(), first_entity(), _parse_folder_spec(), sanitize_folder_name(), test_sanitize_folder_name_rejects_dot_and_dotdot()

### Community 3 - "resolve_target_filename"
Cohesion: 0.06
Nodes (39): detect_file_metadata(), get_extractor_for_tool(), compute_file_sha256(), resolve_target_filename(), test_detect_exact_sha256(), test_detect_extensionless_file(), test_detect_fallback_mimetype(), test_detect_misnamed_file() (+31 more)

### Community 4 - "TaxonomyRouter"
Cohesion: 0.11
Nodes (21): TaxonomyRouter, test_route_all_people(), test_route_exact_structure_spelling(), test_route_financial_bank_statement(), test_route_financial_bills(), test_route_financial_documents_by_entity(), test_route_financial_misc(), test_route_financial_receipts_by_entity() (+13 more)

### Community 5 - "FolderWatcher"
Cohesion: 0.05
Nodes (31): Global Constraints, Graphify Document Graph Implementation Plan, Review Focus, Task 2: GraphifyUpdater core, Task 4: Watcher integration, Task 5: Docs, graph refresh, restart, end-to-end verification, Config-Driven Folder Structure — Design (2026-10-18), Intent (+23 more)

### Community 6 - "Six-Stage Processing Pipeline"
Cohesion: 0.16
Nodes (11): Graphify Project Rules, Implementation Plan (10 TDD Tasks), Auto-File System Design Spec, Detect Stage, Dispatch Stage (Laya tool choice), Execute & Audit Stage, Extract Stage (PDF/Image/Text/Audio/Fallback), Route Stage (hierarchical taxonomy) (+3 more)

### Community 7 - "test_cli.py"
Cohesion: 0.06
Nodes (23): _mock_understander(), _free_port(), _install_fake_llama_server(), _port_is_free(), test_cli_config_commands(), test_cli_dry_run_sort(), test_cli_help(), test_cli_history_empty_and_populated() (+15 more)

### Community 9 - "AuditLedger"
Cohesion: 0.10
Nodes (9): AuditLedger, test_cli_history_with_run_id(), test_cli_live_sort_single_file(), test_cli_undo_by_run_id(), test_pipeline_batch_process_directory(), test_pipeline_batch_process_directory_dry_run(), test_pipeline_duplicate_file_skipped(), test_pipeline_needs_review_leaves_unreadable_file_in_inbox() (+1 more)

### Community 12 - "cli.py"
Cohesion: 0.06
Nodes (19): Task 3: CLI commands `graph update` and `graph status`, _default_llm_binary(), _guess_mmproj(), _llm_settings(), main(), get_config_value(), get_default_config_path(), get_default_dest() (+11 more)

### Community 13 - "FilePipelineExecutor"
Cohesion: 0.11
Nodes (20): FilePipelineExecutor, _make_executor(), _RoutingStubUnderstander, test_llm_routing_invalid_folder_gates_to_needs_review(), test_llm_routing_moves_to_chosen_folder(), test_llm_routing_none_gates_to_needs_review(), test_llm_routing_unreachable_falls_back_to_keyword_router(), test_pipeline_batch_process_directory_recursive() (+12 more)

### Community 14 - "UnderstandingResult"
Cohesion: 0.18
Nodes (3): _is_informative(), UnderstandingResult, test_understanding_result_to_dict()

### Community 15 - "Taxonomy"
Cohesion: 0.09
Nodes (5): child_key(), _matches(), _norm(), Taxonomy, test_custom_taxonomy_is_valid_folder_unknown_root()

### Community 16 - "test_graphing.py"
Cohesion: 0.16
Nodes (7): _graphify_updater_from_config(), test_factory_uses_the_provided_server_instance(), test_graphify_disabled_config_returns_no_updater(), test_graphify_factory_schedules_catchup_for_leftover_marker(), test_llama_server_manager_ctx_is_configurable(), test_llama_server_manager_defaults_to_8k_context(), test_update_now_without_server_keeps_marker()

### Community 17 - "GraphifyUpdater"
Cohesion: 0.18
Nodes (3): GraphifyUpdater, test_graph_status_reports_dirty_and_last_updated(), test_mark_dirty_writes_marker_and_stop_cancels()

### Community 18 - "sort"
Cohesion: 0.14
Nodes (10): Decisions, config(), graph_status(), graph_update(), history(), _resolved_structure(), setup(), sort() (+2 more)

### Community 19 - "test_stop_during_running_update_neither_joins_nor_raises"
Cohesion: 0.20
Nodes (3): test_stop_during_running_update_neither_joins_nor_raises(), test_update_now_single_flight(), slow_run()

### Community 20 - "core/__init__.py"
Cohesion: 0.20
Nodes (4): ResolvedDestination, sanitize_slug(), test_sanitize_slug_trailing_underscore_truncation(), test_sanitize_slug_variations()

### Community 21 - "_StubLLMServer"
Cohesion: 0.22
Nodes (6): stub_llm_server(), _make(), _StubLLMServer, do_GET(), do_POST(), _send()

### Community 22 - "PipelineResult"
Cohesion: 0.24
Nodes (6): PipelineResult, test_pipeline_result_dataclass_coercion(), test_callback_swallows_updater_errors(), test_duplicate_result_never_marks_graph_dirty(), test_moved_result_marks_graph_dirty_via_callback(), _wired_callback()

### Community 23 - "LlamaServerManager"
Cohesion: 0.05
Nodes (17): Task 1: LlamaServerManager context-size parameter, Constraints, Decisions already made (by Aaron), Decisions made by the designer (Aaron can veto), Design: Graphify document graph managed by auto-file, Goals, Intent, Left to the builder (+9 more)

### Community 24 - "test_taxonomy.py"
Cohesion: 0.08
Nodes (32): default_taxonomy(), load_taxonomy(), taxonomy_to_yaml(), test_all_paths_covers_roots_children_grandchildren_and_people(), test_all_paths_uses_custom_people(), test_cli_setup_noninteractive_generates_structure(), test_default_taxonomy_exact_spelling(), test_default_taxonomy_matches_builtin_constants() (+24 more)

### Community 25 - "auto-file"
Cohesion: 0.11
Nodes (17): auto-file, CLI Usage, Design docs, Development & Testing, Document graph, Folder structure file, How it works, Installation (+9 more)

### Community 26 - "test_update_timer_fires_in_background_thread"
Cohesion: 0.20
Nodes (3): test_update_now_force_sets_graphify_force(), test_update_now_success_clears_marker_and_sets_env(), fake_run()

### Community 27 - "_content"
Cohesion: 0.15
Nodes (7): _content(), test_deterministic_rich_generic_text_is_understood(), test_deterministic_scan_without_text_is_not_understood(), test_deterministic_specific_category_is_understood(), test_llama_server_unreachable_falls_back_to_deterministic(), test_neural_empty_output_is_not_understood(), test_understander_ondemand_spawn_failure_uses_deterministic_gate()

### Community 28 - ".process_directory"
Cohesion: 0.25
Nodes (3): test_pipeline_audit_rollback_restores_files(), test_pipeline_batch_skips_do_not_move_placeholder(), test_pipeline_needs_review_counts_as_handled_in_the_ledger()

### Community 30 - "test_understander.py"
Cohesion: 0.09
Nodes (13): _clean_json_string(), _extract_date_from_text(), _extract_entities_from_text(), normalize_date_string(), parse_llm_json_response(), test_parse_conversational_wrapped_json(), test_parse_date_normalization_formats(), test_parse_empty_and_garbage_input_safety() (+5 more)

### Community 31 - "GemmaUnderstander"
Cohesion: 0.07
Nodes (12): GemmaUnderstander, test_understander_exposes_its_server_manager(), test_understander_callable_interface(), test_understander_custom_mock_response(), test_understander_deterministic_audio_metadata(), test_understander_deterministic_image_with_exif(), test_understander_deterministic_medical_record(), test_understander_deterministic_text_bank_statement() (+4 more)

### Community 32 - "_extract_category_hint_from_text"
Cohesion: 0.25
Nodes (4): _extract_category_hint_from_text(), test_heuristic_hint_insurance_letter(), test_heuristic_medical_requires_specific_terms(), test_heuristic_resume_outranks_medical()

### Community 33 - "_load_transformer_model"
Cohesion: 0.22
Nodes (3): _load_transformer_model(), test_understander_model_loading_and_cuda_oom_fallback(), test_understander_model_loading_passes_local_files_only()

### Community 44 - "subprocess"
Cohesion: 0.22
Nodes (5): test_manager_kills_the_orphan_it_started(), test_manager_never_kills_a_foreign_pid_from_the_pidfile(), test_understander_shutdown_server_stops_the_manager(), _wait_for_execve(), _write_fake_llama_server()

### Community 45 - "_route"
Cohesion: 0.13
Nodes (10): _route(), test_parse_raw_json_without_fences(), test_route_with_llama_counts_as_in_flight_request(), test_route_with_llama_parses_fenced_json(), test_route_with_llama_parses_plain_json(), test_route_with_llama_prompt_advertises_dynamic_folders(), test_route_with_llama_prompt_lists_the_real_tree(), test_route_with_llama_reports_none_when_model_declines() (+2 more)

### Community 47 - "test_watch_passes_the_executor_server_manager_to_the_factory"
Cohesion: 0.15
Nodes (3): test_watch_command_wires_graph_updater_end_to_end(), fake_sleep(), test_watch_passes_the_executor_server_manager_to_the_factory()

### Community 56 - "_FakeResponse"
Cohesion: 0.22
Nodes (3): _FakeResponse, test_llama_server_generic_category_still_counts_as_understood(), test_llama_server_path_parses_understanding()

## Knowledge Gaps
- **6 isolated node(s):** `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)`, `Graphify Project Rules`, `CLI Interface (typer/rich)` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 481 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LlamaServerManager` connect `LlamaServerManager` to `understander.py`, `FolderWatcher`, `cli.py`, `subprocess`, `_route`, `test_watch_passes_the_executor_server_manager_to_the_factory`, `test_graphing.py`, `GraphifyUpdater`, `GemmaUnderstander`?**
  _High betweenness centrality (0.101) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `AuditLedger` (e.g. with `FilePipelineExecutor` and `test_audit_lifecycle_and_rollback()`) actually correct?**
  _`AuditLedger` has 45 INFERRED edges - model-reasoned connections that need verification._
- **What connects `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AuditLedger` be split into smaller, more focused modules?**
  _Cohesion score 0.07231638418079096 - nodes in this community are weakly interconnected._
- **Why does `AuditLedger` connect `AuditLedger` to `AuditLedger`, `executor.py`, `.__init__`, `FolderWatcher`, `test_cli.py`, `cli.py`, `FilePipelineExecutor`, `sort`, `.process_directory`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 41 inferred relationships involving `FilePipelineExecutor` (e.g. with `LayaDispatcher` and `TaxonomyRouter`) actually correct?**
  _`FilePipelineExecutor` has 41 INFERRED edges - model-reasoned connections that need verification._
- **Should `executor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05651176133103844 - nodes in this community are weakly interconnected._