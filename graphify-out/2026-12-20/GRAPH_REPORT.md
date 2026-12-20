# Graph Report - auto-file  (2026-12-20)

## Corpus Check
- 47 files · ~60,832 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 3 file(s) not represented in the graph (top: (none) 2, .lock 1)

## Summary
- 1333 nodes · 3043 edges · 72 communities (47 shown, 25 thin omitted)
- Extraction: 79% EXTRACTED · 21% INFERRED · 0% AMBIGUOUS · INFERRED: 624 edges (avg confidence: 0.89)
- Token cost: 4,254 input · 2,800 output

## Graph Freshness
- Built from commit: `86b3183b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- AuditLedger
- executor.py
- executor.py
- detect_file_metadata
- TaxonomyRouter
- test_watcher.py
- Six-Stage Processing Pipeline
- test_cli.py
- CLI Interface (typer/rich)
- AuditLedger
- auto_file
- config.py
- FilePipelineExecutor
- Taxonomy
- test_graphing.py
- GraphifyUpdater
- main
- test_fresh_filing_attempts_update_even_when_surrendered
- detect_injection_in_image
- _StubLLMServer
- test_security.py
- LlamaServerManager
- test_taxonomy.py
- auto-file
- .mark_dirty
- _content
- Any
- Path
- understander.py
- GemmaUnderstander
- test_watcher_boundary_checks_and_nested_target_root
- _load_transformer_model
- cli.py
- status_dirties_graph
- PipelineResult
- test_update_timer_fires_in_background_thread
- wrap_untrusted_block
- _route
- test_server_death_during_run_blocks_escalation
- .stop
- audit.py
- Design: Graphify document graph managed by auto-file
- test_understander.py
- _create_onnx_session
- test_watch_passes_the_executor_server_manager_to_the_factory
- _MockNdarray
- test_escalated_excludes_persist_across_restart
- _FakeResponse
- FolderWatcher
- Config-Driven Folder Structure — Design (2026-10-18)
- _failed_run
- test_route_with_llama_unreachable_when_server_is_down
- _write_fake_llama_server
- .start
- _CapturingLLMServer
- test_router_scanned_document_files_by_filename
- harden_openai_chat_payload
- test_cli_watch_invalid_inbox
- _GraphifyPromptProxy
- ensure_within_root
- test_escalation_requires_a_dispatch_signal_and_manifest
- _parse_folder_spec
- test_watcher_context_manager
- test_llama_server_manager_spawns_single_slot_by_default

## God Nodes (most connected - your core abstractions)
1. `GraphifyUpdater` - 68 edges
2. `AuditLedger` - 66 edges
3. `FilePipelineExecutor` - 61 edges
4. `GemmaUnderstander` - 58 edges
5. `TaxonomyRouter` - 48 edges
6. `LlamaServerManager` - 45 edges
7. `FolderWatcher` - 36 edges
8. `detect_file_metadata()` - 36 edges
9. `load_taxonomy()` - 33 edges
10. `ExtractedContent` - 30 edges

## Surprising Connections (you probably didn't know these)
- `Decisions made by the designer (Aaron can veto)` --references--> `GraphifyUpdater`  [INFERRED]
  docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md → src/auto_file/core/graphing.py
- `Task 3: CLI commands `graph update` and `graph status`` --references--> `get_config_value()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/config.py
- `Task 4: Watcher integration` --references--> `watch()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/cli.py
- `Task 4: Watcher integration` --references--> `_on_file_processed()`  [INFERRED]
  docs/superpowers/plans/2026-11-27-graphify-document-graph.md → src/auto_file/cli.py
- `Decisions` --references--> `setup()`  [INFERRED]
  docs/superpowers/specs/2026-10-18-config-driven-taxonomy-design.md → src/auto_file/cli.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Laya Used Twice: Dispatch + Route** — idea_laya_decision_model, docs_superpowers_specs_2026_10_09_auto_file_system_design_dispatch_stage, docs_superpowers_specs_2026_10_09_auto_file_system_design_route_stage [EXTRACTED 1.00]
- **Reversibility Guarantee (hash + ledger + undo)** — docs_superpowers_specs_2026_10_09_auto_file_system_design_sqlite_audit_ledger, docs_superpowers_plans_2026_10_12_auto_file_system_rollback_safety, docs_superpowers_specs_2026_10_09_auto_file_system_design_execute_audit_stage [EXTRACTED 1.00]

## Communities (72 total, 25 thin omitted)

### Community 0 - "AuditLedger"
Cohesion: 0.12
Nodes (15): AuditLedger, _sha256(), test_audit_lifecycle_and_rollback(), test_context_manager_support(), test_empty_database_rollback(), test_finish_run_and_get_history(), test_finish_run_auto_aggregates_counts(), test_rollback_collision_raises_strict() (+7 more)

### Community 1 - "executor.py"
Cohesion: 0.06
Nodes (22): FileMetadata, _create_onnx_session(), dispatch_tool(), LayaDispatcher, AudioExtractor, _get_tag_value(), BaseExtractor, ExtractedContent (+14 more)

### Community 2 - "executor.py"
Cohesion: 0.09
Nodes (4): detect_injection_in_content(), detect_injection_in_understanding(), detect_prompt_injection(), strip_invisible_and_control()

### Community 3 - "detect_file_metadata"
Cohesion: 0.06
Nodes (41): detect_file_metadata(), get_extractor_for_tool(), compute_file_sha256(), resolve_target_filename(), test_detect_exact_sha256(), test_detect_extensionless_file(), test_detect_fallback_mimetype(), test_detect_misnamed_file() (+33 more)

### Community 4 - "TaxonomyRouter"
Cohesion: 0.11
Nodes (21): TaxonomyRouter, test_route_all_people(), test_route_exact_structure_spelling(), test_route_financial_bank_statement(), test_route_financial_bills(), test_route_financial_documents_by_entity(), test_route_financial_misc(), test_route_financial_receipts_by_entity() (+13 more)

### Community 5 - "test_watcher.py"
Cohesion: 0.12
Nodes (12): test_cli_watch_clean_interrupt(), test_cli_watch_inbox_not_a_directory(), test_cli_watch_missing_dest(), test_watcher_debounce_waits_for_file_stability(), test_watcher_detects_and_sorts_file(), test_watcher_ignores_do_not_move_placeholder(), test_watcher_ignores_hidden_files(), test_watcher_non_recursive_mode_ignores_subdirectories() (+4 more)

### Community 6 - "Six-Stage Processing Pipeline"
Cohesion: 0.16
Nodes (11): Graphify Project Rules, Implementation Plan (10 TDD Tasks), Auto-File System Design Spec, Detect Stage, Dispatch Stage (Laya tool choice), Execute & Audit Stage, Extract Stage (PDF/Image/Text/Audio/Fallback), Route Stage (hierarchical taxonomy) (+3 more)

### Community 7 - "test_cli.py"
Cohesion: 0.05
Nodes (26): _mock_understander(), _free_port(), _install_fake_llama_server(), _port_is_free(), test_cli_config_commands(), test_cli_dry_run_sort(), test_cli_help(), test_cli_history_empty_and_populated() (+18 more)

### Community 12 - "config.py"
Cohesion: 0.17
Nodes (9): setup(), get_default_config_path(), get_default_dest(), get_default_source(), get_structure_path(), load_config(), save_config(), set_config_value() (+1 more)

### Community 13 - "FilePipelineExecutor"
Cohesion: 0.09
Nodes (25): FilePipelineExecutor, _make_executor(), _RoutingStubUnderstander, test_llm_routing_invalid_folder_gates_to_needs_review(), test_llm_routing_moves_to_chosen_folder(), test_llm_routing_none_gates_to_needs_review(), test_llm_routing_unreachable_falls_back_to_keyword_router(), test_pipeline_batch_process_directory_dry_run() (+17 more)

### Community 15 - "Taxonomy"
Cohesion: 0.09
Nodes (5): child_key(), _matches(), _norm(), Taxonomy, test_custom_taxonomy_is_valid_folder_unknown_root()

### Community 16 - "test_graphing.py"
Cohesion: 0.12
Nodes (10): test_callback_swallows_updater_errors(), test_corrupt_ledger_never_crashes_startup(), test_duplicate_result_never_marks_graph_dirty(), test_escalated_paths_are_gitignore_escaped(), test_graph_status_is_read_only(), test_graphify_excludes_string_config_falls_back_to_default(), test_ledger_is_scoped_per_dest_root(), test_moved_result_marks_graph_dirty_via_callback() (+2 more)

### Community 17 - "GraphifyUpdater"
Cohesion: 0.09
Nodes (6): Amendment 2026-12-03 — automatic staleness checks, GraphifyUpdater, test_graph_status_reports_dirty_and_last_updated(), test_needs_update_false_when_graph_is_at_least_as_new_as_corpus(), test_needs_update_true_when_graph_missing(), test_graphify_updater_excludes_injection_files_before_extract()

### Community 19 - "test_fresh_filing_attempts_update_even_when_surrendered"
Cohesion: 0.13
Nodes (5): test_fresh_filing_attempts_update_even_when_surrendered(), slow_run(), test_stop_during_running_update_neither_joins_nor_raises(), test_update_now_single_flight(), slow_run()

### Community 20 - "detect_injection_in_image"
Cohesion: 0.24
Nodes (10): detect_injection_in_image(), _image_to_data_uri(), _render_text_image(), test_detect_injection_in_benign_invoice_image_has_no_false_positive(), test_detect_injection_in_color_channel_stealth_image(), test_detect_injection_in_high_contrast_image_and_pipeline_gate(), test_detect_injection_in_image_degrades_gracefully_without_tesseract(), test_detect_injection_in_stealth_low_contrast_image() (+2 more)

### Community 21 - "_StubLLMServer"
Cohesion: 0.22
Nodes (6): stub_llm_server(), _make(), _StubLLMServer, do_GET(), do_POST(), _send()

### Community 22 - "test_security.py"
Cohesion: 0.08
Nodes (18): test_chat_retries_once_without_response_format_on_http_400(), test_destination_symlink_escape_is_blocked(), test_detect_prompt_injection_avoids_benign_false_positives(), test_detect_prompt_injection_flags_attacks(), test_generate_prompt_frames_untrusted_data_with_random_nonces(), test_load_taxonomy_rejects_unsafe_folder_names(), test_parse_llm_json_response_sanitizes_and_bounds_fields(), test_pdf_extractor_caps_metadata_and_pages() (+10 more)

### Community 23 - "LlamaServerManager"
Cohesion: 0.12
Nodes (7): Task 1: LlamaServerManager context-size parameter, LlamaServerManager, test_llama_server_manager_ctx_is_configurable(), test_llama_server_manager_defaults_to_16k_context(), test_llama_server_manager_bad_binary_falls_back(), test_llama_server_manager_url_and_idle(), test_manager_pidfile_is_scoped_to_the_port()

### Community 24 - "test_taxonomy.py"
Cohesion: 0.07
Nodes (34): default_taxonomy(), load_taxonomy(), taxonomy_to_yaml(), test_all_paths_covers_roots_children_grandchildren_and_people(), test_all_paths_uses_custom_people(), test_cli_setup_noninteractive_generates_structure(), test_cli_sort_rejects_invalid_structure_file(), test_cli_sort_uses_configured_structure() (+26 more)

### Community 25 - "auto-file"
Cohesion: 0.11
Nodes (17): auto-file, CLI Usage, Design docs, Development & Testing, Document graph, Folder structure file, How it works, Installation (+9 more)

### Community 26 - ".mark_dirty"
Cohesion: 0.08
Nodes (10): test_deep_rescan_poll_surrenders_too(), test_mark_dirty_writes_marker_and_stop_cancels(), test_poll_backs_off_after_a_failed_update(), test_poll_marks_dirty_when_a_file_arrives_from_outside_the_watcher(), test_poll_surrenders_after_max_consecutive_failures(), test_update_now_nonzero_exit_keeps_marker(), test_update_now_passes_configured_excludes(), test_update_now_server_wont_start_keeps_marker() (+2 more)

### Community 27 - "_content"
Cohesion: 0.15
Nodes (7): _content(), test_deterministic_rich_generic_text_is_understood(), test_deterministic_scan_without_text_is_not_understood(), test_deterministic_specific_category_is_understood(), test_llama_server_unreachable_falls_back_to_deterministic(), test_neural_empty_output_is_not_understood(), test_understander_ondemand_spawn_failure_uses_deterministic_gate()

### Community 28 - "Any"
Cohesion: 0.24
Nodes (5): _expose_low_contrast_text(), extract_ocr_text_from_image(), _image_part_is_poisoned(), _is_uniform_image(), _run_tesseract()

### Community 29 - "Path"
Cohesion: 0.09
Nodes (6): resolve_destination(), route_destination(), first_entity(), sanitize_folder_name(), test_sanitize_folder_name_hardening(), test_sanitize_folder_name_rejects_dot_and_dotdot()

### Community 30 - "understander.py"
Cohesion: 0.09
Nodes (13): ResolvedDestination, sanitize_slug(), sanitize_untrusted_text(), _clean_json_string(), _extract_category_hint_from_text(), _extract_date_from_text(), _extract_entities_from_text(), _has_structured_json() (+5 more)

### Community 31 - "GemmaUnderstander"
Cohesion: 0.06
Nodes (16): GemmaUnderstander, test_understander_exposes_its_server_manager(), test_has_llm_routing_is_false_without_an_llm(), test_understander_callable_interface(), test_understander_custom_mock_response(), test_understander_deterministic_audio_metadata(), test_understander_deterministic_image_with_exif(), test_understander_deterministic_markdown_header_slug() (+8 more)

### Community 33 - "_load_transformer_model"
Cohesion: 0.22
Nodes (3): _load_transformer_model(), test_understander_model_loading_and_cuda_oom_fallback(), test_understander_model_loading_passes_local_files_only()

### Community 34 - "cli.py"
Cohesion: 0.09
Nodes (19): Decisions, config(), _default_llm_binary(), graph_status(), graph_update(), _graphify_updater_from_config(), _guess_mmproj(), _llm_settings() (+11 more)

### Community 35 - "status_dirties_graph"
Cohesion: 0.40
Nodes (4): status_dirties_graph(), test_status_dirties_graph_only_on_moved(), _on_processed(), test_pipeline_gates_prompt_injection_text_without_calling_llm()

### Community 36 - "PipelineResult"
Cohesion: 0.12
Nodes (4): PipelineResult, test_pipeline_audit_rollback_restores_files(), test_pipeline_batch_skips_do_not_move_placeholder(), test_pipeline_result_dataclass_coercion()

### Community 37 - "test_update_timer_fires_in_background_thread"
Cohesion: 0.10
Nodes (5): test_update_now_force_sets_graphify_force(), test_update_now_harden_prompts_false_uses_direct_server_url(), test_update_now_success_clears_marker_and_sets_env(), fake_run(), test_update_timer_fires_in_background_thread()

### Community 38 - "wrap_untrusted_block"
Cohesion: 0.25
Nodes (5): _harden_corpus_text(), neutralize_chat_tokens(), wrap_untrusted_block(), test_neutralize_chat_tokens_covers_major_formats(), test_wrap_untrusted_block_strips_spoofed_matching_tags()

### Community 39 - "_route"
Cohesion: 0.13
Nodes (9): _route(), test_route_with_llama_counts_as_in_flight_request(), test_route_with_llama_parses_fenced_json(), test_route_with_llama_parses_plain_json(), test_route_with_llama_prompt_advertises_dynamic_folders(), test_route_with_llama_prompt_lists_the_real_tree(), test_route_with_llama_reports_none_when_model_declines(), test_route_with_llama_uses_manager_url() (+1 more)

### Community 40 - "test_server_death_during_run_blocks_escalation"
Cohesion: 0.09
Nodes (10): _ledger_json(), _make_graph(), _stamped_manifest(), test_escalates_repeatedly_failing_files(), fake_run(), test_midrun_filing_is_not_escalated_off_one_failed_run(), test_needs_update_ignores_files_inside_graphify_out(), test_needs_update_true_when_a_file_is_newer_than_the_graph() (+2 more)

### Community 41 - ".stop"
Cohesion: 0.18
Nodes (7): Global Constraints, Graphify Document Graph Implementation Plan, Review Focus, Task 2: GraphifyUpdater core, Task 3: CLI commands `graph update` and `graph status`, Task 5: Docs, graph refresh, restart, end-to-end verification, test_watcher_boundary_checks_and_nested_target_root()

### Community 42 - "audit.py"
Cohesion: 0.19
Nodes (5): AuditError, RollbackCollisionError, RollbackError, RollbackMissingFileError, RollbackVerificationError

### Community 43 - "Design: Graphify document graph managed by auto-file"
Cohesion: 0.20
Nodes (9): Constraints, Decisions already made (by Aaron), Decisions made by the designer (Aaron can veto), Design: Graphify document graph managed by auto-file, Goals, Intent, Left to the builder, Non-goals (+1 more)

### Community 45 - "test_understander.py"
Cohesion: 0.07
Nodes (16): test_manager_kills_the_orphan_it_started(), test_manager_never_kills_a_foreign_pid_from_the_pidfile(), test_parse_conversational_wrapped_json(), test_parse_date_normalization_formats(), test_parse_empty_and_garbage_input_safety(), test_parse_entities_normalization(), test_parse_json_with_trailing_commas(), test_parse_llm_json_response_with_comments_before_brace_in_code_fence() (+8 more)

### Community 47 - "test_watch_passes_the_executor_server_manager_to_the_factory"
Cohesion: 0.11
Nodes (4): test_watch_command_wires_graph_updater_end_to_end(), fake_sleep(), test_watch_loop_polls_the_graph_updater(), test_watch_passes_the_executor_server_manager_to_the_factory()

### Community 50 - "_FakeResponse"
Cohesion: 0.22
Nodes (3): _FakeResponse, test_llama_server_generic_category_still_counts_as_understood(), test_llama_server_path_parses_understanding()

### Community 52 - "Config-Driven Folder Structure — Design (2026-10-18)"
Cohesion: 0.33
Nodes (5): Config-Driven Folder Structure — Design (2026-10-18), Intent, Personal deployment (Kirby), Watcher loop guard (directional), YAML schema

### Community 53 - "_failed_run"
Cohesion: 0.13
Nodes (5): _failed_run(), test_escalation_respects_a_global_cap(), test_ledger_is_private_and_written_atomically(), fake_run(), fake_run()

### Community 56 - "_write_fake_llama_server"
Cohesion: 0.20
Nodes (7): test_atexit_shutdown_spares_an_adopted_server(), test_atexit_shutdown_still_kills_a_server_we_spawned(), test_ensure_running_cold_path_still_kills_orphan(), test_idle_shutdown_spares_an_adopted_server(), test_llm_settings_server_honors_llm_ctx_config(), test_llm_settings_server_uses_16k_ctx_default(), _write_fake_llama_server()

### Community 58 - "_CapturingLLMServer"
Cohesion: 0.25
Nodes (3): capturing_server(), _make(), _CapturingLLMServer

### Community 59 - "test_router_scanned_document_files_by_filename"
Cohesion: 0.40
Nodes (3): test_router_insurance_letter_routes_to_insurance_child(), test_router_root_keywords_route_traffic(), test_router_scanned_document_files_by_filename()

### Community 60 - "harden_openai_chat_payload"
Cohesion: 0.43
Nodes (5): do_GET(), do_POST(), _forward(), _send_bytes(), harden_openai_chat_payload()

### Community 63 - "ensure_within_root"
Cohesion: 0.33
Nodes (3): ensure_within_root(), is_unsafe_source_path(), test_ensure_within_root_allows_nonexistent_subdirs()

## Knowledge Gaps
- **6 isolated node(s):** `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)`, `Graphify Project Rules`, `CLI Interface (typer/rich)` (+1 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 600 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `GraphifyUpdater` connect `GraphifyUpdater` to `test_escalation_requires_a_dispatch_signal_and_manifest`, `executor.py`, `cli.py`, `test_update_timer_fires_in_background_thread`, `test_server_death_during_run_blocks_escalation`, `Design: Graphify document graph managed by auto-file`, `test_watch_passes_the_executor_server_manager_to_the_factory`, `test_graphing.py`, `test_escalated_excludes_persist_across_restart`, `test_fresh_filing_attempts_update_even_when_surrendered`, `_failed_run`, `.mark_dirty`?**
  _High betweenness centrality (0.122) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `GraphifyUpdater` (e.g. with `Amendment 2026-12-03 — automatic staleness checks` and `Decisions made by the designer (Aaron can veto)`) actually correct?**
  _`GraphifyUpdater` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `auto_file`, `Detect Stage`, `Extract Stage (PDF/Image/Text/Audio/Fallback)` to the rest of the system?**
  _6 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AuditLedger` be split into smaller, more focused modules?**
  _Cohesion score 0.12292358803986711 - nodes in this community are weakly interconnected._
- **Why does `LlamaServerManager` connect `LlamaServerManager` to `.end_request`, `cli.py`, `executor.py`, `.shutdown`, `._owns_process`, `test_llama_server_manager_spawns_single_slot_by_default`, `.unavailable_reason`, `_route`, `.stop`, `._chat`, `test_understander.py`, `.ensure_running`, `GraphifyUpdater`, `_write_fake_llama_server`, `understander.py`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `AuditLedger` (e.g. with `test_audit_lifecycle_and_rollback()` and `test_context_manager_support()`) actually correct?**
  _`AuditLedger` has 44 INFERRED edges - model-reasoned connections that need verification._
- **Should `executor.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06034801925212884 - nodes in this community are weakly interconnected._