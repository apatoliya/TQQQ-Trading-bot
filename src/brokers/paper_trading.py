"""Paper trading (simulation) broker"""

from typing import Dict, Optional, List
from datetime import datetime
import logging
from .base import BaseBroker

logger = logging.getLogger(__name__)


class PaperBroker(BaseBroker):
    """Simulated broker for paper trading"""

    def __init__(self, credentials: Dict = None, initial_balance: float = 100000.0):
        """
        Initialize paper trading broker

        Args:
            credentials: Not used for paper trading
            initial_balance: Starting cash balance
        """
        super().__init__(credentials or {})
        self.initial_balance = initial_balance
        self.cash = initial_balance
        self.positions = {}  # ticker -> {shares, avg_price}
        self.orders = []
        self.order_counter = 0
        self.trades = []

    def connect(self) -> bool:
        """Connect to paper trading (always succeeds)"""
        self.connected = True
        logger.info(f"Paper trading initialized with ${self.cash:,.2f}")
        return True

    def disconnect(self):
        """Disconnect from paper trading"""
        self.connected = False
        logger.info("Paper trading session ended")
        self._print_summary()

    def get_account_info(self) -> Optional[Dict]:
        """Get simulated account information"""
        total_equity = self.cash
        positions_value = 0.0

        # Calculate positions value (would need current prices in real implementation)
        for ticker, position in self.positions.items():
            position_value = position['shares'] * position['avg_price']
            positions_value += position_value

        total_equity += positions_value

        return {
            'cash': self.cash,
            'buying_power': self.cash,
            'positions_value': positions_value,
            'total_equity': total_equity,
            'initial_balance': self.initial_balance,
            'total_pnl': total_equity - self.initial_balance,
            'total_pnl_percent': ((total_equity - self.initial_balance) / self.initial_balance) * 100
        }

    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        positions_list = []
        for ticker, position in self.positions.items():
            positions_list.append({
                'ticker': ticker,
                'shares': position['shares'],
                'avg_price': position['avg_price'],
                'market_value': position['shares'] * position['avg_price']
            })
        return positions_list

    def buy_market(self, ticker: str, shares: int, price: float = None) -> Optional[Dict]:
        """
        Execute simulated market buy order

        Args:
            ticker: Stock ticker symbol
            shares: Number of shares to buy
            price: Price per share (must be provided for simulation)

        Returns:
            Order details dictionary
        """
        # Validate order
        is_valid, error = self.validate_order(ticker, shares, 'buy')
        if not is_valid:
            logger.error(f"Invalid buy order: {error}")
            return None

        if price is None:
            logger.error("Price required for paper trading")
            return None

        # Calculate cost
        cost = shares * price

        # Check buying power
        if cost > self.cash:
            logger.error(
                f"Insufficient funds: need ${cost:.2f}, have ${self.cash:.2f}"
            )
            return None

        # Execute trade
        self.cash -= cost
        self.order_counter += 1

        # Update or create position
        if ticker in self.positions:
            current_shares = self.positions[ticker]['shares']
            current_avg = self.positions[ticker]['avg_price']
            new_shares = current_shares + shares
            new_avg = ((current_shares * current_avg) + (shares * price)) / new_shares

            self.positions[ticker] = {
                'shares': new_shares,
                'avg_price': new_avg
            }
        else:
            self.positions[ticker] = {
                'shares': shares,
                'avg_price': price
            }

        order = {
            'order_id': f"PAPER_{self.order_counter}",
            'ticker': ticker,
            'shares': shares,
            'price': price,
            'total_cost': cost,
            'action': 'buy',
            'status': 'filled',
            'timestamp': datetime.now()
        }

        self.orders.append(order)
        self.trades.append(order)

        logger.info(
            f"BUY: {shares} shares of {ticker} at ${price:.2f} "
            f"(total: ${cost:.2f}, remaining cash: ${self.cash:.2f})"
        )

        return order

    def sell_market(self, ticker: str, shares: int, price: float = None) -> Optional[Dict]:
        """
        Execute simulated market sell order

        Args:
            ticker: Stock ticker symbol
            shares: Number of shares to sell
            price: Price per share (must be provided for simulation)

        Returns:
            Order details dictionary
        """
        # Validate order
        is_valid, error = self.validate_order(ticker, shares, 'sell')
        if not is_valid:
            logger.error(f"Invalid sell order: {error}")
            return None

        if price is None:
            logger.error("Price required for paper trading")
            return None

        # Check if we have the position
        if ticker not in self.positions:
            logger.error(f"No position in {ticker} to sell")
            return None

        if self.positions[ticker]['shares'] < shares:
            logger.error(
                f"Insufficient shares: trying to sell {shares}, "
                f"have {self.positions[ticker]['shares']}"
            )
            return None

        # Execute trade
        proceeds = shares * price
        self.cash += proceeds
        self.order_counter += 1

        # Calculate P&L
        avg_cost = self.positions[ticker]['avg_price']
        pnl = (price - avg_cost) * shares
        pnl_percent = ((price - avg_cost) / avg_cost) * 100

        # Update position
        self.positions[ticker]['shares'] -= shares
        if self.positions[ticker]['shares'] == 0:
            del self.positions[ticker]

        order = {
            'order_id': f"PAPER_{self.order_counter}",
            'ticker': ticker,
            'shares': shares,
            'price': price,
            'total_proceeds': proceeds,
            'action': 'sell',
            'status': 'filled',
            'pnl': pnl,
            'pnl_percent': pnl_percent,
            'timestamp': datetime.now()
        }

        self.orders.append(order)
        self.trades.append(order)

        logger.info(
            f"SELL: {shares} shares of {ticker} at ${price:.2f} "
            f"(proceeds: ${proceeds:.2f}, P&L: ${pnl:.2f} [{pnl_percent:.2f}%], "
            f"new cash: ${self.cash:.2f})"
        )

        return order

    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """Get order status"""
        for order in self.orders:
            if order['order_id'] == order_id:
                return order
        return None

    def cancel_order(self, order_id: str) -> bool:
        """Cancel order (paper orders execute immediately, so this always fails)"""
        logger.warning("Paper trading orders execute immediately and cannot be cancelled")
        return False

    def _print_summary(self):
        """Print trading session summary"""
        account = self.get_account_info()

        logger.info("\n" + "="*60)
        logger.info("PAPER TRADING SESSION SUMMARY")
        logger.info("="*60)
        logger.info(f"Initial Balance: ${self.initial_balance:,.2f}")
        logger.info(f"Final Equity:    ${account['total_equity']:,.2f}")
        logger.info(f"Total P&L:       ${account['total_pnl']:,.2f} ({account['total_pnl_percent']:.2f}%)")
        logger.info(f"Total Trades:    {len(self.trades)}")
        logger.info(f"Cash:            ${self.cash:,.2f}")

        if self.positions:
            logger.info("\nOpen Positions:")
            for ticker, pos in self.positions.items():
                logger.info(f"  {ticker}: {pos['shares']} shares @ ${pos['avg_price']:.2f}")

        logger.info("="*60 + "\n")
