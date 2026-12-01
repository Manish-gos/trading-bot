# NSE Trading Desk

A local screener for Indian stocks with an HTML dashboard. It:

- **finds swing-trade setups** (holding period 3–15 days) in the Nifty 200 every evening;
- **tracks every pick** afterwards: triggered or not, target or stop hit, P&L;
- **runs a demo intraday scan** (Opening Range Breakout + VWAP) on delayed 5-minute data;
- **builds `reports/dashboard.html`**, a single page with all of the above, charts and explanations.

> Research and education tool. Not investment advice. It suggests trades; it never places them.

**New here? Read the full user guide: [docs/INSTRUCTIONS.md](docs/INSTRUCTIONS.md).** It covers setup, the daily routine, how to read the dashboard, how to place the orders, settings and troubleshooting.

## Quick start
```powershell
cd C:\Users\m.goswami\git\trading-bot
python -m pip install --user -r requirements.txt
python main.py --open
```
Or double-click **`run_daily.bat`**. It scans and then opens the dashboard.

## Commands
| Command | What it does |
|---|---|
| `python main.py` | Swing scan, intraday scan, dashboard |
| `python main.py swing --universe nifty500 --top 15` | Swing scan only, bigger universe |
| `python main.py intraday` | Intraday ORB/VWAP scan only |
| `python main.py dashboard --open` | Rebuild and open the dashboard from saved results |

Run the swing scan **after 3:45 PM IST**. While the market is open it uses the previous day's close.

## Dashboard tabs
- **Overview**: market regime, Nifty chart, top ideas, track-record summary.
- **Swing picks**: table and, for each stock, a candlestick chart with entry, stop and target, the reasons it was picked, and a trade plan.
- **Intraday**: ORB/VWAP signals for the latest session, with 5-minute chart, VWAP and outcome.
- **Track record**: every past pick and what happened to it, win rate and average P&L.
- **How it works**: the full strategy and scoring rules.
- **Intraday & APIs**: what you need for live intraday trading. Same content as `docs/INTRADAY.md`.

## Project layout
```
C:\Users\m.goswami\git\trading-bot
├─ main.py               entry point (CLI)
├─ config.py             all settings: capital, risk %, thresholds
├─ run_daily.bat         scan and open dashboard (double-click / Task Scheduler)
├─ run_intraday.bat      intraday scan only
├─ requirements.txt
├─ bot/
│  ├─ network.py         HTTPS via Windows certificates (works behind corporate proxy)
│  ├─ data.py            NSE index lists, Yahoo daily / 5-minute downloads
│  ├─ indicators.py      EMA, RSI, MACD, ATR, VWAP
│  ├─ swing.py           swing strategy and scoring
│  ├─ history.py         saves picks, simulates outcomes, stats
│  ├─ intraday.py        ORB + VWAP intraday strategy
│  ├─ dashboard.py       builds reports/dashboard.html
│  └─ brokers/           base interface, paper broker, Upstox and Kite data adapters
├─ data/                 universe lists (cached)
├─ docs/INSTRUCTIONS.md  full user guide
├─ docs/INTRADAY.md      intraday requirements, broker APIs, SEBI rules, costs
└─ reports/              dashboard.html, swing_*.json, intraday_latest.json, history.json
```

## Automate it (Windows Task Scheduler)
Runs every weekday at 4:00 PM:
```powershell
schtasks /Create /TN "NSE Swing Scan" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 16:00 /TR "C:\Users\m.goswami\git\trading-bot\run_daily.bat"
```

## Before you trust it
1. Let the **Track record** tab build up over a few weeks. It shows how the rules really perform.
2. Paper trade first, then use small size.
3. Read `docs/INTRADAY.md` before attempting live intraday trading.
