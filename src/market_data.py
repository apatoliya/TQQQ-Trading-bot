"""Market data fetching and price monitoring"""

import yfinance as yf
from datetime import datetime, timedelta
from typing import Optional, Dict
import time
import logging

logger = logging.getLogger(__name__)


class MarketDataProvider:
    """Fetch and monitor real-time market data"""

    def __init__(self, ticker: str):
        """
        Initialize market data provider

        Args:
            ticker: Stock ticker symbol (e.g., 'TQQQ')
        """
        self.ticker = ticker
        self.yf_ticker = yf.Ticker(ticker)
        self._daily_open = None
        self._last_fetch_date = None
        self._cache = {}
        self._cache_duration = 5  # Cache data for 5 seconds

    def get_current_price(self) -> Optional[float]:
        """
        Get current stock price

        Returns:
            Current price or None if unavailable
        """
        try:
            # Try to get real-time data
            data = self.yf_ticker.info
            price = data.get('currentPrice') or data.get('regularMarketPrice')

            if price is None:
                # Fallback to recent history
                hist = self.yf_ticker.history(period='1d', interval='1m')
                if not hist.empty:
                    price = hist['Close'].iloc[-1]

            if price:
                logger.debug(f"Current price for {self.ticker}: ${price:.2f}")
                return float(price)

            logger.warning(f"Could not fetch price for {self.ticker}")
            return None

        except Exception as e:
            logger.error(f"Error fetching current price: {e}")
            return None

    def get_daily_open(self) -> Optional[float]:
        """
        Get today's opening price

        Returns:
            Opening price or None if unavailable
        """
        today = datetime.now().date()

        # Return cached value if we already fetched it today
        if self._daily_open and self._last_fetch_date == today:
            return self._daily_open

        try:
            # Get today's data
            hist = self.yf_ticker.history(period='1d', interval='1d')

            if not hist.empty:
                self._daily_open = float(hist['Open'].iloc[-1])
                self._last_fetch_date = today
                logger.info(f"Daily open for {self.ticker}: ${self._daily_open:.2f}")
                return self._daily_open

            logger.warning(f"Could not fetch daily open for {self.ticker}")
            return None

        except Exception as e:
            logger.error(f"Error fetching daily open: {e}")
            return None

    def get_price_change_from_open(self) -> Optional[Dict[str, float]]:
        """
        Calculate price change from daily open

        Returns:
            Dictionary with current price, open price, dollar change, and percent change
        """
        current_price = self.get_current_price()
        open_price = self.get_daily_open()

        if current_price is None or open_price is None:
            return None

        dollar_change = current_price - open_price
        percent_change = (dollar_change / open_price) * 100

        return {
            'current_price': current_price,
            'open_price': open_price,
            'dollar_change': dollar_change,
            'percent_change': percent_change,
            'timestamp': datetime.now()
        }

    def is_price_below_open_threshold(self, threshold_percent: float) -> bool:
        """
        Check if current price is below open by specified threshold

        Args:
            threshold_percent: Percentage drop threshold (e.g., 5.0 for 5%)

        Returns:
            True if price dropped by threshold or more, False otherwise
        """
        change_data = self.get_price_change_from_open()

        if change_data is None:
            return False

        # Check if price dropped (negative percent change) by at least threshold
        is_below = change_data['percent_change'] <= -threshold_percent

        if is_below:
            logger.info(
                f"{self.ticker} is down {abs(change_data['percent_change']):.2f}% "
                f"from open (${change_data['open_price']:.2f} → ${change_data['current_price']:.2f})"
            )

        return is_below

    def get_intraday_data(self, interval: str = '1m', period: str = '1d') -> Optional[object]:
        """
        Get intraday price data

        Args:
            interval: Data interval ('1m', '5m', '15m', etc.)
            period: Time period ('1d', '5d', etc.)

        Returns:
            DataFrame with intraday data
        """
        try:
            data = self.yf_ticker.history(period=period, interval=interval)
            return data if not data.empty else None
        except Exception as e:
            logger.error(f"Error fetching intraday data: {e}")
            return None

    def get_quote(self) -> Optional[Dict]:
        """
        Get comprehensive quote data

        Returns:
            Dictionary with quote information
        """
        try:
            info = self.yf_ticker.info
            return {
                'symbol': self.ticker,
                'current_price': info.get('currentPrice') or info.get('regularMarketPrice'),
                'open': info.get('regularMarketOpen'),
                'high': info.get('dayHigh'),
                'low': info.get('dayLow'),
                'volume': info.get('volume'),
                'previous_close': info.get('previousClose'),
                'timestamp': datetime.now()
            }
        except Exception as e:
            logger.error(f"Error fetching quote: {e}")
            return None

    def monitor_price(self, callback, interval_seconds: int = 10):
        """
        Continuously monitor price and call callback function

        Args:
            callback: Function to call with price data
            interval_seconds: Seconds between price checks
        """
        logger.info(f"Starting price monitoring for {self.ticker} (interval: {interval_seconds}s)")

        while True:
            try:
                price_data = self.get_price_change_from_open()
                if price_data:
                    callback(price_data)
                else:
                    logger.warning("Failed to fetch price data")

                time.sleep(interval_seconds)

            except KeyboardInterrupt:
                logger.info("Price monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in price monitoring: {e}")
                time.sleep(interval_seconds)


class AlpacaDataProvider:
    """Alpaca market data provider (real-time)"""

    def __init__(self, ticker: str, api_key: str, api_secret: str):
        """
        Initialize Alpaca data provider

        Args:
            ticker: Stock ticker symbol
            api_key: Alpaca API key
            api_secret: Alpaca API secret
        """
        try:
            from alpaca_trade_api import REST
            self.ticker = ticker
            self.api = REST(api_key, api_secret, base_url='https://paper-api.alpaca.markets')
            logger.info(f"Initialized Alpaca data provider for {ticker}")
        except ImportError:
            raise ImportError("alpaca-trade-api package required. Install: pip install alpaca-trade-api")

    def get_current_price(self) -> Optional[float]:
        """Get current price from Alpaca"""
        try:
            quote = self.api.get_latest_trade(self.ticker)
            return float(quote.price)
        except Exception as e:
            logger.error(f"Error fetching Alpaca price: {e}")
            return None

    def get_daily_open(self) -> Optional[float]:
        """Get today's opening price from Alpaca"""
        try:
            bars = self.api.get_bars(self.ticker, '1Day', limit=1)
            if bars:
                return float(bars[0].o)
            return None
        except Exception as e:
            logger.error(f"Error fetching Alpaca open: {e}")
            return None
