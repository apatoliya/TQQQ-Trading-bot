"""Main trading bot orchestrator"""

import sys
import time
import signal
from datetime import datetime
from pathlib import Path
import argparse
import logging

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_config
from src.market_data import MarketDataProvider
from src.strategy import TQQQStrategy
from src.brokers.paper_trading import PaperBroker
from src.brokers.alpaca import AlpacaBroker
from src.brokers.robinhood import RobinhoodBroker
from src.utils.market_hours import MarketHours
from src.utils.logger import setup_logger
from src.utils.notifications import NotificationManager

logger = logging.getLogger(__name__)


class TQQQTradingBot:
    """Main trading bot class"""

    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize trading bot

        Args:
            config_path: Path to configuration file
        """
        self.config = get_config(config_path)
        self.running = False
        self.paused = False

        # Setup logging
        log_level = self.config.get('monitoring.log_level', 'INFO')
        global logger
        logger = setup_logger(log_level=log_level)

        logger.info("="*60)
        logger.info("TQQQ Trading Bot Starting")
        logger.info("="*60)

        # Initialize components
        self.market_hours = MarketHours(
            start_time=self.config.get('market.start_time', '09:30'),
            end_time=self.config.get('market.end_time', '16:00'),
            trading_days=self.config.get('market.trading_days', [0, 1, 2, 3, 4])
        )

        self.market_data = MarketDataProvider(self.config.ticker)

        self.strategy = TQQQStrategy(
            ticker=self.config.ticker,
            entry_drop_percent=self.config.entry_drop_percent,
            exit_profit_percent=self.config.exit_profit_percent,
            shares_per_trade=self.config.shares_per_trade,
            max_positions=self.config.max_positions
        )

        self.broker = self._init_broker()
        self.notifications = NotificationManager(
            self.config.get('notifications', {})
        )

        # Connect to broker
        if not self.broker.connect():
            raise RuntimeError("Failed to connect to broker")

        # Display configuration
        self._display_config()

    def _init_broker(self):
        """Initialize broker based on configuration"""
        broker_name = self.config.primary_broker
        credentials = self.config.get(f'broker.credentials.{broker_name}', {})

        logger.info(f"Initializing broker: {broker_name}")

        if broker_name == 'paper':
            return PaperBroker()
        elif broker_name == 'alpaca':
            return AlpacaBroker(credentials)
        elif broker_name == 'robinhood':
            return RobinhoodBroker(credentials)
        else:
            logger.warning(f"Unknown broker: {broker_name}, defaulting to paper trading")
            return PaperBroker()

    def _display_config(self):
        """Display current configuration"""
        logger.info("\nConfiguration:")
        logger.info(f"  Ticker: {self.config.ticker}")
        logger.info(f"  Entry Trigger: {self.config.entry_drop_percent}% drop from open")
        logger.info(f"  Exit Target: {self.config.exit_profit_percent}% profit")
        logger.info(f"  Shares per Trade: {self.config.shares_per_trade}")
        logger.info(f"  Max Positions: {self.config.max_positions}")
        logger.info(f"  Broker: {self.config.primary_broker}")
        logger.info(f"  Paper Trading: {self.config.paper_trading}")
        logger.info(f"  Max Daily Loss: ${self.config.max_daily_loss:.2f}")
        logger.info("")

        # Display account info
        account = self.broker.get_account_info()
        if account:
            logger.info("Account Info:")
            logger.info(f"  Buying Power: ${account.get('buying_power', 0):,.2f}")
            logger.info(f"  Cash: ${account.get('cash', 0):,.2f}")
            logger.info("")

    def wait_for_market_open(self):
        """Wait until market opens"""
        while not self.market_hours.is_market_open():
            status = self.market_hours.get_market_status()
            logger.info("Market is closed")
            logger.info(f"Current time (ET): {status['current_time_et']}")

            if status.get('opens_today', False):
                logger.info(f"Market opens in {status['time_until_open']} seconds")
                time.sleep(60)  # Check every minute
            else:
                logger.info("Market closed for the day")
                return False

        logger.info("Market is now OPEN")
        return True

    def execute_buy(self, price: float):
        """
        Execute buy order

        Args:
            price: Current price
        """
        try:
            # Create strategy position
            position = self.strategy.enter_position(price)

            # Execute broker order
            if self.config.paper_trading:
                order = self.broker.buy_market(
                    self.config.ticker,
                    self.config.shares_per_trade,
                    price=price
                )
            else:
                order = self.broker.buy_market(
                    self.config.ticker,
                    self.config.shares_per_trade
                )

            if order:
                logger.info(f"✓ BUY ORDER EXECUTED: {position.position_id}")
                self.notifications.notify_trade(
                    'buy',
                    self.config.ticker,
                    self.config.shares_per_trade,
                    price
                )
            else:
                logger.error("✗ BUY ORDER FAILED")
                position.status = "failed"

        except Exception as e:
            logger.error(f"Error executing buy: {e}")
            self.notifications.notify_error(f"Buy order failed: {e}")

    def execute_sell(self, position, price: float):
        """
        Execute sell order

        Args:
            position: Position to close
            price: Current price
        """
        try:
            # Execute broker order
            if self.config.paper_trading:
                order = self.broker.sell_market(
                    self.config.ticker,
                    self.config.shares_per_trade,
                    price=price
                )
            else:
                order = self.broker.sell_market(
                    self.config.ticker,
                    self.config.shares_per_trade
                )

            if order:
                trade_record = self.strategy.exit_position(position, price)
                logger.info(
                    f"✓ SELL ORDER EXECUTED: {position.position_id} "
                    f"(P&L: ${trade_record['pnl']:.2f})"
                )
                self.notifications.notify_trade(
                    'sell',
                    self.config.ticker,
                    self.config.shares_per_trade,
                    price
                )
            else:
                logger.error("✗ SELL ORDER FAILED")

        except Exception as e:
            logger.error(f"Error executing sell: {e}")
            self.notifications.notify_error(f"Sell order failed: {e}")

    def trading_loop(self):
        """Main trading loop"""
        logger.info("Starting trading loop...")

        # Get today's open price
        open_price = self.market_data.get_daily_open()
        if not open_price:
            logger.error("Could not fetch opening price")
            return

        logger.info(f"Daily Open: ${open_price:.2f}")

        while self.running and self.market_hours.is_market_open():
            try:
                # Check if trading should stop
                if self.strategy.should_stop_trading(self.config.max_daily_loss):
                    logger.warning("Daily loss limit reached. Stopping trading.")
                    break

                # Get current price
                current_price = self.market_data.get_current_price()
                if not current_price:
                    logger.warning("Could not fetch current price, retrying...")
                    time.sleep(self.config.check_interval)
                    continue

                price_change = self.market_data.get_price_change_from_open()
                if price_change:
                    logger.debug(
                        f"Price: ${current_price:.2f} "
                        f"({price_change['percent_change']:+.2f}%)"
                    )

                # Check entry conditions
                if self.strategy.should_enter(open_price, current_price):
                    logger.info("ENTRY SIGNAL TRIGGERED")
                    self.execute_buy(current_price)

                # Check exit conditions
                positions_to_exit = self.strategy.check_exit_conditions(current_price)
                for position in positions_to_exit:
                    logger.info("EXIT SIGNAL TRIGGERED")
                    self.execute_sell(position, current_price)

                # Display status
                if len(self.strategy.get_open_positions()) > 0:
                    logger.info(
                        f"Open Positions: {len(self.strategy.get_open_positions())}"
                    )

                # Sleep before next check
                time.sleep(self.config.check_interval)

            except KeyboardInterrupt:
                logger.info("Trading loop interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in trading loop: {e}")
                time.sleep(self.config.check_interval)

        logger.info("Trading loop ended")

    def run(self):
        """Run the trading bot"""
        self.running = True

        try:
            # Wait for market to open
            if not self.wait_for_market_open():
                logger.info("Exiting - market is closed")
                return

            # Start trading
            self.trading_loop()

        except KeyboardInterrupt:
            logger.info("\nShutdown requested by user")
        except Exception as e:
            logger.error(f"Fatal error: {e}")
            self.notifications.notify_error(f"Bot crashed: {e}")
        finally:
            self.shutdown()

    def shutdown(self):
        """Cleanup and shutdown"""
        logger.info("\nShutting down...")
        self.running = False

        # Display final performance
        summary = self.strategy.get_performance_summary()
        logger.info("\nFinal Performance Summary:")
        logger.info(f"  Total Trades: {summary['total_trades']}")
        logger.info(f"  Win Rate: {summary['win_rate']:.2f}%")
        logger.info(f"  Total P&L: ${summary['total_pnl']:.2f}")
        logger.info(f"  Open Positions: {summary['open_positions']}")

        # Send daily summary
        self.notifications.notify_daily_summary(summary)

        # Disconnect broker
        self.broker.disconnect()

        logger.info("Shutdown complete")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='TQQQ Trading Bot')
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--mode',
        choices=['live', 'paper', 'monitor'],
        default='paper',
        help='Trading mode'
    )

    args = parser.parse_args()

    # Create and run bot
    bot = TQQQTradingBot(args.config)

    # Setup signal handlers
    def signal_handler(sig, frame):
        logger.info("\nReceived shutdown signal")
        bot.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Run bot
    bot.run()


if __name__ == "__main__":
    main()
