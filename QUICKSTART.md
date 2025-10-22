# Quick Start Guide - TQQQ Trading Bot

## 5-Minute Setup

### Step 1: Install Dependencies

```bash
cd tqqq-trading-bot
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 2: Create Configuration

```bash
# Copy example configuration
cp config.example.yaml config.yaml

# Copy environment variables template
cp .env.example .env
```

### Step 3: Edit Configuration

Edit `config.yaml` - the most important settings:

```yaml
strategy:
  ticker: TQQQ
  entry_drop_percent: 5.0   # Buy when down 5% from open
  exit_profit_percent: 1.0  # Sell when up 1% from buy
  shares_per_trade: 100     # 100 shares per trade

safety:
  paper_trading: true       # KEEP THIS TRUE for testing!
  max_daily_loss: 1000.00   # Stop if losing more than $1000/day

broker:
  primary: paper            # Start with paper trading
```

### Step 4: Run Paper Trading (Simulation)

```bash
python -m src.main --mode paper
```

That's it! The bot will:
- Wait for market to open
- Monitor TQQQ price
- Buy when price drops 5% below open
- Sell when price rises 1% from buy price
- Log all activity to console and `logs/` directory

## Testing the Bot

### Monitor Mode (No Trading)
```bash
python -m src.main --mode monitor
```
This only monitors prices without executing trades.

### View Logs
```bash
# Watch real-time logs
tail -f logs/trading_$(date +%Y-%m-%d).log

# View errors
cat logs/errors.log
```

## Moving to Live Trading

### Option 1: Alpaca (Recommended - Easiest)

1. Sign up at https://alpaca.markets (free account)
2. Get API keys from dashboard
3. Edit `.env`:
   ```
   ALPACA_API_KEY=your_key
   ALPACA_API_SECRET=your_secret
   ```
4. Edit `config.yaml`:
   ```yaml
   broker:
     primary: alpaca
   safety:
     paper_trading: false  # ONLY when ready for real trading!
   ```

### Option 2: Robinhood

1. Edit `.env`:
   ```
   ROBINHOOD_USERNAME=your_username
   ROBINHOOD_PASSWORD=your_password
   ```
2. Edit `config.yaml`:
   ```yaml
   broker:
     primary: robinhood
   ```

## Strategy Explanation

### Entry Condition
- **When**: TQQQ drops 5% or more below daily opening price
- **Action**: Buy 100 shares
- **Example**:
  - Open: $100
  - Triggers at: $95 or below
  - Buys: 100 shares at $95 = $9,500

### Exit Condition
- **When**: Price rises 1% from buy price
- **Action**: Sell 100 shares
- **Example**:
  - Bought at: $95
  - Triggers at: $95.95
  - Sells: 100 shares at $95.95 = $9,595
  - Profit: $95

### Multiple Positions
- Bot can open multiple positions (up to `max_positions`)
- If price keeps dropping, will buy more
- Each position exits independently when its 1% target is hit

## Safety Features

1. **Paper Trading Mode** - Test without real money
2. **Daily Loss Limit** - Stops trading if losses exceed limit
3. **Market Hours Only** - Only trades during 9:30 AM - 4:00 PM ET
4. **Position Limits** - Maximum concurrent positions
5. **Order Validation** - Checks all orders before execution

## Common Issues

### "Configuration file not found"
```bash
cp config.example.yaml config.yaml
```

### "Could not fetch opening price"
- Market might be closed
- Check internet connection
- Wait for market hours (9:30 AM - 4:00 PM ET)

### "Failed to connect to broker"
- Check credentials in `.env` file
- Verify API keys are correct
- For Alpaca, check if using correct URL (paper vs live)

## Monitoring Performance

View trade history in:
- `logs/trading_YYYY-MM-DD.log` - Daily logs
- `data/trades.csv` - Trade history (if configured)

Performance metrics shown when bot stops:
- Total trades
- Win rate
- Total P&L
- Best/worst trades

## Important Warnings

- **Start with paper trading** - Test thoroughly before using real money
- **Monitor regularly** - Check bot performance daily
- **Understand risks** - Stock trading involves risk of loss
- **Day trading rules** - Be aware of Pattern Day Trader regulations
- **Commissions** - Factor in any trading fees

## Next Steps

1. Run in paper mode for several days
2. Analyze performance
3. Adjust strategy parameters if needed
4. When confident, switch to live trading with small position size
5. Gradually increase as you gain confidence

## Getting Help

Check logs first:
```bash
cat logs/errors.log
cat logs/trading_$(date +%Y-%m-%d).log
```

Review configuration:
```bash
cat config.yaml
```

Test broker connection:
```bash
python -c "from src.brokers.paper_trading import PaperBroker; b = PaperBroker(); print('OK' if b.connect() else 'FAIL')"
```

## Customizing Strategy

Edit these in `config.yaml`:

```yaml
strategy:
  entry_drop_percent: 5.0    # Change entry trigger
  exit_profit_percent: 1.0   # Change profit target
  shares_per_trade: 100      # Change position size
  max_positions: 5           # Change max concurrent positions
```

For more advanced modifications, edit `src/strategy.py`.
