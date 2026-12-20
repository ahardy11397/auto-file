"""Debounced graphify updates for the filed document corpus.

The watcher marks the document graph dirty every time a file is successfully
filed; after a quiet period a background thread runs ``graphify extract`` on
the destination root with the ``openai`` backend pointed at the same on-demand
llama.cpp Gemma server the sorter uses. Graph updates are best-effort: any
failure is logged and leaves the dirty marker in place for the next attempt —
nothing here may ever break filing.
"""

from __future__ import annotations

import fnmatch
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import os
import re
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

from auto_file.core.detector import detect_file_metadata
from auto_file.core.extractors.pdf import PDFExtractor
from auto_file.core.security import (
    detect_injection_in_content,
    detect_injection_in_image,
    detect_prompt_injection,
    harden_openai_chat_payload,
)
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

# Extensions graphify extracts via the semantic (LLM) pass — the union of its
# document/paper/image/office/video detection sets. These are the files whose
# semantic-extraction failure leaves them unstamped in the manifest (the AST
# code stage can also leave files pending, but those runs exit 0 and write
# outputs, so they never hit the failure ledger).
_SEMANTIC_EXTS = frozenset(
    {
        ".md", ".mdx", ".qmd", ".skill", ".txt", ".rst", ".html", ".j2", ".jinja",
        ".jinja2", ".tpl", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
        ".docx", ".xlsx", ".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v", ".mp3",
        ".wav", ".m4a", ".ogg",
    }
)

_TEXT_SCAN_EXTS = frozenset(
    {
        ".md", ".mdx", ".qmd", ".skill", ".txt", ".rst", ".html", ".j2", ".jinja",
        ".jinja2", ".tpl",
    }
)

_IMAGE_SCAN_EXTS = frozenset({".png", ".jpg", ".jpeg", ".gif", ".webp"})
_MAX_PROXY_BODY_BYTES = 64 * 1024 * 1024  # 64 MB


class _GraphifyPromptProxy:
    """Ephemeral localhost OpenAI-compatible proxy that hardens graphify requests.

    Intercepts ``/v1/chat/completions`` requests on ``127.0.0.1:<ephemeral>``,
    applies ``harden_openai_chat_payload`` (system prompt reinforcement,
    Gemma/Unicode smuggling neutralization without stripping ZWSP, randomized
    ``<untrusted_corpus_*>`` framing, and OCR filtering of poisoned images),
    and forwards requests to the local llama-server.
    """

    def __init__(self, upstream_url: str, *, ocr_images: bool = True) -> None:
        self.upstream_url = upstream_url.rstrip("/")
        self.ocr_images = ocr_images
        self.requests_hardened = 0
        self.blocked_images = 0
        self._stats_lock = threading.Lock()
        proxy = self

        class Handler(BaseHTTPRequestHandler):
            def _send_bytes(self, status: int, data: bytes, content_type: str = "application/json") -> None:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def _forward(self, method: str, body: bytes | None = None) -> None:
                headers: dict[str, str] = {}
                auth = self.headers.get("Authorization")
                if auth:
                    headers["Authorization"] = auth
                ctype = self.headers.get("Content-Type")
                if ctype:
                    headers["Content-Type"] = ctype
                req = urllib.request.Request(
                    f"{proxy.upstream_url}{self.path}",
                    data=body,
                    headers=headers,
                    method=method,
                )
                try:
                    with urllib.request.urlopen(req, timeout=600) as resp:
                        resp_body = resp.read()
                        resp_ctype = resp.headers.get("Content-Type", "application/json")
                        self._send_bytes(resp.status, resp_body, resp_ctype)
                except urllib.error.HTTPError as exc:
                    err_body = exc.read()
                    err_ctype = exc.headers.get("Content-Type", "application/json") if exc.headers else "application/json"
                    self._send_bytes(exc.code, err_body, err_ctype)
                except Exception as exc:
                    payload = json.dumps({"error": f"upstream unreachable: {exc}"}).encode("utf-8")
                    self._send_bytes(502, payload)

            def do_GET(self) -> None:
                self._forward("GET")

            def do_POST(self) -> None:
                raw_len = self.headers.get("Content-Length")
                try:
                    content_len = int(raw_len or 0)
                except ValueError:
                    self._send_bytes(400, b'{"error": "invalid Content-Length"}')
                    return
                if content_len < 0 or content_len > _MAX_PROXY_BODY_BYTES:
                    self._send_bytes(413, b'{"error": "request body too large"}')
                    return
                raw_body = self.rfile.read(content_len) if content_len > 0 else b""
                if self.path.rstrip("/").endswith("/chat/completions"):
                    try:
                        parsed = json.loads(raw_body.decode("utf-8"))
                    except (UnicodeDecodeError, ValueError):
                        parsed = None
                    if isinstance(parsed, dict):
                        hardened, blocked = harden_openai_chat_payload(
                            parsed, ocr_images=proxy.ocr_images
                        )
                        with proxy._stats_lock:
                            proxy.requests_hardened += 1
                            proxy.blocked_images += blocked
                        raw_body = json.dumps(hardened).encode("utf-8")
                self._forward("POST", raw_body)

            def log_message(self, format: str, *args: Any) -> None:
                logger.debug("graphify-proxy: " + format, *args)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self._server.server_address[1]}"
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    def __enter__(self) -> "_GraphifyPromptProxy":
        self._thread.start()
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)

# graphify reports files it dispatched but got nothing back for, e.g.
# "[graphify] WARNING: 12/40 dispatched file(s) produced no nodes ...". That
# count is the proof the semantic stage actually ran and failed on real work;
# without it, a run that crashed during detection looks identical to one whose
# files genuinely cannot be extracted.
_DISPATCHED_EMPTY_RE = re.compile(r"(\d+)/\d+ dispatched file\(s\) produced no nodes")

# Default per-run excludes. The cabinet's giant SMS-export XMLs (one is 10 GB)
# overflow the model context — and their size makes reading them an OOM risk —
# so they can never produce graph nodes. Override with the `graphify_excludes`
# config key; set it to [] to disable pattern excludes entirely.
DEFAULT_EXCLUDES: tuple[str, ...] = ("*.xml",)

FAILURE_LEDGER_NAME = "graph-failures.json"
DEFAULT_MAX_CONSECUTIVE_FAILURES = 3
# Escalation adds exact-path --exclude args to the graphify command line; the
# per-run batch cap bounds a single round, the global cap bounds the list
# forever (argv must stay well under ARG_MAX, and every entry is one more
# file the graph will never see).
MAX_ESCALATION_BATCH = 500
MAX_ESCALATED_TOTAL = 2000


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
        excludes: Iterable[str] | None = None,
        max_consecutive_failures: int = DEFAULT_MAX_CONSECUTIVE_FAILURES,
        harden_prompts: bool = True,
    ) -> None:
        self.dest_root = Path(dest_root)
        self.server = server
        self.quiet_seconds = float(quiet_seconds)
        self.retry_seconds = float(retry_seconds)
        self.rescan_seconds = float(rescan_seconds)
        self.harden_prompts = bool(harden_prompts)
        # gitignore-style patterns passed as --exclude on every extract run.
        self.excludes = [str(p) for p in excludes] if excludes is not None else list(DEFAULT_EXCLUDES)
        self.max_consecutive_failures = int(max_consecutive_failures)
        self._state_dir = Path(state_dir) if state_dir else DEFAULT_STATE_DIR
        self._marker = self._state_dir / DIRTY_MARKER_NAME
        # Ledger scoped per dest root: two cabinets sharing the default state
        # dir must never apply each other's escalated excludes.
        dest_digest = hashlib.sha1(str(self.dest_root).encode("utf-8")).hexdigest()[:8]
        self._ledger_path = self._state_dir / f"graph-failures-{dest_digest}.json"
        self._consecutive_failures = 0
        self._escalated: list[str] = []
        self._injection_excluded: dict[str, float] = {}
        self._surrender_logged = False
        self._last_unstamped: list[str] | None = None
        self._attempt_start = 0.0
        self._load_ledger()
        self._timer: threading.Timer | None = None
        self._update_lock = threading.Lock()
        self._thread: threading.Thread | None = None
        self._last_attempt = 0.0
        self._last_deep_scan = 0.0

    # -- dirty tracking ------------------------------------------------------

    @property
    def consecutive_failures(self) -> int:
        """Consecutive failed update attempts (persisted across restarts)."""
        return self._consecutive_failures

    @property
    def graph_path(self) -> Path:
        return self.dest_root / "graphify-out" / "graph.json"

    @property
    def dirty(self) -> bool:
        return self._marker.exists()

    def mark_dirty(self) -> bool:
        """Flag the graph stale and (re)start the quiet-period timer.

        Called by the watcher whenever a document is actually filed, so it
        re-arms updates even after the retry cap surrendered — a real filing
        always earns one fresh attempt.
        """
        self._marker.parent.mkdir(parents=True, exist_ok=True)
        self._marker.touch()
        self._surrender_logged = False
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
            if self._consecutive_failures >= self.max_consecutive_failures:
                # The retry cap: after this many failed runs the periodic
                # poll stops re-arming every retry_seconds — the same doomed
                # files would just be re-attempted forever. A real filing
                # (mark_dirty), a daemon restart's catch-up check, and
                # `auto-file graph update` each still earn one attempt.
                if not self._surrender_logged:
                    logger.warning(
                        "graph update failed %s consecutive time(s); not retrying "
                        "automatically until new files are filed (run 'auto-file "
                        "graph update' to retry now)",
                        self._consecutive_failures,
                    )
                    self._surrender_logged = True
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
            "consecutive_failures": self._consecutive_failures,
            "excluded_files": len(self._escalated),
            "injection_excluded_files": len(self._injection_excluded),
        }

    # -- failure ledger -------------------------------------------------------

    def _load_ledger(self) -> None:
        """Restore failure state (counter + escalated excludes) across restarts.

        A corrupt or hand-edited ledger degrades to clean state field by
        field — it must never take down updater construction (and with it
        every CLI entry), which is the whole point of the best-effort design.
        """
        try:
            data = json.loads(self._ledger_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError, OverflowError, RecursionError):
            return
        if not isinstance(data, dict):
            return
        counter = data.get("consecutive_failures")
        if isinstance(counter, int) and not isinstance(counter, bool) and counter >= 0:
            self._consecutive_failures = counter
        escalated = data.get("escalated")
        if isinstance(escalated, list):
            self._escalated = [str(p) for p in escalated if isinstance(p, str) and p][
                :MAX_ESCALATED_TOTAL
            ]
        unstamped = data.get("last_unstamped")
        if isinstance(unstamped, list):
            self._last_unstamped = [str(p) for p in unstamped if isinstance(p, str) and p]
        injection = data.get("injection_excluded")
        if isinstance(injection, dict):
            self._injection_excluded = {
                str(path): float(mtime)
                for path, mtime in injection.items()
                if isinstance(path, str)
                and path
                and isinstance(mtime, (int, float))
                and not isinstance(mtime, bool)
            }

    def _save_ledger(self, last_unstamped: list[str] | None) -> None:
        if last_unstamped is not None:
            self._last_unstamped = list(last_unstamped)
        try:
            # 0700 dir + 0600 file: the ledger inventories cabinet document
            # names (legal/medical/financial), so it stays private. Written
            # atomically (tmp + rename) so a crash mid-write can never revert
            # the ledger to "no failures" — that would fail-open into
            # re-attempting doomed files.
            self._ledger_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            payload = json.dumps(
                {
                    "consecutive_failures": self._consecutive_failures,
                    "escalated": self._escalated,
                    "injection_excluded": self._injection_excluded,
                    "last_unstamped": last_unstamped,
                },
                indent=2,
                ensure_ascii=False,
            )
            tmp = self._ledger_path.with_suffix(".json.tmp")
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            try:
                os.fchmod(fd, 0o600)
                os.write(fd, payload.encode("utf-8"))
            finally:
                os.close(fd)
            os.replace(tmp, self._ledger_path)
            os.chmod(self._ledger_path.parent, 0o700)
        except OSError:
            logger.warning("could not write %s; failure tracking won't survive restarts", self._ledger_path)

    def _unstamped_semantic_files(self, attempt_start: float) -> list[str]:
        """Semantic corpus files (relative paths) that extraction never stamped.

        The manifest lists only files that produced extraction output, so a
        semantic file absent from it either failed or was never attempted.
        Files excluded by pattern or by a previous escalation can never be
        stamped and are filtered out, as are files that arrived mid-run (their
        mtime is newer than the attempt's start — they belong to the next run).
        """
        manifest_path = self.dest_root / "graphify-out" / "manifest.json"
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(manifest, dict) or not manifest:
            return []
        patterns = list(self.excludes) + list(self._escalated) + list(self._injection_excluded)
        # Compile the pattern list once (fnmatch.translate -> one alternation):
        # testing every semantic file against every pattern one fnmatch at a
        # time is O(files x patterns) with a 256-entry regex cache that
        # thrashes on big corpora.
        combined = (
            re.compile("|".join(f"(?:{fnmatch.translate(p)})" for p in patterns))
            if patterns
            else None
        )
        unstamped: list[str] = []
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
                                rel = entry.path[len(str(self.dest_root)) + 1 :]
                                if os.path.splitext(entry.name)[1].lower() not in _SEMANTIC_EXTS:
                                    continue
                                if rel in manifest and manifest[rel].get("semantic_hash"):
                                    continue
                                if combined is not None and combined.match(rel):
                                    continue
                                if entry.stat(follow_symlinks=False).st_mtime > attempt_start:
                                    continue
                                unstamped.append(rel)
                        except OSError:
                            continue
            except OSError:
                continue
        return sorted(unstamped)

    @staticmethod
    def _gitignore_escape(rel_path: str) -> str:
        """Escape one relative path so graphify's gitignore engine treats it
        as a literal path, not pattern syntax: a leading ``#`` would parse as
        a comment (exclude silently dropped -> the failure loop never
        converges), a leading ``!`` as negation (re-including files the
        pattern excludes removed), and glob metachars would over-match
        collateral files."""
        escaped = rel_path.replace("\\", "\\\\")
        for ch in ("*", "?", "["):
            escaped = escaped.replace(ch, "\\" + ch)
        if escaped.startswith("!"):
            escaped = "\\!" + escaped[1:]
        elif escaped.startswith("#"):
            escaped = "\\#" + escaped[1:]
        return escaped

    @staticmethod
    def _dispatched_empty_count(result: subprocess.CompletedProcess) -> int:
        """Files graphify dispatched but got nothing back for (semantic stage ran)."""
        text = f"{result.stderr or ''}\n{result.stdout or ''}"
        return sum(int(m) for m in _DISPATCHED_EMPTY_RE.findall(text))

    def _record_failure(
        self,
        result: subprocess.CompletedProcess,
        infrastructure_failure: bool = False,
        count_failure: bool = True,
    ) -> None:
        if count_failure:
            self._consecutive_failures += 1
        # Cut the snapshot at the attempt's start, not the record time: files
        # that arrived while the failed run was executing were never attempted
        # by it and belong to the next run (the docstring contract).
        snapshot = self._unstamped_semantic_files(self._attempt_start or time.time())
        previous = self._last_unstamped
        if (
            self._consecutive_failures >= self.max_consecutive_failures
            and previous is not None
            and not infrastructure_failure
            and self._dispatched_empty_count(result) > 0
        ):
            repeated = sorted((set(previous) & set(snapshot)) - set(self._escalated))
            budget = max(0, MAX_ESCALATED_TOTAL - len(self._escalated))
            batch = repeated[: min(MAX_ESCALATION_BATCH, budget)]
            if batch:
                self._escalated.extend(batch)
                logger.warning(
                    "graph update kept failing on the same files; excluded %d "
                    "repeatedly-failing file(s) from future updates (e.g. %s). "
                    "Remove entries from %s to retry them.",
                    len(batch),
                    ", ".join(batch[:3]),
                    self._ledger_path,
                )
        self._save_ledger(snapshot)

    def _record_success(self) -> None:
        self._consecutive_failures = 0
        self._surrender_logged = False
        if self._escalated:
            logger.info(
                "graph update succeeded; %d unextractable file(s) remain excluded "
                "(ledger: %s)",
                len(self._escalated),
                self._ledger_path,
            )
        self._save_ledger([])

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

    def _scan_corpus_for_injections(self, force: bool = False) -> list[str]:
        """Scan un-stamped/modified semantic corpus files for prompt injection.

        Returns sorted relative paths to pass as ``--exclude`` to graphify so
        poisoned documents (text, PDF, metadata, filename, or image OCR) never
        enter the knowledge-graph extraction prompt.
        """
        manifest_path = self.dest_root / "graphify-out" / "manifest.json"
        manifest: dict[str, Any] = {}
        manifest_mtime = 0.0
        try:
            manifest_mtime = manifest_path.stat().st_mtime
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                manifest = loaded
        except (OSError, ValueError):
            manifest = {}

        patterns = list(self.excludes) + list(self._escalated)
        combined = (
            re.compile("|".join(f"(?:{fnmatch.translate(p)})" for p in patterns))
            if patterns
            else None
        )

        flagged: dict[str, float] = {}
        cleared: set[str] = set()
        root_prefix_len = len(str(self.dest_root)) + 1
        stack = [self.dest_root]
        while stack and len(flagged) < MAX_ESCALATED_TOTAL:
            current = stack.pop()
            try:
                with os.scandir(current) as entries:
                    for entry in entries:
                        if len(flagged) >= MAX_ESCALATED_TOTAL:
                            break
                        try:
                            if entry.is_dir(follow_symlinks=False):
                                if entry.name not in _IGNORED_DIRS:
                                    stack.append(Path(entry.path))
                                continue
                            if not entry.is_file(follow_symlinks=False):
                                continue
                            ext = os.path.splitext(entry.name)[1].lower()
                            if ext not in _SEMANTIC_EXTS:
                                continue
                            rel = entry.path[root_prefix_len:]
                            if combined is not None and combined.match(rel):
                                continue
                            entry_mtime = entry.stat(follow_symlinks=False).st_mtime
                            if (
                                not force
                                and rel in manifest
                                and isinstance(manifest[rel], dict)
                                and manifest[rel].get("semantic_hash")
                                and entry_mtime <= manifest_mtime
                            ):
                                continue
                            # Ledger persistence: a file already flagged with an
                            # unchanged mtime is skipped (no repeated PDF render
                            # + OCR on every update). A changed mtime re-opens
                            # it for scanning.
                            recorded = self._injection_excluded.get(rel)
                            if not force and recorded is not None and entry_mtime <= recorded:
                                continue

                            signals: list[str] = list(detect_prompt_injection(rel))
                            if not signals:
                                if ext in _TEXT_SCAN_EXTS:
                                    with open(entry.path, "rb") as fh:
                                        raw_text = fh.read(32768).decode("utf-8", errors="replace")
                                    signals = detect_prompt_injection(raw_text)
                                elif ext == ".pdf":
                                    meta = detect_file_metadata(Path(entry.path))
                                    extracted = PDFExtractor().extract(meta)
                                    signals = detect_injection_in_content(
                                        extracted, filename_hint=entry.name, ocr_images=True
                                    )
                                elif ext in _IMAGE_SCAN_EXTS:
                                    try:
                                        from PIL import Image

                                        with Image.open(entry.path) as img:
                                            img.load()
                                            signals = detect_injection_in_image(img)
                                    except Exception:
                                        # Fail closed: an image we cannot decode or
                                        # screen is treated as suspicious instead of
                                        # being silently forwarded to the LLM.
                                        signals = ["image_scan_failed"]

                            if signals:
                                flagged[rel] = entry_mtime
                            elif rel in self._injection_excluded:
                                cleared.add(rel)
                        except OSError:
                            continue
                        except Exception:
                            logger.debug("Injection scan skipped %s due to read error", entry.path, exc_info=True)
            except OSError:
                continue

        if len(flagged) >= MAX_ESCALATED_TOTAL:
            logger.warning(
                "Injection scan hit the %d-file cap; remaining corpus files were "
                "not scanned this run (raise MAX_ESCALATED_TOTAL or narrow the corpus)",
                MAX_ESCALATED_TOTAL,
            )

        # Persist: keep prior flags (unless force rebuilds from scratch), add
        # new ones, and drop files that re-scanned clean after modification.
        merged = {} if force else dict(self._injection_excluded)
        merged.update(flagged)
        for path in cleared:
            merged.pop(path, None)
        self._injection_excluded = merged
        # Persist immediately: the exclusion must survive a restart and every
        # update run, independent of the extract result that follows.
        self._save_ledger(None)
        return sorted(merged)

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

        self._injection_excluded = self._scan_corpus_for_injections(force=force)
        if self._injection_excluded:
            logger.warning(
                "graph update excluded %d file(s) due to suspected prompt injection (e.g. %s)",
                len(self._injection_excluded),
                ", ".join(list(self._injection_excluded)[:3]),
            )

        env = dict(os.environ)
        # Hermes-style PYTHONPATH venvs break pydantic_core/openai inside the
        # graphify tool venv ("openai package is required" on every chunk).
        env.pop("PYTHONPATH", None)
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
        # Pattern excludes first (*.xml etc.), then exact paths escalated after
        # repeated extraction failures or flagged for prompt injection (escaped
        # so graphify's gitignore engine treats them as literal paths, not
        # pattern syntax). graphify persists CLI excludes in
        # graphify-out/.graphify_build.json, but passing them every run keeps
        # the behavior independent of that sidecar file.
        for pattern in list(self.excludes) + [
            self._gitignore_escape(p) for p in list(self._escalated) + list(self._injection_excluded)
        ]:
            cmd += ["--exclude", pattern]
        logger.info("Running graph update: %s", " ".join(cmd))
        self.server.begin_request()
        # Snapshot cutoff for failure accounting: everything with a later
        # mtime arrived while this run was executing and belongs to the next
        # run — it was never attempted, so it must never count as "failing".
        self._attempt_start = time.time()
        server_pid_before, server_alive_before = getattr(
            self.server, "managed_server_pid", lambda: (0, False)
        )()
        try:
            if self.harden_prompts:
                with _GraphifyPromptProxy(self.server.url) as proxy:
                    env["OPENAI_BASE_URL"] = f"{proxy.url}/v1"
                    result = subprocess.run(cmd, env=env, capture_output=True, text=True)
                    if proxy.blocked_images > 0:
                        logger.warning(
                            "graphify proxy omitted %d image(s) due to suspected visual prompt injection",
                            proxy.blocked_images,
                        )
            else:
                env["OPENAI_BASE_URL"] = f"{self.server.url}/v1"
                result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        finally:
            # Held for the WHOLE subprocess: the idle shutdown can never kill
            # the server mid-update.
            self.server.end_request()

        tail = (result.stdout or "")[-2000:]
        if result.returncode != 0:
            # "Server died mid-run" is infrastructure, not evidence about the
            # content: graphify reports every file in failed chunks the same
            # way whether the model rejected them or the process vanished, so
            # escalating on a dead server would mass-exclude healthy files.
            server_died = (
                server_alive_before
                and server_pid_before > 0
                and not getattr(self.server, "managed_server_pid", lambda: (0, False))()[1]
            )
            # A signal-terminated run (reboot, service stop/restart, manual
            # kill) is likewise infrastructure: it says nothing about the
            # content, and counting it would burn a retry-cap strike on every
            # reboot — while its stale baseline snapshot (potentially the
            # whole unstamped corpus) could mass-escalate healthy files.
            interrupted = result.returncode < 0
            self._record_failure(
                result,
                infrastructure_failure=server_died or interrupted,
                count_failure=not interrupted,
            )
            logger.warning(
                "graphify extract exited %s%s; graph not updated\nstderr tail: %s\nstdout tail: %s",
                result.returncode,
                " (interrupted by signal — retry scheduled, not counted as failure)"
                if interrupted
                else (" (llama-server died mid-run — infrastructure failure, no escalation)" if server_died else ""),
                (result.stderr or "")[-2000:],
                tail,
            )
            return False
        self._record_success()
        logger.info("Graph update finished%s:\n%s", " (force rebuild)" if force else "", tail)
        self._marker.unlink(missing_ok=True)
        return True
