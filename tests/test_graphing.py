"""Tests for the graphify document-graph integration (GraphifyUpdater)."""

import json
import subprocess
import threading
import time
from pathlib import Path

from auto_file.cli import app
from auto_file.core.graphing import GraphifyUpdater, status_dirties_graph
from auto_file.core.understander import LlamaServerManager


def test_llama_server_manager_defaults_to_8k_context():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf")
    assert mgr.ctx == 8192


def test_llama_server_manager_ctx_is_configurable():
    mgr = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf", ctx=4096)
    assert mgr.ctx == 4096


def test_status_dirties_graph_only_on_moved():
    assert status_dirties_graph("moved") is True
    assert status_dirties_graph("moved".upper()) is True
    for s in ("duplicate_skipped", "needs_review", "failed", "preview", "", "moved_extra"):
        assert status_dirties_graph(s) is False


def test_mark_dirty_writes_marker_and_stop_cancels(tmp_path):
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


def test_update_timer_fires_in_background_thread(tmp_path, monkeypatch):
    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    called = threading.Event()

    def fake_run(cmd, env=None, **kwargs):
        called.set()
        return subprocess.CompletedProcess(cmd, 0, stdout="", stderr="")

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr("auto_file.core.graphing.subprocess.run", fake_run)
    (tmp_path / "graphify-out").mkdir()
    (tmp_path / "graphify-out" / "graph.json").write_text("{}")
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), quiet_seconds=0.2, state_dir=tmp_path)
    updater.mark_dirty()
    assert called.wait(timeout=10)
    deadline = time.time() + 5
    while updater.dirty and time.time() < deadline:
        time.sleep(0.1)
    updater.stop()
    assert not updater.dirty


def test_graph_status_command_reports(tmp_path):
    from typer.testing import CliRunner

    from auto_file.cli import app

    dest = tmp_path / "cabinet"
    (dest / "graphify-out").mkdir(parents=True)
    (dest / "graphify-out" / "graph.json").write_text("{}")
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest)}))
    result = CliRunner().invoke(app, ["graph", "status", "--config-file", str(cfg)])
    assert result.exit_code == 0
    assert "document graph" in result.output.lower()
    assert "last updated" in result.output.lower()


def test_graph_update_command_without_llm_config_fails_cleanly(tmp_path):
    from typer.testing import CliRunner

    from auto_file.cli import app

    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest), "llm_backend": "none"}))
    result = CliRunner().invoke(app, ["graph", "update", "--config-file", str(cfg)])
    assert result.exit_code == 1


def test_graphify_disabled_config_returns_no_updater(tmp_path):
    from auto_file.cli import _graphify_updater_from_config

    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(tmp_path / "c"), "graphify_enabled": False}))
    assert _graphify_updater_from_config(cfg) is None


def test_graphify_factory_schedules_catchup_for_leftover_marker(tmp_path):
    from auto_file.cli import _graphify_updater_from_config

    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest), "graphify_quiet_seconds": 3600}))
    (tmp_path / "state").mkdir()
    (tmp_path / "state" / "graph-dirty").touch()

    updater = _graphify_updater_from_config(cfg, dest, state_dir=tmp_path / "state")
    try:
        assert updater is not None
        assert updater.dirty
        assert updater.quiet_seconds == 3600
    finally:
        updater.stop()


def _wired_callback(updater):
    """The same wiring watch() installs: mark dirty only on real filings."""
    from auto_file.core.graphing import status_dirties_graph

    def _on_processed(res):
        try:
            if status_dirties_graph(res.status):
                updater.mark_dirty()
        except Exception:
            pass

    return _on_processed


def test_moved_result_marks_graph_dirty_via_callback(tmp_path):
    updater = GraphifyUpdater(dest_root=tmp_path / "cabinet", server=None, state_dir=tmp_path)
    from auto_file.core.executor import PipelineResult

    res = PipelineResult(
        status="moved",
        original_path=tmp_path / "inbox" / "alpha-note.txt",
        destination_path=tmp_path / "cabinet" / "alpha-note.txt",
        proposed_relative_path=Path("alpha-note.txt"),
        details={},
    )
    _wired_callback(updater)(res)
    assert updater.dirty
    updater.stop()


def test_duplicate_result_never_marks_graph_dirty(tmp_path):
    updater = GraphifyUpdater(dest_root=tmp_path / "cabinet", server=None, state_dir=tmp_path)
    from auto_file.core.executor import PipelineResult

    for status in ("duplicate_skipped", "needs_review", "failed", "preview"):
        res = PipelineResult(
            status=status,
            original_path=tmp_path / "inbox" / "alpha-note.txt",
            destination_path=tmp_path / "cabinet" / "alpha-note.txt",
            proposed_relative_path=Path("alpha-note.txt"),
            details={},
        )
        _wired_callback(updater)(res)
        assert not updater.dirty, status
    updater.stop()


def test_callback_swallows_updater_errors(tmp_path, monkeypatch):
    from auto_file.core.executor import PipelineResult

    updater = GraphifyUpdater(dest_root=tmp_path / "cabinet", server=None, state_dir=tmp_path)
    monkeypatch.setattr(updater, "mark_dirty", lambda: (_ for _ in ()).throw(RuntimeError("boom")))
    res = PipelineResult(
        status="moved",
        original_path=tmp_path / "inbox" / "alpha-note.txt",
        destination_path=tmp_path / "cabinet" / "alpha-note.txt",
        proposed_relative_path=Path("alpha-note.txt"),
        details={},
    )
    _wired_callback(updater)(res)  # must not raise into the filing path
    updater.stop()


def test_watch_command_wires_graph_updater_end_to_end(tmp_path, monkeypatch):
    """watch() must create the updater and mark dirty on moved results.

    Full wiring test: invokes the real watch() command with a stubbed
    FolderWatcher, calls the on_processed callback watch() installed, and
    asserts the dirty marker appears in the (patched) state dir.
    """
    from auto_file import cli as cli_mod
    from auto_file.core import graphing as graphing_mod
    from auto_file.core.executor import PipelineResult
    from typer.testing import CliRunner

    state_dir = tmp_path / "state"
    state_dir.mkdir()
    monkeypatch.setattr(graphing_mod, "DEFAULT_STATE_DIR", state_dir)

    captured = {}

    class FakeWatcher:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def start(self):
            pass

        def stop(self):
            pass

    monkeypatch.setattr(cli_mod, "FolderWatcher", FakeWatcher)

    real_sleep = cli_mod.time.sleep

    def fake_sleep(_seconds):
        # The watch loop sleeps forever; one tick is enough to verify wiring.
        real_sleep(0.01)
        raise KeyboardInterrupt

    monkeypatch.setattr(cli_mod.time, "sleep", fake_sleep)

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(
        json.dumps({"inbox": str(inbox), "dest": str(dest), "llm_backend": "none"})
    )
    result = CliRunner().invoke(app, ["watch", str(inbox), "--config-file", str(cfg)])
    assert result.exit_code == 0

    callback = captured["on_processed"]
    assert callback is not None

    moved = PipelineResult(
        status="moved",
        original_path=inbox / "alpha-note.txt",
        destination_path=dest / "alpha-note.txt",
        proposed_relative_path=Path("alpha-note.txt"),
        details={},
    )
    callback(moved)
    assert (state_dir / "graph-dirty").exists()

    # And a non-filing result must not dirty the graph.
    (state_dir / "graph-dirty").unlink()
    dup = PipelineResult(
        status="duplicate_skipped",
        original_path=inbox / "alpha-note.txt",
        destination_path=dest / "alpha-note.txt",
        proposed_relative_path=Path("alpha-note.txt"),
        details={},
    )
    callback(dup)
    assert not (state_dir / "graph-dirty").exists()


# -- server-instance sharing + atexit fixes (review findings 1 & 2) ----------


def _write_fake_llama_server(tmp_path):
    binary = tmp_path / "llama-server"
    binary.write_text(
        "#!/usr/bin/env python3\nimport time\ntime.sleep(300)\n", encoding="utf-8"
    )
    binary.chmod(0o755)
    model = tmp_path / "gemma-test.gguf"
    model.write_text("placeholder", encoding="utf-8")
    return binary, model


def test_understander_exposes_its_server_manager():
    from auto_file.core.understander import GemmaUnderstander

    u = GemmaUnderstander(
        mock=False,
        llama_server={
            "binary": "/usr/bin/llama-server",
            "model": "/tmp/x.gguf",
            "port": 8091,
        },
    )
    assert u.server_manager is u._server_mgr
    u2 = GemmaUnderstander(mock=True)
    assert u2.server_manager is None


def test_factory_uses_the_provided_server_instance(tmp_path):
    from auto_file.cli import _graphify_updater_from_config

    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(json.dumps({"dest": str(dest), "llm_backend": "none"}))
    provided = LlamaServerManager(binary="/usr/bin/llama-server", model="/tmp/x.gguf", port=8093)
    updater = _graphify_updater_from_config(cfg, dest, server=provided)
    assert updater is not None and updater.server is provided


def test_watch_passes_the_executor_server_manager_to_the_factory(tmp_path, monkeypatch):
    """The watcher must share ONE manager instance (finding 1 regression)."""
    from typer.testing import CliRunner

    from auto_file import cli as cli_mod

    real_factory = cli_mod._graphify_updater_from_config
    captured = {}

    def spy(config_file, dest=None, state_dir=None, server="__unset__"):
        captured["server"] = server
        return real_factory(config_file, dest, state_dir, server)

    monkeypatch.setattr(cli_mod, "_graphify_updater_from_config", spy)
    # Rebind the callback capture (the earlier e2e test already patched these;
    # monkeypatch scoping is per-test so set them up again here).
    captured_watcher = {}

    class FakeWatcher:
        def __init__(self, **kwargs):
            captured_watcher.update(kwargs)

        def start(self):
            pass

        def stop(self):
            pass

    monkeypatch.setattr(cli_mod, "FolderWatcher", FakeWatcher)
    real_sleep = cli_mod.time.sleep

    def fake_sleep(_seconds):
        real_sleep(0.01)
        raise KeyboardInterrupt

    monkeypatch.setattr(cli_mod.time, "sleep", fake_sleep)

    inbox = tmp_path / "inbox"
    inbox.mkdir()
    dest = tmp_path / "cabinet"
    dest.mkdir()
    cfg = tmp_path / "config.json"
    cfg.write_text(
        json.dumps(
            {
                "inbox": str(inbox),
                "dest": str(dest),
                "llm_backend": "llama.cpp",
                "llm_model": str(tmp_path / "gemma-test.gguf"),
                "llm_binary": str(tmp_path / "llama-server"),
                "llm_port": 8095,
            }
        )
    )
    (tmp_path / "llama-server").write_text("#!/bin/sh\n", encoding="utf-8")
    (tmp_path / "llama-server").chmod(0o755)
    (tmp_path / "gemma-test.gguf").write_text("placeholder", encoding="utf-8")

    result = CliRunner().invoke(app, ["watch", str(inbox), "--config-file", str(cfg)])
    assert result.exit_code == 0
    assert isinstance(captured["server"], LlamaServerManager)
    # Identity: the same instance the executor's understander holds.
    executor = captured_watcher["executor"]
    assert captured["server"] is executor.understander.server_manager


def test_atexit_shutdown_spares_an_adopted_server(tmp_path):
    """A CLI process that only adopted the watcher's server must not kill it at exit."""
    binary, model = _write_fake_llama_server(tmp_path)
    proc = subprocess.Popen([str(binary), "-m", str(model), "--port", "8096"])
    try:
        mgr = LlamaServerManager(binary=str(binary), model=str(model), port=8096)
        mgr._pidfile.parent.mkdir(parents=True, exist_ok=True)
        mgr._pidfile.write_text(str(proc.pid))
        # Wait out the two-stage exec (env -> python3) so the ownership check
        # reads a stable cmdline (same race _wait_for_execve guards in
        # test_understander.py).
        deadline = time.monotonic() + 10
        last = None
        while time.monotonic() < deadline:
            raw = Path(f"/proc/{proc.pid}/cmdline").read_bytes().replace(b"\0", b" ")
            if raw == last and b"llama-server" in raw and b"gemma-test.gguf" in raw:
                break
            last = raw
            time.sleep(0.05)
        assert mgr._proc is None  # adopted, never spawned
        mgr._atexit_shutdown()
        assert proc.poll() is None  # still alive
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait(timeout=5)
        mgr._clear_pidfile()


def test_atexit_shutdown_still_kills_a_server_we_spawned(tmp_path):
    binary, model = _write_fake_llama_server(tmp_path)
    mgr = LlamaServerManager(binary=str(binary), model=str(model), port=8097)
    proc = subprocess.Popen([str(binary), "-m", str(model), "--port", "8097"])
    mgr._proc = proc
    mgr._write_pidfile(proc.pid)
    try:
        mgr._atexit_shutdown()
        assert proc.wait(timeout=10) is not None
    finally:
        if proc.poll() is None:
            proc.kill()
        mgr._clear_pidfile()


def test_update_now_nonzero_exit_keeps_marker(tmp_path, monkeypatch):
    class FakeServer:
        url = "http://127.0.0.1:8082"
        def ensure_running(self): return True
        def begin_request(self): pass
        def end_request(self): pass

    monkeypatch.setattr("auto_file.core.graphing.shutil.which", lambda name: "/usr/local/bin/graphify")
    monkeypatch.setattr(
        "auto_file.core.graphing.subprocess.run",
        lambda cmd, env=None, **kw: subprocess.CompletedProcess(cmd, 3, stdout="", stderr="boom"),
    )
    updater = GraphifyUpdater(dest_root=tmp_path, server=FakeServer(), state_dir=tmp_path)
    updater.mark_dirty()
    assert updater.update_now() is False
    assert updater.dirty


def test_llama_server_manager_spawns_single_slot_by_default(tmp_path, monkeypatch):
    """graphify sends one request at a time; extra llama.cpp slots waste KV memory."""
    import subprocess as _subprocess

    from auto_file.core.understander import LlamaServerManager

    binary, model = _write_fake_llama_server(tmp_path)
    mgr = LlamaServerManager(binary=str(binary), model=str(model), port=8098, idle_seconds=0)

    seen = {}

    class FakeProc:
        pid = 424242
        returncode = None
        def poll(self):
            return 0  # pretends the server exits immediately: spawn returns False fast

    def fake_popen(cmd, **kwargs):
        seen["cmd"] = cmd
        return FakeProc()

    monkeypatch.setattr("auto_file.core.understander.subprocess.Popen", fake_popen)
    monkeypatch.setattr(mgr, "_healthy", lambda: False)
    monkeypatch.setattr(mgr, "_pidfile_pid", lambda: None)
    monkeypatch.setattr(mgr, "_write_pidfile", lambda pid: None)
    monkeypatch.setattr(mgr, "_stop_locked", lambda: None)

    mgr.ensure_running()
    assert "--parallel" in seen["cmd"]
    assert seen["cmd"][seen["cmd"].index("--parallel") + 1] == "1"
    assert mgr.parallel == 1
