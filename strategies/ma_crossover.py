"""
Example strategy: simple/exponential moving average crossover.
Replace with your own logic — this is just to show the interface.
"""
import pandas_ta as ta
from strategies.base_strategy import BaseStrategy, Signal


class MACrossoverStrategy(BaseStrategy):
    def __init__(self, symbol: str, fast_period: int = 9, slow_period: int = 21):
        super().__init__(symbol)
        self.fast_period = fast_period
        self.slow_period = slow_period
        self._last_position = None  # tracks whether we're currently "in" a long

    def generate_signal(self, candles) -> str:
        if len(candles) < self.slow_period + 1:
            return Signal.HOLD

        candles = candles.copy()
        candles["ema_fast"] = ta.ema(candles["close"], length=self.fast_period)
        candles["ema_slow"] = ta.ema(candles["close"], length=self.slow_period)

        prev = candles.iloc[-2]
        curr = candles.iloc[-1]

        crossed_up = prev["ema_fast"] <= prev["ema_slow"] and curr["ema_fast"] > curr["ema_slow"]
        crossed_down = prev["ema_fast"] >= prev["ema_slow"] and curr["ema_fast"] < curr["ema_slow"]

        if crossed_up and self._last_position != "LONG":
            self._last_position = "LONG"
            return Signal.BUY
        elif crossed_down and self._last_position == "LONG":
            self._last_position = None
            return Signal.SELL

        return Signal.HOLD
