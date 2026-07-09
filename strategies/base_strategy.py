"""
Abstract strategy interface. Every strategy takes OHLC data in and
returns a signal — it never touches the broker directly. This is what
lets the exact same class run in backtest, paper, and live mode.
"""
from abc import ABC, abstractmethod
import pandas as pd


class Signal:
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class BaseStrategy(ABC):
    def __init__(self, symbol: str):
        self.symbol = symbol

    @abstractmethod
    def generate_signal(self, candles: pd.DataFrame) -> str:
        """
        candles: DataFrame with columns [timestamp, open, high, low, close, volume]
        Returns one of Signal.BUY / Signal.SELL / Signal.HOLD
        """
        raise NotImplementedError
