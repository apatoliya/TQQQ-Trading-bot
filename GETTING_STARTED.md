# Getting Started with TQQQ Trading Bot

## Overview

This automated trading bot implements a specific strategy for TQQQ trading:

**Strategy:**
- **Entry**: Buy 100 shares when TQQQ drops 5% below daily open
- **Exit**: Sell 100 shares when price rises 1% from buy price
- **Timing**: During market hours only (9:30 AM - 4:00 PM ET)
- **Multiple Positions**: Can open up to 5 concurrent positions

## Installation

### Quick Setup (Recommended)

```bash
cd tqqq-trading-bot
./setup.sh
```

This will:
- Create virtual environment
- Install dependencies
- Create configuration files
- Set up directories

### Manual Setup

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create config files
cp config.example.yaml config.yaml
cp .env.example .env
```

## Configuration

### 1. Basic Configuration (config.yaml)

Edit `config.yaml` with your strategy parameters:

```yaml
strategy:
  ticker: TQQQ                  # Stock to trade
  entry_drop_percent: 5.0       # Buy trigger: 5% drop from open
  exit_profit_percent: 1.0      # Sell trigger: 1% profit
  shares_per_trade: 100         # Position size
  max_positions: 5              # Max concurrent positions

safety:
  paper_trading: true           # Start with simulation!
  max_daily_loss: 1000.00       # Stop if loss exceeds this
  max_daily_trades: 20          # Maximum trades per day

broker:
  primary: paper                # paper, alpaca, robinhood
```

### 2. Broker Setup

Choose one of the following:

#### Option A: Paper Trading (Recommended for Testing)
No setup needed! Just keep `broker.primary: paper` in config.yaml

#### Option B: Alpaca (Easiest Real Trading)
1. Sign up at https://alpaca.markets
2. Get API keys from dashboard
3. Edit `.env`:
   ```
   ALPACA_API_KEY=your_key_here
   ALPACA_API_SECRET=your_secret_here
   ```
4. Update `config.yaml`:
   ```yaml
   broker:
     primary: alpaca
     credentials:
       alpaca:
         base_url: "https://paper-api.alpaca.markets"  # Paper trading
         # base_url: "https://api.alpaca.markets"      # Live trading
   ```

#### Option C: Robinhood
1. Edit `.env`:
   ```
   ROBINHOOD_USERNAME=your_username
   ROBINHOOD_PASSWORD=your_password
   ```
2. Update `config.yaml`:
   ```yaml
   broker:
     primary: robinhood
   ```

## Running the Bot

### Test Components

```bash
# Test all components
python test_bot.py
```

This verifies:
- All imports work
- Market data can be fetched
- Strategy logic works
- Broker connections work

### Paper Trading (Simulation)

```bash
# Activate virtual environment
source venv/bin/activate

# Run paper trading
python -m src.main --mode paper
```

The bot will:
1. Wait for market to open
2. Fetch TQQQ's opening price
3. Monitor price every 10 seconds
4. Execute trades according to strategy
5. Log all activity

### Monitor Mode (No Trading)

```bash
# Just monitor, don't trade
python -m src.main --mode monitor
```

### Live Trading

**WARNING: Only do this after thorough testing!**

1. Switch broker to alpaca or robinhood in config.yaml
2. Set `safety.paper_trading: false`
3. Start with small position sizes
4. Run:
   ```bash
   python -m src.main --mode live
   ```

## Understanding the Output

### Console Output
```
======================================================
TQQQ Trading Bot Starting
======================================================

Configuration:
  Ticker: TQQQ
  Entry Trigger: 5.0% drop from open
  Exit Target: 1.0% profit
  Shares per Trade: 100
  Max Positions: 5
  Broker: paper
  Paper Trading: True

Market is now OPEN
Daily Open: $95.50

Starting trading loop...
Price: $95.20 (-0.31%)
Price: $94.80 (-0.73%)
Price: $90.50 (-5.24%)
ENTRY SIGNAL TRIGGERED
✓ BUY ORDER EXECUTED: POS_20241022_103045
  Bought 100 shares at $90.50
  Target exit: $91.41

Price: $91.00 (+0.55%)
Price: $91.45 (+1.05%)
EXIT SIGNAL TRIGGERED
✓ SELL ORDER EXECUTED: POS_20241022_103045
  Sold 100 shares at $91.45
  P&L: $95.00 (+1.05%)
```

### Log Files

Logs are written to `logs/` directory:
- `trading_YYYY-MM-DD.log` - Daily trading activity
- `errors.log` - Error messages

View logs:
```bash
# Real-time monitoring
tail -f logs/trading_$(date +%Y-%m-%d).log

# View errors
cat logs/errors.log
```

## How the Strategy Works

### Example Scenario

**Market Open:**
- TQQQ opens at $100.00

**10:30 AM - Entry Condition Met:**
- Price drops to $95.00 (-5.0%)
- Bot buys 100 shares at $95.00
- Sets target exit at $95.95 (1% profit)
- Cost: $9,500

**11:15 AM - Exit Condition Met:**
- Price rises to $95.95
- Bot sells 100 shares at $95.95
- Profit: $95.00

**If price continues to drop:**
- At $90.00 (-10%), bot buys another 100 shares
- Now has 2 positions open
- Each position exits independently at its 1% target

### Position Management

- Maximum 5 concurrent positions (configurable)
- Each position tracks its own entry price and target
- Positions exit independently
- No position held overnight (closes at 4 PM)

## Safety Features

### Automatic Protections

1. **Paper Trading Mode**
   - Simulates trading without real money
   - Perfect for testing and learning

2. **Daily Loss Limit**
   - Stops trading if losses exceed configured amount
   - Prevents catastrophic losses

3. **Market Hours Only**
   - Only trades during regular market hours
   - Respects market holidays

4. **Position Limits**
   - Prevents over-leveraging
   - Controls risk exposure

5. **Order Validation**
   - Checks all orders before execution
   - Validates buying power

### Manual Controls

- **Ctrl+C**: Graceful shutdown
- Edit config while running: Bot reads on restart
- Pause file: Create `pause.txt` in project root to pause trading

## Monitoring Performance

### Real-time Status

While running, the bot displays:
- Current price and change from open
- Entry/exit signals
- Order executions
- Position status
- P&L for each trade

### End-of-Day Summary

When stopped, shows:
- Total trades executed
- Win rate
- Total profit/loss
- Open positions
- Best and worst trades

### Historical Analysis

Trade history stored in:
- Log files: `logs/trading_*.log`
- CSV file: `data/trades.csv` (if enabled)

## Customizing the Strategy

### Adjust Entry Threshold

```yaml
strategy:
  entry_drop_percent: 3.0  # More aggressive (more trades)
  # or
  entry_drop_percent: 7.0  # More conservative (fewer trades)
```

### Adjust Profit Target

```yaml
strategy:
  exit_profit_percent: 0.5  # Take profits sooner
  # or
  exit_profit_percent: 2.0  # Wait for larger gains
```

### Change Position Size

```yaml
strategy:
  shares_per_trade: 50   # Smaller positions (less risk)
  # or
  shares_per_trade: 200  # Larger positions (more risk)
```

### Allow More Positions

```yaml
strategy:
  max_positions: 10  # More concurrent positions
```

## Troubleshooting

### Bot won't start

**Check configuration:**
```bash
# Verify config file exists
ls config.yaml

# Test configuration loading
python -c "from src.config import get_config; c = get_config(); print('OK')"
```

**Check dependencies:**
```bash
pip install -r requirements.txt
```

### Can't fetch prices

**Verify internet connection:**
```bash
ping google.com
```

**Check if market is open:**
```bash
python -c "from src.utils.market_hours import MarketHours; m = MarketHours(); print(m.get_market_status())"
```

**Try different data source:**
Edit `config.yaml`:
```yaml
data:
  primary_source: "yahoo"  # Free, no API key needed
```

### Orders not executing

**Check paper trading mode:**
```yaml
safety:
  paper_trading: true  # Should be false for real trading
```

**Verify broker credentials:**
```bash
# Check .env file
cat .env
```

**Test broker connection:**
```bash
python test_bot.py
```

### Daily loss limit hit

The bot stops trading when daily losses exceed the configured limit:

```yaml
safety:
  max_daily_loss: 1000.00  # Adjust as needed
```

To continue trading:
1. Restart the bot (resets daily counter)
2. Or increase the limit in config

## Best Practices

### Testing Phase (Week 1-2)

1. Run in paper trading mode
2. Monitor for several full trading days
3. Review logs daily
4. Analyze win rate and P&L
5. Adjust strategy parameters if needed

### Initial Live Trading (Week 3-4)

1. Start with minimum position size (10-50 shares)
2. Use small daily loss limit ($100-200)
3. Monitor closely
4. Keep paper trading running in parallel for comparison

### Ongoing Operations

1. Check logs daily
2. Review weekly performance
3. Adjust strategy based on market conditions
4. Keep sufficient buying power in account
5. Monitor for errors or unusual behavior

## Important Warnings

- **Risk of Loss**: Trading involves risk. You can lose money.
- **Market Volatility**: TQQQ is a 3x leveraged ETF, highly volatile
- **Pattern Day Trading**: If you execute 4+ day trades in 5 days, you need $25k minimum
- **Slippage**: Actual prices may differ from displayed prices
- **Gaps**: Stocks can gap up/down, bypassing your exit price
- **Technology Risks**: Internet outages, API failures, bugs
- **No Guarantees**: Past performance doesn't predict future results

## Support Resources

- **Logs**: Check `logs/` directory first
- **Test Script**: Run `python test_bot.py`
- **Configuration**: Review `config.yaml`
- **Documentation**: See `README.md` for detailed info
- **Quick Start**: See `QUICKSTART.md` for fast setup

## Next Steps

1. Complete setup following this guide
2. Run `python test_bot.py` to verify installation
3. Start paper trading: `python -m src.main --mode paper`
4. Monitor for several days
5. Review and adjust strategy
6. When confident, move to live trading with small positions
7. Scale up gradually as you gain experience

Good luck and trade responsibly!
