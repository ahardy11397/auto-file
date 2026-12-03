"""Debounced graphify updates for the filed document corpus.

The watcher marks the document graph dirty every time a file is successfully
filed; after a quiet period a background thread runs ``graphify extract`` on
the destination root with the ``openai`` backend pointed at the same on-demand
llama.cpp Gemma server the sorter uses. Graph updates are best-effort: any
failure is logged and leaves the dirty marker in place for the next attempt —
nothing here may ever break filing.
"""

from __future__ import annotations

import logging
import os
import shutil
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

from auto_file.core.understander import LlamaServerManager

logger = logging.getLogger(__name__)

DIRTY_MARKER_NAME = "graph-dirty"
DEFAULT_STATE_DIR = Path.home() / ".local" / "state" / "auto-file"

# Never descend into these while looking for corpus files newer than the graph.
_IGNORED_DIRS = {"graphify-out", ".git", ".hg", ".svn", "node_modules", "__pycache__", ".opencode"}

# Dummy key for the llama.cpp server (it ignores Authorization, but the
# graphify openai backend raises when OPENAI_API_KEY is unset).
LOCAL_API_KEY = "local"
LOCAL_MODEL_NAME = "gemma"


def status_dirties_graph(status: str) -> bool:
    """True only for results that actually filed a document into the cabinet.

    duplicates, needs_review, and failed results add nothing to the corpus, so
    they never make the graph stale.
    """
    return status.strip().lower() == "moved"


class GraphifyUpdater:
    """Owns the dirty marker, the debounce timer, and the graphify subprocess.

    Single-flight by lock: a second ``update_now`` while one runs is a no-op.
    The quiet timer runs the update in a daemon thread so the timer never
    blocks; ``stop()`` cancels the pending timer and never touches a running
    update.
    """

    def __init__(
        self,
        dest_root: Path,
        server: LlamaServerManager | None,
        quiet_seconds: float = 600,
        state_dir: Path | None = None,
        retry_seconds: float = 900,
        rescan_seconds: float = 3600,
    ) -> None:
        self.dest_root = Path(dest_root)
        self.server = server
        self.quiet_seconds = float(quiet_seconds)
        self.retry_seconds = float(retry_seconds)
        self.rescan_seconds = float(rescan_seconds)
        self._state_dir = Path(state_dir) if state_dir else DEFAULT_STATE_DIR
        self._marker = self._state_dir / DIRTY_MARKER_NAME
        self._timer: threading.Timer | None = None
        self._update_lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._last_attempt = 0.0
        self._last_deep_scan = 0.0

    # -- dirty tracking ------------------------------------------------------

    @property
    def graph_path(self) -> Path:
        return self.dest_root / "graphify-out" / "graph.json"

    @property
    def dirty(self) -> bool:
        return self._marker.exists()

    def mark_dirty(self) -> bool:
        """Flag the graph stale and (re)start the quiet-period timer."""
        self._marker.parent.mkdir(parents=True, exist_ok=True)
        self._marker.touch()
        if self._timer is not None:
            self._timer.cancel()
        self._timer = threading.Timer(self.quiet_seconds, self._timer_fired)
        self._timer.daemon = True
        self._timer.start()
        return True

    def _timer_fired(self) -> None:
        self._timer = None
        self._thread = threading.Thread(target=self.update_now, daemon=True)
        self._thread.start()

    # -- staleness detection -------------------------------------------------

    def corpus_is_newer(self) -> bool:
        """True when any corpus file was modified after graph.json was written.

        Catches files added outside the watcher (manual drops, Drive sync,
        undo/redo, a stale marker lost with the state dir). Walks the corpus
        with scandir and stops at the first newer file; graphify's own output
        tree is skipped so a fresh build never self-dirties.
        """
        try:
            graph_mtime = self.graph_path.stat().st_mtime
        except OSError:
            return True
        stack = [self.dest_root]
        while stack:
            current = stack.pop()
            try:
                with os.scandir(current) as entries:
                    for entry in entries:
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                if entry.name not in _IGNORED_DIRS:
                                    stack.append(Path(entry.path))
                            elif entry.is_file(follow_symlinks=False):
                                if entry.stat(follow_symlinks=False).st_mtime > graph_mtime:
                                    return True
                        except OSError:
                            continue
            except OSError:
                continue
        return False

    def needs_update(self, deep: bool = True) -> bool:
        """True when the graph is missing, known-dirty, or older than the corpus."""
        if self.dirty:
            return True
        if not self.graph_path.is_file():
            return True
        if deep and self.corpus_is_newer():
            return True
        return False

    def poll(self, deep: bool | None = None) -> bool:
        """Cheap periodic check run by the watcher loop.

        Schedules an update when the graph is stale (respecting a retry backoff
        after a failed run) without ever stacking timers or racing a running
        update. ``deep`` forces/forbids the full corpus mtime scan; ``None``
        runs it at most every ``rescan_seconds``.
        """
        if self._update_lock.locked() or self._timer is not None:
            return False
        now = time.monotonic()
        if self.dirty:
            if now - self._last_attempt < self.retry_seconds:
                return False
            return self.mark_dirty()
        if deep is None:
            deep = now - self._last_deep_scan >= self.rescan_seconds
        if not deep:
            return False
        self._last_deep_scan = now
        if self.needs_update(deep=True):
            return self.mark_dirty()
        return False

    def schedule_if_stale(self) -> bool:
        """Startup hook: schedule a catch-up update when the graph is stale."""
        return self.mark_dirty() if self.needs_update() else False

    def stop(self) -> None:
        """Cancel the pending timer. A running update is left alone."""
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    # -- status ---------------------------------------------------------------

    def status(self, deep: bool = False) -> dict[str, Any]:
        last_updated: str | None = None
        if self.graph_path.is_file():
            last_updated = datetime.fromtimestamp(self.graph_path.stat().st_mtime).isoformat(
                timespec="seconds"
            )
        reason: str | None = None
        if self.dirty:
            reason = "dirty marker set (files filed since the last update)"
        elif not self.graph_path.is_file():
            reason = "graph file missing"
        elif deep and self.corpus_is_newer():
            reason = "corpus has files newer than the graph"
        return {
            "dirty": self.dirty,
            "graph_path": str(self.graph_path),
            "graph_exists": self.graph_path.is_file(),
            "last_updated": last_updated,
            "needs_update": reason is not None,
            "reason": reason,
        }

    # -- the update itself -----------------------------------------------------

    def update_now(self, force: bool = False) -> bool:
        """Run one graphify extract over the destination root.

        Returns True when the graph was updated (dirty marker cleared). Any
        failure — no server, no binary, nonzero exit, unexpected exception —
        is logged and returns False with the marker left in place.
        """
        if not self._update_lock.acquire(blocking=False):
            logger.info("Graph update already running; skipping")
            return False
        self._last_attempt = time.monotonic()
        try:
            return self._run_update_once(force=force)
        except Exception:
            logger.exception("Graph update failed unexpectedly; will retry on next trigger")
            return False
        finally:
            self._update_lock.release()

    def _run_update_once(self, force: bool) -> bool:
        if self.server is None:
            logger.warning(
                "Graph update skipped: no llama.cpp server configured (llm_backend/llm_model)"
            )
            return False
        if not self.server.ensure_running():
            logger.warning(
                "Graph update skipped: LLM server unavailable (%s)", self.server.unavailable_reason
            )
            return False
        graphify = shutil.which("graphify")
        if graphify is None:
            logger.warning("graphify CLI not found on PATH; graph not updated")
            return False

        env = dict(os.environ)
        # Hermes-style PYTHONPATH venvs break pydantic_core/openai inside the
        # graphify tool venv ("openai package is required" on every chunk).
        env.pop("PYTHONPATH", None)
        env["OPENAI_BASE_URL"] = f"{self.server.url}/v1"
        env["OPENAI_MODEL"] = LOCAL_MODEL_NAME
        env["OPENAI_API_KEY"] = LOCAL_API_KEY
        if force:
            env["GRAPHIFY_FORCE"] = "1"

        cmd = [
            graphify,
            "extract",
            str(self.dest_root),
            "--backend",
            "openai",
            "--max-concurrency",
            "1",
        ]
        logger.info("Running graph update: %s", " ".join(cmd))
        self.server.begin_request()
        try:
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        finally:
            # Held for the WHOLE subprocess: the idle shutdown can never kill
            # the server mid-update.
            self.server.end_request()

        tail = (result.stdout or "")[-2000:]
        if result.returncode != 0:
            logger.warning(
                "graphify extract exited %s; graph not updated\nstderr tail: %s\nstdout tail: %s",
                result.returncode,
                (result.stderr or "")[-2000:],
                tail,
            )
            return False
        logger.info("Graph update finished%s:\n%s", " (force rebuild)" if force else "", tail)
        self._marker.unlink(missing_ok=True)
        return True
