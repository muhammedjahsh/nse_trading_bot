"""
Market data feed. Wraps Kite's websocket ticker for live ticks, and
builds rolling OHLC candles that get handed to the strategy engine.
"""
import pandas as pd
from kiteconnect import KiteTicker
from config import settings
from core.logger_config import logger


class DataFeed:
    def __init__(self, instrument_tokens: list[int], on_candle_callback):
        """
        instrument_tokens: list of Kite instrument tokens to subscribe to.
        on_candle_callback: function(token, candle_df) called on each new candle.
        """
        self.tokens = instrument_tokens
        self.on_candle_callback = on_candle_callback
        self.ticker = KiteTicker(settings.kite_api_key, settings.kite_access_token)
        self._buffers = {token: [] for token in instrument_tokens}

        self.ticker.on_ticks = self._on_ticks
        self.ticker.on_connect = self._on_connect
        self.ticker.on_close = self._on_close

    def _on_connect(self, ws, response):
        logger.info(f"WebSocket connected. Subscribing to {len(self.tokens)} instruments.")
        ws.subscribe(self.tokens)
        ws.set_mode(ws.MODE_FULL, self.tokens)

    def _on_close(self, ws, code, reason):
        logger.warning(f"WebSocket closed: {code} — {reason}")

    def _on_ticks(self, ws, ticks):
        for tick in ticks:
            token = tick["instrument_token"]
            self._buffers[token].append({
                "timestamp": tick["timestamp"],
                "price": tick["last_price"],
                "volume": tick.get("volume_traded", 0),
            })
            # Simplified: resample into 1-min candles once enough ticks accumulate.
            # In production, use a proper time-based resampler per token.
            if len(self._buffers[token]) >= 20:
                df = pd.DataFrame(self._buffers[token])
                self.on_candle_callback(token, df)
                self._buffers[token] = []

    def start(self, threaded: bool = True):
        self.ticker.connect(threaded=threaded)

    def get_historical(self, broker_client, instrument_token, from_date, to_date, interval="5minute"):
        data = broker_client.get_historical_data(instrument_token, from_date, to_date, interval)
        return pd.DataFrame(data)
