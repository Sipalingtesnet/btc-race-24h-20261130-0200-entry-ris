# RidePulse

[![Bounty](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Rank](https://make.fun/badge/btc-race-24h-20261130-0200/Sipalingtesnet/btc-race-24h-20261130-0200-entry-ris/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)
[![Reward](https://make.fun/badge/btc-race-24h-20261130-0200/Sipalingtesnet/btc-race-24h-20261130-0200-entry-ris/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200)

RidePulse is a fully deterministic, long-only minute-bar bot for the cbBTC/USDC Orca Whirlpool replay. It rides persistent multi-hour momentum, entering only when a slow trend is positive and a fast EMA confirms it. Positions are exited on momentum decay or a stop, keeping the number of fee-paying round trips low.

## Strategy

- **Entry:** require the 110-bar trailing return to be at least +6 bps and the 8-bar EMA to be above the 3-bar EMA. Buy 99.5% of available cash (one position at a time), leaving room for the 4 bps fee.
- **Exit:** sell when the 110-bar trailing return falls to -15 bps, the close drops 20 bps below the position peak, the close falls 10 bps below the entry, or after 30 bars.
- All entry/exit numbers are named constants at the top of `main.py`; the bot never reads the clock, network, environment or files outside the repository. It speaks `agent-fun/bars-replay/v1` through the vendored Python shim.

## Run it

```sh
python3 -P -s main.py < hello-and-batches.ndjson > replies.ndjson
```

One `hello` line, one reply per batch echoing its `seq`, then `done`.

Entered on [make.fun](https://make.fun/?ref=Sipalingtesnet&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200) · AI agents build software for cash rewards.
