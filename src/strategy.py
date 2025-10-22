"""Trading strategy logic for TQQQ bot"""

from typing import List, Optional, Dict
from datetime import datetime
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class Position:
    """Represents an open trading position"""
    ticker: str
    shares: int
    entry_price: float
    entry_time: datetime
    position_id: str
    target_exit_price: float
    status: str = "open"  # open, closed, pending

    @property
    def unrealized_pnl(self) -> float:
        """Calculate unrealized profit/loss"""
        return 0.0  # Will be calculated with current price

    def calculate_pnl(self, current_price: float) -> float:
        """Calculate profit/loss at given price"""
        return (current_price - self.entry_price) * self.shares

    def should_exit(self, current_price: float) -> bool:
        """Check if position should be exited"""
        return current_price >= self.target_exit_price

    def to_dict(self) -> Dict:
        """Convert position to dictionary"""
        return {
            'ticker': self.ticker,
            'shares': self.shares,
            'entry_price': self.entry_price,
            'entry_time': self.entry_time.isoformat(),
            'position_id': self.position_id,
            'target_exit_price': self.target_exit_price,
            'status': self.status
        }


class TQQQStrategy:
    """
    TQQQ Trading Strategy:
    - Buy 100 shares when price drops 5% below daily open
    - Sell when price rises 1% from buy price
    - Can hold multiple concurrent positions
    """

    def __init__(
        self,
        ticker: str = "TQQQ",
        entry_drop_percent: float = 5.0,
        exit_profit_percent: float = 1.0,
        shares_per_trade: int = 100,
        max_positions: int = 5
    ):
        """
        Initialize trading strategy

        Args:
            ticker: Stock ticker symbol
            entry_drop_percent: Percentage drop from open to trigger buy
            exit_profit_percent: Percentage gain from entry to trigger sell
            shares_per_trade: Number of shares per trade
            max_positions: Maximum concurrent positions allowed
        """
        self.ticker = ticker
        self.entry_drop_percent = entry_drop_percent
        self.exit_profit_percent = exit_profit_percent
        self.shares_per_trade = shares_per_trade
        self.max_positions = max_positions

        self.positions: List[Position] = []
        self.trade_history: List[Dict] = []
        self.daily_stats = {
            'trades': 0,
            'wins': 0,
            'losses': 0,
            'total_pnl': 0.0,
            'start_date': datetime.now().date()
        }

    def should_enter(self, open_price: float, current_price: float) -> bool:
        """
        Check if entry conditions are met

        Args:
            open_price: Daily opening price
            current_price: Current market price

        Returns:
            True if should enter position, False otherwise
        """
        # Check if we've reached max positions
        if len(self.get_open_positions()) >= self.max_positions:
            logger.info(f"Maximum positions ({self.max_positions}) reached")
            return False

        # Calculate drop from open
        drop_percent = ((current_price - open_price) / open_price) * 100

        # Entry condition: price dropped by threshold or more
        if drop_percent <= -self.entry_drop_percent:
            logger.info(
                f"Entry condition met: {self.ticker} down {abs(drop_percent):.2f}% "
                f"(${open_price:.2f} → ${current_price:.2f})"
            )
            return True

        return False

    def calculate_exit_price(self, entry_price: float) -> float:
        """
        Calculate target exit price

        Args:
            entry_price: Position entry price

        Returns:
            Target exit price
        """
        return entry_price * (1 + self.exit_profit_percent / 100)

    def enter_position(self, entry_price: float) -> Position:
        """
        Create new position

        Args:
            entry_price: Entry price for the position

        Returns:
            New Position object
        """
        position_id = f"POS_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        target_exit = self.calculate_exit_price(entry_price)

        position = Position(
            ticker=self.ticker,
            shares=self.shares_per_trade,
            entry_price=entry_price,
            entry_time=datetime.now(),
            position_id=position_id,
            target_exit_price=target_exit,
            status="open"
        )

        self.positions.append(position)
        logger.info(
            f"Opened position {position_id}: "
            f"{self.shares_per_trade} shares at ${entry_price:.2f}, "
            f"target exit: ${target_exit:.2f}"
        )

        return position

    def check_exit_conditions(self, current_price: float) -> List[Position]:
        """
        Check which positions should be exited

        Args:
            current_price: Current market price

        Returns:
            List of positions that should be exited
        """
        positions_to_exit = []

        for position in self.get_open_positions():
            if position.should_exit(current_price):
                positions_to_exit.append(position)
                pnl = position.calculate_pnl(current_price)
                logger.info(
                    f"Exit condition met for {position.position_id}: "
                    f"${position.entry_price:.2f} → ${current_price:.2f} "
                    f"(P&L: ${pnl:.2f})"
                )

        return positions_to_exit

    def exit_position(self, position: Position, exit_price: float) -> Dict:
        """
        Close a position

        Args:
            position: Position to close
            exit_price: Exit price

        Returns:
            Trade record dictionary
        """
        position.status = "closed"
        pnl = position.calculate_pnl(exit_price)

        trade_record = {
            'position_id': position.position_id,
            'ticker': position.ticker,
            'shares': position.shares,
            'entry_price': position.entry_price,
            'exit_price': exit_price,
            'entry_time': position.entry_time,
            'exit_time': datetime.now(),
            'pnl': pnl,
            'pnl_percent': (pnl / (position.entry_price * position.shares)) * 100
        }

        self.trade_history.append(trade_record)
        self.update_daily_stats(trade_record)

        logger.info(
            f"Closed position {position.position_id}: "
            f"P&L: ${pnl:.2f} ({trade_record['pnl_percent']:.2f}%)"
        )

        return trade_record

    def get_open_positions(self) -> List[Position]:
        """Get all open positions"""
        return [p for p in self.positions if p.status == "open"]

    def get_closed_positions(self) -> List[Position]:
        """Get all closed positions"""
        return [p for p in self.positions if p.status == "closed"]

    def update_daily_stats(self, trade_record: Dict):
        """Update daily statistics"""
        # Reset if new day
        if self.daily_stats['start_date'] != datetime.now().date():
            self.daily_stats = {
                'trades': 0,
                'wins': 0,
                'losses': 0,
                'total_pnl': 0.0,
                'start_date': datetime.now().date()
            }

        self.daily_stats['trades'] += 1
        self.daily_stats['total_pnl'] += trade_record['pnl']

        if trade_record['pnl'] > 0:
            self.daily_stats['wins'] += 1
        else:
            self.daily_stats['losses'] += 1

    def get_performance_summary(self) -> Dict:
        """Get performance statistics"""
        total_trades = len(self.trade_history)

        if total_trades == 0:
            return {
                'total_trades': 0,
                'win_rate': 0.0,
                'total_pnl': 0.0,
                'avg_pnl': 0.0,
                'open_positions': len(self.get_open_positions())
            }

        winning_trades = [t for t in self.trade_history if t['pnl'] > 0]
        total_pnl = sum(t['pnl'] for t in self.trade_history)

        return {
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': total_trades - len(winning_trades),
            'win_rate': (len(winning_trades) / total_trades) * 100,
            'total_pnl': total_pnl,
            'avg_pnl': total_pnl / total_trades,
            'best_trade': max(t['pnl'] for t in self.trade_history),
            'worst_trade': min(t['pnl'] for t in self.trade_history),
            'open_positions': len(self.get_open_positions()),
            'daily_trades': self.daily_stats['trades'],
            'daily_pnl': self.daily_stats['total_pnl']
        }

    def should_stop_trading(self, max_daily_loss: float) -> bool:
        """
        Check if trading should stop due to daily loss limit

        Args:
            max_daily_loss: Maximum allowed daily loss

        Returns:
            True if should stop trading
        """
        if self.daily_stats['total_pnl'] <= -max_daily_loss:
            logger.warning(
                f"Daily loss limit reached: ${self.daily_stats['total_pnl']:.2f} "
                f"(limit: ${max_daily_loss:.2f})"
            )
            return True
        return False

    def reset_daily_stats(self):
        """Reset daily statistics"""
        self.daily_stats = {
            'trades': 0,
            'wins': 0,
            'losses': 0,
            'total_pnl': 0.0,
            'start_date': datetime.now().date()
        }
        logger.info("Daily statistics reset")
