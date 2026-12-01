"""All tunable settings in one place. Edit and re-run."""

# ---------------- general
UNIVERSE = "nifty200"          # nifty50 | nifty100 | nifty200 | nifty500 | path to .txt
CAPITAL = 200_000              # trading capital in Rs (used for position sizing)
RISK_PER_TRADE_PCT = 1.0       # % of capital you are willing to lose per trade
TOP_N = 10                     # how many picks to show

# ---------------- swing strategy
MIN_PRICE = 50                 # skip penny stocks
MIN_AVG_TURNOVER_CR = 10       # min 20-day avg traded value (Rs crore)
ATR_STOP_MULT = 1.5            # stop = entry - 1.5 x ATR (or 10-day swing low)
REWARD_RISK = 2.0              # target = entry + 2R
MAX_STOP_PCT = 8.0             # skip setups whose stop is further than this
MIN_SCORE = 55                 # minimum score to be listed
MAX_HOLD_DAYS = 15             # open pick is closed as "time exit" after this many sessions

# ---------------- intraday strategy (demo on delayed 5-minute data)
INTRADAY_UNIVERSE = "nifty50"
INTRADAY_INTERVAL = "5m"
ORB_MINUTES = 15               # opening range = first 15 minutes (9:15 - 9:30)
INTRADAY_REWARD_RISK = 1.5
INTRADAY_MIN_VOL_X = 1.5       # breakout candle volume vs average 5m volume
INTRADAY_RISK_PCT = 0.5        # % of capital risked per intraday trade
INTRADAY_MIN_STOP_PCT = 0.35   # stop at least this far from entry (costs+noise)
OR_WIDTH_PCT = (0.4, 2.0)      # skip stocks whose opening range is narrower/wider than this %
INTRADAY_DATA_SOURCE = "yahoo" # yahoo (free, delayed) | upstox | kite  -> see docs/INTRADAY.md
