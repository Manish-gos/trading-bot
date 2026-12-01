"""Stores every swing pick and tracks what actually happened afterwards.

Rules used to simulate each pick (conservative):
  * Entry only if the next session trades above the signal-day high (trigger).
    Fill = max(open, trigger). Otherwise the pick is "Not triggered".
  * After entry: low <= stop -> "Stop hit"; high >= target -> "Target hit".
    If both happen in the same candle we assume the stop came first.
  * Still open after MAX_HOLD_DAYS sessions -> "Time exit" at that close.
"""
from __future__ import annotations

import json

import pandas as pd

import config as C
from . import data
from .network import ROOT

HISTORY_FILE = ROOT / "reports" / "history.json"
KEEP = ("symbol", "setup", "score", "entry", "stop", "target", "trigger", "risk_pct", "qty")


def load() -> list[dict]:
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save(rows: list[dict]) -> None:
    HISTORY_FILE.parent.mkdir(exist_ok=True)
    HISTORY_FILE.write_text(json.dumps(rows, indent=1), encoding="utf-8")


def add_picks(rows: list[dict], as_of: str, picks: list[dict]) -> list[dict]:
    seen = {(r["date"], r["symbol"]) for r in rows}
    for p in picks:
        if (as_of, p["symbol"]) not in seen:
            rows.append({"date": as_of, **{k: p[k] for k in KEEP}, "status": "Pending"})
    return rows


def _simulate(r: dict, bars: pd.DataFrame) -> dict:
    after = bars[bars.index.strftime("%Y-%m-%d") > r["date"]]
    r = {**r, "status": "Pending", "fill": None, "exit": None, "exit_date": None,
         "pnl_pct": None, "days": 0}
    if after.empty:
        return r
    first = after.iloc[0]
    if first["High"] <= r["trigger"]:
        r["status"] = "Not triggered"
        return r
    fill = max(float(first["Open"]), r["trigger"])
    r["fill"] = round(fill, 2)
    for i, (d, b) in enumerate(after.iterrows(), start=1):
        hit_stop = b["Low"] <= r["stop"]
        hit_tgt = b["High"] >= r["target"]
        if i == 1 and fill <= r["stop"]:
            hit_stop = True
        if hit_stop:
            px, status = min(float(b["Open"]), r["stop"]) if i > 1 else r["stop"], "Stop hit"
        elif hit_tgt:
            px, status = max(float(b["Open"]), r["target"]) if i > 1 else r["target"], "Target hit"
        elif i >= C.MAX_HOLD_DAYS:
            px, status = float(b["Close"]), "Time exit"
        else:
            r.update(status="Open", days=i, exit=round(float(b["Close"]), 2),
                     pnl_pct=round((float(b["Close"]) - fill) / fill * 100, 2))
            continue
        r.update(status=status, exit=round(px, 2), exit_date=d.strftime("%Y-%m-%d"), days=i,
                 pnl_pct=round((px - fill) / fill * 100, 2))
        break
    return r


def update(rows: list[dict], prices: dict[str, pd.DataFrame]) -> list[dict]:
    need = sorted({r["symbol"] for r in rows if r["status"] in ("Pending", "Open")} - prices.keys())
    if need:
        prices = {**prices, **data.daily(need, period="6mo")}
    out = []
    for r in rows:
        if r["status"] in ("Pending", "Open") and r["symbol"] in prices:
            r = _simulate(r, prices[r["symbol"]])
        out.append(r)
    return out


def stats(rows: list[dict]) -> dict:
    closed = [r for r in rows if r["status"] in ("Target hit", "Stop hit", "Time exit")]
    wins = [r for r in closed if (r["pnl_pct"] or 0) > 0]
    pnl = [r["pnl_pct"] for r in closed]
    return {
        "total": len(rows),
        "open": sum(r["status"] == "Open" for r in rows),
        "pending": sum(r["status"] == "Pending" for r in rows),
        "not_triggered": sum(r["status"] == "Not triggered" for r in rows),
        "closed": len(closed),
        "win_rate": round(len(wins) / len(closed) * 100, 1) if closed else None,
        "avg_pnl": round(sum(pnl) / len(pnl), 2) if pnl else None,
        "best": max(pnl) if pnl else None,
        "worst": min(pnl) if pnl else None,
    }
