# Going from swing to intraday: what you need

Swing trading uses end-of-day data, and you make decisions in the evening. Intraday is a different job:

| | Swing (current bot) | Intraday |
|---|---|---|
| Data | End-of-day, free (Yahoo) | **Real-time** ticks or 1–5 min candles, from a broker or a paid vendor |
| Decision time | Evening, unhurried | Seconds, during 9:15–15:30 |
| Holding period | 3–15 days | Minutes to hours, **closed by 15:15–15:20** |
| Execution | You place orders manually | Usually automated through a broker API |
| Costs impact | Small vs a 5–10% move | Large vs a 0.3–1% move |
| Machine | Any PC, run once a day | Always on during market hours, **static IP** |

The **Intraday** tab already runs an Opening Range Breakout + VWAP strategy on *delayed* Yahoo 5-minute data (`bot/intraday.py`). That's fine for learning. To run it live you need the pieces below.

## 1. Requirements

1. **Real-time data.** Use a broker WebSocket feed, or an NSE-authorised vendor (TrueData, Global Datafeeds).
2. **A broker trading API.** You need it to place, modify and cancel orders and to read positions.
3. **Historical intraday data.** Get 6–12 months of 1–5 minute data for backtesting.
4. **An always-on machine with a static IP.** This can be a PC on a static-IP connection, or a cloud VM in Mumbai (for example AWS ap-south-1 with an Elastic IP).
5. **Daily login.** Broker tokens expire every day and logging in needs 2FA/TOTP. Keep the API key, secret and token in environment variables, never in code.
6. **A risk manager.** It should enforce:
   - a maximum loss per day
   - a maximum number of open positions
   - a maximum number of orders per minute
   - a kill switch
   - square-off of all positions by 15:15
7. **Monitoring.** Log every order and error, send Telegram or email alerts, and keep a trade database (SQLite is enough).

## 2. Broker APIs in India (check current terms, they change)

| Broker | API | Cost (approx.) | Python | Notes |
|---|---|---|---|---|
| Zerodha | Kite Connect | Paid monthly plan for live + historical data. A free "personal" tier allows orders without data. | `kiteconnect` | Most mature, large community. Adapter: `bot/brokers/kite.py` |
| Upstox | Upstox API v2/v3 | Free for account holders | `upstox-python-sdk` or REST | WebSocket feed + candles. Adapter: `bot/brokers/upstox.py` |
| Angel One | SmartAPI | Free | `smartapi-python` | WebSocket, historical candles, TOTP login |
| Dhan | DhanHQ | Trading API free; data API may need a subscription | `dhanhq` | Super orders (entry + SL + target) |
| Fyers | Fyers API v3 | Free | `fyers-apiv3` | Popular with algo hobbyists |
| ICICI Direct | Breeze | Free | `breeze-connect` | 1-second and 1-minute history |
| Kotak / Finvasia | Neo / Shoonya | Free | vendor SDKs | Low or zero brokerage |

Pick the broker you already trade with. What matters most is uptime on volatile days.

## 3. Regulation (SEBI retail algo framework, phased in from 2025)

- API orders go through your broker, are tagged, and must come from a **whitelisted static IP**.
- Above the exchange's orders-per-second threshold, a strategy must be **registered** with the exchange through the broker.
- Running your own algo for your own account is allowed. Selling signals or algos to others requires SEBI registration (for example as a Research Analyst).
- Read your broker's latest circular before going live.

## 4. Costs and tax

- **Per-trade charges:**
  - brokerage (often ₹20 or 0.03%)
  - STT on the sell side
  - exchange transaction charges
  - SEBI fee
  - GST
  - stamp duty

  A ₹1 lakh round trip costs roughly ₹40–70.
- **Slippage:** market orders at breakouts often slip 0.05–0.2%. Model this in backtests.
- **Tax:** intraday equity profit is **speculative business income**, taxed at your slab rate.
- **Leverage:** intraday (MIS) leverage magnifies losses as much as gains.

## 5. Architecture

```
          daily login (OAuth/TOTP)
                   |
 WebSocket ticks -> candle builder (1m/5m) -> strategy (ORB, VWAP...) -> signal
                                                                         |
                       risk manager (size, daily loss, max trades, kill switch)
                                                                         |
                order manager (entry + SL order, track fills, 15:15 square-off)
                                                                         |
                          logs + Telegram alerts + dashboard.html
```

What already exists in this project:

| Component | File |
|---|---|
| Strategy | `bot/intraday.py` |
| Data adapters | `bot/brokers/upstox.py`, `bot/brokers/kite.py` (REST candles) |
| Paper order manager | `bot/brokers/paper.py` |
| Dashboard | `reports/dashboard.html` |

Still to build for live trading:
- the WebSocket candle builder
- the risk manager
- live order placement

## 6. Step-by-step

1. **Open an API-enabled account.** Upstox, Angel One and Fyers are free to start. Create an app to get an API key and secret.
2. **Set your token** (Upstox example), in PowerShell:
   ```powershell
   setx UPSTOX_ACCESS_TOKEN "your-token"
   ```
   Then set `INTRADAY_DATA_SOURCE = "upstox"` in `config.py` and run `python main.py intraday`.
3. **Backtest** the ORB/VWAP rules on 6–12 months of 5-minute data, **including costs and slippage**.
4. **Paper trade live** for at least 4 weeks with `PaperBroker` and compare the results to the backtest.
5. **Go live small.** Only after paper trading, add real order placement with the broker SDK. Start with tiny size, a hard daily loss limit and a manual kill switch.

> SEBI studies show most retail intraday and F&O traders lose money. Treat this as a learning project first.
