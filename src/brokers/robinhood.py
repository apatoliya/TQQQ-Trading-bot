"""Robinhood broker integration"""

from typing import Dict, Optional
import logging
from .base import BaseBroker

logger = logging.getLogger(__name__)


class RobinhoodBroker(BaseBroker):
    """Robinhood broker implementation using robin_stocks"""

    def __init__(self, credentials: Dict):
        """
        Initialize Robinhood broker

        Args:
            credentials: Dictionary with 'username' and 'password'
        """
        super().__init__(credentials)

        try:
            import robin_stocks.robinhood as rh
            self.rh = rh
        except ImportError:
            raise ImportError(
                "robin_stocks package required. Install: pip install robin-stocks"
            )

    def connect(self) -> bool:
        """Connect to Robinhood API"""
        try:
            username = self.credentials.get('username')
            password = self.credentials.get('password')

            if not username or not password:
                logger.error("Robinhood credentials missing")
                return False

            # Login to Robinhood
            login = self.rh.login(username, password)

            if login:
                self.connected = True
                logger.info("Successfully connected to Robinhood")
                return True
            else:
                logger.error("Failed to login to Robinhood")
                return False

        except Exception as e:
            logger.error(f"Error connecting to Robinhood: {e}")
            return False

    def disconnect(self):
        """Disconnect from Robinhood"""
        try:
            self.rh.logout()
            self.connected = False
            logger.info("Disconnected from Robinhood")
        except Exception as e:
            logger.error(f"Error disconnecting from Robinhood: {e}")

    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        try:
            profile = self.rh.profiles.load_account_profile()
            portfolio = self.rh.profiles.load_portfolio_profile()

            return {
                'cash': float(portfolio.get('withdrawable_amount', 0)),
                'buying_power': float(profile.get('buying_power', 0)),
                'total_equity': float(portfolio.get('equity', 0)),
                'portfolio_value': float(portfolio.get('market_value', 0))
            }

        except Exception as e:
            logger.error(f"Error getting account info: {e}")
            return None

    def get_positions(self) -> list:
        """Get current positions"""
        try:
            positions = self.rh.account.get_open_stock_positions()
            return positions
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []

    def buy_market(self, ticker: str, shares: int) -> Optional[Dict]:
        """Execute market buy order"""
        is_valid, error = self.validate_order(ticker, shares, 'buy')
        if not is_valid:
            logger.error(f"Invalid buy order: {error}")
            return None

        try:
            order = self.rh.orders.order_buy_market(ticker, shares)
            logger.info(f"BUY order placed: {shares} shares of {ticker}")
            return order

        except Exception as e:
            logger.error(f"Error placing buy order: {e}")
            return None

    def sell_market(self, ticker: str, shares: int) -> Optional[Dict]:
        """Execute market sell order"""
        is_valid, error = self.validate_order(ticker, shares, 'sell')
        if not is_valid:
            logger.error(f"Invalid sell order: {error}")
            return None

        try:
            order = self.rh.orders.order_sell_market(ticker, shares)
            logger.info(f"SELL order placed: {shares} shares of {ticker}")
            return order

        except Exception as e:
            logger.error(f"Error placing sell order: {e}")
            return None

    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """Get order status"""
        try:
            order = self.rh.orders.get_stock_order_info(order_id)
            return order
        except Exception as e:
            logger.error(f"Error getting order status: {e}")
            return None

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        try:
            result = self.rh.orders.cancel_stock_order(order_id)
            return result is not None
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return False
