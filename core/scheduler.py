"""
Handles NSE market hours and the pre-close square-off.
For a production bot, plug in an NSE holiday calendar (a static list is
fine — it changes once a year) so the bot doesn't try to trade on holidays.
"""
from datetime import datetime, time
from config import settings

# Update this list yearly from the NSE holiday calendar.
NSE_HOLIDAYS_2026 = {
    # "2026-01-26",  # example — fill in actual dates
}


def is_market_open(now: datetime = None) -> bool:
    now = now or datetime.now()
    if now.strftime("%Y-%m-%d") in NSE_HOLIDAYS_2026:
        return False
    if now.weekday() >= 5:  # Sat/Sun
        return False

    open_t = time.fromisoformat(settings.market_open)
    close_t = time.fromisoformat(settings.market_close)
    return open_t <= now.time() <= close_t


def should_square_off(now: datetime = None) -> bool:
    now = now or datetime.now()
    square_off_t = time.fromisoformat(settings.square_off_time)
    return now.time() >= square_off_t
