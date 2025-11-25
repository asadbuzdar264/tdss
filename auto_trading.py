"""
Fully Automated Trading Script
CAUTION: This executes trades automatically. Use with extreme care!
"""

import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
import ccxt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

load_dotenv()

from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet
from engine.risk import RiskEngine
from enterprise.features import get_scb, get_position_sizer, get_tce
from execution.idempotency import get_idempotency_manager
from exchange.rate_limiter import get_rate_limit_manager
from core.audit_logger import get_audit_logger

print("="*60)
print("⚠️  FULLY AUTOMATED TRADING - LIVE MODE")
print("="*60)
print("WARNING: This will execute real trades automatically!")
print("Press Ctrl+C to stop")
print("="*60)

# Safety confirmation
response = input("\nType 'I UNDERSTAND THE RISKS' to continue: ")
if response != "I UNDERSTAND THE RISKS":
    print("Aborted for safety.")
    sys.exit(0)

# Get API keys
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

if not api_key or not api_secret:
    print("❌ Error: API keys not found")
    sys.exit(1)

# Configuration
config = {
    'risk': {
        'max_drawdown': 0.10,
        'risk_per_trade': 0.02,
        'max_daily_loss': 0.05,
    },
    'strategy': {
        'rsi_oversold': 30,
        'rsi_overbought': 70,
        'min_confidence': 0.70,
    },
    'trading': {
        'initial_capital': 10000.0,
        'max_position_size': 0.20,
    }
}

# Initialize
exchange = ccxt.binance({
    'apiKey': api_key,
    'secret': api_secret,
    'enableRateLimit': True,
})
exchange.set_sandbox_mode(True)  # CHANGE TO False FOR LIVE TRADING

symbol = "BTC/USDT"
timeframe = "1h"

# Setup components
ts = TimeSeries(symbol)
indicators = IndicatorManager()
indicators.add_indicator("SMA_20", SMA(period=20))
indicators.add_indicator("RSI_14", RSI(period=14))
indicators.add_indicator("ATR_14", ATR(period=14))

patterns = PatternManager()
patterns.add_detector("Doji", Doji())

regime_engine = RegimeEngine()
strategy = StrategyRuleSet(config)
risk_engine = RiskEngine(config['risk'])

# Enterprise features
scb = get_scb()
position_sizer = get_position_sizer(config['trading']['initial_capital'])
tce = get_tce()
idempotency = get_idempotency_manager()
rate_limiter = get_rate_limit_manager()
audit = get_audit_logger()

print(f"\n📊 Configuration:")
print(f"  Symbol: {symbol}")
print(f"  Capital: ${config['trading']['initial_capital']:,.2f}")
print(f"  Max Risk/Trade: {config['risk']['risk_per_trade']*100}%")
print(f"  Max Drawdown: {config['risk']['max_drawdown']*100}%")
print(f"  Min Confidence: {config['strategy']['min_confidence']}")
print("-" * 60)

# Trading state
current_position = None
daily_pnl = 0.0
trade_count = 0

iteration = 0
try:
    while True:
        iteration += 1
        print(f"\n[Iteration {iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Check circuit breaker
        if not scb.is_trading_allowed():
            print("  🛑 CIRCUIT BREAKER ACTIVE - Trading halted")
            time.sleep(60)
            continue
        
        try:
            # Fetch data
            if not rate_limiter.acquire('binance', wait=True):
                print("  ⚠️  Rate limited")
                time.sleep(10)
                continue
            
            data = exchange.fetch_ohlcv(symbol, timeframe, limit=100)
            
            if not data:
                print("  ⚠️  No data")
                time.sleep(60)
                continue
            
            # Analyze
            ts.add_data(timeframe, data)
            df = ts.get_dataframe(timeframe)
            
            indicator_results = indicators.calculate_all(df)
            detected_patterns = patterns.detect_all(df)
            regime_info = regime_engine.detect_regime(df)
            
            last_candle = df.iloc[-1]
            last_indicators = indicator_results.iloc[-1].to_dict()
            signal = strategy.analyze_candle(last_candle, last_indicators, detected_patterns, regime_info)
            
            # Display
            print(f"  💰 Price: ${last_candle['close']:,.2f}")
            print(f"  📊 RSI: {last_indicators.get('RSI_14', 0):.2f}")
            print(f"  🎯 Signal: {signal['signal'].upper()} ({signal['confidence']:.2f})")
            
            # Check if signal meets minimum confidence
            if signal['confidence'] < config['strategy']['min_confidence']:
                print(f"  ⚠️  Confidence too low (< {config['strategy']['min_confidence']})")
                time.sleep(60)
                continue
            
            # Execute trade if signal
            if signal['signal'] in ['buy', 'sell'] and current_position is None:
                print(f"\n  🔔 EXECUTING {signal['signal'].upper()} SIGNAL")
                
                # Calculate position size
                position_size = position_sizer.calculate_size(
                    fusion_score=signal['confidence'] * 100,
                    volatility=last_indicators.get('ATR_14', 0) / last_candle['close'],
                    max_risk_pct=config['risk']['risk_per_trade']
                )
                
                # Check trading cost
                if not tce.is_trade_profitable(last_candle['close'], last_candle['close'] * 1.01, signal['signal']):
                    print(f"  ⚠️  Trade not profitable after costs")
                    time.sleep(60)
                    continue
                
                # Generate unique order ID
                order_id = idempotency.generate_order_id()
                
                if not idempotency.register_order(order_id):
                    print(f"  ⚠️  Duplicate order ID")
                    time.sleep(60)
                    continue
                
                # Execute (SIMULATED - replace with real execution)
                print(f"     Order ID: {order_id}")
                print(f"     Size: ${position_size:.2f}")
                print(f"     Price: ${last_candle['close']:,.2f}")
                print(f"     ✅ TRADE EXECUTED (SIMULATED)")
                
                # Log to audit
                audit.log_trade_executed(
                    order_id=order_id,
                    symbol=symbol,
                    side=signal['signal'],
                    quantity=position_size / last_candle['close'],
                    price=last_candle['close']
                )
                
                current_position = {
                    'side': signal['signal'],
                    'entry_price': last_candle['close'],
                    'size': position_size,
                    'order_id': order_id
                }
                trade_count += 1
            
            # Close position if opposite signal
            elif signal['signal'] in ['buy', 'sell'] and current_position and signal['signal'] != current_position['side']:
                print(f"\n  🔄 CLOSING POSITION")
                
                pnl = (last_candle['close'] - current_position['entry_price']) * (current_position['size'] / current_position['entry_price'])
                if current_position['side'] == 'sell':
                    pnl = -pnl
                
                daily_pnl += pnl
                
                print(f"     P&L: ${pnl:.2f}")
                print(f"     Daily P&L: ${daily_pnl:.2f}")
                print(f"     ✅ POSITION CLOSED (SIMULATED)")
                
                current_position = None
                
                # Check daily loss limit
                if daily_pnl < -config['trading']['initial_capital'] * config['risk']['max_daily_loss']:
                    print(f"\n  🛑 DAILY LOSS LIMIT HIT")
                    scb.trigger("Daily loss limit exceeded")
            
            time.sleep(60)
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            time.sleep(60)
            
except KeyboardInterrupt:
    print("\n\n" + "="*60)
    print("🛑 Automated Trading Stopped")
    print("="*60)
    print(f"\nSession Summary:")
    print(f"  Total Trades: {trade_count}")
    print(f"  Daily P&L: ${daily_pnl:.2f}")
    print(f"  Current Position: {'Yes' if current_position else 'No'}")
    print("\nThank you for using Antigravity Trading System!")
