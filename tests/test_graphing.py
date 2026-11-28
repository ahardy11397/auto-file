"""Tests for the graphify document-graph integration (GraphifyUpdater)."""

import json
import subprocess
import threading
import time
from pathlib import Path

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
