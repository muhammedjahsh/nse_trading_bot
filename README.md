# NSE Trading Bot — Starter Framework

A modular, broker-agnostic scaffold for building an automated trading bot for NSE using Python.

⚠️ **Before going live**: SEBI's 2025–26 retail algo trading framework requires strategies to be
registered with your broker and tagged with an exchange-issued Algo-ID before placing real orders.
Paper-trade and backtest freely; register with your broker before connecting to real capital.
This code is educational scaffolding, not financial advice — trading involves risk of loss.

## Folder structure

```
nse_trading_bot/
├── main.py                  # entry point — wires everything together
├── config.py                 # loads settings/env vars
├── .env.example               # template for secrets
├── requirements.txt
├── core/
│   ├── broker_client.py       # broker API wrapper (Kite Connect example)
│   ├── data_feed.py           # websocket ticks + historical data
│   ├── risk_manager.py        # position sizing, stop-loss, daily loss limit
│   ├── order_manager.py       # order placement/tracking/retries
│   ├── portfolio.py            # positions & P&L tracking
│   ├── logger_config.py        # loguru setup + Telegram alerts
│   └── scheduler.py             # market hours / holiday calendar
├── strategies/
│   ├── base_strategy.py        # abstract strategy interface
│   └── ma_crossover.py          # example: moving average crossover
├── data/
│   └── trades.db                # sqlite db (created at runtime)
└── logs/
    └── bot.log
```

## How the pieces connect

1. `data_feed.py` streams live ticks (or you replay historical candles for backtests).
2. Each new candle/tick is passed to a `Strategy` object (`strategies/`), which returns a signal:
   `BUY`, `SELL`, or `HOLD`.
3. Any non-`HOLD` signal goes through `risk_manager.py` — it can veto the trade (position limits,
   daily loss cap already hit, etc.) or approve it with a calculated quantity.
4. Approved signals go to `order_manager.py`, which talks to `broker_client.py` to actually place
   the order, and updates `portfolio.py` on fills.
5. Everything is logged via `logger_config.py`, with critical events (fills, errors, daily loss
   limit hit) also pushed to Telegram.

## Getting started

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in your broker API key/secret
python main.py --mode paper     # dry-run, no real orders
python main.py --mode live      # places real orders (only after broker registration!)
```

## Design principles baked into this scaffold

- **Strategy code never talks to the broker directly.** It only emits signals. This means the
  exact same strategy class can run in backtest, paper, or live mode unchanged.
- **Risk manager sits between strategy and orders as a hard gate**, not a suggestion.
- **Everything is logged and alertable** — you want to know the instant something goes wrong,
  not find out at day's end.
