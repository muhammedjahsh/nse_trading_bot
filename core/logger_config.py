"""
Central logging: file logs via loguru + optional Telegram alerts for
critical events (fills, errors, risk-limit breaches).
"""
import sys
from loguru import logger
from config import settings

logger.remove()
logger.add(sys.stdout, level="INFO", format="{time:HH:mm:ss} | {level} | {message}")
logger.add("logs/bot.log", rotation="1 day", retention="30 days", level="DEBUG")


def alert(message: str):
    """Log + push to Telegram for anything that needs immediate attention."""
    logger.warning(f"ALERT: {message}")
    if settings.telegram_bot_token and settings.telegram_chat_id:
        try:
            import requests
            url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendMessage"
            requests.post(url, data={"chat_id": settings.telegram_chat_id, "text": message}, timeout=5)
        except Exception as e:
            logger.error(f"Telegram alert failed: {e}")
