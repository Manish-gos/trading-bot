"""Swing-trading screener: trend + pullback/breakout setups on daily candles."""
from __future__ import annotations

from dataclasses import dataclass, asdict, field

import pandas as pd

import config as C
from . import data
from .indicators import add_daily, ema


@dataclass
class Pick:
    symbol: str
    setup: str
    score: int
    entry: float
    stop: float
    target: float
    risk_pct: float
    reward_pct: float
    rsi: float
    vol_x: float
    ret_3m_pct: float
    rs_vs_nifty_pct: float
    qty: int
    capital_needed: float
    trigger: float               # buy only if price trades above this next session
    reasons: list[str] = field(default_factory=list)
    chart: dict = field(default_factory=dict)


def market_regime() -> dict:
    c = data.index_daily("^NSEI")
    if len(c) < 200:
        return {"label": "UNKNOWN", "detail": "Nifty data unavailable", "nifty": None,
                "ret63": 0.0, "chart": {}}
    e20, e50, e200 = ema(c, 20), ema(c, 50), ema(c, 200)
    last = float(c.iloc[-1])
    if last > e50.iloc[-1] > e200.iloc[-1]:
        label, detail = "BULLISH", "Nifty above 50 & 200 EMA - favourable for swing longs."
    elif last > e200.iloc[-1]:
        label, detail = "NEUTRAL", "Nifty above 200 EMA but below 50 EMA - be selective, reduce size."
    else:
        label, detail = "BEARISH", "Nifty below 200 EMA - most breakouts fail; consider staying in cash."
    tail = c.tail(250)
    return {
        "label": label, "detail": detail, "nifty": round(last, 2),
        "chg_1d_pct": round(float(c.pct_change().iloc[-1] * 100), 2),
        "ema50": round(float(e50.iloc[-1]), 2), "ema200": round(float(e200.iloc[-1]), 2),
        "ret63": float(c.pct_change(63).iloc[-1]),
        "as_of": c.index[-1].strftime("%Y-%m-%d"),
        "chart": {
            "d": [d.strftime("%Y-%m-%d") for d in tail.index],
            "c": [round(float(v), 2) for v in tail],
            "e50": [round(float(v), 2) for v in e50.tail(250)],
            "e200": [round(float(v), 2) for v in e200.tail(250)],
        },
    }


def _chart(df: pd.DataFrame, n: int = 120) -> dict:
    t = df.tail(n)
    r = lambda s: [round(float(v), 2) for v in s]
    return {"d": [d.strftime("%Y-%m-%d") for d in t.index], "o": r(t["Open"]), "h": r(t["High"]),
            "l": r(t["Low"]), "c": r(t["Close"]), "v": [int(v) for v in t["Volume"]],
            "e20": r(t["EMA20"]), "e50": r(t["EMA50"])}


def evaluate(symbol: str, raw: pd.DataFrame, nifty_ret63: float) -> Pick | None:
    if len(raw) < 210:
        return None
    df = add_daily(raw)
    t, y = df.iloc[-1], df.iloc[-2]

    # hard filters: liquidity + primary uptrend
    if t["Close"] < C.MIN_PRICE or (t["Close"] * t["VOL20"]) / 1e7 < C.MIN_AVG_TURNOVER_CR:
        return None
    if not (t["Close"] > t["EMA200"] and t["EMA50"] > t["EMA200"]):
        return None

    score, why, setup = 0, [], None
    vol_x = float(t["Volume"] / t["VOL20"]) if t["VOL20"] else 0.0

    if t["EMA20"] > t["EMA50"]:
        score += 15; why.append("Short-term trend up (EMA20 > EMA50)")
    if df["EMA50"].iloc[-1] > df["EMA50"].iloc[-10]:
        score += 10; why.append("50-day EMA rising")

    rs = float(t["RET63"] - nifty_ret63)
    if rs > 0.10:
        score += 15; why.append(f"Strong relative strength: +{rs*100:.0f}% vs Nifty in 3 months")
    elif rs > 0:
        score += 8; why.append(f"Outperforming Nifty by {rs*100:.1f}% in 3 months")

    if t["Close"] > t["HIGH20"] and vol_x >= 1.5:
        setup = "Breakout"
        score += 25 + min(10, int((vol_x - 1.5) * 10))
        why.append(f"Closed above 20-day high on {vol_x:.1f}x average volume")

    near = abs(t["Low"] - t["EMA20"]) / t["EMA20"] < 0.02 or t["Low"] <= t["EMA20"] <= t["Close"]
    if setup is None and near and t["Close"] > y["Close"] and t["Close"] > t["Open"]:
        setup = "Pullback"
        score += 30; why.append("Pulled back to 20-day EMA and closed green (bounce)")
        if vol_x >= 1.2:
            score += 5; why.append(f"Bounce on {vol_x:.1f}x volume")
    if setup is None:
        return None

    if 50 <= t["RSI"] <= 70:
        score += 15; why.append(f"RSI {t['RSI']:.0f} - healthy momentum")
    elif t["RSI"] > 75:
        score -= 10; why.append(f"RSI {t['RSI']:.0f} - overbought, risk of pullback")
    if t["MACD_HIST"] > 0 and t["MACD_HIST"] > y["MACD_HIST"]:
        score += 10; why.append("MACD histogram positive and rising")
    if (t["Close"] - t["EMA20"]) / t["ATR"] > 3:
        score -= 15; why.append("Price stretched far above EMA20 (chasing risk)")

    entry = float(t["Close"])
    atr_stop = entry - C.ATR_STOP_MULT * float(t["ATR"])
    swing_stop = float(t["LOW10"]) * 0.995
    stop = max(atr_stop, swing_stop) if swing_stop < entry else atr_stop
    risk = entry - stop
    if risk <= 0 or risk / entry * 100 > C.MAX_STOP_PCT:
        return None
    target = entry + C.REWARD_RISK * risk
    qty = int((C.CAPITAL * C.RISK_PER_TRADE_PCT / 100) // risk)
    qty = max(0, min(qty, int(C.CAPITAL // entry)))

    return Pick(
        symbol=symbol, setup=setup, score=int(max(0, min(100, score))),
        entry=round(entry, 2), stop=round(stop, 2), target=round(target, 2),
        risk_pct=round(risk / entry * 100, 2), reward_pct=round((target - entry) / entry * 100, 2),
        rsi=round(float(t["RSI"]), 1), vol_x=round(vol_x, 2),
        ret_3m_pct=round(float(t["RET63"]) * 100, 1), rs_vs_nifty_pct=round(rs * 100, 1),
        qty=qty, capital_needed=round(qty * entry, 0), trigger=round(float(t["High"]), 2),
        reasons=why, chart=_chart(df),
    )


def scan(universe: str | None = None, top: int | None = None) -> dict:
    regime = market_regime()
    print(f"Nifty 50: {regime['nifty']}   Regime: {regime['label']} - {regime['detail']}")
    symbols = data.load_universe(universe or C.UNIVERSE)
    prices = data.daily(symbols)
    if not prices:
        raise SystemExit("No price data downloaded. Check internet / proxy connection.")

    picks, scanned = [], 0
    for sym, df in prices.items():
        scanned += 1
        try:
            p = evaluate(sym, df, regime["ret63"])
            if p and p.score >= C.MIN_SCORE:
                picks.append(p)
        except Exception as e:
            print(f"  skip {sym}: {e}")
    picks.sort(key=lambda p: (p.score, p.ret_3m_pct), reverse=True)
    as_of = max(d.index[-1] for d in prices.values()).strftime("%Y-%m-%d")
    return {
        "as_of": as_of, "regime": regime, "scanned": scanned,
        "candidates": len(picks), "picks": [asdict(p) for p in picks[: top or C.TOP_N]],
        "prices": prices,  # used by history tracker, not saved
    }
