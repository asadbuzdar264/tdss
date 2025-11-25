# Antigravity Trading System - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

This guide will get you up and running with the Antigravity Trading System quickly.

---

## Prerequisites

- **Python 3.9+** installed
- **pip** package manager
- **Git** (optional, for cloning)

---

## Installation

### Step 1: Navigate to Project Directory
```bash
cd ddss
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Install Package (Optional)
```bash
pip install -e .
```

---

## Quick Test

### Run the Demo
See the system in action with synthetic data:
```bash
python demo.py
```

**Expected Output:**
- ✅ Components initialized
- ✅ Market data generated
- ✅ Indicators calculated
- ✅ Patterns detected
- ✅ Trading signal generated

### Run Tests
Verify everything works:
```bash
python tests/run_all.py
```

**Expected Result:** `22 tests passed`

---

## Core Features

### 1. Interactive Dashboard
Launch the Streamlit UI for visual analysis:
```bash
streamlit run dashboard/app.py
```

**Features:**
- Real-time market data visualization
- Technical indicator charts
- Pattern detection overlay
- Backtest simulation interface

### 2. Run Backtest
Test strategies on historical data:
```python
from engine.backtest import BacktestingEngine
from data.storage import DataStorage
from strategy.ruleset import StrategyRuleSet
from engine.risk import RiskEngine

config = {
    'backtest': {'initial_balance': 10000.0},
    'risk': {'max_drawdown': 0.10, 'risk_per_trade': 0.02},
    'strategy': {'rsi_oversold': 30, 'rsi_overbought': 70}
}

storage = DataStorage(db_path="tests/data/market_data.db")
strategy = StrategyRuleSet(config)
risk_engine = RiskEngine(config['risk'])

backtester = BacktestingEngine(config, storage, strategy, risk_engine)
results = backtester.run_backtest("BTC/USDT", "1h")

print(f"Total Return: {results['total_return_pct']:.2f}%")
print(f"Win Rate: {results['win_rate']:.2f}%")
```

### 3. Analyze Market Data
Use the core analysis pipeline:
```python
from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI
from core.patterns import PatternManager, Doji, Hammer
from core.regime import RegimeEngine

# Setup
ts = TimeSeries("BTC/USDT")
indicators = IndicatorManager()
indicators.add_indicator("SMA_20", SMA(period=20))
indicators.add_indicator("RSI_14", RSI(period=14))

patterns = PatternManager()
patterns.add_detector("Doji", Doji())

regime_engine = RegimeEngine()

# Add data (from exchange or file)
ts.add_data("1h", your_ohlcv_data)
df = ts.get_dataframe("1h")

# Analyze
indicator_results = indicators.calculate_all(df)
detected_patterns = patterns.detect_all(df)
regime_info = regime_engine.detect_regime(df)

print(f"Current Regime: {regime_info['primary_regime']}")
print(f"RSI: {indicator_results.iloc[-1]['RSI_14']:.2f}")
print(f"Patterns Found: {len(detected_patterns)}")
```

---

## Configuration

### Basic Config Example
Create a `config.ini` or use a dictionary:

```python
config = {
    'exchange': {
        'name': 'binance',
        'api_key': 'your_api_key',
        'api_secret': 'your_api_secret'
    },
    'risk': {
        'max_drawdown': 0.10,      # 10% max drawdown
        'risk_per_trade': 0.02,    # 2% risk per trade
        'max_daily_loss': 0.05     # 5% max daily loss
    },
    'strategy': {
        'rsi_oversold': 30,
        'rsi_overbought': 70
    },
    'backtest': {
        'initial_balance': 10000.0,
        'slippage': 0.0001,        # 0.01%
        'commission': 0.001        # 0.1%
    }
}
```

---

## Common Use Cases

### Use Case 1: Paper Trading
Monitor signals without executing trades:
```bash
python main.py --mode paper
```

### Use Case 2: Live Trading
**⚠️ Use with caution - real money at risk!**
```bash
python main.py --mode live
```

### Use Case 3: Data Collection
Fetch and store historical data:
```python
from data.fetcher import DataFetcher
from data.storage import DataStorage
from exchange.connector import ExchangeConnector

connector = ExchangeConnector(exchange_name='binance')
fetcher = DataFetcher(connector)
storage = DataStorage(db_path="data/market_data.db")

# Fetch 1000 candles
data = fetcher.fetch_ohlcv("BTC/USDT", "1h", limit=1000)
storage.save_data("BTC/USDT", "1h", data)
```

---

## Project Structure

```
ddss/
├── core/              # Core analysis (indicators, patterns, regime)
├── data/              # Data fetching, validation, storage
├── engine/            # Main engines (fusion, risk, backtest, XAI)
├── strategy/          # Trading strategies and rulesets
├── exchange/          # Exchange connectors (CCXT, WebSocket)
├── dashboard/         # Streamlit UI
├── alerts/            # Alert system (email, desktop, telegram)
├── tests/             # Unit and integration tests
├── demo.py            # Quick demo script
├── main.py            # Main entry point
├── requirements.txt   # Dependencies
└── README.md          # Full documentation
```

---

## Troubleshooting

### Issue: Import Errors
**Solution:** Ensure you're in the project root and dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Database Errors
**Solution:** Ensure the `tests/data` directory exists:
```bash
mkdir -p tests/data
```

### Issue: WebSocket Connection Fails
**Solution:** Check your internet connection and API credentials.

---

## Next Steps

1. **Read Full Documentation**: See `README.md` for detailed information
2. **Explore the Code**: Start with `demo.py` to understand the flow
3. **Run Tests**: Verify your setup with `python tests/run_all.py`
4. **Customize Strategy**: Modify `strategy/ruleset.py` for your needs
5. **Deploy**: Use the dashboard or integrate into your workflow

---

## Support & Resources

- **Documentation**: `README.md`, `RELEASE_NOTES.md`
- **API Docs**: Generated in project root
- **Tests**: `tests/` directory for examples
- **Demo**: `demo.py` for quick reference

---

## Safety Reminders

⚠️ **Important:**
- Always test strategies in paper trading mode first
- Never risk more than you can afford to lose
- Use proper risk management settings
- Monitor your positions regularly
- Keep API keys secure

---

**Happy Trading! 🚀**
