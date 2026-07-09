"""
Broker abstraction. This example wraps Kite Connect (Zerodha).
Swap this class out for Upstox / Angel One SmartAPI / Fyers — keep the
same method names so the rest of the bot doesn't need to change.
"""
from kiteconnect import KiteConnect
from config import settings
from core.logger_config import logger, alert


class BrokerClient:
    def __init__(self):
        self.kite = KiteConnect(api_key=settings.kite_api_key)
        if settings.kite_access_token:
            self.kite.set_access_token(settings.kite_access_token)

    def get_login_url(self) -> str:
        """First-time auth: visit this URL, log in, capture request_token."""
        return self.kite.login_url()

    def generate_session(self, request_token: str) -> str:
        """Exchange request_token for an access_token (store it in .env)."""
        data = self.kite.generate_session(request_token, api_secret=settings.kite_api_secret)
        return data["access_token"]

    def get_ltp(self, symbol: str) -> float:
        """symbol format: 'NSE:RELIANCE'"""
        quote = self.kite.ltp([symbol])
        return quote[symbol]["last_price"]

    def get_historical_data(self, instrument_token: int, from_date, to_date, interval="5minute"):
        return self.kite.historical_data(instrument_token, from_date, to_date, interval)

    def place_order(self, symbol: str, qty: int, transaction_type: str,
                     order_type: str = "MARKET", product: str = "MIS", price: float = None):
        """
        transaction_type: 'BUY' | 'SELL'
        product: 'MIS' (intraday) | 'CNC' (delivery) | 'NRML'
        """
        if settings.trading_mode == "paper":
            logger.info(f"[PAPER] {transaction_type} {qty} x {symbol} @ {order_type}")
            return {"order_id": "PAPER-ORDER", "status": "SIMULATED"}

        try:
            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                exchange=self.kite.EXCHANGE_NSE,
                tradingsymbol=symbol,
                transaction_type=transaction_type,
                quantity=qty,
                order_type=order_type,
                product=product,
                price=price,
            )
            logger.info(f"Order placed: {order_id} — {transaction_type} {qty} x {symbol}")
            return {"order_id": order_id, "status": "PLACED"}
        except Exception as e:
            alert(f"Order FAILED: {transaction_type} {qty} x {symbol} — {e}")
            return {"order_id": None, "status": "FAILED", "error": str(e)}

    def get_positions(self):
        return self.kite.positions()

    def get_margins(self):
        return self.kite.margins()
