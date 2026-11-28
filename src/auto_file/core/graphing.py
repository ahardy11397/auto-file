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
from datetime import datetime
from pathlib import Path
from typing import Any

from auto_file.core.understander import LlamaServerManager

logger = logging.getLogger(__name__)

DIRTY_MARKER_NAME = "graph-dirty"
DEFAULT_STATE_DIR = Path.home() / ".local" / "state" / "auto-file"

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
    ) -> None:
        self.dest_root = Path(dest_root)
        self.server = server
        self.quiet_seconds = float(quiet_seconds)
        self._state_dir = Path(state_dir) if state_dir else DEFAULT_STATE_DIR
        self._marker = self._state_dir / DIRTY_MARKER_NAME
        self._timer: threading.Timer | None = None
        self._update_lock = threading.Lock()
        self._thread: threading.Thread | None = None

    # -- dirty tracking ------------------------------------------------------

    @property
    def dirty(self) -> bool:
        return self._marker.exists()

    def mark_dirty(self) -> None:
        """Flag the graph stale and (re)start the quiet-period timer."""
        self._marker.parent.mkdir(parents=True, exist_ok=True)
        self._marker.touch()
        if self._timer is not None:
            self._timer.cancel()
        self._timer = threading.Timer(self.quiet_seconds, self._timer_fired)
        self._timer.daemon = True
        self._timer.start()

    def _timer_fired(self) -> None:
        self._thread = threading.Thread(target=self.update_now, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Cancel the pending timer. A running update is left alone."""
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None

    # -- status ---------------------------------------------------------------

    def status(self) -> dict[str, Any]:
        graph_path = self.dest_root / "graphify-out" / "graph.json"
        last_updated: str | None = None
        if graph_path.is_file():
            last_updated = datetime.fromtimestamp(graph_path.stat().st_mtime).isoformat(
                timespec="seconds"
            )
        return {
            "dirty": self.dirty,
            "graph_path": str(graph_path),
            "last_updated": last_updated,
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
