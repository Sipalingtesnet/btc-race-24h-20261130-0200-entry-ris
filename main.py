"""RidePulse: deterministic long-only momentum bot for bars-replay/v1."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# ---- Tuned strategy parameters ----
FAST_EMA = 8             # fast EMA length
SLOW_EMA = 3             # slow EMA length (fast must exceed slow)
MOM_LEN = 110            # momentum lookback in bars
ENTRY_MOM_BPS = 6.0      # minimum trailing momentum to enter
EXIT_MOM_BPS = -15.0     # exit when trailing momentum turns too negative
TRAIL_BPS = 20           # trailing stop from the position's peak close
STOP_BPS = 10            # hard stop from the estimated entry
MAX_HOLD_BARS = 30     # maximum bars in a position
MAX_SLIPPAGE_BPS = 200   # guard against an unexpectedly large next-open gap
CASH_FRACTION = 995      # spend 99.5% of cash, leaving room for the 4 bps fee
MIN_HISTORY = MOM_LEN + 1

STATE = {"closes": [], "entry": 0, "hold": 0, "peak": 0}


def ema(values, period):
    alpha = 2.0 / (period + 1.0)
    seed = sum(values[:period]) / period
    for value in values[period:]:
        seed += alpha * (value - seed)
    return seed


def on_batch(state, batch):
    bar = state.latest.get("CBBTC")
    if bar is None:
        return []
    close = int(bar["c"])
    closes = STATE["closes"]
    if STATE["entry"] and STATE["hold"] > 0:
        STATE["hold"] += 1
        STATE["peak"] = max(STATE["peak"], close)
    else:
        STATE["entry"] = 0
        STATE["hold"] = 0
        STATE["peak"] = 0
    orders = []
    held = "CBBTC" in state.positions

    if held:
        entry = STATE["entry"] or int(state.positions["CBBTC"].cost)
        move = 10000.0 * (close - entry) / entry
        fall = 10000.0 * (STATE["peak"] - close) / STATE["peak"] if STATE["peak"] else 0.0
        mom = 10000.0 * (close - closes[-1 - MOM_LEN]) / closes[-1 - MOM_LEN]
        if mom <= EXIT_MOM_BPS or fall >= TRAIL_BPS or move <= -STOP_BPS or STATE["hold"] >= MAX_HOLD_BARS:
            orders.append({"side": "sell", "symbol": "CBBTC",
                           "qty": state.positions["CBBTC"].qty,
                           "max_slippage_bps": MAX_SLIPPAGE_BPS})
            STATE["entry"] = 0
            STATE["hold"] = 0
            STATE["peak"] = 0
    elif state.cash > 0 and len(closes) >= MIN_HISTORY:
        mom = 10000.0 * (close - closes[-1 - MOM_LEN]) / closes[-1 - MOM_LEN]
        fast = ema(closes, FAST_EMA)
        slow = ema(closes, SLOW_EMA)
        if mom >= ENTRY_MOM_BPS and fast > slow:
            amount = min(state.cash * CASH_FRACTION // 1000, state.weight_room("CBBTC"))
            if amount >= 1_000_000:
                orders.append({"side": "buy", "symbol": "CBBTC",
                               "notional_quote_units": amount,
                               "max_slippage_bps": MAX_SLIPPAGE_BPS})
                STATE["entry"] = close
                STATE["hold"] = 0
                STATE["peak"] = close

    closes.append(close)
    return orders


makefun_bars.run(on_batch)
