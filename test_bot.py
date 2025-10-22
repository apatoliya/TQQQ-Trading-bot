#!/usr/bin/env python3
"""
Quick test script to verify bot components are working
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from src.config import Config
        from src.market_data import MarketDataProvider
        from src.strategy import TQQQStrategy
        from src.brokers.paper_trading import PaperBroker
        from src.utils.market_hours import MarketHours
        from src.utils.logger import setup_logger
        print("✓ All imports successful")
        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False


def test_market_data():
    """Test market data fetching"""
    print("\nTesting market data...")
    try:
        from src.market_data import MarketDataProvider

        provider = MarketDataProvider("TQQQ")
        price = provider.get_current_price()

        if price:
            print(f"✓ Current TQQQ price: ${price:.2f}")

            # Test open price
            open_price = provider.get_daily_open()
            if open_price:
                print(f"✓ Daily open price: ${open_price:.2f}")

            # Test price change
            change = provider.get_price_change_from_open()
            if change:
                print(f"✓ Change from open: {change['percent_change']:+.2f}%")

            return True
        else:
            print("✗ Could not fetch price (market may be closed)")
            return False

    except Exception as e:
        print(f"✗ Market data test failed: {e}")
        return False


def test_strategy():
    """Test trading strategy"""
    print("\nTesting strategy...")
    try:
        from src.strategy import TQQQStrategy

        strategy = TQQQStrategy(
            ticker="TQQQ",
            entry_drop_percent=5.0,
            exit_profit_percent=1.0,
            shares_per_trade=100
        )

        # Test entry condition
        should_enter = strategy.should_enter(open_price=100, current_price=94.5)
        print(f"✓ Entry check (100 -> 94.5): {should_enter}")

        # Test position creation
        position = strategy.enter_position(94.5)
        print(f"✓ Created position: {position.position_id}")

        # Test exit calculation
        target_exit = strategy.calculate_exit_price(94.5)
        print(f"✓ Target exit price: ${target_exit:.2f}")

        # Test exit condition
        positions_to_exit = strategy.check_exit_conditions(95.45)
        print(f"✓ Should exit at 95.45: {len(positions_to_exit) > 0}")

        return True

    except Exception as e:
        print(f"✗ Strategy test failed: {e}")
        return False


def test_broker():
    """Test paper trading broker"""
    print("\nTesting paper trading broker...")
    try:
        from src.brokers.paper_trading import PaperBroker

        broker = PaperBroker(initial_balance=100000)

        # Test connection
        if broker.connect():
            print("✓ Broker connected")

        # Test account info
        account = broker.get_account_info()
        print(f"✓ Account balance: ${account['cash']:,.2f}")

        # Test buy order
        order = broker.buy_market("TQQQ", 100, price=95.00)
        if order:
            print(f"✓ Buy order executed: {order['order_id']}")

        # Test sell order
        order = broker.sell_market("TQQQ", 100, price=96.00)
        if order:
            print(f"✓ Sell order executed: {order['order_id']}")
            print(f"  P&L: ${order['pnl']:.2f}")

        broker.disconnect()
        return True

    except Exception as e:
        print(f"✗ Broker test failed: {e}")
        return False


def test_market_hours():
    """Test market hours checker"""
    print("\nTesting market hours...")
    try:
        from src.utils.market_hours import MarketHours

        market_hours = MarketHours()
        status = market_hours.get_market_status()

        print(f"✓ Current time (ET): {status['current_time_et']}")
        print(f"✓ Market open: {status['is_open']}")
        print(f"✓ Trading day: {status['is_trading_day']}")

        if status['is_open']:
            print(f"✓ Time until close: {status['time_until_close']} seconds")
        else:
            if status.get('opens_today'):
                print(f"✓ Time until open: {status['time_until_open']} seconds")
            else:
                print("✓ Market closed for the day")

        return True

    except Exception as e:
        print(f"✗ Market hours test failed: {e}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("TQQQ Trading Bot - Component Tests")
    print("="*60)

    results = []

    # Run tests
    results.append(("Imports", test_imports()))
    results.append(("Market Hours", test_market_hours()))
    results.append(("Strategy", test_strategy()))
    results.append(("Broker", test_broker()))
    results.append(("Market Data", test_market_data()))

    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)

    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{name:20} {status}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n✓ All tests passed! Bot is ready to run.")
        print("\nNext steps:")
        print("1. Copy config.example.yaml to config.yaml")
        print("2. Edit config.yaml with your settings")
        print("3. Run: python -m src.main --mode paper")
    else:
        print("\n✗ Some tests failed. Please check errors above.")
        print("\nCommon issues:")
        print("- Missing dependencies: pip install -r requirements.txt")
        print("- Market closed: Some tests require market hours")

    print("="*60)


if __name__ == "__main__":
    main()
