"""Market hours validation and timezone handling"""

from datetime import datetime, time
from typing import Tuple
import pytz
from dateutil import tz


class MarketHours:
    """Validate market hours and handle timezone conversions"""

    def __init__(
        self,
        start_time: str = "09:30",
        end_time: str = "16:00",
        trading_days: list = None
    ):
        """
        Initialize market hours

        Args:
            start_time: Market open time in HH:MM format (ET)
            end_time: Market close time in HH:MM format (ET)
            trading_days: List of trading days (0=Monday, 4=Friday)
        """
        self.eastern = pytz.timezone('US/Eastern')
        self.start_time = self._parse_time(start_time)
        self.end_time = self._parse_time(end_time)
        self.trading_days = trading_days or [0, 1, 2, 3, 4]  # Monday-Friday

        # US Market holidays (approximate - should use exchange calendar)
        self.holidays_2024 = [
            "2024-01-01",  # New Year's Day
            "2024-01-15",  # MLK Day
            "2024-02-19",  # Presidents Day
            "2024-03-29",  # Good Friday
            "2024-05-27",  # Memorial Day
            "2024-06-19",  # Juneteenth
            "2024-07-04",  # Independence Day
            "2024-09-02",  # Labor Day
            "2024-11-28",  # Thanksgiving
            "2024-12-25",  # Christmas
        ]

    def _parse_time(self, time_str: str) -> time:
        """Parse time string to time object"""
        hours, minutes = map(int, time_str.split(':'))
        return time(hours, minutes)

    def get_current_time_et(self) -> datetime:
        """Get current time in Eastern Time"""
        return datetime.now(self.eastern)

    def is_market_open(self) -> bool:
        """
        Check if market is currently open

        Returns:
            True if market is open, False otherwise
        """
        now_et = self.get_current_time_et()

        # Check if it's a trading day
        if now_et.weekday() not in self.trading_days:
            return False

        # Check if it's a holiday
        if now_et.strftime("%Y-%m-%d") in self.holidays_2024:
            return False

        # Check if within market hours
        current_time = now_et.time()
        if self.start_time <= current_time <= self.end_time:
            return True

        return False

    def time_until_open(self) -> Tuple[bool, int]:
        """
        Calculate time until market opens

        Returns:
            Tuple of (is_today, seconds_until_open)
        """
        now_et = self.get_current_time_et()
        current_time = now_et.time()

        # If market is open, return 0
        if self.is_market_open():
            return True, 0

        # If before market open today
        if current_time < self.start_time and now_et.weekday() in self.trading_days:
            market_open = now_et.replace(
                hour=self.start_time.hour,
                minute=self.start_time.minute,
                second=0,
                microsecond=0
            )
            seconds = (market_open - now_et).total_seconds()
            return True, int(seconds)

        # Market opens next trading day
        # This is simplified - a full implementation would handle holidays
        return False, 0

    def time_until_close(self) -> int:
        """
        Calculate time until market closes

        Returns:
            Seconds until close, or 0 if market is closed
        """
        if not self.is_market_open():
            return 0

        now_et = self.get_current_time_et()
        market_close = now_et.replace(
            hour=self.end_time.hour,
            minute=self.end_time.minute,
            second=0,
            microsecond=0
        )

        seconds = (market_close - now_et).total_seconds()
        return int(seconds)

    def is_near_close(self, minutes: int = 15) -> bool:
        """
        Check if market is about to close

        Args:
            minutes: Number of minutes before close

        Returns:
            True if within specified minutes of close
        """
        seconds_until_close = self.time_until_close()
        return 0 < seconds_until_close <= (minutes * 60)

    def get_market_status(self) -> dict:
        """
        Get comprehensive market status

        Returns:
            Dictionary with market status information
        """
        now_et = self.get_current_time_et()
        is_open = self.is_market_open()

        status = {
            "is_open": is_open,
            "current_time_et": now_et.strftime("%Y-%m-%d %H:%M:%S %Z"),
            "market_open": self.start_time.strftime("%H:%M"),
            "market_close": self.end_time.strftime("%H:%M"),
            "is_trading_day": now_et.weekday() in self.trading_days,
        }

        if is_open:
            status["time_until_close"] = self.time_until_close()
        else:
            is_today, seconds = self.time_until_open()
            status["time_until_open"] = seconds
            status["opens_today"] = is_today

        return status
