"""Common interface every broker adapter implements."""
from __future__ import annotations

from abc import ABC, abstractmethod

import pandas as pd


class DataFeed(ABC):
    """Market data. candles() must return a DataFrame indexed by IST timestamps
    with columns Open, High, Low, Close, Volume (same shape as yfinance)."""

    @abstractmethod
    def candles(self, symbol: str, interval: str = "5m", days: int = 5) -> pd.DataFrame: ...

    def ltp(self, symbol: str) -> float:
        """Last traded price (optional)."""
        raise NotImplementedError


class OrderClient(ABC):
    """Order placement. Only PaperBroker is implemented in this project on purpose:
    the bot SUGGESTS trades, you place them. See docs/INTRADAY.md before going live."""

    @abstractmethod
    def place(self, symbol: str, side: str, qty: int, price: float | None = None,
              stop: float | None = None, target: float | None = None, tag: str = "") -> str: ...

    @abstractmethod
    def positions(self) -> list[dict]: ...
