"""
Risk manager: sits between strategy signals and the order manager.
It can VETO any trade. Never let a strategy talk to the broker directly —
route every signal through here first.
"""
from config import settings
from core.logger_config import logger, alert


class RiskManager:
    def __init__(self):
        self.daily_pnl = 0.0
        self.open_positions = 0
        self.trading_halted = False

    def check_daily_loss_limit(self) -> bool:
        if self.daily_pnl <= -abs(settings.max_daily_loss):
            if not self.trading_halted:
                alert(f"Daily loss limit hit ({self.daily_pnl}). Halting all new trades for today.")
            self.trading_halted = True
        return not self.trading_halted

    def calculate_quantity(self, price: float) -> int:
        if price <= 0:
            return 0
        qty = int(settings.max_capital_per_trade // price)
        return max(qty, 0)

    def approve_trade(self, signal: str, symbol: str, price: float) -> dict:
        """
        Returns {'approved': bool, 'quantity': int, 'reason': str}
        """
        if not self.check_daily_loss_limit():
            return {"approved": False, "quantity": 0, "reason": "Daily loss limit reached"}

        if signal == "BUY" and self.open_positions >= settings.max_open_positions:
            return {"approved": False, "quantity": 0, "reason": "Max open positions reached"}

        qty = self.calculate_quantity(price)
        if qty == 0:
            return {"approved": False, "quantity": 0, "reason": "Calculated quantity is zero"}

        logger.info(f"Risk check passed for {signal} {symbol}: qty={qty}")
        return {"approved": True, "quantity": qty, "reason": "OK"}

    def update_pnl(self, realized_pnl: float):
        self.daily_pnl += realized_pnl
        logger.info(f"Daily P&L updated: {self.daily_pnl}")

    def on_position_opened(self):
        self.open_positions += 1

    def on_position_closed(self):
        self.open_positions = max(0, self.open_positions - 1)
