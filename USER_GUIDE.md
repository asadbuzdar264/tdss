# Antigravity Trading System - Complete User Guide
## From Beginner to Advanced

**Version**: 2.0.0  
**Last Updated**: November 2025

---

## Table of Contents

1. [Introduction](#introduction)
2. [Quick Start (Beginner)](#quick-start-beginner)
3. [Installation & Setup](#installation--setup)
4. [Trading Modes](#trading-modes)
5. [Configuration Guide](#configuration-guide)
6. [Using the Dashboard](#using-the-dashboard)
7. [Advanced Features](#advanced-features)
8. [Troubleshooting](#troubleshooting)
9. [API Reference](#api-reference)

---

## Introduction

### What is Antigravity Trading System?

Antigravity is an institutional-grade algorithmic trading system that provides:
- **Automated Trading**: Fully automated signal generation and execution
- **Semi-Automated**: Human approval for trades
- **Manual Trading**: Human-controlled with system assistance
- **Paper Trading**: Risk-free testing with real market data

### Key Features

✅ Real-time market analysis  
✅ AI-powered signal generation  
✅ Advanced risk management  
✅ Multiple trading modes  
✅ Enterprise-grade security  
✅ Comprehensive monitoring  

---

## Quick Start (Beginner)

### 5-Minute Setup

**Step 1: Install Dependencies**
```bash
cd ddss
pip install -r requirements.txt
```

**Step 2: Run Demo**
```bash
python demo.py
```

**Step 3: Try Paper Trading**
```bash
python paper_trading.py
```

That's it! You're now running the system with simulated data.

---

## Installation & Setup

### Prerequisites

- Python 3.9 or higher
- 4GB RAM minimum
- Internet connection
- Exchange API keys (for live trading)

### Detailed Installation

#### 1. Clone/Download Project
```bash
# If using Git
git clone <repository-url>
cd ddss

# Or extract downloaded ZIP
cd ddss
```

#### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Verify Installation
```bash
python tests/run_all.py
```

Expected output: `Ran 22 tests in X.XXXs - OK`

### Getting Exchange API Keys

#### Binance Testnet (Recommended for Beginners)
1. Go to https://testnet.binance.vision/
2. Login with GitHub or email
3. Generate API keys
4. Save keys securely

#### Binance Live (For Real Trading)
1. Create account at https://www.binance.com
2. Enable 2FA (Two-Factor Authentication)
3. Go to API Management
4. Create new API key
5. **Important**: Disable withdrawals for safety
6. Save API key and secret

### Configuring API Keys

Create a `.env` file in the project root:

```env
# .env file
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_secret_key_here
```

**Security Note**: Never commit `.env` to Git!

---

## Trading Modes

### Mode 1: Paper Trading (Beginner)

**What it does**: Analyzes real market data but doesn't execute trades.

**Best for**: 
- Learning the system
- Testing strategies
- Risk-free practice

**How to use**:
```bash
python paper_trading.py
```

**What you'll see**:
- Real-time price updates
- Trading signals (BUY/SELL/HOLD)
- Confidence scores
- Reasoning for each signal

**Example Output**:
```
[Iteration 1] 2025-11-26 02:00:00
  💰 Market Data:
     Price:    $86,850.00
     Volume:   3.15

  🔔 Trading Signal:
     Signal:     BUY
     Confidence: 0.85
     Reason:     Uptrend Dip (RSI 42.50)
```

### Mode 2: Semi-Automated Trading (Intermediate)

**What it does**: System generates signals, you approve trades.

**Best for**:
- Gaining confidence
- Learning market behavior
- Maintaining control

**How to use**:

1. **Enable Manual Approval Mode**:
   ```python
   # In your trading script
   from security.rbac import Permission
   from enterprise.features import get_override_manager
   
   override_mgr = get_override_manager()
   ```

2. **Run with Approval Workflow**:
   ```bash
   python semi_auto_trading.py
   ```

3. **Approve Trades via Dashboard**:
   - Open dashboard: `streamlit run dashboard/app.py`
   - Go to "Alert & Override" page
   - Review pending trades
   - Approve or reject

**Example Workflow**:
```
1. System detects BUY signal
2. Creates override request
3. You receive notification
4. Review signal details
5. Approve → Trade executes
   Reject → Trade cancelled
```

### Mode 3: Fully Automated Trading (Advanced)

**What it does**: System trades automatically based on signals.

**Best for**:
- Experienced users
- Tested strategies
- 24/7 trading

**How to use**:

1. **Configure Risk Limits** (CRITICAL):
   ```python
   config = {
       'risk': {
           'max_drawdown': 0.10,        # 10% max loss
           'risk_per_trade': 0.02,      # 2% per trade
           'max_daily_loss': 0.05,      # 5% daily limit
           'max_position_size': 0.20    # 20% of capital
       }
   }
   ```

2. **Enable Auto-Trading**:
   ```bash
   python auto_trading.py
   ```

3. **Monitor via Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

**Safety Features**:
- Circuit breaker (auto-stops on extreme events)
- Risk limits (auto-enforced)
- Audit trail (all actions logged)
- Failover (switches exchanges on failure)

### Mode 4: Manual Trading with Assistance (All Levels)

**What it does**: You make decisions, system provides analysis.

**Best for**:
- Discretionary traders
- Learning technical analysis
- Custom strategies

**How to use**:

1. **Launch Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

2. **Use Analysis Tools**:
   - View indicators (RSI, MACD, SMA)
   - See pattern detection
   - Check market regime
   - Review signal suggestions

3. **Execute Manually**:
   - Use your exchange interface
   - Or integrate with system's execution engine

---

## Configuration Guide

### Basic Configuration

Create `config.py`:

```python
CONFIG = {
    # Exchange Settings
    'exchange': {
        'name': 'binance',
        'testnet': True,  # Set False for live trading
    },
    
    # Trading Settings
    'trading': {
        'symbols': ['BTC/USDT', 'ETH/USDT'],
        'timeframe': '1h',
        'mode': 'paper',  # 'paper', 'semi-auto', 'auto'
    },
    
    # Risk Management
    'risk': {
        'max_drawdown': 0.10,
        'risk_per_trade': 0.02,
        'max_daily_loss': 0.05,
        'max_position_size': 0.20,
    },
    
    # Strategy Parameters
    'strategy': {
        'rsi_oversold': 30,
        'rsi_overbought': 70,
        'min_confidence': 0.70,
    },
    
    # Monitoring
    'monitoring': {
        'enable_alerts': True,
        'alert_email': 'your@email.com',
    }
}
```

### Advanced Configuration

#### Risk Management Profiles

**Conservative**:
```python
'risk': {
    'max_drawdown': 0.05,      # 5%
    'risk_per_trade': 0.01,    # 1%
    'max_daily_loss': 0.02,    # 2%
}
```

**Moderate**:
```python
'risk': {
    'max_drawdown': 0.10,      # 10%
    'risk_per_trade': 0.02,    # 2%
    'max_daily_loss': 0.05,    # 5%
}
```

**Aggressive**:
```python
'risk': {
    'max_drawdown': 0.20,      # 20%
    'risk_per_trade': 0.05,    # 5%
    'max_daily_loss': 0.10,    # 10%
}
```

#### Strategy Customization

```python
'strategy': {
    # RSI Settings
    'rsi_period': 14,
    'rsi_oversold': 30,
    'rsi_overbought': 70,
    
    # Moving Averages
    'sma_fast': 20,
    'sma_slow': 50,
    
    # Signal Confidence
    'min_confidence': 0.70,
    
    # Regime-Specific
    'uptrend_buy_rsi': 45,
    'downtrend_sell_rsi': 55,
    'ranging_buy_rsi': 30,
    'ranging_sell_rsi': 70,
}
```

---

## Using the Dashboard

### Launching the Dashboard

```bash
streamlit run dashboard/app.py
```

Opens in browser at: `http://localhost:8501`

### Dashboard Pages

#### 1. Live Market
- Real-time price charts
- Volume analysis
- Market data table

**How to use**:
1. Select symbol (BTC/USDT, ETH/USDT)
2. Choose timeframe (1m, 5m, 15m, 1h, 4h, 1d)
3. View live updates

#### 2. Signal Fusion
- AI-powered signal aggregation
- Confidence scores
- Feature importance

**How to use**:
1. Click "Generate Signal Analysis"
2. Review fusion score
3. Check confidence level
4. Read reasoning

#### 3. Analysis
- Technical indicators
- Pattern detection
- Market regime

**How to use**:
1. View indicator charts (RSI, MACD, SMA)
2. See detected patterns (Doji, Hammer, Engulfing)
3. Check current market regime (Trending/Ranging)

#### 4. Backtesting
- Test strategies on historical data
- Performance metrics
- Trade history

**How to use**:
1. Select date range
2. Configure strategy parameters
3. Click "Run Backtest"
4. Review results:
   - Total return
   - Win rate
   - Max drawdown
   - Sharpe ratio

#### 5. Risk & Performance
- Portfolio overview
- Risk metrics
- Drawdown analysis

**How to use**:
1. Monitor current positions
2. Check risk exposure
3. Review performance charts

#### 6. Alerts
- Alert history
- Notification settings

**How to use**:
1. View recent alerts
2. Configure alert channels (email, desktop)
3. Set alert thresholds

#### 7. Data
- Market data browser
- Data export

**How to use**:
1. Browse stored data
2. Export to CSV/JSON
3. Check data quality

#### 8. Settings
- System configuration
- User management (RBAC)

**How to use**:
1. Update strategy parameters
2. Configure risk limits
3. Manage user roles

---

## Advanced Features

### 1. Audit Trail

**What it does**: Logs all trading actions for compliance.

**How to use**:
```python
from core.audit_logger import get_audit_logger

audit = get_audit_logger()

# Query recent trades
from core.audit_query import AuditQuery
query = AuditQuery(audit.storage)
trades = query.query_trades(limit=100)

# Export to CSV
query.export_to_csv("audit_report.csv", limit=1000)
```

### 2. Role-Based Access Control (RBAC)

**What it does**: Manages user permissions.

**Roles**:
- **Admin**: Full access
- **Trader**: Execute trades, view data
- **Analyst**: View and analyze, no trading
- **Viewer**: Read-only access

**How to use**:
```python
from security.rbac import get_rbac_manager, User, Role

rbac = get_rbac_manager()

# Add users
admin = User("user1", "Admin User", Role.ADMIN)
trader = User("user2", "Trader User", Role.TRADER)

rbac.add_user(admin)
rbac.add_user(trader)

# Set current user
rbac.set_current_user("user1")
```

### 3. Self-Healing System

**What it does**: Auto-recovers from errors.

**Features**:
- Detects error patterns
- Triggers automatic recovery
- Logs healing actions

**How it works**:
```python
from enterprise.features import get_shs

shs = get_shs()

# Automatically detects patterns like:
# - Exchange connection failures
# - Data quality issues
# - Order execution errors

# And triggers healing:
# - Retry with backoff
# - Switch to backup exchange
# - Pause trading temporarily
```

### 4. Circuit Breaker

**What it does**: Emergency stop for extreme events.

**Triggers**:
- Price spike > 10% in 1 minute
- Exchange failure
- Data quality failure
- Manual trigger

**How to use**:
```python
from enterprise.features import get_scb

scb = get_scb()

# Manual trigger
scb.trigger("Manual intervention required")

# Check status
if not scb.is_trading_allowed():
    print("Trading halted by circuit breaker")

# Reset
scb.reset()
```

### 5. Dynamic Position Sizing

**What it does**: Adjusts position size based on confidence and volatility.

**How to use**:
```python
from enterprise.features import get_position_sizer

sizer = get_position_sizer(total_capital=10000.0)

# Calculate position size
size = sizer.calculate_size(
    fusion_score=75.0,    # 0-100
    volatility=0.02,      # 2%
    max_risk_pct=0.02     # 2% max risk
)

print(f"Position size: ${size:.2f}")
```

---

## Troubleshooting

### Common Issues

#### Issue 1: "API Key Invalid"
**Solution**:
- Check `.env` file exists
- Verify API keys are correct
- Ensure no extra spaces
- For testnet, use testnet keys

#### Issue 2: "No Data Fetched"
**Solution**:
- Check internet connection
- Verify exchange is accessible
- Check rate limits
- Try different symbol

#### Issue 3: "Tests Failing"
**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Run tests again
python tests/run_all.py
```

#### Issue 4: "Dashboard Won't Start"
**Solution**:
```bash
# Install streamlit
pip install streamlit

# Run with full path
python -m streamlit run dashboard/app.py
```

### Getting Help

1. Check logs: `logs/` directory
2. Review audit trail: `data/audit_trail.db`
3. Check system status in dashboard
4. Review error messages carefully

---

## API Reference

### Quick Reference

#### Start Paper Trading
```python
from paper_trading import run_paper_trading
run_paper_trading()
```

#### Get Current Signal
```python
from strategy.ruleset import StrategyRuleSet
from core.regime import RegimeEngine

strategy = StrategyRuleSet(config)
regime_engine = RegimeEngine()

# Analyze
regime = regime_engine.detect_regime(df)
signal = strategy.analyze_candle(candle, indicators, patterns, regime)

print(f"Signal: {signal['signal']}")
print(f"Confidence: {signal['confidence']}")
print(f"Reason: {signal['reason']}")
```

#### Execute Trade
```python
from execution.idempotency import get_idempotency_manager
from exchange.rate_limiter import get_rate_limit_manager

# Generate unique order ID
idempotency = get_idempotency_manager()
order_id = idempotency.generate_order_id()

# Check rate limit
rate_limiter = get_rate_limit_manager()
if rate_limiter.acquire('binance'):
    # Execute trade
    pass
```

#### Query Audit Trail
```python
from core.audit_logger import get_audit_logger
from core.audit_query import AuditQuery

audit = get_audit_logger()
query = AuditQuery(audit.storage)

# Get recent trades
trades = query.query_trades(limit=10)

# Get errors
errors = query.query_errors(limit=10)

# Export
query.export_to_json("audit.json", limit=100)
```

---

## Best Practices

### For Beginners

1. **Start with Paper Trading**
   - Run for at least 1 week
   - Understand signal generation
   - Learn risk management

2. **Use Small Amounts**
   - Start with minimum capital
   - Test with 1-5% of total funds
   - Gradually increase

3. **Monitor Closely**
   - Check dashboard daily
   - Review audit trail
   - Understand each trade

### For Intermediate Users

1. **Backtest Thoroughly**
   - Test on 6+ months of data
   - Try different market conditions
   - Optimize parameters

2. **Use Semi-Auto Mode**
   - Approve trades manually
   - Build confidence
   - Learn patterns

3. **Set Conservative Limits**
   - Max 2% risk per trade
   - Max 10% drawdown
   - Stop trading on 5% daily loss

### For Advanced Users

1. **Customize Strategies**
   - Modify `strategy/ruleset.py`
   - Add custom indicators
   - Implement ML models

2. **Use Advanced Features**
   - Enable self-healing
   - Configure failover
   - Set up monitoring

3. **Optimize Performance**
   - Use canary deployments
   - Monitor metrics
   - Tune parameters

---

## Safety Checklist

Before going live:

- [ ] Tested on paper trading for 1+ week
- [ ] Backtested on 6+ months of data
- [ ] Risk limits configured
- [ ] API keys secured (no withdrawals enabled)
- [ ] Monitoring enabled
- [ ] Alerts configured
- [ ] Backup strategy in place
- [ ] Emergency stop procedure known
- [ ] Starting with small capital
- [ ] Understanding all signals

---

## Glossary

**Paper Trading**: Simulated trading with real data, no real money  
**Backtest**: Testing strategy on historical data  
**RSI**: Relative Strength Index (momentum indicator)  
**MACD**: Moving Average Convergence Divergence  
**Regime**: Market condition (trending/ranging)  
**Fusion Score**: Combined signal confidence  
**Circuit Breaker**: Emergency trading halt  
**Idempotency**: Preventing duplicate orders  
**Failover**: Switching to backup exchange  
**RBAC**: Role-Based Access Control  

---

## Support

For issues or questions:
1. Check this guide
2. Review code documentation
3. Check `README.md`
4. Review `RELEASE_NOTES.md`

---

**Version**: 2.0.0  
**Last Updated**: November 2025  
**License**: Proprietary

---

**Disclaimer**: Trading involves risk. Past performance does not guarantee future results. Use at your own risk.
