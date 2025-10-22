# TQQQ Automated Trading Bot

An automated trading bot that implements a specific strategy for trading TQQQ (ProShares UltraPro QQQ) during market hours.

## Trading Strategy

### Entry Condition
- **Ticker**: TQQQ
- **Trigger**: When TQQQ price drops 5% or more below the daily open price
- **Action**: Buy 100 shares
- **Timing**: During market hours only (9:30 AM - 4:00 PM ET)

### Exit Condition
- **Trigger**: When price rises 1% from buy price
- **Action**: Sell 100 shares
- **Multiple Positions**: Can open multiple positions if price continues to drop

## Features

- Real-time price monitoring during market hours
- Automatic position tracking
- Multiple broker support (Robinhood, Charles Schwab, etc.)
- Safety controls and circuit breakers
- Comprehensive logging and notifications
- Paper trading mode for testing
- Position and profit/loss tracking

## Architecture

```
tqqq-trading-bot/
├── src/
│   ├── __init__.py
│   ├── main.py                 # Main bot orchestrator
│   ├── strategy.py             # Trading strategy logic
│   ├── market_data.py          # Price fetching and monitoring
│   ├── order_manager.py        # Order execution and tracking
│   ├── brokers/
│   │   ├── __init__.py
│   │   ├── base.py            # Base broker interface
│   │   ├── robinhood.py       # Robinhood integration
│   │   ├── schwab.py          # Charles Schwab integration
│   │   └── paper_trading.py   # Simulated trading
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── market_hours.py    # Market hours validation
│   │   ├── logger.py          # Logging setup
│   │   └── notifications.py   # Email/SMS alerts
│   └── config/
│       ├── __init__.py
│       └── settings.py        # Configuration management
├── tests/
├── logs/
├── data/                       # Trade history and positions
├── config.yaml                 # User configuration
├── requirements.txt
├── setup.py
└── README.md
```

## Installation

### Prerequisites
- Python 3.9+
- Active brokerage account (Robinhood, Schwab, etc.)
- API credentials from your broker

### Setup

1. Clone or download the project
```bash
cd tqqq-trading-bot
```

2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Configure the bot
```bash
cp config.example.yaml config.yaml
# Edit config.yaml with your settings
```

## Configuration

Edit `config.yaml`:

```yaml
# Trading Strategy
strategy:
  ticker: TQQQ
  entry_drop_percent: 5.0      # Buy when down 5% from open
  exit_profit_percent: 1.0     # Sell when up 1% from buy price
  shares_per_trade: 100
  max_positions: 5             # Maximum concurrent positions

# Broker Configuration
broker:
  primary: robinhood             # robinhood, schwab, paper
  credentials:
    robinhood:
      username: your_username
      password: your_password
      # Use environment variables for security
    schwab:
      api_key: your_api_key
      api_secret: your_api_secret

# Safety Controls
safety:
  paper_trading: true            # Set to false for real trading
  max_daily_trades: 10
  max_daily_loss: 500.00        # Stop trading if loss exceeds this
  require_confirmation: true     # Manual approval before trades

# Market Hours (Eastern Time)
market:
  start_time: "09:30"
  end_time: "16:00"
  trading_days: [0, 1, 2, 3, 4]  # Monday-Friday

# Monitoring
monitoring:
  check_interval_seconds: 10     # Price check frequency
  log_level: INFO

# Notifications
notifications:
  email:
    enabled: true
    recipients: [your_email@example.com]
  sms:
    enabled: false
    phone_number: "+1234567890"
```

## Usage

### Start the Bot

```bash
# Paper trading (simulation)
python -m src.main --mode paper

# Live trading (real money - BE CAREFUL!)
python -m src.main --mode live

# Dry run (monitor only, no trades)
python -m src.main --mode monitor
```

### Command Line Options

```bash
python -m src.main [OPTIONS]

Options:
  --mode [live|paper|monitor]   Trading mode (default: paper)
  --config PATH                 Config file path (default: config.yaml)
  --verbose                     Enable verbose logging
  --no-notifications            Disable notifications
```

### View Current Positions

```bash
python -m src.main --status
```

### View Trade History

```bash
python -m src.main --history --days 30
```

## Safety Features

### Circuit Breakers
- Maximum daily loss limit
- Maximum number of concurrent positions
- Maximum daily trade count
- Automatic shutdown on critical errors

### Manual Controls
- Pause/resume trading via signal files
- Emergency liquidation command
- Trade confirmation mode for cautious trading

### Risk Management
- Position sizing limits
- Broker API rate limiting
- Order validation before execution
- Duplicate order prevention

## Broker Integration

### Robinhood
Uses the unofficial `robin_stocks` library. Note: Robinhood has limited API support.

```python
pip install robin_stocks
```

### Charles Schwab
Uses Schwab's official API (requires approval).

```python
pip install schwab-py
```

### Interactive Brokers (Optional)
```python
pip install ib_insync
```

## Monitoring and Logs

### Log Files
- `logs/trading_YYYY-MM-DD.log` - Daily trading logs
- `logs/errors.log` - Error tracking
- `data/positions.json` - Current positions
- `data/trades.csv` - Trade history

### Real-time Monitoring
```bash
# Watch logs in real-time
tail -f logs/trading_$(date +%Y-%m-%d).log
```

## Testing

### Run Tests
```bash
pytest tests/

# With coverage
pytest --cov=src tests/
```

### Backtesting
```bash
python -m src.backtest --start 2024-01-01 --end 2024-12-31
```

## Example Scenarios

### Scenario 1: Single Trade
1. Market opens at 9:30 AM, TQQQ opens at $100
2. At 10:15 AM, TQQQ drops to $94.50 (5.5% down)
3. Bot buys 100 shares at $94.50
4. At 11:00 AM, TQQQ rises to $95.45 (1.0% profit)
5. Bot sells 100 shares at $95.45
6. Profit: $95 (before fees)

### Scenario 2: Multiple Positions
1. Market opens, TQQQ at $100
2. Drops to $95 - Buy 100 shares (Position 1)
3. Drops to $90 - Buy 100 shares (Position 2)
4. Rises to $95.50 - Sell Position 1 (1% profit from $95)
5. Rises to $90.90 - Sell Position 2 (1% profit from $90)

## Important Warnings

- **REAL MONEY**: This bot trades with real money. Use paper trading mode first.
- **Market Risk**: Past performance does not guarantee future results.
- **API Limits**: Broker APIs may have rate limits and restrictions.
- **Gaps**: Stocks can gap up/down, bypassing your exit price.
- **Fees**: Consider commission and fees in your calculations.
- **Liquidity**: Ensure sufficient buying power in your account.
- **Monitoring**: Regularly monitor bot performance and logs.
- **Maintenance**: Keep dependencies updated and secure.

## Legal and Compliance

- Ensure you comply with your broker's API terms of service
- Understand day trading rules (Pattern Day Trader rules)
- Keep accurate records for tax purposes
- This software is for educational purposes
- Use at your own risk

## Troubleshooting

### Common Issues

**Bot not executing trades**
- Check paper trading mode is disabled
- Verify API credentials
- Ensure sufficient buying power
- Check market hours

**Connection errors**
- Verify internet connection
- Check broker API status
- Review API rate limits

**Incorrect prices**
- Verify data source
- Check for market holidays
- Review timestamp synchronization

## Performance Tracking

The bot tracks:
- Total trades executed
- Win rate
- Average profit per trade
- Total P&L
- Maximum drawdown
- Sharpe ratio

View statistics:
```bash
python -m src.main --stats
```

## Contributing

This is a personal trading bot. Modify as needed for your strategy.

## Disclaimer

THIS SOFTWARE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND. TRADING STOCKS INVOLVES RISK OF LOSS. THE AUTHORS ARE NOT RESPONSIBLE FOR ANY FINANCIAL LOSSES INCURRED THROUGH USE OF THIS SOFTWARE.

## License

MIT License - Use at your own risk

## Support

For issues or questions, review the logs first:
- Check `logs/errors.log`
- Review `logs/trading_*.log`
- Verify configuration in `config.yaml`

## Roadmap

- [ ] Support for additional brokers
- [ ] Web dashboard for monitoring
- [ ] Machine learning price predictions
- [ ] Multi-ticker support
- [ ] Advanced order types (stop-loss, trailing stop)
- [ ] Backtesting framework
- [ ] Performance analytics dashboard
- [ ] Mobile app notifications
