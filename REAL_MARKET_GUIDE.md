# Real Market Testing Guide - Antigravity Trading System

## ⚠️ IMPORTANT SAFETY NOTICE

**Before you start:**
- ✅ Use **TESTNET** or **PAPER TRADING** first (no real money)
- ✅ Start with **very small amounts** when going live
- ✅ Never risk more than you can afford to lose
- ✅ Test thoroughly before using real funds
- ✅ Keep your API keys secure (never commit to Git)

---

## 🔧 Step 1: Get Exchange API Keys

### For Binance (Recommended for Testing)

1. **Create Account**: Go to [Binance.com](https://www.binance.com)
2. **Enable 2FA**: Security → Two-Factor Authentication
3. **Create API Key**:
   - Account → API Management
   - Create API Key
   - **Label**: "Antigravity Trading Bot"
   - **Restrictions**: 
     - ✅ Enable Reading
     - ✅ Enable Spot & Margin Trading (if you want to trade)
     - ❌ Disable Withdrawals (for safety!)
   - **IP Whitelist**: Add your IP for extra security
4. **Save Keys Securely**:
   - API Key: `your_api_key_here`
   - Secret Key: `your_secret_key_here`

### For Binance Testnet (Recommended First!)

1. Go to [Testnet Binance](https://testnet.binance.vision/)
2. Login with GitHub or email
3. Get free test API keys
4. Use test BTC/USDT with no real money risk!

---

## 🔐 Step 2: Configure API Keys

### Method 1: Environment Variables (Most Secure)

Create a `.env` file in your project root:

```bash
# .env file (DO NOT commit this to Git!)
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_secret_key_here
EXCHANGE_NAME=binance
```

Add `.env` to your `.gitignore`:
```bash
echo .env >> .gitignore
```

Install python-dotenv:
```bash
pip install python-dotenv
```

### Method 2: Config File (Less Secure)

Create `config_live.py` (add to .gitignore):

```python
# config_live.py - DO NOT COMMIT TO GIT!
CONFIG = {
    'exchange': {
        'name': 'binance',
        'api_key': 'your_api_key_here',
        'api_secret': 'your_secret_key_here',
        'testnet': True,  # Set to False for real trading
    },
    'trading': {
        'symbols': ['BTC/USDT'],
        'timeframe': '1h',
        'mode': 'paper',  # 'paper' or 'live'
    },
    'risk': {
        'max_drawdown': 0.10,
        'risk_per_trade': 0.01,  # 1% per trade
        'max_daily_loss': 0.05,
        'max_position_size': 0.20,  # 20% of portfolio
    },
    'strategy': {
        'rsi_oversold': 30,
        'rsi_overbought': 70,
    }
}
```

---

## 📊 Step 3: Fetch Real Market Data

Create a new script `fetch_live_data.py`:

```python
import os
from dotenv import load_dotenv
from exchange.connector import ExchangeConnector
from data.fetcher import DataFetcher
from data.storage import DataStorage

# Load environment variables
load_dotenv()

# Initialize
connector = ExchangeConnector(
    exchange_name='binance',
    api_key=os.getenv('BINANCE_API_KEY'),
    api_secret=os.getenv('BINANCE_API_SECRET'),
    testnet=True  # Set to False for real exchange
)

fetcher = DataFetcher(connector)
storage = DataStorage(db_path="data/live_market_data.db")

# Fetch historical data
symbol = "BTC/USDT"
timeframe = "1h"

print(f"Fetching {symbol} data...")
data = fetcher.fetch_ohlcv(symbol, timeframe, limit=1000)

if data:
    print(f"Fetched {len(data)} candles")
    
    # Save to database
    storage.save_data(symbol, timeframe, data)
    print(f"Saved to database")
    
    # Display latest candle
    latest = data[-1]
    print(f"\nLatest candle:")
    print(f"  Time: {latest[0]}")
    print(f"  Open: ${latest[1]:.2f}")
    print(f"  High: ${latest[2]:.2f}")
    print(f"  Low: ${latest[3]:.2f}")
    print(f"  Close: ${latest[4]:.2f}")
    print(f"  Volume: {latest[5]:.2f}")
else:
    print("Failed to fetch data")
```

Run it:
```bash
python fetch_live_data.py
```

---

## 🤖 Step 4: Paper Trading (No Real Money)

Create `paper_trading.py`:

```python
import os
import time
from dotenv import load_dotenv
from exchange.connector import ExchangeConnector
from data.fetcher import DataFetcher
from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet

# Load config
load_dotenv()

# Initialize components
connector = ExchangeConnector(
    exchange_name='binance',
    api_key=os.getenv('BINANCE_API_KEY'),
    api_secret=os.getenv('BINANCE_API_SECRET'),
    testnet=True
)

fetcher = DataFetcher(connector)
symbol = "BTC/USDT"
timeframe = "1h"

# Setup analysis
ts = TimeSeries(symbol)
indicators = IndicatorManager()
indicators.add_indicator("SMA_20", SMA(period=20))
indicators.add_indicator("RSI_14", RSI(period=14))
indicators.add_indicator("ATR_14", ATR(period=14))

patterns = PatternManager()
patterns.add_detector("Doji", Doji())
patterns.add_detector("Hammer", Hammer())
patterns.add_detector("Engulfing", Engulfing())

regime_engine = RegimeEngine()
strategy = StrategyRuleSet({'strategy': {'rsi_oversold': 30, 'rsi_overbought': 70}})

print("🤖 Paper Trading Bot Started")
print(f"Symbol: {symbol}")
print(f"Timeframe: {timeframe}")
print("-" * 50)

# Main loop
while True:
    try:
        # Fetch latest data
        data = fetcher.fetch_ohlcv(symbol, timeframe, limit=100)
        
        if not data:
            print("Failed to fetch data, retrying...")
            time.sleep(60)
            continue
        
        # Update timeseries
        ts.add_data(timeframe, data)
        df = ts.get_dataframe(timeframe)
        
        # Analyze
        indicator_results = indicators.calculate_all(df)
        detected_patterns = patterns.detect_all(df)
        regime_info = regime_engine.detect_regime(df)
        
        # Get signal
        last_candle = df.iloc[-1]
        last_indicators = indicator_results.iloc[-1].to_dict()
        signal = strategy.analyze_candle(last_candle, last_indicators, detected_patterns, regime_info)
        
        # Display
        print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}]")
        print(f"Price: ${last_candle['close']:.2f}")
        print(f"RSI: {last_indicators.get('RSI_14', 0):.2f}")
        print(f"Regime: {regime_info['primary_regime']}")
        print(f"Signal: {signal['signal'].upper()} (Confidence: {signal['confidence']:.2f})")
        print(f"Reason: {signal['reason']}")
        
        if signal['signal'] in ['buy', 'sell']:
            print(f"⚠️  SIGNAL DETECTED: {signal['signal'].upper()}")
            # In real trading, you would execute the trade here
            # For paper trading, just log it
        
        # Wait before next check (1 hour for 1h timeframe)
        print(f"\nWaiting 60 seconds before next check...")
        time.sleep(60)  # Check every minute (for testing)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Bot stopped by user")
        break
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(60)
```

Run it:
```bash
python paper_trading.py
```

Press `Ctrl+C` to stop.

---

## 🎯 Step 5: Backtest with Real Historical Data

Create `backtest_real_data.py`:

```python
from data.storage import DataStorage
from engine.backtest import BacktestingEngine
from strategy.ruleset import StrategyRuleSet
from engine.risk import RiskEngine

# Configuration
config = {
    'backtest': {
        'initial_balance': 10000.0,
        'slippage': 0.001,  # 0.1%
        'commission': 0.001  # 0.1%
    },
    'risk': {
        'max_drawdown': 0.10,
        'risk_per_trade': 0.02,
        'max_daily_loss': 0.05
    },
    'strategy': {
        'rsi_oversold': 30,
        'rsi_overbought': 70
    }
}

# Load real data
storage = DataStorage(db_path="data/live_market_data.db")
strategy = StrategyRuleSet(config)
risk_engine = RiskEngine(config['risk'])

# Run backtest
backtester = BacktestingEngine(config, storage, strategy, risk_engine)
results = backtester.run_backtest("BTC/USDT", "1h")

# Display results
print("\n" + "="*60)
print("BACKTEST RESULTS - REAL MARKET DATA")
print("="*60)

if results:
    print(f"Initial Balance: ${results.get('initial_balance', 0):,.2f}")
    print(f"Final Balance:   ${results.get('final_balance', 0):,.2f}")
    print(f"Total Return:    {results.get('total_return_pct', 0):.2f}%")
    print(f"Total Trades:    {results.get('total_trades', 0)}")
    print(f"Winning Trades:  {results.get('winning_trades', 0)}")
    print(f"Losing Trades:   {results.get('losing_trades', 0)}")
    print(f"Win Rate:        {results.get('win_rate', 0):.2f}%")
    print(f"Max Drawdown:    {results.get('max_drawdown_pct', 0):.2f}%")
else:
    print("No results available")
```

Run it:
```bash
python backtest_real_data.py
```

---

## ⚡ Step 6: Live Trading (Real Money - USE WITH EXTREME CAUTION!)

**Only proceed if:**
- ✅ You've tested extensively on testnet
- ✅ You've backtested with real historical data
- ✅ You understand the risks
- ✅ You're using small amounts you can afford to lose

Modify `paper_trading.py`:
1. Set `testnet=False`
2. Add actual trade execution logic
3. Start with VERY small position sizes
4. Monitor closely!

---

## 📋 Testing Checklist

Before going live with real money:

- [ ] Tested on Binance Testnet successfully
- [ ] Fetched real market data successfully
- [ ] Ran backtest on real historical data
- [ ] Paper trading running for at least 1 week
- [ ] Win rate is acceptable (>50%)
- [ ] Max drawdown is within limits (<10%)
- [ ] API keys are secure (not in code)
- [ ] Risk management is configured properly
- [ ] You understand all signals and reasons
- [ ] You have a plan to monitor the bot
- [ ] You're starting with small amounts

---

## 🛡️ Safety Tips

1. **Start Small**: Use 1-5% of your trading capital
2. **Monitor Daily**: Check the bot at least once per day
3. **Set Alerts**: Configure alerts for large losses
4. **Use Stop Losses**: Always have stop losses enabled
5. **Diversify**: Don't put all funds in one bot/strategy
6. **Keep Learning**: Continuously improve your strategy
7. **Have an Exit Plan**: Know when to stop the bot

---

## 🆘 Troubleshooting

### "Invalid API Key"
- Check if keys are correct
- Verify API permissions are enabled
- Check if IP whitelist is configured

### "Insufficient Balance"
- Check your exchange balance
- Reduce position size in config

### "Rate Limit Exceeded"
- Reduce API call frequency
- Use longer timeframes

---

## 📞 Next Steps

1. **Get Testnet API Keys** from Binance Testnet
2. **Run `fetch_live_data.py`** to get real market data
3. **Run `backtest_real_data.py`** to test strategy
4. **Run `paper_trading.py`** to simulate live trading
5. **Monitor and Optimize** your strategy
6. **Go Live** (when ready and confident)

---

**Good luck and trade safely! 🚀**

Remember: The best traders are patient, disciplined, and always learning.
