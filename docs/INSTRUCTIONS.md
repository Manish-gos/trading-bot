# NSE Trading Desk – User Instructions

A step-by-step guide to installing, running and using the bot day to day.

> **Important:** This is a research and education tool. It suggests trades based on fixed technical rules. It does **not** place orders and it is **not** investment advice. You are responsible for every trade you take. Start with paper trading.

---

## Contents
1. [What the bot does](#1-what-the-bot-does)
2. [One-time setup](#2-one-time-setup)
3. [Running the bot](#3-running-the-bot)
4. [Your daily routine](#4-your-daily-routine)
5. [Reading the dashboard](#5-reading-the-dashboard)
6. [How to act on a swing pick](#6-how-to-act-on-a-swing-pick)
7. [Using the intraday scanner](#7-using-the-intraday-scanner)
8. [Changing settings (config.py)](#8-changing-settings-configpy)
9. [Run it automatically every day](#9-run-it-automatically-every-day)
10. [Files and folders](#10-files-and-folders)
11. [Troubleshooting](#11-troubleshooting)
12. [FAQ](#12-faq)
13. [Safety rules](#13-safety-rules)

---

## 1. What the bot does

| Part | What it does | When to use |
|---|---|---|
| **Swing scanner** | Scans the Nifty 200 for stocks in an uptrend showing a *breakout* or *pullback* setup. Gives entry, stop-loss, target and quantity. | Every evening after 3:45 PM IST. You trade the next morning and hold 3–15 days. |
| **Track record** | Saves every swing pick and checks what happened next: triggered or not, target hit, stop hit, profit or loss. | Builds up automatically. Review weekly. |
| **Intraday scanner (demo)** | Opening Range Breakout + VWAP signals on 5-minute candles. | For learning and paper trading only. The free data is delayed. |
| **Dashboard** | `reports\dashboard.html`: one page showing all of the above, with charts. | Opens after every run. |

How the strategies work is explained in the dashboard's **How it works** tab.

---

## 2. One-time setup

### 2.1 Install Python
1. Check whether Python is installed by opening **PowerShell** and running:
   ```powershell
   python --version
   ```
   Version 3.10 or newer is needed.
2. If it isn't installed, get it from the Microsoft Store (search "Python 3.13") or from python.org. If you use the python.org installer, tick **"Add Python to PATH"**.

### 2.2 Install the bot's libraries
```powershell
cd C:\Users\m.goswami\git\trading-bot
python -m pip install --user -r requirements.txt
```
You can ignore warnings like `script ... is not on PATH`.

### 2.3 Set your capital and risk
Open `C:\Users\m.goswami\git\trading-bot\config.py` in Notepad or VS Code and change these lines:
```python
CAPITAL = 200_000          # your trading capital in rupees
RISK_PER_TRADE_PCT = 1.0   # max % of capital you accept losing on one trade
```
Save the file.

### 2.4 First test run
```powershell
cd C:\Users\m.goswami\git\trading-bot
python main.py --open
```
It takes 1–2 minutes and should open the dashboard in your browser. If it doesn't, see [Troubleshooting](#11-troubleshooting).

---

## 3. Running the bot

### Easiest: double-click
| File | What it does |
|---|---|
| `run_daily.bat` | Swing scan, intraday scan, opens the dashboard |
| `run_intraday.bat` | Intraday scan only, opens the dashboard |

### From PowerShell
Run these from `C:\Users\m.goswami\git\trading-bot`:

| Command | What it does |
|---|---|
| `python main.py` | Everything: swing, intraday, dashboard |
| `python main.py --open` | Same, then opens the dashboard |
| `python main.py swing` | Swing scan and track record only |
| `python main.py intraday` | Intraday scan only |
| `python main.py dashboard --open` | Rebuilds the page from saved results, without downloading anything |
| `python main.py swing --universe nifty500` | Scan the bigger Nifty 500 list |
| `python main.py swing --universe nifty50 --top 5` | Scan only Nifty 50 and show 5 picks |
| `python main.py swing --universe data\mylist.txt` | Scan your own list of stocks |

### Timing
- **Swing scan:** run after **3:45 PM IST** so it uses the completed daily candle. If you run it while the market is open, it uses the previous day's close and prints a message saying so.
- **Intraday scan:** can be run any time during or after market hours. The data is delayed by Yahoo.

---

## 4. Your daily routine

### Evening (after 3:45 PM): about 15 minutes
1. Double-click `run_daily.bat`.
2. **Overview tab:** check the market regime.
   - **BULLISH**: trade normally.
   - **NEUTRAL**: take only the best 1–2 setups, at half size.
   - **BEARISH**: preferably no new long trades.
3. **Swing picks tab:** click each pick and check:
   - Does the chart look clean, with a clear trend and no huge spike candle?
   - Any **quarterly results, AGM, or big news** in the next 1–2 weeks? Check the NSE website or your broker app. If yes, skip it.
   - Do you already hold a lot of the same sector? Avoid having too many trades in one sector.
4. Shortlist at most 3–5 trades. Note the **Buy above**, **Stop** and **Target** for each.

### Next morning (9:15 AM onwards)
5. Place the orders for your shortlist as described in [section 6](#6-how-to-act-on-a-swing-pick).

### Each day while in a trade
6. Run the bot as usual. The **Track record** tab updates the status of each pick automatically.
7. Move or trail your stop if you follow a trailing plan (see 6.3).

### Weekly (weekend)
8. Review the **Track record** tab: win rate, average profit or loss, and which setup (Breakout or Pullback) works better for you.

---

## 5. Reading the dashboard

### Overview tab
| Item | Meaning |
|---|---|
| Market regime | Nifty vs its 50/200-day EMAs (exponential moving averages). Decides how aggressive to be. |
| Nifty 50 | Last close and daily change |
| Swing setups | How many picks are shown, and how many of the scanned stocks qualified |
| Intraday signals | Number of opening-range-breakout signals in the latest session |
| Track record | Win rate of completed picks |

### Swing picks tab: table columns
| Column | Meaning |
|---|---|
| **Setup** | **Breakout**: closed above its 20-day high on heavy volume. **Pullback**: dipped to its 20-day average in an uptrend and bounced. |
| **Score** | 0–100. Higher means more rules agree. Only 55+ is shown. |
| **Buy above** | Signal day's high. Buy only if the price crosses this next session. |
| **Stop** | Stop-loss price. Exit if the price falls here. |
| **Target** | Profit target, 2× the risk |
| **Risk** | Distance from entry to stop, in % |
| **RSI** | Momentum, 0–100. 50–70 is healthy; above 75 is overbought. |
| **Vol** | Today's volume ÷ 20-day average volume. 1.5x means 50% above normal. |
| **3M** | Stock's return over the last 3 months |
| **Qty** | Shares to buy so that hitting the stop loses about `CAPITAL × RISK_PER_TRADE_PCT` |

Click any row to see:
- the **chart**: candles, 20-day average in blue, 50-day average in orange, and dashed lines for entry, stop and target;
- **Why it was picked**: the rules that passed;
- **Plan**: the exact trade plan;
- **Max loss**: rupees lost if the stop is hit.

### Intraday tab
| Column | Meaning |
|---|---|
| Time | 5-minute candle on which the signal happened |
| Side | **LONG** (buy) or **SHORT** (sell first, buy back later) |
| Entry / Stop / Target | Levels for that signal |
| Vol | Volume on the signal candle vs the normal 5-minute volume |
| Outcome | What happened afterwards in the data we have: Open, Target hit, Stop hit or Squared off |
| P&L | % result |

### Track record tab
| Status | Meaning |
|---|---|
| Pending | Signal was today; the next session hasn't happened yet |
| Not triggered | Next session never crossed "Buy above", so no trade |
| Open | Trade entered, neither stop nor target hit yet |
| Target hit / Stop hit | Trade closed at that level |
| Time exit | Closed after 15 sessions at the closing price |

The P&L figures exclude brokerage and taxes. Your real results will be slightly lower.

---

## 6. How to act on a swing pick

Example pick: **Buy above ₹950.50 · Stop ₹911.33 · Target ₹1,028.84 · Qty 51**

### 6.1 Entry (next morning)
**Option A: stop-limit buy order (recommended).** In your broker app, place:
- Product: **CNC / Delivery** (not intraday)
- Order type: **SL** (stop-loss limit)
- Trigger price: **950.50**
- Limit price: about 0.3–0.5% above the trigger, e.g. **954**
- Quantity: **51**

The order only executes if the price rises through ₹950.50.

**Option B: watch and buy manually.** If the price crosses ₹950.50 during the day, buy with a limit order.

**Skip the trade if:**
- the stock **opens far above** the trigger (more than 2–3%), because the risk is now much bigger than planned; or
- it never crosses the trigger that day. The pick expires; don't chase it later.

### 6.2 Protect it: stop-loss (immediately after the buy executes)
- Place a **GTT** (Good Till Triggered) sell order, or an SL-M sell order, at the **Stop** price (₹911.33).
- Most brokers let you set a **GTT OCO** (one-cancels-other) with both stop and target in one order. This is the easiest option.

### 6.3 Exit
| Situation | Action |
|---|---|
| Price reaches **Target** | Sell all, or sell half and trail the rest |
| Price hits **Stop** | Exit. Never move the stop lower. |
| Price goes up 1R (gain equals the initial risk) | Optional: move the stop to your entry price (breakeven) |
| Trailing (optional) | Raise the stop to just below the 20-day average each evening |
| 15 sessions pass with no result | Exit; the setup didn't work |
| Bad news or results coming | Consider exiting early |

### 6.4 Position-size check
The bot calculates quantity as:
```
Qty = (Capital × Risk%) ÷ (Entry − Stop)
    = (2,00,000 × 1%) ÷ (950.50 − 911.33) = 2,000 ÷ 39.17 ≈ 51 shares
```
So if the stop is hit you lose about ₹2,000, which is 1% of capital.

**Running several trades:**
- Keep total open risk under about 5% of capital (for example, no more than 5 trades at 1% each).
- Make sure the total value of all positions fits within your capital.

---

## 7. Using the intraday scanner

### 7.1 What it is today
- Uses **delayed** Yahoo 5-minute data, so it is **not suitable for live trading**.
- Use it to:
  - learn how Opening Range Breakout signals behave;
  - review the day after the close and see which signals would have worked;
  - paper trade by writing down signals and comparing them with outcomes.

### 7.2 The rules in brief
- The opening range is the high and low of the first 15 minutes (9:15–9:30).
- **LONG:** a 5-minute candle closes above the range high, above VWAP, on at least 1.5× volume.
- **SHORT:** a 5-minute candle closes below the range low, below VWAP, on at least 1.5× volume.
- Stop = middle of the range (at least 0.35% away). Target = 1.5× the risk.
- No new trades after 2:30 PM. Everything is closed by 3:15 PM.

### 7.3 Switching to live broker data (advanced)
Full details are in **`docs\INTRADAY.md`**. In short, for Upstox:
1. Create an app in the Upstox developer console and complete the login to get today's access token.
2. Save the token as an environment variable in PowerShell (this needs repeating daily, because tokens expire):
   ```powershell
   setx UPSTOX_ACCESS_TOKEN "paste-token-here"
   ```
   Then close and reopen PowerShell.
3. In `config.py` set:
   ```python
   INTRADAY_DATA_SOURCE = "upstox"
   ```
4. Run `python main.py intraday`.

Never paste API keys or tokens into `config.py` or any file you share.

---

## 8. Changing settings (config.py)

Edit `C:\Users\m.goswami\git\trading-bot\config.py`, save, and re-run.

### General
| Setting | Default | What it controls |
|---|---|---|
| `UNIVERSE` | `"nifty200"` | Stocks to scan: `nifty50`, `nifty100`, `nifty200`, `nifty500`, or a path to a `.txt` file |
| `CAPITAL` | `200_000` | Your capital (₹), used for quantity |
| `RISK_PER_TRADE_PCT` | `1.0` | % of capital risked per swing trade. 0.5–1% is sensible. |
| `TOP_N` | `10` | Number of picks shown |

### Swing
| Setting | Default | What it controls |
|---|---|---|
| `MIN_PRICE` | `50` | Ignore stocks below this price |
| `MIN_AVG_TURNOVER_CR` | `10` | Minimum daily traded value (₹ crore). Raise it for only very liquid stocks. |
| `ATR_STOP_MULT` | `1.5` | Stop distance in ATRs (average daily ranges). Higher means a wider stop and smaller quantity. |
| `REWARD_RISK` | `2.0` | Target as a multiple of risk |
| `MAX_STOP_PCT` | `8.0` | Skip setups needing a stop wider than this % |
| `MIN_SCORE` | `55` | Minimum score to show. Raise to 70+ for fewer, stronger picks. |
| `MAX_HOLD_DAYS` | `15` | Time exit used in the track record |

### Intraday
| Setting | Default | What it controls |
|---|---|---|
| `INTRADAY_UNIVERSE` | `"nifty50"` | Stocks for the intraday scan |
| `ORB_MINUTES` | `15` | Opening range length in minutes |
| `INTRADAY_REWARD_RISK` | `1.5` | Intraday target multiple |
| `INTRADAY_MIN_VOL_X` | `1.5` | Volume needed on the breakout candle |
| `INTRADAY_RISK_PCT` | `0.5` | % of capital risked per intraday trade |
| `INTRADAY_MIN_STOP_PCT` | `0.35` | Minimum stop distance |
| `OR_WIDTH_PCT` | `(0.4, 2.0)` | Allowed opening-range width in % |
| `INTRADAY_DATA_SOURCE` | `"yahoo"` | `yahoo`, `upstox` or `kite` |

### Your own stock list
Create e.g. `C:\Users\m.goswami\git\trading-bot\data\mylist.txt` with one NSE symbol per line (no `.NS`):
```
RELIANCE
TCS
HDFCBANK
```
Then either:
- set `UNIVERSE = r"C:\Users\m.goswami\git\trading-bot\data\mylist.txt"` in `config.py`, or
- run `python main.py swing --universe data\mylist.txt`.

---

## 9. Run it automatically every day

Use Windows Task Scheduler to run the scan every weekday at 4:00 PM. Run this once in PowerShell:
```powershell
schtasks /Create /TN "NSE Swing Scan" /SC WEEKLY /D MON,TUE,WED,THU,FRI /ST 16:00 /TR "C:\Users\m.goswami\git\trading-bot\run_daily.bat"
```
- The PC must be on and logged in at 4:00 PM.
- To check or remove the task, open **Task Scheduler**, then **Task Scheduler Library**, then **NSE Swing Scan**. Or run:
  ```powershell
  schtasks /Delete /TN "NSE Swing Scan" /F
  ```
- On NSE holidays the scan simply shows the previous session's data again.

---

## 10. Files and folders

```
C:\Users\m.goswami\git\trading-bot
├─ main.py               ← the program you run
├─ config.py             ← YOUR SETTINGS
├─ run_daily.bat         ← double-click: daily scan + dashboard
├─ run_intraday.bat      ← double-click: intraday scan
├─ requirements.txt      ← Python libraries
├─ README.md             ← short overview
├─ docs\
│  ├─ INSTRUCTIONS.md    ← this guide
│  └─ INTRADAY.md        ← intraday requirements, broker APIs, SEBI rules, costs
├─ bot\                  ← program code (no need to edit)
│  ├─ swing.py           swing strategy and scoring
│  ├─ intraday.py        intraday ORB + VWAP strategy
│  ├─ history.py         track record
│  ├─ dashboard.py       builds the HTML page
│  ├─ data.py            downloads stock lists and prices
│  ├─ indicators.py      EMA, RSI, MACD, ATR, VWAP
│  ├─ network.py         secure connections (works on office networks)
│  └─ brokers\           paper broker, Upstox and Kite data adapters
├─ data\                 stock lists (auto-downloaded and cached)
└─ reports\              ← OUTPUT
   ├─ dashboard.html     open this in your browser
   ├─ swing_latest.json  latest swing scan
   ├─ swing_YYYY-MM-DD.json  one file per day (archive)
   ├─ intraday_latest.json
   └─ history.json       track record. BACK THIS UP.
```

**Backups:** `reports\history.json` holds your whole track record. Copy it somewhere safe now and then. Deleting it resets the track record.

**Git:** the project is a git repository. `.gitignore` keeps generated files (`reports\`, cached stock lists, the certificate bundle) and any secrets out of commits. Because `reports\` isn't committed, back up `history.json` separately.

---

## 11. Troubleshooting

| Problem | Fix |
|---|---|
| `python` is not recognized | Install Python (section 2.1) and tick "Add to PATH", or use `py` instead of `python`. |
| `ModuleNotFoundError: No module named 'yfinance'` (or another library) | Run `python -m pip install --user -r requirements.txt` again. |
| `CertificateVerifyError` / SSL errors | The bot already trusts your Windows certificates. If it still fails, delete `data\.ca_bundle.pem` and run again. On VPN, try reconnecting. |
| "NSE list unavailable … using cached/fallback list" | NSE sometimes blocks downloads. The bot uses the last saved list, so this is safe to ignore. |
| "Market still open – using previous close" | Normal before 3:45 PM IST. Run again after the close for today's signals. |
| "N symbols had no data and were skipped" | Yahoo sometimes lacks a stock, e.g. after a symbol change or demerger. Safe to ignore if it's only a few. |
| "No price data downloaded" | No internet, or Yahoo is temporarily blocking you. Wait 10–15 minutes and retry. |
| No swing picks shown | Nothing passed the rules today. This is common in weak markets, and cash is a valid position. Optionally lower `MIN_SCORE`. |
| Dashboard shows old data | Check the "Updated …" time at the top right. Re-run `python main.py --open` and refresh the browser (Ctrl+F5). |
| Intraday scan failed | Usually a network issue, or a broker token problem if you use `upstox`/`kite`. Read the printed error. |
| `.bat` window closes instantly | Open PowerShell in `C:\Users\m.goswami\git\trading-bot` and run `python main.py` to see the error message. |

---

## 12. FAQ

**How accurate is it?**
Nobody can predict prices reliably. The bot finds setups with a defined risk. With a 2:1 reward-to-risk ratio you can be profitable while winning only 40–45% of trades, if you always honour the stop. Your own **Track record** tab shows the real numbers over time.

**Should I take every pick?**
No. Use the list as a shortlist, and apply your own checks: chart, news, results dates, sector concentration.

**Breakout or Pullback: which is better?**
It depends on the market phase. Breakouts work best in strong bull markets; pullbacks in steady trends. Compare them in your track record after a few weeks.

**Can it short sell for swing trades?**
Not currently. Swing picks are long only, because delivery shorting isn't possible in Indian cash equities.

**Can it place orders automatically?**
Not by design. Automating orders requires a broker API, a static IP and compliance with SEBI's algo rules (see `docs\INTRADAY.md`). Paper trade first.

**Does it cost anything?**
No. It uses free Yahoo Finance data. Broker APIs for live intraday data may be paid (see `docs\INTRADAY.md`).

**How do I update the stock list?**
It refreshes automatically from NSE on every run. Index changes are picked up by themselves.

---

## 13. Safety rules

1. **Always place the stop-loss** as soon as you are in a trade. Never move it lower.
2. **Risk at most 1% of capital per trade** and about 5% in total across open trades.
3. **Skip trades with results or major events** due within the holding period.
4. **Paper trade for at least 4–6 weeks** before using real money, then start small.
5. **In a BEARISH regime, mostly stay out.**
6. **Account for costs and tax.** Brokerage, STT, GST and stamp duty reduce returns. Short-term capital gains tax applies to swing trades; intraday profits are taxed as speculative business income.
7. **This is not investment advice.** Consult a SEBI-registered investment adviser for personal financial advice.
