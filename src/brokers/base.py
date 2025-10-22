"""Base broker interface"""

from abc import ABC, abstractmethod
from typing import Dict, Optional
from datetime import datetime


class BaseBroker(ABC):
    """Abstract base class for broker implementations"""

    def __init__(self, credentials: Dict):
        """
        Initialize broker

        Args:
            credentials: Dictionary with broker-specific credentials
        """
        self.credentials = credentials
        self.connected = False

    @abstractmethod
    def connect(self) -> bool:
        """
        Connect to broker API

        Returns:
            True if connection successful
        """
        pass

    @abstractmethod
    def disconnect(self):
        """Disconnect from broker API"""
        pass

    @abstractmethod
    def get_account_info(self) -> Optional[Dict]:
        """
        Get account information

        Returns:
            Dictionary with account details (balance, buying power, etc.)
        """
        pass

    @abstractmethod
    def get_positions(self) -> list:
        """
        Get current positions

        Returns:
            List of position dictionaries
        """
        pass

    @abstractmethod
    def buy_market(self, ticker: str, shares: int) -> Optional[Dict]:
        """
        Execute market buy order

        Args:
            ticker: Stock ticker symbol
            shares: Number of shares to buy

        Returns:
            Order details dictionary or None if failed
        """
        pass

    @abstractmethod
    def sell_market(self, ticker: str, shares: int) -> Optional[Dict]:
        """
        Execute market sell order

        Args:
            ticker: Stock ticker symbol
            shares: Number of shares to sell

        Returns:
            Order details dictionary or None if failed
        """
        pass

    @abstractmethod
    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """
        Get status of an order

        Args:
            order_id: Order identifier

        Returns:
            Order status dictionary or None if not found
        """
        pass

    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """
        Cancel an order

        Args:
            order_id: Order identifier

        Returns:
            True if cancellation successful
        """
        pass

    def validate_order(self, ticker: str, shares: int, action: str) -> tuple:
        """
        Validate order parameters

        Args:
            ticker: Stock ticker symbol
            shares: Number of shares
            action: 'buy' or 'sell'

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not ticker or not isinstance(ticker, str):
            return False, "Invalid ticker symbol"

        if not isinstance(shares, int) or shares <= 0:
            return False, "Shares must be a positive integer"

        if action not in ['buy', 'sell']:
            return False, "Action must be 'buy' or 'sell'"

        return True, ""
