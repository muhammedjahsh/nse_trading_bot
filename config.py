"""
Central config loader. Reads .env and exposes typed settings.
Never hardcode secrets — everything comes from environment variables.
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    kite_api_key: str = os.getenv("KITE_API_KEY", "")
    kite_api_secret: str = os.getenv("KITE_API_SECRET", "")
    kite_access_token: str = os.getenv("KITE_ACCESS_TOKEN", "")

    max_capital_per_trade: float = float(os.getenv("MAX_CAPITAL_PER_TRADE", 10000))
    max_daily_loss: float = float(os.getenv("MAX_DAILY_LOSS", 2000))
    max_open_positions: int = int(os.getenv("MAX_OPEN_POSITIONS", 3))

    telegram_bot_token: str = os.getenv("TELEGRAM_BOT_TOKEN", "")
    telegram_chat_id: str = os.getenv("TELEGRAM_CHAT_ID", "")

    trading_mode: str = os.getenv("TRADING_MODE", "paper")  # paper | live

    # NSE market hours (IST)
    market_open: str = "09:15"
    market_close: str = "15:30"
    square_off_time: str = "15:15"  # exit intraday positions before close


settings = Settings()
