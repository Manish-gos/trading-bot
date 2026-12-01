"""Upstox data adapter (free API for Upstox account holders).

Setup:
  1. Open an Upstox account, create an app at https://account.upstox.com/developer/apps
  2. Do the daily OAuth login to get an access token (tokens expire every day).
  3. set UPSTOX_ACCESS_TOKEN=<token>   (environment variable - never hard-code it)
  4. In config.py: INTRADAY_DATA_SOURCE = "upstox"

Upstox identifies stocks by instrument key "NSE_EQ|<ISIN>". We download the
public instrument master once a day to map symbol -> key.
Endpoints change between API versions - check https://upstox.com/developer/api-documentation
"""
from __future__ import annotations

import gzip
import io
import json
import os
from functools import lru_cache

import pandas as pd
import requests

from ..network import ca_bundle
from .base import DataFeed

API = "https://api.upstox.com"
INSTRUMENTS = "https://assets.upstox.com/market-quote/instruments/exchange/NSE.json.gz"
_INTERVAL = {"1m": ("minutes", 1), "5m": ("minutes", 5), "15m": ("minutes", 15),
             "30m": ("minutes", 30), "1h": ("hours", 1), "1d": ("days", 1)}


class UpstoxFeed(DataFeed):
    def __init__(self, token: str | None = None):
        self.token = token or os.environ.get("UPSTOX_ACCESS_TOKEN")
        if not self.token:
            raise RuntimeError("Set the UPSTOX_ACCESS_TOKEN environment variable (see docs/INTRADAY.md).")
        self.s = requests.Session()
        self.s.verify = ca_bundle()
        self.s.headers.update({"Authorization": f"Bearer {self.token}", "Accept": "application/json"})

    @lru_cache
    def _keys(self) -> dict[str, str]:
        raw = requests.get(INSTRUMENTS, timeout=30, verify=ca_bundle()).content
        rows = json.load(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw))))
        return {r["trading_symbol"]: r["instrument_key"] for r in rows
                if r.get("segment") == "NSE_EQ" and r.get("instrument_type") == "EQ"}

    def candles(self, symbol: str, interval: str = "5m", days: int = 5) -> pd.DataFrame:
        key = self._keys().get(symbol)
        if not key:
            return pd.DataFrame()
        unit, n = _INTERVAL[interval]
        to = pd.Timestamp.now(tz="Asia/Kolkata").date()
        frm = to - pd.Timedelta(days=days + 3)
        hist = self.s.get(f"{API}/v3/historical-candle/{key}/{unit}/{n}/{to}/{frm}", timeout=20)
        today = self.s.get(f"{API}/v3/historical-candle/intraday/{key}/{unit}/{n}", timeout=20)
        rows = []
        for r in (hist, today):
            if r.ok:
                rows += r.json().get("data", {}).get("candles", [])
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows, columns=["ts", "Open", "High", "Low", "Close", "Volume", "OI"])
        df.index = pd.to_datetime(df.pop("ts")).dt.tz_convert("Asia/Kolkata")
        return df.drop(columns="OI").sort_index().loc[lambda d: ~d.index.duplicated()]

    def ltp(self, symbol: str) -> float:
        key = self._keys()[symbol]
        r = self.s.get(f"{API}/v2/market-quote/ltp", params={"instrument_key": key}, timeout=10)
        r.raise_for_status()
        return float(next(iter(r.json()["data"].values()))["last_price"])
