"""Zero-permission optional telemetry collectors (JSON drop-in inbox + opt-in session metadata)."""

from __future__ import annotations

import json
import os
import time
import threading
import uuid
from pathlib import Path
from typing import Any

from .config import _replace_with_retry
from .store import TriBodyStore


class InboxCollector:
    """Ingests structured JSON event files dropped into `<data_dir>/inbox/`."""

    def __init__(self, store: TriBodyStore) -> None:
        self._lock = threading.RLock()
        self.store = store
        self.inbox_dir = store.data_dir / "inbox"
        self.processed_dir = self.inbox_dir / "processed"
        self.inbox_dir.mkdir(parents=True, exist_ok=True)

    def poll(self, min_interval_sec: float = 0.0) -> int:
        with self._lock:
            return self._poll_locked(min_interval_sec)

    def _poll_locked(self, min_interval_sec: float) -> int:
        if not self.inbox_dir.exists():
            return 0
        applied = 0
        for path in sorted(self.inbox_dir.glob("*.json")):
            if not path.is_file():
                continue
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                items = payload if isinstance(payload, list) else [payload]
                for item in items:
                    if isinstance(item, dict) and self._apply_event(item):
                        applied += 1
                self.processed_dir.mkdir(parents=True, exist_ok=True)
                dest = self.processed_dir / f"{int(time.time())}-{uuid.uuid4().hex}-{path.name}"
                _replace_with_retry(path, dest)
                old = sorted(self.processed_dir.glob("*.json"))
                for stale in old[:-100]:
                    stale.unlink(missing_ok=True)
            except (OSError, ValueError, KeyError):
                continue
        return applied

    def _apply_event(self, ev: dict[str, Any]) -> bool:
        kind = str(ev.get("type", "")).lower().strip()
        if kind == "quota":
            self.store.set_quota(
                role=str(ev.get("role", "")),
                remaining_pct=ev.get("remaining_pct"),
                burn_rate_pct_per_h=ev.get("burn_rate_pct_per_h"),
                window_label=str(ev.get("window_label", "5h window")),
                source=str(ev.get("source", "inbox")),
                eta_minutes=ev.get("eta_minutes"),
                resets_at=ev.get("resets_at"),
            )
            return True
        if kind == "session":
            self.store.upsert_session(
                session_id=str(ev.get("session_id", "")),
                role=str(ev.get("role", "executor")),
                label=str(ev.get("label", "")),
                status=str(ev.get("status", "running")),
                task_id=ev.get("task_id"),
            )
            return True
        if kind == "dispatch":
            self.store.record_dispatch(
                source=str(ev.get("source", "hub")),
                target=str(ev.get("target", "executor")),
                summary=str(ev.get("summary", "")),
                kind=str(ev.get("kind", "dispatch")),
                status=str(ev.get("status", "active")),
                task_id=ev.get("task_id"),
                receipt_hash=ev.get("receipt_hash"),
            )
            return True
        if kind == "task":
            task_id = ev.get("task_id")
            if task_id:
                try:
                    self.store.update_task(
                        str(task_id),
                        status=ev.get("status"),
                        owner=ev.get("owner"),
                        stage=ev.get("stage"),
                        progress=ev.get("progress"),
                        notes=ev.get("notes"),
                        rework_count=ev.get("rework_count"),
                        receipt_verified=ev.get("receipt_verified"),
                    )
                    return True
                except KeyError:
                    pass
            self.store.create_task(
                title=str(ev.get("title", "")),
                owner=str(ev.get("owner", "executor")),
                project=str(ev.get("project", "default")),
                notes=str(ev.get("notes", "")),
                track=str(ev.get("track", "track2")),
                status=str(ev.get("status", "in_progress")),
                stage=str(ev.get("stage", "execute")),
                progress=int(ev.get("progress", 25)),
            )
            return True
        if kind == "decision":
            self.store.create_decision(
                question=str(ev.get("question", "")),
                options=list(ev.get("options", [])),
                task_id=ev.get("task_id"),
                recommended=ev.get("recommended"),
            )
            return True
        if kind == "tokens":
            self.store.record_token_day(
                date_str=str(ev.get("date", "")),
                hub=int(ev.get("hub", 0)),
                executor=int(ev.get("executor", 0)),
                kimi=int(ev.get("kimi", 0)),
                minimax=int(ev.get("minimax", 0)),
                advisor=int(ev.get("advisor", 0)),
            )
            return True
        return False


def collect_local_sessions_metadata(
    store: TriBodyStore,
    enabled_override: bool | None = None,
    sessions_dir: Path | None = None,
    now_ts: float | None = None,
) -> dict[str, Any]:
    """Opt-in metadata-only collector for standard local Codex session files.

    Privacy & safety guarantees:
    - Disabled by default (`collectors.codex_sessions.enabled = false`). Performs ZERO reads when off.
    - Reads ONLY file counts and `mtime` (NEVER reads file contents, transcripts, tokens, or cookies).
    - Emits ONLY sanitized generic satellite IDs/labels with zero filesystem/home paths.
    - Never fabricates quota percentages.
    """
    cfg = store.get_config().get("collectors", {}).get("codex_sessions", {})
    enabled = bool(cfg.get("enabled", False)) if enabled_override is None else bool(enabled_override)
    if not enabled:
        return {"enabled": False, "scanned": False, "active_count": 0, "satellites": []}

    active_window = int(cfg.get("active_window_seconds", 600))
    max_sats = int(cfg.get("max_satellites", 6))
    now = time.time() if now_ts is None else now_ts

    default_mode = sessions_dir is None
    if sessions_dir is not None:
        base_dir = sessions_dir.expanduser().resolve()
    else:
        codex_home = os.environ.get("CODEX_HOME")
        base_dir = (Path(codex_home).expanduser() / "sessions") if codex_home else (Path.home() / ".codex" / "sessions")

    if (not base_dir.exists() or not base_dir.is_dir()) and not default_mode:
        return {"enabled": True, "scanned": True, "active_count": 0, "satellites": []}

    satellites: list[dict[str, Any]] = []
    source_specs = [(base_dir, "executor", "COL-EXE-", "活跃执行会话", "*.jsonl")]
    if default_mode:
        source_specs.extend([
            (Path.home() / ".kimi-code" / "sessions", "kimi", "COL-KIMI-", "活跃 Kimi 会话", "*"),
            (Path.home() / ".minimax" / "v2" / "sessions", "minimax", "COL-MM-", "活跃 MiniMax 会话", "*"),
        ])
    active_counts: dict[str, int] = {}
    for source_dir, role, prefix, label_base, pattern in source_specs:
        active: list[float] = []
        if source_dir.exists() and source_dir.is_dir():
            for p in source_dir.rglob(pattern):
                try:
                    if role != "executor" and not p.is_file():
                        continue
                    st = p.stat()
                except OSError:
                    continue
                age = now - st.st_mtime
                if -5.0 <= age <= active_window:
                    active.append(st.st_mtime)
        active.sort(reverse=True)
        active_counts[role] = len(active)
        for existing in store.get_sessions():
            sid = str(existing.get("session_id", ""))
            if sid.startswith(prefix) and existing.get("status") == "running":
                store.upsert_session(sid, role=role, label=str(existing.get("label", "")), status="idle")
        for idx, mtime in enumerate(active[:max_sats], start=1):
            age_min = max(0, int((now - mtime) // 60))
            sid = f"{prefix}{idx:02d}"
            label = f"{label_base} #{idx}（{age_min}m 前活跃）"
            store.upsert_session(sid, role=role, label=label, status="running")
            satellites.append({"session_id": sid, "role": role, "label": label, "age_minutes": age_min})

    return {
        "enabled": True,
        "scanned": True,
        "active_count": active_counts.get("executor", 0),
        "satellites": satellites,
    }
