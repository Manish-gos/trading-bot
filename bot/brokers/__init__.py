"""Broker adapters. Each one exposes the same small interface (see base.py),
so the strategy code does not care where data comes from.

    from bot.brokers import get_feed
    feed = get_feed("upstox")
    df = feed.candles("RELIANCE", "5m", days=5)
"""
from .base import DataFeed, OrderClient
from .paper import PaperBroker


def get_feed(name: str) -> DataFeed:
    name = name.lower()
    if name == "upstox":
        from .upstox import UpstoxFeed
        return UpstoxFeed()
    if name == "kite":
        from .kite import KiteFeed
        return KiteFeed()
    raise ValueError(f"Unknown data source '{name}'. Use yahoo, upstox or kite.")


__all__ = ["DataFeed", "OrderClient", "PaperBroker", "get_feed"]
