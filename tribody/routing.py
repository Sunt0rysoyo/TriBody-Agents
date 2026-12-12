"""Dynamic budget-aware routing, critical-project advisor override, and 5h gate ledger."""

from __future__ import annotations

import datetime as dt
import math
from typing import Any

from .store import TriBodyStore, utc_now


def _parse_iso(stamp: str | None) -> dt.datetime | None:
    if not stamp:
        return None
    try:
        return dt.datetime.fromisoformat(str(stamp).replace("Z", "+00:00"))
    except ValueError:
        return None


def _valid_pct(value: Any) -> float | None:
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) and math.isfinite(value) and 0.0 <= float(value) <= 100.0:
        return float(value)
    return None


def _is_reset_due(quota_entry: dict[str, Any], now: dt.datetime) -> bool:
    reset = _parse_iso(quota_entry.get("resets_at"))
    if reset is None:
        return False
    if reset.tzinfo is None and now.tzinfo is not None:
        reset = reset.replace(tzinfo=dt.timezone.utc)
    if now.tzinfo is None and reset.tzinfo is not None:
        now = now.replace(tzinfo=dt.timezone.utc)
    return now >= reset


def choose_auto_executor(config: dict[str, Any], quotas: dict[str, Any], difficulty: str = "normal", now: dt.datetime | None = None) -> dict[str, Any]:
    now = now or dt.datetime.now(dt.timezone.utc)
    default_priority = {"hard": ["kimi", "codex", "minimax"], "normal": ["codex", "minimax", "kimi"], "light": ["minimax", "codex", "kimi"]}
    custom_priority = config.get("routing", {}).get("auto_priority") or {}
    order = custom_priority.get(difficulty) or default_priority.get(difficulty, ["codex", "minimax", "kimi"])
    configured = config.get("executors", {})
    names = [name for name in order if name in configured] or list(configured)[:1] or ["codex"]
    threshold = float(config.get("routing", {}).get("executor_recovery_threshold_pct", 20.0))
    candidates = []
    for name in names:
        spec = configured.get(name) or {}
        role = str(spec.get("role") or (name if name in ("hub", "executor", "kimi", "minimax", "advisor") else "executor"))
        quota = quotas.get(role, {})
        pct = _valid_pct(quota.get("remaining_pct"))
        healthy = _is_reset_due(quota, now) or pct is None or pct >= threshold
        candidates.append({"executor": name, "role": role, "healthy": healthy, "remaining_pct": pct})
    chosen = next((item for item in candidates if item["healthy"]), candidates[0])
    return {"executor": chosen["executor"], "role": chosen["role"], "reason_zh": f"按{difficulty}难度优先级选择 {chosen['executor']}" + ("（跳过额度回收候选）" if chosen is not candidates[0] else ""), "reason_en": f"Selected {chosen['executor']} by {difficulty} difficulty priority" + (" after skipping recovering candidates" if chosen is not candidates[0] else ""), "candidates": candidates}


def evaluate_gate_budget(
    quotas: dict[str, Any],
    gate_records: list[dict[str, Any]],
    config: dict[str, Any],
    now: dt.datetime | None = None,
) -> dict[str, Any]:
    now = now or dt.datetime.now(dt.timezone.utc)
    gate_cfg = config.get("advisor_gates", {})
    routing_cfg = config.get("routing", {})
    window_sec = int(gate_cfg.get("window_seconds", 18000))
    breaker_pct = float(routing_cfg.get("advisor_breaker_threshold_pct", 30.0))

    advisor_q = quotas.get("advisor", {})
    advisor_pct = None if _is_reset_due(advisor_q, now) else _valid_pct(advisor_q.get("remaining_pct"))

    if advisor_pct is None:
        limit = int(gate_cfg.get("unknown_quota_limit", 2))
        mode = "unknown_quota"
    elif advisor_pct < breaker_pct:
        limit = int(gate_cfg.get("breaker_limit", 0))
        mode = "circuit_breaker"
    else:
        limit = int(gate_cfg.get("normal_limit", 3))
        mode = "normal"

    recent: list[dict[str, Any]] = []
    for row in gate_records:
        ts = _parse_iso(row.get("at"))
        if ts and 0 <= (now - ts).total_seconds() < window_sec:
            recent.append(row)

    used = len(recent)
    remaining = max(0, limit - used)
    return {
        "limit": limit,
        "used": used,
        "remaining": remaining,
        "window_hours": round(window_sec / 3600, 1),
        "mode": mode,
        "recent": list(reversed(recent[-10:])),
    }


def reserve_advisor_gate(
    store: TriBodyStore,
    event_id: str,
    gate: str,
    reason: str = "",
    override: bool = False,
) -> dict[str, Any]:
    """Reserve a scarce-advisor gate slot.

    When `override=True` (explicit critical-project request so the system doesn't
    over-save advisor tokens), bypasses the automatic quota block while still
    recording `override=True` transparently in the 5h rolling ledger.
    """
    config = store.get_config()
    allowed_gates = config.get("advisor_gates", {}).get(
        "allowed_gates",
        ["visual_or_tone", "major_plan_fork", "rework_arbitration"],
    )
    if gate not in allowed_gates:
        return {"allowed": False, "code": "invalid_gate", "allowed_gates": allowed_gates}
    event_id = event_id.strip()
    if not event_id:
        return {"allowed": False, "code": "missing_event_id"}

    existing = store.get_gates(limit=200)
    if any(r.get("event_id") == event_id for r in existing):
        return {"allowed": False, "code": "duplicate_event_id", "event_id": event_id}

    budget = evaluate_gate_budget(store.get_quotas(), existing, config)
    if budget["remaining"] <= 0 and not override:
        return {
            "allowed": False,
            "code": "budget_exhausted" if budget["mode"] != "circuit_breaker" else "advisor_circuit_breaker",
            "budget": budget,
        }

    record = {
        "event_id": event_id,
        "gate": gate,
        "reason": reason.strip(),
        "override": bool(override),
        "at": utc_now(),
    }
    store.append_gate(record)
    updated_budget = evaluate_gate_budget(store.get_quotas(), existing + [record], config)
    return {
        "allowed": True,
        "code": "reserved_override" if override else "reserved",
        "override": bool(override),
        "record": record,
        "budget": updated_budget,
    }


def evaluate_routing(
    quotas: dict[str, Any],
    gate_records: list[dict[str, Any]],
    config: dict[str, Any],
    now: dt.datetime | None = None,
    priority: str = "normal",
    project: str | None = None,
) -> dict[str, Any]:
    now = now or dt.datetime.now(dt.timezone.utc)
    r_cfg = config.get("routing", {})
    roles = config.get("roles", {})
    stale_after = int(r_cfg.get("quota_stale_after_seconds", 21600))

    hub_name = roles.get("hub", {}).get("name", "Hub")
    exec_name = roles.get("executor", {}).get("name", "Executor")
    kimi_name = roles.get("kimi", {}).get("name", "Kimi")
    minimax_name = roles.get("minimax", {}).get("name", "MiniMax")
    adv_name = roles.get("advisor", {}).get("name", "Advisor")
    adv_provider = roles.get("advisor", {}).get("provider", "Claude")

    def fresh_pct(role: str) -> float | None:
        q = quotas.get(role, {})
        if _is_reset_due(q, now):
            return None
        ts = _parse_iso(q.get("synced_at"))
        if ts is not None and abs((now - ts).total_seconds()) > stale_after:
            return None
        return _valid_pct(q.get("remaining_pct"))

    hub_pct = fresh_pct("hub")
    exec_pct = fresh_pct("executor")
    kimi_pct = fresh_pct("kimi")
    minimax_pct = fresh_pct("minimax")
    adv_pct = fresh_pct("advisor")

    hub_thin = float(r_cfg.get("hub_thin_threshold_pct", 30.0))
    exec_rec = float(r_cfg.get("executor_recovery_threshold_pct", 20.0))
    adv_brk = float(r_cfg.get("advisor_breaker_threshold_pct", 30.0))
    adv_no_src = float(r_cfg.get("advisor_no_source_read_pct", 40.0))

    must_list = [str(p).strip().lower() for p in r_cfg.get("must_consult_projects", []) if str(p).strip()]
    project_hit = bool(project and project.strip().lower() in must_list)
    force_advisor = (priority == "critical") or project_hit

    budget = evaluate_gate_budget(quotas, gate_records, config, now=now)

    if exec_pct is not None and exec_pct < exec_rec:
        tier = "executor_recovery"
        recommended_hub = "hub"
        healthy = [n for n, p in ((kimi_name, kimi_pct), (minimax_name, minimax_pct)) if p is not None and p >= exec_rec]
        if healthy:
            # Same-niche failover: Codex is recovering, route heavy work to healthy co-executors.
            failover = " / ".join(healthy)
            summary_en = f"Recommended Hub: {hub_name} · {exec_name} recovery (<{exec_rec:.0f}%): fail over heavy dispatches to {failover} (same executor niche)."
            summary_zh = f"推荐中枢：{hub_name} · {exec_name} 额度回收（<{exec_rec:.0f}%）：重活故障转移给同生态位的 {failover} 执行。"
        else:
            summary_en = f"Recommended Hub: {hub_name} · Executor recovery (<{exec_rec:.0f}%): handle small tasks directly, pause heavy dispatches."
            summary_zh = f"推荐中枢：{hub_name} · {exec_name} 额度回收（<{exec_rec:.0f}%）：轻量任务直做，重活暂缓派发。"
    elif hub_pct is not None and hub_pct >= hub_thin:
        tier = "standard_3track"
        recommended_hub = "hub"
        summary_en = f"Recommended Hub: {hub_name} · Standard routing: delegate heavy builds & verification to {exec_name} / {kimi_name} / {minimax_name} (triple executors)."
        summary_zh = f"推荐中枢：{hub_name} · 常规路由：重型开发、数据处理与验收派给 {exec_name} / {kimi_name} / {minimax_name} 三执行。"
    elif hub_pct is not None and hub_pct < hub_thin and (adv_pct is None or adv_pct >= adv_brk):
        tier = "advisor_thin_hub"
        recommended_hub = "advisor"
        summary_en = f"Recommended Hub: {adv_name} (thin) · {hub_name} <{hub_thin:.0f}%: route multi-step reads/edits to {exec_name} / {kimi_name} / {minimax_name}."
        summary_zh = f"推荐中枢：{adv_name}（轻量模式）· {hub_name} <{hub_thin:.0f}%：多步读写与修改交 {exec_name} / {kimi_name} / {minimax_name}。"
    elif hub_pct is None:
        tier = "unknown_conservative"
        recommended_hub = "hub"
        summary_en = f"Quota unknown · Conservative routing: keep {hub_name} lean (intent, dispatch, receipts), let {exec_name} / {kimi_name} / {minimax_name} carry heavy work."
        summary_zh = f"额度未知 · 保守三轨：{hub_name} 仅做意图拆解、派单与读回执，重活交 {exec_name} / {kimi_name} / {minimax_name}。"
    else:
        tier = "hub_thin_breaker"
        recommended_hub = "hub"
        summary_en = f"Recommended Hub: {hub_name} (thin) · {adv_name} circuit breaker (<{adv_brk:.0f}%): {exec_name} / {kimi_name} / {minimax_name} lead execution."
        summary_zh = f"推荐中枢：{hub_name}（轻量模式）· {adv_name} 熔断（<{adv_brk:.0f}%）：{exec_name} / {kimi_name} / {minimax_name} 主力执行。"

    notes_en: list[str] = []
    notes_zh: list[str] = []
    reset_due_roles = [role for role, quota in quotas.items() if isinstance(quota, dict) and _is_reset_due(quota, now)]
    if reset_due_roles:
        roles_text = ", ".join(reset_due_roles)
        notes_en.append(f"Quota reset due for {roles_text}; stale remaining quota ignored.")
        notes_zh.append(f"{roles_text} 额度窗口已重置，忽略旧剩余额度。")
    for co_name, co_pct in ((kimi_name, kimi_pct), (minimax_name, minimax_pct)):
        if co_pct is not None and co_pct < exec_rec:
            healthy = [name for name, pct in ((exec_name, exec_pct), (kimi_name, kimi_pct), (minimax_name, minimax_pct)) if pct is not None and pct >= exec_rec and name != co_name]
            failover = " / ".join(healthy) if healthy else "no healthy executor"
            failover_zh = " / ".join(healthy) if healthy else "暂无健康执行器"
            notes_en.append(f"{co_name} recovering (<{exec_rec:.0f}%): route heavy dispatches to healthy executors: {failover}.")
            notes_zh.append(f"{co_name} 额度回收（<{exec_rec:.0f}%）：重活派给健康执行器：{failover_zh}。")
    if adv_pct is not None and adv_pct < adv_no_src and not force_advisor:
        notes_en.append(f"Keep {adv_name} off raw source reads (<{adv_no_src:.0f}%).")
        notes_zh.append(f"禁止 {adv_name} 直接翻大源码（<{adv_no_src:.0f}%）。")

    if force_advisor:
        notes_en.append(
            f"Critical-project override active: consult {adv_name} ({adv_provider}) on major_plan_fork before building (logged with override=true)."
        )
        notes_zh.append(
            f"重要项目直请顾问生效：开工前必须请示 {adv_name}（{adv_provider}）定方案/把关（绕过过度省额，账本记 override=true）。"
        )

    gate_en = f"Advisor gates left: {budget['remaining']}/{budget['limit']} ({budget['window_hours']:g}h)."
    gate_zh = f"顾问自动关口余 {budget['remaining']}/{budget['limit']} 次（{budget['window_hours']:g}h）。"

    return {
        "tier": tier,
        "recommended_hub": recommended_hub,
        "priority": priority,
        "must_consult": force_advisor,
        "consult_target": "advisor" if force_advisor else None,
        "consult_provider": adv_provider if force_advisor else None,
        "override": force_advisor,
        "required_gate": "major_plan_fork" if force_advisor else None,
        "summary_en": " ".join([summary_en, *notes_en, gate_en]),
        "summary_zh": "".join([summary_zh, *notes_zh, gate_zh]),
        "gate_budget": budget,
        "reset_due_roles": reset_due_roles,
    }
