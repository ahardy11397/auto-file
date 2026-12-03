# Design: Graphify document graph managed by auto-file

Date: 2026-11-27
Status: approved by Aaron in chat (trigger timing + rebuild decisions)

## Intent

Every document auto-file sorts into the cabinet (/mnt/hdd/drive-cabinet) should
become part of a queryable knowledge graph, maintained automatically as part of
the filing pipeline. Aaron asks questions of his documents ("everything from the
insurance company", "all truck paperwork") with `graphify query/path/explain`
instead of hunting through folders.

## Goals

- New filed documents are added to the graph automatically, within minutes of a
  filing batch going quiet — no manual step.
- Semantic extraction runs on the LOCAL Gemma model via the existing on-demand
  llama.cpp server (LlamaServerManager, port 8082). Never the cloud. No API
  keys that cost money.
- Incremental: only new/changed documents hit the LLM (graphify's per-file
  semantic cache + manifest, already in drive-cabinet/graphify-out/cache).
- A manual command `auto-file graph update` does the same thing on demand.
- Graph update failures never affect filing. Filing is the product; the graph
  is a best-effort companion.

## Non-goals

- Not graphing the auto-file codebase — that graph (repo graphify-out/) already
  exists and stays as-is.
- Not vendoring graphify as a Python dependency. auto-file shells out to the
  installed `graphify` CLI (uv tool, package `graphifyy`).
- No per-file realtime graphing; debounced quiet-period updates only.

## Decisions already made (by Aaron)

1. Trigger: right after each filing batch, debounced ("within minutes").
2. The existing cabinet graph gets rebuilt once from scratch on the local
   model. (First reported as "0 edges" — wrong: it has 624 nodes / 334 edges.
   The rebuild stands anyway: the old run spent ~4.4M cloud tokens and the
   goal is a clean all-local graph.)

## Decisions made by the designer (Aaron can veto)

- **Mechanism**: run `graphify extract <dest>` (plain — the CLI appends
  `graphify-out/` to the root itself; passing `--out <dest>/graphify-out`
  would nest a second graphify-out and force a full re-extract) with
  `--backend openai --max-concurrency 1` and env `OPENAI_BASE_URL=http://127.0.0.1:8082/v1`,
  `OPENAI_MODEL=gemma`, `OPENAI_API_KEY=local` (llama-server ignores it;
  graphify raises on an empty key). The headless extract path is incremental
  when graph.json exists (cache/manifest, `incremental=True` in cli.py), and
  thin/failed docs stay unstamped and re-queue next run (graphify #933) —
  no auto-file-side retry logic needed. Version-sensitive: requires
  graphifyy >= 0.9.121 (installed: 0.9.121).
- **Server reuse**: the graph updater shares the same LlamaServerManager /
  port 8082 as the understander, so a graph update right after a filing batch
  reuses the already-warm server instead of a second 2.5-7 min model load. It
  must respect the same idle-shutdown and never kill in-flight requests.
  - **Context window**: LlamaServerManager currently spawns llama-server with
    `-c 4096`, but graphify's openai path requests up to 8192 completion
    tokens per call. The spawned context is raised to 8192 (via the existing
    `llama_server` config dict / a ctx parameter on LlamaServerManager).
    CPU KV cache at 8k is trivial; filing behavior is unaffected except a
    slightly larger resident server.
  - **In-flight protection**: the graph updater wraps the ENTIRE graphify
    subprocess in `begin_request()` / `end_request()` so the idle-shutdown
    can never kill the server mid-update. The manual `auto-file graph update`
    command runs in a separate process: it creates its own LlamaServerManager
    (cross-process adoption via pidfile + /proc cmdline check is verified)
    and likewise holds a request open for the subprocess duration.
- **Concurrency**: `--max-concurrency 1` — the CPU llama-server is
  single-slot; queuing 4 parallel calls only adds latency and timeout risk.
- **Debounce**: watcher marks the graph dirty after each successful filing
  and (re)starts a quiet timer (default 10 min, config `graphify.quiet_seconds`).
  "Successful filing" = result status `moved` only — duplicates, needs_review,
  and failed results add nothing to the cabinet, so they never dirty the graph.
  When the timer fires, one graph update runs covering everything filed since
  the last update, in a background thread of the watcher process. A pending
  update at watcher shutdown leaves the dirty marker; the next watcher start
  (or manual command) clears it.
- **Dirty marker**: `~/.local/state/auto-file/graph-dirty` (empty file,
  outside graphify's own files, readable by both the watcher and the manual
  command).
- **Config**: flat keys matching config.py's existing string-keyed convention:
  - `graphify_enabled` (default true)
  - `graphify_quiet_seconds` (default 600)
- **Module**: new `src/auto_file/core/graphing.py` with a `GraphifyUpdater`
  class (dirty marking, timer thread, subprocess run of the CLI with env, log
  capture to the journal via logger). CLI: `auto-file graph update` (manual
  run; safe to run while the watcher is active — the dirty marker plus the
  graphify manifest make this idempotent) and `auto-file graph status`
  (reports dirty-marker state and graph.json mtime as "last updated"; no
  fancier staleness definition).
- **Subprocess timeout**: none for the graphify run. It is a background
  thread in the watcher (not bound by foreground timeouts), and the one-time
  full rebuild of ~600 docs on a CPU llama-server legitimately runs for
  hours. Progress goes to the journal via logger.
- **One-time rebuild**: the first `graph update` run passes `--force`
  (GRAPHIFY_FORCE=1) to rebuild from scratch on the local model. Note: the
  existing graph is NOT edgeless as first thought — it has 624 nodes / 334
  edges — but it was extracted with ~4.4M cloud tokens, and the rebuild
  gives a clean all-local graph with aligned cache/manifest entries. The
  rebuild replaces graph.json, GRAPH_REPORT.md, and graph.html in
  drive-cabinet/graphify-out.
- **Vision**: Gemma's mmproj handles scans; graphify's openai backend sends
  images as base64 content (5 MB/image cap — larger scans are skipped by
  graphify itself and re-tried never; acceptable, they stay as text-only or
  thin nodes).

## Constraints

- Public repo: no real names in code, tests, or examples. The cabinet path and
  structure stay in the gitignored config.
- The watcher must be restarted after this ships (it loads code at start).
- Tests: `uv run pytest -q` must pass; graph updater tests mock the graphify
  binary and never touch the real model or network (same conftest pattern as
  the understander tests).

## Left to the builder

- Exact hook point in watcher.py (likely next to `_process_file_safe`'s
  success path / the `_on_file_processed` callback in cli.py watch()).
- Whether the updater thread lives in FolderWatcher or a separate object
  owned by the watch() command; keep sort() non-blocking either way (a manual
  `auto-file sort` should NOT trigger a graph update inline — it leaves the
  dirty marker for the watcher/next command).
- Subprocess timeout and log handling details.

## Amendment 2026-12-03 — automatic staleness checks

Aaron asked for two things after the first graph attempt stalled:

1. A complete graph of the cabinet as it stands, built once with FREE
   OpenRouter models (initial seed only; the graph is maintained locally
   afterwards). Run as a transient unit `graph-init-or` using the existing
   per-file semantic cache — no `GRAPHIFY_FORCE`, which would re-extract all
   14.7K files and never compound progress (the cause of the earlier restart
   loop).
2. auto-file must check whether the graph needs updating whenever it runs,
   not only when a filing happens.

Implemented in `GraphifyUpdater`:

- `corpus_is_newer()` — scandir walk of the destination, skipping
  `graphify-out/` and VCS/build dirs, comparing mtimes against `graph.json`.
  Catches files added outside the watcher (Drive sync, manual drops, undo).
- `needs_update()` — dirty marker, missing graph, or corpus newer than graph.
- `schedule_if_stale()` — called by the factory on every start (`watch`,
  `sort`, `graph update`, `graph status`), so a missing or stale graph
  schedules its own catch-up.
- `poll()` — called once per watcher-loop tick (0.5 s) but only does stat
  work; it deep-scans at most once per `rescan_seconds` (3600) and refuses to
  stack timers or race a running update. After a failed update it waits
  `retry_seconds` (900) before retrying, so a dead llama-server cannot turn
  into a tight retry loop.
- `sort` marks the graph dirty when it filed anything (a one-shot sort is a
  run too); the marker is picked up by the watcher or the next command.
- `update_now` drops `PYTHONPATH` from the subprocess env: Hermes-style
  PYTHONPATH venvs break graphify's own pydantic/openai imports.
- Deployment: the systemd user unit now declares
  `Environment=PATH=...:~/.local/bin:...` because systemd's default PATH does
  not include it, which made every update fail with "graphify CLI not found".

Non-goal unchanged: the watcher never runs an update inline with filing.
