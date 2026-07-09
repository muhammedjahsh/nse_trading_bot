"""
Tracks current positions and realized P&L. Simple in-memory version —
swap for a SQLite/SQLAlchemy-backed store for persistence across restarts.
"""
from core.logger_config import logger


class Portfolio:
    def __init__(self):
        self.positions = {}  # symbol -> {"qty": int, "entry_price": float}

    def add_position(self, symbol: str, qty: int, price: float):
        self.positions[symbol] = {"qty": qty, "entry_price": price}
        logger.info(f"Position opened: {symbol} qty={qty} @ {price}")

    def close_position(self, symbol: str, exit_price: float):
        pos = self.positions.pop(symbol, None)
        if not pos:
            logger.warning(f"Tried to close {symbol} but no open position found.")
            return None
        pnl = (exit_price - pos["entry_price"]) * pos["qty"]
        logger.info(f"Position closed: {symbol} qty={pos['qty']} entry={pos['entry_price']} "
                    f"exit={exit_price} pnl={pnl:.2f}")
        return pnl

    def get_open_symbols(self):
        return list(self.positions.keys())
