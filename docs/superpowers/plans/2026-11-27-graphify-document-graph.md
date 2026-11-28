# Graphify Document Graph Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Newly filed documents are automatically added to a local graphify knowledge graph of the cabinet, with semantic extraction running on the same on-demand Gemma llama-server the sorter already uses.

**Architecture:** A new `GraphifyUpdater` owns a dirty marker and a debounced quiet timer; the watcher's `on_processed` callback marks the graph dirty on every successful filing, and when the timer fires the updater shells out to `graphify extract <dest> --backend openai` pointed at the shared llama-server (port 8082). A manual `auto-file graph update` runs the same path synchronously in its own process. Graph failures never touch filing.

**Tech Stack:** Python 3.12, uv, typer, pytest; external `graphify` CLI (graphifyy >= 0.9.121, uv tool install) with `--backend openai`.

**Spec:** `docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md`

## Global Constraints

- Python 3.12, repo /mnt/ssd/projects/auto-file, test with `uv run pytest -q` (set `-o pipefail` first; check the echoed exit code).
- Public GitHub repo: NO real names in any tracked file — synthetic placeholders only (Alpha, Bravo, Charlie, Delta, Echo). Config file is gitignored.
- graphify CLI version floor: graphifyy >= 0.9.121 (installed 0.9.121). `graphify extract <root>` writes to `<root>/graphify-out/` — never pass `--out <dest>/graphify-out`.
- llama-server port 8082, `OPENAI_API_KEY=local` dummy (graphify raises on empty), `OPENAI_BASE_URL=http://127.0.0.1:8082/v1`, `OPENAI_MODEL=gemma`.
- Graph update failures must never affect filing: no exception from graphing code may escape into the filing path.
- Commit on `testing`; run the full suite immediately before EVERY commit.
- After code changes: `graphify update .` (repo AGENTS.md rule) before committing.

## Review Focus

1. **A hung/slow graphify run must not block filing or spawn overlapping updates** — single-flight lock; a second `mark_dirty` while an update runs only re-arms the marker. Test in Task 2.
2. **`graphify` binary missing** — update logs a warning, keeps the dirty marker, returns False; no exception. Test in Task 2.
3. **LLM server unavailable** (backend `none`, binary/model file missing) — scheduled update keeps the marker and warns; manual `graph update` exits code 1 with a plain message. Tests in Tasks 2 and 3.
4. **Non-`moved` results never dirty the graph** (duplicate_skipped, needs_review, failed, preview). Test in Task 2.
5. **Watcher shutdown while an update thread is running** — `stop()` cancels the pending timer, never joins/kills the running update, and the dirty marker behavior stays consistent (cleared only on success). Test in Task 4.

---

### Task 1: LlamaServerManager context-size parameter

**Files:**
- Modify: `src/auto_file/core/understander.py` (class `LlamaServerManager`, `__init__` at ~line 559, spawn `cmd` at ~line 730-738)
- Test: `tests/test_graphing.py` (new file)

**Interfaces:**
- Consumes: nothing new.
- Produces: `LlamaServerManager(..., ctx: int = 8192)` — new keyword param, stored as `self.ctx`, used in the spawn command as `"-c", str(self.ctx)` replacing the hardcoded `"4096"`. Default changes 4096 → 8192 for ALL spawns (filing included) so a server spawned for filing can also serve graphify's larger completion requests.

- [ ] **Step 1: Write the failing test**

```python
# tests/test_graphing.py
from auto_file.core.understander import LlamaServerManager


def test_llama_server_manager_defaults_to_8k_context():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf")
    assert mgr.ctx == 8192


def test_llama_server_manager_ctx_is_configurable():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf", ctx=4096)
    assert mgr.ctx == 4096
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: FAIL with `TypeError: ... unexpected keyword argument 'ctx'` (first test) — the attribute does not exist yet.

- [ ] **Step 3: Implement the `ctx` parameter in `LlamaServerManager.__init__`**

Add `ctx: int = 8192` as the last keyword parameter (after `start_timeout`), store `self.ctx = int(ctx)`, and in `ensure_running()`'s `cmd` list replace the literal `"-c", "4096"` with `"-c", str(self.ctx)`.

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: PASS (both).

- [ ] **Step 5: Run the full suite and commit**

Run: `set -o pipefail; uv run pytest -q; echo EXIT=$?` — expect EXIT=0 (the existing suite has no assertion on the 4096 context; if one exists, update it to follow the new parameter, do not delete it).

```bash
git add tests/test_graphing.py src/auto_file/core/understander.py
git commit -m "feat: configurable llama-server context (default 8k) for graphify requests"
```

---

### Task 2: GraphifyUpdater core

**Files:**
- Create: `src/auto_file/core/graphing.py`
- Test: `tests/test_graphing.py` (extend)

**Interfaces:**
- Consumes: `LlamaServerManager` (`ensure_running() -> bool`, `begin_request() -> None`, `end_request() -> None`, `.url -> str`).
- Produces:
  - `status_dirties_graph(status: str) -> bool` — True only for `"moved"`.
  - `class GraphifyUpdater` with:
    - `__init__(self, dest_root: Path, server: LlamaServerManager | None, quiet_seconds: int = 600, state_dir: Path | None = None)` — `state_dir` defaults to `Path.home()/".local"/"state"/"auto-file"`; dirty marker file is `<state_dir>/graph-dirty`.
    - `dirty -> bool` (property; marker file exists)
    - `mark_dirty(self) -> None` — writes the marker, (re)starts a `threading.Timer(quiet_seconds, self._timer_fired)` stored as `self._timer` (cancel any prior one)
    - `status(self) -> dict[str, Any]` — `{"dirty": bool, "graph_path": str, "last_updated": str | None}` where `last_updated` is the ISO mtime of `<dest_root>/graphify-out/graph.json` or None
    - `update_now(self, force: bool = False) -> bool` — synchronous update run (used by the CLI and by the timer thread)
    - `stop(self) -> None` — cancels the pending timer only; never touches a running update

- [ ] **Step 1: Write the failing tests**

```python
def test_status_dirties_graph_only_on_moved():
    assert status_dirties_graph("moved") is True
    assert status_dirties_graph("moved".upper()) is True
    for s in ("duplicate_skipped", "needs_review", "failed", "preview", "", "moved_extra"):
        assert status_dirties_graph(s) is False


def test_mark_dirty_writes_marker_and_stop_cancels(tmp_path):
    calls = []
    updater = GraphifyUpdater(dest_root=tmp_path, server=None, quiet_seconds=3600, state_dir=tmp_path)
    updater.mark_dirty()
    assert (tmp_path / "graph-dirty").exists() and updater.dirty
    updater.stop()
    assert (tmp_path / "graph-dirty").exists()  # marker persists until a successful update


def test_update_now_without_server_keeps_marker(tmp_path):
    updater = GraphifyUpdater(dest_root=tmp_path, server=None, state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now() is False
    assert updater.dirty


def test_update_now_without_graphify_binary_keeps_marker(tmp_path, monkeypatch):
    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: None)
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now() is False
    assert updater.dirty


def test_update_now_success_clears_marker_and_sets_env(tmp_path, monkeypatch):
    seen = {}

    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): seen["begun"] = True
        def end_request(self): seen["ended"] = True

    def fake_run(cmd, env=None, **kwargs):
        seen["cmd"] = cmd
        seen["env"] = env
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr("auto_file.core.graphing.subprocess.run", fake_run)
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text("{}")

    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now() is True
    assert not updater.dirty
    assert seen["cmd"] == ["/usr/local/bin/graphify", "extract", str(tmp_path), "--backend", "openai", "--max-concurrency", "1"]
    assert seen["env"]["OPENAI_BASE_URL"] == "http://127.0.0.1:8082/v1"
    assert seen["env"]["OPENAI_MODEL"] == "gemma"
    assert seen["env"]["OPENAI_API_KEY"] == "local"
    assert seen["begun"] and seen["ended"]


def test_update_now_force_sets_graphify_force(tmp_path, monkeypatch):
    env_seen = {}

    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    def fake_run(cmd, env=None, **kwargs):
        env_seen.update(env or {})
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr("auto_file.core.graphing.subprocess.run", fake_run)
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now(force=True) is True
    assert env_seen.get("GRAPHIFY_FORCE") == "1"


def test_update_now_server_wont_start_keeps_marker(tmp_path):
    class DeadServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return False
        def begin_request(self): raise AssertionError("must not be called")
        def end_request(self): raise AssertionError("must not be called")

    updater = GraphifyUpdater(dest_root=tmp_path, server=DeadServer(), state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now() is False
    assert updater.dirty


def test_update_now_single_flight(tmp_path, monkeypatch):
    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    started = threading.Event()
    release = threading.Event()

    def slow_run(cmd, env=None, **kwargs):
        started.set()
        release.wait(timeout=5)
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr("auto_file.core.graphing.subprocess.run", slow_run)
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text("{}")
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()

    thread = threading.Thread(target=updater.update_now)
    thread.start()
    assert started.wait(timeout=5)
    assert updater.update_now() is False  # second call while running is a no-op, not an error
    release.set()
    thread.join(timeout=5)
    assert not updater.dirty


def test_stop_during_running_update_neither_joins_nor_raises(tmp_path, monkeypatch):
    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    started = threading.Event()
    release = threading.Event()

    def slow_run(cmd, env=None, **kwargs):
        started.set()
        release.wait(timeout=5)
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr("auto_file.core.graphing.subprocess.run", slow_run)
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text("{}")
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()
    thread = threading.Thread(target=updater.update_now)
    thread.start()
    assert started.wait(timeout=5)
    updater.stop()  # must cancel only the timer; running update keeps going
    updater.mark_dirty()  # re-arming while an update runs is safe
    release.set()
    thread.join(timeout=5)
    assert not updater.dirty


def test_graph_status_reports_dirty_and_last_updated(tmp_path):
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text("{}")
    updater = GraphifyUpdater(dest_root=tmp_path, server=None, state_dir=tmp_path)
    info = updater.status()
    assert info["dirty"] is False
    assert info["last_updated"] is not None
    assert info["graph_path"].endswith("graph.json")
    updater.mark_dirty()
    assert updater.status()["dirty"] is True
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: FAIL with `ModuleNotFoundError`/`ImportError` for `auto_file.core.graphing`.

- [ ] **Step 3: Implement `src/auto_file/core/graphing.py`**

Module layout:
- Module logger `logger = logging.getLogger(__name__)`; imports: `logging, shutil, subprocess, threading, time` plus `pathlib.Path`, `typing.Any`.
- `DIRTY_MARKER_NAME = "graph-dirty"`.
- `status_dirties_graph(status: str) -> bool`: `return status.strip().lower() == "moved"`.
- `GraphifyUpdater`:
  - `__init__` stores all params; `self._marker = state_dir / DIRTY_MARKER_NAME`; `self._timer: threading.Timer | None = None`; `self._update_lock = threading.Lock()`; `self._thread: threading.Thread | None = None`.
  - `dirty` property: `self._marker.exists()`.
  - `mark_dirty()`: `self._marker.parent.mkdir(parents=True, exist_ok=True)`; `self._marker.touch()`; cancel + recreate the timer with `quiet_seconds`.
  - `_timer_fired()`: run `self._thread = threading.Thread(target=self.update_now, daemon=True); self._thread.start()` — the timer must never block (timer threads are reused).
  - `update_now(force=False) -> bool`: non-blocking `self._update_lock.acquire(blocking=False)`; if it fails return False (single-flight). Body wrapped so ANY exception is caught, logged, and returns False (graph failures never propagate). Flow: (1) `if self.server is None: logger.warning(...); return False`. (2) `if not self.server.ensure_running(): logger.warning(...); return False`. (3) `graphify = shutil.which("graphify"); if graphify is None: logger.warning("graphify CLI not found on PATH; graph not updated"); return False`. (4) build `env = dict(os.environ)`, set `OPENAI_BASE_URL=f"{self.server.url}/v1"`, `OPENAI_MODEL="gemma"`, `OPENAI_API_KEY="local"`; `if force: env["GRAPHIFY_FORCE"] = "1"`. (5) `cmd = [graphify, "extract", str(self.dest_root), "--backend", "openai", "--max-concurrency", "1"]`. (6) `self.server.begin_request()`; in a `try:` run `subprocess.run(cmd, env=env, capture_output=True, text=True)` (NO timeout — a full CPU rebuild legitimately runs for hours) and log a tail of stdout/stderr at INFO/WARNING; `finally: self.server.end_request()`. (7) rc 0 → `self._marker.unlink(missing_ok=True)`, return True; else log and return False (marker stays).
  - `stop()`: cancel `self._timer` if set, set to None; do NOT join `self._thread`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: PASS (all, including Task 1's).

- [ ] **Step 5: Run the full suite and commit**

Run: `set -o pipefail; uv run pytest -q; echo EXIT=$?` — expect EXIT=0.

```bash
git add src/auto_file/core/graphing.py tests/test_graphing.py
git commit -m "feat: GraphifyUpdater — debounced local graphify updates for filed documents"
```

---

### Task 3: CLI commands `graph update` and `graph status`

**Files:**
- Modify: `src/auto_file/cli.py` (new typer sub-app near the other commands; helper `_graphify_updater_from_config`)
- Test: `tests/test_graphing.py` (extend)

**Interfaces:**
- Consumes: `GraphifyUpdater(dest_root, server, quiet_seconds, state_dir)` from Task 2; `_llm_settings(config_file) -> dict` with `["server"]` (dict with binary/model/mmproj/port/idle_seconds, or None) and `["backend"]`; `LlamaServerManager(**server_dict)`; `get_default_dest(config_file)`; `get_config_value(key, default, config_file)`.
- Produces:
  - `_graphify_updater_from_config(config_file: Path | None, dest: Path | None = None) -> GraphifyUpdater | None` in cli.py — returns None when `graphify_enabled` is falsy (default True) or dest resolves to nothing. When the resolved dest has a dirty marker already on disk, calls `mark_dirty()` so a pending update from a previous watcher session gets scheduled.
  - Typer sub-app: `graph_app = typer.Typer(help="Manage the document knowledge graph.")`; `app.add_typer(graph_app, name="graph")`; commands `graph update --force/--no-force` and `graph status`.

- [ ] **Step 1: Write the failing tests**

Use typer's `CliRunner` (see `tests/test_cli.py` for the existing pattern of building a runner and invoking with `--config-file` pointing at a tmp config JSON).

```python
def test_graph_status_command_reports(tmp_path):
    dest = tmp_path / "cabinet"
    (dest / "graphify-out").mkdir(parents=True)
    (dest / "graphify-out" / "graph.json").write_text("{}")
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest)}))
    result = runner.invoke(app, ["graph", "status", "--config-file", str(cfg)])
    assert result.exit_code == 0
    assert "dirty" in result.output.lower()


def test_graph_update_command_without_llm_config_fails_cleanly(tmp_path):
    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest), "llm_backend": "none"}))
    result = runner.invoke(app, ["graph", "update", "--config-file", str(cfg)])
    assert result.exit_code == 1


def test_graphify_disabled_config_returns_no_updater(tmp_path):
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(tmp_path / "c"), "graphify_enabled": False}))
    assert _graphify_updater_from_config(cfg) is None
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: FAIL — `graph` command unknown / `_graphify_updater_from_config` not defined.

- [ ] **Step 3: Implement the sub-app and factory in `cli.py`**

- Factory `_graphify_updater_from_config(config_file, dest=None)`: resolve `dest = dest or get_default_dest(config_file)`; return None if no dest. Read `graphify_enabled` (default True) and `graphify_quiet_seconds` (default 600) via `get_config_value`. Build `server`: `llm = _llm_settings(config_file)`; if `llm["server"]` is a dict, `server = LlamaServerManager(**llm["server"])`, else `server = None`. Construct the updater; if `updater.dirty` (leftover marker), call `updater.mark_dirty()` to schedule the catch-up. Return it.
- `graph status`: build the updater from config (None → print "Graphify disabled." and exit 0); print dirty state and `last_updated` in the existing `console.print` rich style.
- `graph update`: build updater; None → exit 1. If `updater.server is None`, print a plain error ("no LLM server configured — the graph needs the llama.cpp Gemma server") and exit 1. Otherwise run `updater.update_now(force=force)`; print success ("Graph updated: <graph_path>") or failure, exit 0/1 accordingly. This runs in the foreground of the CLI process — it is a deliberate manual command, hours-long is acceptable; say so in the command help.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: PASS (all).

- [ ] **Step 5: Run the full suite and commit**

Run: `set -o pipefail; uv run pytest -q; echo EXIT=$?` — expect EXIT=0.

```bash
git add src/auto_file/cli.py tests/test_graphing.py
git commit -m "feat: auto-file graph update/status commands"
```

---

### Task 4: Watcher integration

**Files:**
- Modify: `src/auto_file/cli.py` (`watch()`, lines ~714-791: factory call after executor creation, `_on_file_processed` hook at ~735, `finally` block at ~787)
- Test: `tests/test_graphing.py` (extend)

**Interfaces:**
- Consumes: `_graphify_updater_from_config(config_file, target_dest)`, `GraphifyUpdater.mark_dirty()`, `.stop()`, `status_dirties_graph(res.status)`.
- Produces: watcher behavior only — every `moved` result marks the graph dirty; the updater's quiet timer fires the update in a daemon thread; `watcher.stop()` + `updater.stop()` in the `finally`.

- [ ] **Step 1: Write the failing test**

The full watch() command needs an inbox/executor; test the wiring at the seam instead — `_on_file_processed` is a local closure, so pin the contract via a small integration test using `FolderWatcher` with a stub executor that returns a `moved` PipelineResult, asserting the updater's marker appears:

```python
def test_watcher_moved_result_marks_graph_dirty(tmp_path, monkeypatch):
    from auto_file.core.executor import PipelineResult
    from auto_file.core.watcher import FolderWatcher

    updater = GraphifyUpdater(dest_root=tmp_path / "cabinet", server=None, state_dir=tmp_path)

    class StubExecutor:
        def process_file(self, path, force=False, **kwargs):
            return PipelineResult(
                status="moved",
                original_path=path,
                destination_path=tmp_path / "cabinet" / path.name,
                proposed_relative_path=Path(path.name),
                details={},
            )
        def shutdown(self): pass

    seen = []
    watcher = FolderWatcher(
        inbox_dir=tmp_path / "inbox",
        executor=StubExecutor(),
        debounce_seconds=0.0,
        on_processed=lambda res: seen.append(res) or (
            updater.mark_dirty() if status_dirties_graph(res.status) else None
        ),
    )
    (tmp_path / "inbox").mkdir(exist_ok=True)
    (tmp_path / "inbox" / "alpha-note.txt").write_text("hello world note")
    watcher.start()
    deadline = time.time() + 10
    while not updater.dirty and time.time() < deadline:
        time.sleep(0.1)
    watcher.stop()
    updater.stop()
    assert updater.dirty
```

(If `FolderWatcher` needs more constructor args, match its real signature; the assertion that matters is: a `moved` result ends with `updater.dirty is True`, and the same wiring with `status="duplicate_skipped"` leaves it False — add that second case.)

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: the new test FAILS (the wiring does not exist yet — this test pins the contract the watch() edit must satisfy).

- [ ] **Step 3: Wire the updater into `watch()`**

In `src/auto_file/cli.py` `watch()`:
1. After `executor = FilePipelineExecutor(...)`: `graph_updater = _graphify_updater_from_config(config_file, target_dest)`.
2. At the top of `_on_file_processed`: `if graph_updater is not None and status_dirties_graph(res.status): graph_updater.mark_dirty()` (never let this raise into the callback — wrap in try/except Exception + logger.warning if the callback context allows exceptions to propagate; check how `_process_file_safe` handles callback errors and match it).
3. In the `finally` block, after `executor.shutdown()`: `if graph_updater is not None: graph_updater.stop()`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/test_graphing.py -v`
Expected: PASS (all).

- [ ] **Step 5: Run the full suite and commit**

Run: `set -o pipefail; uv run pytest -q; echo EXIT=$?` — expect EXIT=0.

```bash
git add src/auto_file/cli.py tests/test_graphing.py
git commit -m "feat: watcher marks the document graph dirty after each filing"
```

---

### Task 5: Docs, graph refresh, restart, end-to-end verification

**Files:**
- Modify: `README.md` (short "Document graph" section: what it is, `auto-file graph update|status`, that queries run with `graphify query "..." ` from the cabinet)
- Modify: `docs/superpowers/specs/2026-11-27-graphify-document-graph-design.md` only if reality forced a deviation

- [ ] **Step 1: Add the README section** (no real names; mention the graph lives in `<dest>/graphify-out` and updates ~10 min after filings go quiet).

- [ ] **Step 2: Run the full suite, then `graphify update .`** — both clean.

- [ ] **Step 3: Commit docs**

```bash
git add README.md
git commit -m "docs: document the graphify document-graph integration"
```

- [ ] **Step 4: Restart the watcher and verify live**

```bash
systemctl --user restart auto-file-watch.service
systemctl --user status auto-file-watch.service --no-pager
```

Then the real end-to-end run (manual, kicks the one-time rebuild): `auto-file graph update --force`. Expect hours on CPU — run it detached (nohup or a background terminal), then verify `graph.json` mtime, node/link counts, and that `graphify query "what documents exist about insurance"` from the cabinet returns an answer. Finally drop one test file in the Inbox, confirm it files AND the dirty marker appears, then `auto-file undo --last` and delete the test file (per auto-file-ops workflow).

- [ ] **Step 5: Push**

```bash
git push origin testing:main && git push origin testing
```
