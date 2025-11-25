"""
24-Hour Paper Trading Test
Perfect for PythonAnywhere - No external API calls required
Generates synthetic market data and tests all system logic
"""

import os
import sys
import time
import random
from datetime import datetime, timedelta
import pandas as pd

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet
from engine.risk import RiskEngine
from enterprise.features import get_scb, get_position_sizer, get_tce
from execution.idempotency import get_idempotency_manager
from core.audit_logger import get_audit_logger

print("="*60)
print("📊 24-Hour Paper Trading Test")
print("="*60)
print("Mode: Synthetic Data (No API calls)")
print("Duration: 24 hours")
print("Purpose: System validation")
print("Press Ctrl+C to stop")
print("="*60)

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

symbol = "BTC/USDT"
timeframe = "1h"

# Initialize components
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
strategy = StrategyRuleSet(config)
risk_engine = RiskEngine(config['risk'])

# Enterprise features
scb = get_scb()
position_sizer = get_position_sizer(config['trading']['initial_capital'])
tce = get_tce()
idempotency = get_idempotency_manager()
audit = get_audit_logger()

# Trading state
current_position = None
balance = config['trading']['initial_capital']
trades_executed = 0
wins = 0
losses = 0
total_pnl = 0.0

# Generate initial synthetic data
def generate_candle(prev_close, volatility=0.02):
    """Generate realistic candle data"""
    change = random.uniform(-volatility, volatility)
    close = prev_close * (1 + change)
    high = close * (1 + random.uniform(0, volatility/2))
    low = close * (1 - random.uniform(0, volatility/2))
    open_price = prev_close * (1 + random.uniform(-volatility/2, volatility/2))
    volume = random.uniform(1, 10)
    
    return {
        'timestamp': int(time.time() * 1000),
        'open': open_price,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    }

# Initialize with historical data
print("\n📈 Generating initial market data...")
current_price = 50000.0  # Starting BTC price
historical_data = []

for i in range(100):
    candle = generate_candle(current_price)
    historical_data.append([
        candle['timestamp'] - (100-i) * 3600000,  # 1 hour intervals
        candle['open'],
        candle['high'],
        candle['low'],
        candle['close'],
        candle['volume']
    ])
    current_price = candle['close']

ts.add_data(timeframe, historical_data)

print(f"✓ Generated {len(historical_data)} historical candles")
print(f"  Starting Price: ${historical_data[0][4]:,.2f}")
print(f"  Current Price: ${current_price:,.2f}")
print("-" * 60)

# Main trading loop
iteration = 0
start_time = datetime.now()
end_time = start_time + timedelta(hours=24)

print(f"\n🚀 Starting 24-hour test at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
print(f"   Will end at {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
print("-" * 60)

try:
    while datetime.now() < end_time:
        iteration += 1
        
        # Generate new candle
        new_candle = generate_candle(current_price)
        current_price = new_candle['close']
        
        # Add to timeseries
        new_data = [[
            new_candle['timestamp'],
            new_candle['open'],
            new_candle['high'],
            new_candle['low'],
            new_candle['close'],
            new_candle['volume']
        ]]
        ts.add_data(timeframe, new_data)
        
        # Analyze
        df = ts.get_dataframe(timeframe)
        indicator_results = indicators.calculate_all(df)
        detected_patterns = patterns.detect_all(df)
        regime_info = regime_engine.detect_regime(df)
        
        last_candle = df.iloc[-1]
        last_indicators = indicator_results.iloc[-1].to_dict()
        signal = strategy.analyze_candle(last_candle, last_indicators, detected_patterns, regime_info)
        
        # Display every 10 iterations
        if iteration % 10 == 0:
            elapsed = datetime.now() - start_time
            remaining = end_time - datetime.now()
            
            print(f"\n[Iteration {iteration}] {datetime.now().strftime('%H:%M:%S')}")
            print(f"  ⏱️  Elapsed: {str(elapsed).split('.')[0]} | Remaining: {str(remaining).split('.')[0]}")
            print(f"  💰 Price: ${current_price:,.2f} | Balance: ${balance:,.2f}")
            print(f"  📊 RSI: {last_indicators.get('RSI_14', 0):.2f} | Regime: {regime_info['primary_regime'].upper()}")
            print(f"  📈 Trades: {trades_executed} | Wins: {wins} | Losses: {losses}")
            print(f"  💵 Total P&L: ${total_pnl:,.2f} ({(total_pnl/config['trading']['initial_capital']*100):.2f}%)")
        
        # Trading logic
        if signal['confidence'] >= config['strategy']['min_confidence']:
            # Buy signal
            if signal['signal'] == 'buy' and current_position is None:
                position_size = position_sizer.calculate_size(
                    fusion_score=signal['confidence'] * 100,
                    volatility=last_indicators.get('ATR_14', 0) / current_price,
                    max_risk_pct=config['risk']['risk_per_trade']
                )
                
                if position_size > 0 and position_size <= balance:
                    order_id = idempotency.generate_order_id()
                    
                    current_position = {
                        'side': 'buy',
                        'entry_price': current_price,
                        'size': position_size,
                        'quantity': position_size / current_price,
                        'order_id': order_id
                    }
                    
                    balance -= position_size
                    trades_executed += 1
                    
                    audit.log_trade_executed(
                        order_id=order_id,
                        symbol=symbol,
                        side='buy',
                        quantity=current_position['quantity'],
                        price=current_price
                    )
                    
                    print(f"  🟢 BUY: ${position_size:,.2f} @ ${current_price:,.2f} ({signal['reason']})")
            
            # Sell signal (close position)
            elif signal['signal'] == 'sell' and current_position and current_position['side'] == 'buy':
                exit_value = current_position['quantity'] * current_price
                pnl = exit_value - current_position['size']
                
                balance += exit_value
                total_pnl += pnl
                
                if pnl > 0:
                    wins += 1
                else:
                    losses += 1
                
                audit.log_trade_executed(
                    order_id=idempotency.generate_order_id(),
                    symbol=symbol,
                    side='sell',
                    quantity=current_position['quantity'],
                    price=current_price
                )
                
                print(f"  🔴 SELL: ${exit_value:,.2f} @ ${current_price:,.2f} | P&L: ${pnl:,.2f}")
                
                current_position = None
        
        # Check circuit breaker
        if total_pnl < -config['trading']['initial_capital'] * config['risk']['max_daily_loss']:
            print(f"\n  🛑 CIRCUIT BREAKER: Daily loss limit hit (${total_pnl:,.2f})")
            scb.trigger("Daily loss limit exceeded")
            break
        
        # Sleep (simulate 1 hour = 1 minute in test)
        time.sleep(3.6)  # 3.6 seconds = 1 minute in 24-hour compressed time
        
except KeyboardInterrupt:
    print("\n\n🛑 Test stopped by user")

# Final summary
print("\n" + "="*60)
print("📊 24-HOUR TEST COMPLETE")
print("="*60)

elapsed = datetime.now() - start_time
final_balance = balance
if current_position:
    final_balance += current_position['quantity'] * current_price

win_rate = (wins / trades_executed * 100) if trades_executed > 0 else 0

print(f"\n⏱️  Duration: {str(elapsed).split('.')[0]}")
print(f"📈 Total Iterations: {iteration}")
print(f"\n💰 FINANCIAL RESULTS:")
print(f"   Starting Balance: ${config['trading']['initial_capital']:,.2f}")
print(f"   Final Balance: ${final_balance:,.2f}")
print(f"   Total P&L: ${total_pnl:,.2f} ({(total_pnl/config['trading']['initial_capital']*100):.2f}%)")
print(f"\n📊 TRADING STATISTICS:")
print(f"   Total Trades: {trades_executed}")
print(f"   Wins: {wins}")
print(f"   Losses: {losses}")
print(f"   Win Rate: {win_rate:.2f}%")
print(f"\n📁 AUDIT TRAIL:")
print(f"   Total Events: {audit.get_count()}")
print(f"   Database: data/audit_trail.db")

print("\n" + "="*60)
print("✓ Test completed successfully!")
print("Check data/audit_trail.db for full trade history")
print("="*60)
