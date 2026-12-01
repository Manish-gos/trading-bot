"""NSE Trading Desk - command line entry point.

    python main.py              # swing scan + intraday scan + dashboard (default)
    python main.py swing        # swing scan + update track record + dashboard
    python main.py intraday     # intraday ORB/VWAP scan + dashboard
    python main.py dashboard    # rebuild dashboard from saved results
    python main.py swing --universe nifty500 --top 15 --open

Research tool only - not investment advice.
"""
from __future__ import annotations

import argparse
import json
import sys
import warnings
import webbrowser

warnings.filterwarnings("ignore")

from bot import dashboard, history  # noqa: E402
from bot.network import ROOT  # noqa: E402

REPORTS = ROOT / "reports"


def _save(name: str, obj: dict) -> None:
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / name).write_text(json.dumps(obj, indent=1), encoding="utf-8")


def run_swing(universe: str | None, top: int | None) -> None:
    from bot import swing
    res = swing.scan(universe, top)
    prices = res.pop("prices")
    _save("swing_latest.json", res)
    _save(f"swing_{res['as_of']}.json", {k: v for k, v in res.items()})

    rows = history.add_picks(history.load(), res["as_of"], res["picks"])
    rows = history.update(rows, prices)
    history.save(rows)

    print(f"\nTop swing setups (data as of {res['as_of']}):")
    if not res["picks"]:
        print("  None passed the filters. Cash is a position too.")
    for i, p in enumerate(res["picks"], 1):
        print(f"  {i:>2}. {p['symbol']:<12} {p['setup']:<9} score {p['score']:>3}  "
              f"buy>{p['trigger']:>9.2f}  SL {p['stop']:>9.2f}  T {p['target']:>9.2f}  qty {p['qty']}")
    s = history.stats(rows)
    print(f"\nTrack record: {s['total']} picks, {s['open']} open, {s['closed']} closed, "
          f"win rate {s['win_rate'] if s['win_rate'] is not None else '-'}%")


def run_intraday(universe: str | None) -> None:
    from bot import intraday
    res = intraday.scan(universe)
    _save("intraday_latest.json", res)
    print(f"\nIntraday ORB/VWAP signals - session {res['session']} ({res['source']}, delayed):")
    if not res["signals"]:
        print("  None.")
    for s in res["signals"]:
        print(f"  {s['time']} {s['symbol']:<12} {s['side']:<5} entry {s['entry']:>9.2f} "
              f"SL {s['stop']:>9.2f} T {s['target']:>9.2f}  -> {s['status']} ({s['pnl_pct']:+.2f}%)")


def main() -> None:
    ap = argparse.ArgumentParser(description="NSE swing + intraday screener with HTML dashboard")
    ap.add_argument("cmd", nargs="?", default="all", choices=["all", "swing", "intraday", "dashboard"])
    ap.add_argument("--universe", help="override config universe (nifty50/100/200/500 or .txt path)")
    ap.add_argument("--top", type=int, help="number of swing picks")
    ap.add_argument("--open", action="store_true", help="open the dashboard in your browser")
    a = ap.parse_args()

    if a.cmd in ("all", "swing"):
        run_swing(a.universe, a.top)
    if a.cmd in ("all", "intraday"):
        try:
            run_intraday(None if a.cmd == "all" else a.universe)
        except Exception as e:
            print(f"Intraday scan failed: {e}")
    path = dashboard.build()
    print(f"\nDashboard: {path}")
    print("Research tool only - not investment advice.")
    if a.open:
        webbrowser.open(f"file:///{path}")


if __name__ == "__main__":
    sys.exit(main())
