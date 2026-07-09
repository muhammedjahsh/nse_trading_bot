"""
Entry point. Wires data feed -> strategy -> risk manager -> order manager.

Usage:
    python main.py                # runs in mode set by TRADING_MODE in .env
"""
import time
from config import settings
from core.logger_config import logger, alert
from core.broker_client import BrokerClient
from core.portfolio import Portfolio
from core.risk_manager import RiskManager
from core.order_manager import OrderManager
from core.scheduler import is_market_open, should_square_off
from strategies.ma_crossover import MACrossoverStrategy
import pandas as pd

# --- Configuration for this run ---
WATCHLIST = {
    # symbol: instrument_token  (look these up via kite.instruments() once and cache them)
    "RELIANCE": 738561,
    "TCS": 2953217,
}


def build_candles_from_ticks(tick_df):
    """Convert a raw tick buffer into a single OHLC row (very simplified)."""
    return {
        "open": tick_df["price"].iloc[0],
        "high": tick_df["price"].max(),
        "low": tick_df["price"].min(),
        "close": tick_df["price"].iloc[-1],
        "volume": tick_df["volume"].iloc[-1],
    }


def main():
    logger.info(f"Starting NSE trading bot in '{settings.trading_mode}' mode")

    broker = BrokerClient()
    portfolio = Portfolio()
    risk_manager = RiskManager()
    order_manager = OrderManager(broker, portfolio, risk_manager)

    strategies = {symbol: MACrossoverStrategy(symbol) for symbol in WATCHLIST}
    candle_history = {symbol: [] for symbol in WATCHLIST}

    def on_candle(instrument_token, tick_df):
        symbol = next((s for s, t in WATCHLIST.items() if t == instrument_token), None)
        if not symbol:
            return

        candle = build_candles_from_ticks(tick_df)
        candle_history[symbol].append(candle)

        
        df = pd.DataFrame(candle_history[symbol])

        signal = strategies[symbol].generate_signal(df)
        if signal != "HOLD":
            order_manager.execute(signal, symbol, price=candle["close"])

    from core.data_feed import DataFeed
    feed = DataFeed(list(WATCHLIST.values()), on_candle)

    try:
        feed.start(threaded=True)
        while True:
            if not is_market_open():
                logger.info("Market closed. Sleeping...")
                time.sleep(60)
                continue

            if should_square_off() and portfolio.get_open_symbols():
                logger.info("Square-off time reached — closing all open positions.")
                for symbol in portfolio.get_open_symbols():
                    price = broker.get_ltp(f"NSE:{symbol}")
                    order_manager.execute("SELL", symbol, price)

            time.sleep(5)

    except KeyboardInterrupt:
        logger.info("Shutting down gracefully.")
    except Exception as e:
        alert(f"Bot crashed: {e}")
        raise


if __name__ == "__main__":
    main()
