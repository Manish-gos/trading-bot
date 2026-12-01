"""Paper trading: records simulated orders to reports/paper_orders.csv.
Use this for a few weeks before you ever risk real money."""
from __future__ import annotations

import csv
import uuid
from datetime import datetime

from ..network import ROOT
from .base import OrderClient

LOG = ROOT / "reports" / "paper_orders.csv"
FIELDS = ["id", "time", "symbol", "side", "qty", "price", "stop", "target", "tag"]


class PaperBroker(OrderClient):
    def place(self, symbol, side, qty, price=None, stop=None, target=None, tag=""):
        oid = uuid.uuid4().hex[:8]
        new = not LOG.exists()
        LOG.parent.mkdir(exist_ok=True)
        with LOG.open("a", newline="") as f:
            w = csv.DictWriter(f, FIELDS)
            if new:
                w.writeheader()
            w.writerow({"id": oid, "time": datetime.now().isoformat(timespec="seconds"),
                        "symbol": symbol, "side": side, "qty": qty, "price": price,
                        "stop": stop, "target": target, "tag": tag})
        return oid

    def positions(self):
        if not LOG.exists():
            return []
        with LOG.open() as f:
            return list(csv.DictReader(f))
