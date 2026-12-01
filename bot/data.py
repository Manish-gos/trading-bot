"""Universe lists and price downloads (Yahoo Finance via yfinance)."""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

from .network import ROOT, ca_bundle, yf_session

FALLBACK = ROOT / "data" / "universe.txt"
INDEX_URLS = {
    n: f"https://archives.nseindia.com/content/indices/ind_{n}list.csv"
    for n in ("nifty50", "nifty100", "nifty200", "nifty500")
}


def load_universe(source: str) -> list[str]:
    if source in INDEX_URLS:
        cache = ROOT / "data" / f"{source}.txt"
        try:
            r = requests.get(INDEX_URLS[source], headers={"User-Agent": "Mozilla/5.0"},
                             timeout=15, verify=ca_bundle())
            r.raise_for_status()
            syms = pd.read_csv(io.StringIO(r.text))["Symbol"].dropna().str.strip().tolist()
            if syms:
                cache.write_text("\n".join(syms))
                print(f"Universe: {len(syms)} symbols from NSE ({source}).")
                return syms
        except Exception as e:
            print(f"NSE list unavailable ({e.__class__.__name__}); using cached/fallback list.")
        source = str(cache if cache.exists() else FALLBACK)
    path = Path(source)
    if not path.is_absolute() and not path.exists():
        path = ROOT / path          # relative paths are taken from the project folder
    source = str(path)
    syms = [l.strip().upper().removesuffix(".NS") for l in Path(source).read_text().splitlines()
            if l.strip() and not l.startswith("#")]
    print(f"Universe: {len(syms)} symbols from {Path(source).name}.")
    return syms


def now_ist() -> pd.Timestamp:
    return pd.Timestamp.now(tz="Asia/Kolkata")


def market_closed_today() -> bool:
    t = now_ist()
    return t.weekday() >= 5 or (t.hour * 60 + t.minute) >= 15 * 60 + 45


def _split(raw: pd.DataFrame, symbols: list[str]) -> dict[str, pd.DataFrame]:
    out = {}
    for s in symbols:
        try:
            df = raw[f"{s}.NS"] if isinstance(raw.columns, pd.MultiIndex) else raw
            df = df.dropna(subset=["Close"])
            if not df.empty:
                out[s] = df
        except KeyError:
            pass
    return out


def daily(symbols: list[str], period: str = "18mo") -> dict[str, pd.DataFrame]:
    """Daily OHLCV. Drops today's unfinished bar while the market is open."""
    print(f"Downloading daily data for {len(symbols)} stocks...")
    raw = yf.download([f"{s}.NS" for s in symbols], period=period, interval="1d",
                      group_by="ticker", auto_adjust=True, threads=True,
                      progress=False, session=yf_session())
    out = _split(raw, symbols)
    if not market_closed_today():
        today = now_ist().date()
        out = {s: (d.iloc[:-1] if d.index[-1].date() == today else d) for s, d in out.items()}
        print("  Market still open - using previous close (run after 3:45 PM IST for today's).")
    if len(out) < len(symbols):
        print(f"  {len(symbols) - len(out)} symbols had no data and were skipped.")
    return out


def intraday(symbols: list[str], interval: str = "5m", period: str = "5d") -> dict[str, pd.DataFrame]:
    print(f"Downloading {interval} intraday data for {len(symbols)} stocks (Yahoo, delayed)...")
    raw = yf.download([f"{s}.NS" for s in symbols], period=period, interval=interval,
                      group_by="ticker", auto_adjust=False, threads=True,
                      progress=False, session=yf_session())
    out = _split(raw, symbols)
    for s, d in out.items():
        d.index = d.index.tz_convert("Asia/Kolkata") if d.index.tz else d.index.tz_localize("Asia/Kolkata")
    return out


def index_daily(symbol: str = "^NSEI", period: str = "18mo") -> pd.Series:
    n = yf.download(symbol, period=period, auto_adjust=True, progress=False, session=yf_session())
    if isinstance(n.columns, pd.MultiIndex):
        n.columns = n.columns.get_level_values(0)
    c = n["Close"].dropna() if "Close" in n else pd.Series(dtype=float)
    if not market_closed_today() and len(c) and c.index[-1].date() == now_ist().date():
        c = c.iloc[:-1]
    return c
