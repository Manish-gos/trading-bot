"""Intraday demo scanner: Opening Range Breakout (ORB) + VWAP on 5-minute candles.

IMPORTANT: by default this uses Yahoo Finance data, which is DELAYED and can
have gaps. It is fine for learning, paper trading and reviewing the latest
session, NOT for live intraday trading. For live use switch
config.INTRADAY_DATA_SOURCE to a broker feed (see docs/INTRADAY.md).

Strategy (long and short):
  1. Opening range (OR) = high/low of the first ORB_MINUTES (9:15-9:30).
  2. Long  signal: a 5m candle CLOSES above OR high, above VWAP,
     on >= INTRADAY_MIN_VOL_X x the average 5m volume of the prior sessions.
     Short signal: mirror image below OR low and below VWAP.
  3. Only stocks whose opening range is 0.4%-2% wide (config OR_WIDTH_PCT).
     Stop = OR midpoint, but at least INTRADAY_MIN_STOP_PCT from entry;
     signals needing a stop wider than 1.5% are skipped.
     Target = INTRADAY_REWARD_RISK x risk.
  4. Only the first signal per stock per day; no new entries after 14:30;
     everything squared off at 15:15.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
from datetime import time

import pandas as pd

import config as C
from . import data
from .indicators import vwap

NO_ENTRY_AFTER = time(14, 30)
SQUARE_OFF = time(15, 15)


@dataclass
class Signal:
    symbol: str
    side: str
    time: str
    entry: float
    stop: float
    target: float
    or_high: float
    or_low: float
    vwap: float
    vol_x: float
    qty: int
    status: str            # Open / Target hit / Stop hit / Squared off
    exit: float | None
    pnl_pct: float | None
    chart: dict = field(default_factory=dict)


def _chart(day: pd.DataFrame, vw: pd.Series) -> dict:
    r = lambda s: [round(float(v), 2) for v in s]
    return {"d": [t.strftime("%H:%M") for t in day.index], "o": r(day["Open"]), "h": r(day["High"]),
            "l": r(day["Low"]), "c": r(day["Close"]), "v": [int(v) for v in day["Volume"]],
            "vwap": r(vw.ffill().bfill())}


def scan_symbol(symbol: str, df: pd.DataFrame) -> Signal | None:
    dates = sorted(set(df.index.date))
    if len(dates) < 2:
        return None
    session = dates[-1]
    day = df[df.index.date == session]
    prior = df[df.index.date < session]
    if len(day) < 4:
        return None
    avg_vol = prior["Volume"].replace(0, pd.NA).dropna().mean()
    if not avg_vol or pd.isna(avg_vol):
        return None

    start = day.index[0]
    or_bars = day[day.index < start + pd.Timedelta(minutes=C.ORB_MINUTES)]
    or_hi, or_lo = float(or_bars["High"].max()), float(or_bars["Low"].min())
    width = (or_hi - or_lo) / or_lo * 100
    if not (C.OR_WIDTH_PCT[0] <= width <= C.OR_WIDTH_PCT[1]):
        return None
    vw = vwap(day)
    rest = day[day.index >= start + pd.Timedelta(minutes=C.ORB_MINUTES)]

    for ts, b in rest.iterrows():
        if ts.time() > NO_ENTRY_AFTER:
            break
        vx = float(b["Volume"]) / avg_vol
        v = float(vw.loc[ts])
        side = None
        if b["Close"] > or_hi and b["Close"] > v and vx >= C.INTRADAY_MIN_VOL_X:
            side = "LONG"
        elif b["Close"] < or_lo and b["Close"] < v and vx >= C.INTRADAY_MIN_VOL_X:
            side = "SHORT"
        if not side:
            continue

        entry = float(b["Close"])
        mid = (or_hi + or_lo) / 2
        min_risk = entry * C.INTRADAY_MIN_STOP_PCT / 100
        if side == "LONG":
            stop = min(mid, entry - min_risk)
        else:
            stop = max(mid, entry + min_risk)
        risk = abs(entry - stop)
        if risk <= 0 or risk / entry > 0.015:   # skip if stop > 1.5% away
            continue
        target = entry + C.INTRADAY_REWARD_RISK * risk * (1 if side == "LONG" else -1)
        qty = int((C.CAPITAL * C.INTRADAY_RISK_PCT / 100) // risk)

        # what happened after the signal (on the data we have)
        status, exit_px = "Open", float(day["Close"].iloc[-1])
        for ts2, b2 in day[day.index > ts].iterrows():
            if side == "LONG":
                if b2["Low"] <= stop: status, exit_px = "Stop hit", stop; break
                if b2["High"] >= target: status, exit_px = "Target hit", target; break
            else:
                if b2["High"] >= stop: status, exit_px = "Stop hit", stop; break
                if b2["Low"] <= target: status, exit_px = "Target hit", target; break
            if ts2.time() >= SQUARE_OFF:
                status, exit_px = "Squared off", float(b2["Close"]); break
        pnl = (exit_px - entry) / entry * 100 * (1 if side == "LONG" else -1)

        return Signal(symbol=symbol, side=side, time=ts.strftime("%H:%M"),
                      entry=round(entry, 2), stop=round(stop, 2), target=round(target, 2),
                      or_high=round(or_hi, 2), or_low=round(or_lo, 2), vwap=round(v, 2),
                      vol_x=round(vx, 2), qty=qty, status=status, exit=round(exit_px, 2),
                      pnl_pct=round(pnl, 2), chart=_chart(day, vw))
    return None


def scan(universe: str | None = None) -> dict:
    if C.INTRADAY_DATA_SOURCE != "yahoo":
        from .brokers import get_feed
        feed = get_feed(C.INTRADAY_DATA_SOURCE)
        symbols = data.load_universe(universe or C.INTRADAY_UNIVERSE)
        prices = {s: feed.candles(s, C.INTRADAY_INTERVAL, days=5) for s in symbols}
        prices = {s: d for s, d in prices.items() if d is not None and not d.empty}
    else:
        symbols = data.load_universe(universe or C.INTRADAY_UNIVERSE)
        prices = data.intraday(symbols, C.INTRADAY_INTERVAL)
    signals = []
    for s, df in prices.items():
        try:
            sig = scan_symbol(s, df)
            if sig:
                signals.append(sig)
        except Exception as e:
            print(f"  skip {s}: {e}")
    signals.sort(key=lambda x: x.time)
    session = max((d.index[-1] for d in prices.values()), default=None)
    return {
        "session": session.strftime("%Y-%m-%d") if session is not None else None,
        "last_candle": session.strftime("%H:%M") if session is not None else None,
        "source": C.INTRADAY_DATA_SOURCE, "scanned": len(prices),
        "signals": [asdict(s) for s in signals],
    }
