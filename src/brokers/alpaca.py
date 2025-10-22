"""Alpaca broker integration"""

from typing import Dict, Optional
import logging
from .base import BaseBroker

logger = logging.getLogger(__name__)


class AlpacaBroker(BaseBroker):
    """Alpaca broker implementation (recommended - commission-free, easy API)"""

    def __init__(self, credentials: Dict):
        """
        Initialize Alpaca broker

        Args:
            credentials: Dictionary with 'api_key', 'api_secret', and 'base_url'
        """
        super().__init__(credentials)

        try:
            from alpaca_trade_api import REST
            self.REST = REST
            self.api = None
        except ImportError:
            raise ImportError(
                "alpaca-trade-api package required. Install: pip install alpaca-trade-api"
            )

    def connect(self) -> bool:
        """Connect to Alpaca API"""
        try:
            api_key = self.credentials.get('api_key')
            api_secret = self.credentials.get('api_secret')
            base_url = self.credentials.get('base_url', 'https://paper-api.alpaca.markets')

            if not api_key or not api_secret:
                logger.error("Alpaca credentials missing")
                return False

            self.api = self.REST(api_key, api_secret, base_url)

            # Test connection
            account = self.api.get_account()
            if account:
                self.connected = True
                logger.info(f"Successfully connected to Alpaca ({base_url})")
                return True

            return False

        except Exception as e:
            logger.error(f"Error connecting to Alpaca: {e}")
            return False

    def disconnect(self):
        """Disconnect from Alpaca"""
        self.connected = False
        self.api = None
        logger.info("Disconnected from Alpaca")

    def get_account_info(self) -> Optional[Dict]:
        """Get account information"""
        try:
            account = self.api.get_account()

            return {
                'cash': float(account.cash),
                'buying_power': float(account.buying_power),
                'total_equity': float(account.equity),
                'portfolio_value': float(account.portfolio_value),
                'pattern_day_trader': account.pattern_day_trader
            }

        except Exception as e:
            logger.error(f"Error getting account info: {e}")
            return None

    def get_positions(self) -> list:
        """Get current positions"""
        try:
            positions = self.api.list_positions()
            return [
                {
                    'ticker': pos.symbol,
                    'shares': int(pos.qty),
                    'avg_price': float(pos.avg_entry_price),
                    'current_price': float(pos.current_price),
                    'market_value': float(pos.market_value),
                    'unrealized_pnl': float(pos.unrealized_pl)
                }
                for pos in positions
            ]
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
            order = self.api.submit_order(
                symbol=ticker,
                qty=shares,
                side='buy',
                type='market',
                time_in_force='day'
            )

            logger.info(f"BUY order placed: {shares} shares of {ticker} (Order ID: {order.id})")

            return {
                'order_id': order.id,
                'ticker': order.symbol,
                'shares': int(order.qty),
                'action': 'buy',
                'status': order.status,
                'submitted_at': order.submitted_at
            }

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
            order = self.api.submit_order(
                symbol=ticker,
                qty=shares,
                side='sell',
                type='market',
                time_in_force='day'
            )

            logger.info(f"SELL order placed: {shares} shares of {ticker} (Order ID: {order.id})")

            return {
                'order_id': order.id,
                'ticker': order.symbol,
                'shares': int(order.qty),
                'action': 'sell',
                'status': order.status,
                'submitted_at': order.submitted_at
            }

        except Exception as e:
            logger.error(f"Error placing sell order: {e}")
            return None

    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """Get order status"""
        try:
            order = self.api.get_order(order_id)
            return {
                'order_id': order.id,
                'status': order.status,
                'filled_qty': int(order.filled_qty),
                'filled_avg_price': float(order.filled_avg_price) if order.filled_avg_price else None
            }
        except Exception as e:
            logger.error(f"Error getting order status: {e}")
            return None

    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        try:
            self.api.cancel_order(order_id)
            logger.info(f"Order {order_id} cancelled")
            return True
        except Exception as e:
            logger.error(f"Error cancelling order: {e}")
            return False
