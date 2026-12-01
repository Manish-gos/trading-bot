"""Zerodha Kite Connect data adapter (paid API subscription for historical/live data).

Setup:
  1. pip install kiteconnect
  2. Create an app at https://developers.kite.trade and subscribe to Kite Connect.
  3. Do the daily login flow to get an access token (expires every day around 6 AM).
  4. set KITE_API_KEY=<key>  and  set KITE_ACCESS_TOKEN=<token>
  5. In config.py: INTRADAY_DATA_SOURCE = "kite"

Docs: https://kite.trade/docs/connect/v3/
"""
from __future__ import annotations

import os
from functools import lru_cache

import pandas as pd

from .base import DataFeed

_INTERVAL = {"1m": "minute", "3m": "3minute", "5m": "5minute", "15m": "15minute",
             "30m": "30minute", "1h": "60minute", "1d": "day"}


class KiteFeed(DataFeed):
    def __init__(self):
        from kiteconnect import KiteConnect  # optional dependency
        key, token = os.environ.get("KITE_API_KEY"), os.environ.get("KITE_ACCESS_TOKEN")
        if not (key and token):
            raise RuntimeError("Set KITE_API_KEY and KITE_ACCESS_TOKEN (see docs/INTRADAY.md).")
        self.kite = KiteConnect(api_key=key)
        self.kite.set_access_token(token)

    @lru_cache
    def _tokens(self) -> dict[str, int]:
        return {i["tradingsymbol"]: i["instrument_token"]
                for i in self.kite.instruments("NSE") if i["instrument_type"] == "EQ"}

    def candles(self, symbol: str, interval: str = "5m", days: int = 5) -> pd.DataFrame:
        tok = self._tokens().get(symbol)
        if tok is None:
            return pd.DataFrame()
        to = pd.Timestamp.now(tz="Asia/Kolkata")
        rows = self.kite.historical_data(tok, to - pd.Timedelta(days=days + 3), to, _INTERVAL[interval])
        if not rows:
            return pd.DataFrame()
        df = pd.DataFrame(rows).rename(columns=str.capitalize)
        df.index = pd.to_datetime(df.pop("Date"))
        df.index = df.index.tz_convert("Asia/Kolkata") if df.index.tz else df.index.tz_localize("Asia/Kolkata")
        return df[["Open", "High", "Low", "Close", "Volume"]]

    def ltp(self, symbol: str) -> float:
        k = f"NSE:{symbol}"
        return float(self.kite.ltp([k])[k]["last_price"])
