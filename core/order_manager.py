"""
Order manager: converts a risk-approved signal into an actual broker
order, tracks its lifecycle, and updates the portfolio on fills.
"""
from core.logger_config import logger, alert


class OrderManager:
    def __init__(self, broker_client, portfolio, risk_manager):
        self.broker = broker_client
        self.portfolio = portfolio
        self.risk_manager = risk_manager

    def execute(self, signal: str, symbol: str, price: float):
        decision = self.risk_manager.approve_trade(signal, symbol, price)
        if not decision["approved"]:
            logger.info(f"Trade REJECTED by risk manager: {symbol} {signal} — {decision['reason']}")
            return None

        qty = decision["quantity"]
        transaction_type = "BUY" if signal == "BUY" else "SELL"

        result = self.broker.place_order(
            symbol=symbol,
            qty=qty,
            transaction_type=transaction_type,
        )

        if result["status"] in ("PLACED", "SIMULATED"):
            if signal == "BUY":
                self.portfolio.add_position(symbol, qty, price)
                self.risk_manager.on_position_opened()
            else:
                pnl = self.portfolio.close_position(symbol, price)
                self.risk_manager.on_position_closed()
                if pnl is not None:
                    self.risk_manager.update_pnl(pnl)
        else:
            alert(f"Order not filled for {symbol}: {result}")

        return result
