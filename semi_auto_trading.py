"""
Semi-Automated Trading Script
System generates signals, user approves trades via dashboard.
"""

import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
import ccxt

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Load environment
load_dotenv()

from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet
from enterprise.features import get_override_manager
from core.audit_logger import get_audit_logger

print("="*60)
print("🤖 Semi-Automated Trading - Approval Required")
print("="*60)
print("Signals generated automatically, trades require approval")
print("Press Ctrl+C to stop")
print("="*60)

# Get API keys
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

if not api_key or not api_secret:
    print("❌ Error: API keys not found in .env file")
    sys.exit(1)

# Initialize
exchange = ccxt.binance({
    'apiKey': api_key,
    'secret': api_secret,
    'enableRateLimit': True,
})
exchange.set_sandbox_mode(True)  # Testnet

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

# Setup override manager and audit
override_mgr = get_override_manager()
audit = get_audit_logger()

print(f"\n📊 Configuration:")
print(f"  Symbol:     {symbol}")
print(f"  Timeframe:  {timeframe}")
print(f"  Exchange:   Binance Testnet")
print(f"  Mode:       Semi-Automated (Approval Required)")
print("-" * 60)

iteration = 0
try:
    while True:
        iteration += 1
        print(f"\n[Iteration {iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Fetch data
            print("  Fetching market data...")
            data = exchange.fetch_ohlcv(symbol, timeframe, limit=100)
            
            if not data:
                print("  ⚠️  Failed to fetch data")
                time.sleep(60)
                continue
            
            # Analyze
            ts.add_data(timeframe, data)
            df = ts.get_dataframe(timeframe)
            
            indicator_results = indicators.calculate_all(df)
            detected_patterns = patterns.detect_all(df)
            regime_info = regime_engine.detect_regime(df)
            
            # Get signal
            last_candle = df.iloc[-1]
            last_indicators = indicator_results.iloc[-1].to_dict()
            signal = strategy.analyze_candle(last_candle, last_indicators, detected_patterns, regime_info)
            
            # Display
            print(f"\n  💰 Market: ${last_candle['close']:,.2f}")
            print(f"  📊 RSI: {last_indicators.get('RSI_14', 0):.2f}")
            print(f"  🎯 Regime: {regime_info['primary_regime'].upper()}")
            print(f"  🔔 Signal: {signal['signal'].upper()} (Confidence: {signal['confidence']:.2f})")
            
            # If signal detected, request approval
            if signal['signal'] in ['buy', 'sell']:
                print(f"\n  ⚠️  SIGNAL DETECTED: {signal['signal'].upper()}")
                print(f"     Reason: {signal['reason']}")
                print(f"     Entry Price: ${last_candle['close']:,.2f}")
                
                # Create override request
                override_id = override_mgr.request_override(
                    override_type=f"trade_{signal['signal']}",
                    reason=signal['reason'],
                    user_id="system"
                )
                
                print(f"     Override ID: {override_id}")
                print(f"     Status: PENDING APPROVAL")
                print(f"     → Go to dashboard to approve/reject")
                
                # Log to audit trail
                audit.log_trade_signal(
                    signal_type=signal['signal'],
                    symbol=symbol,
                    price=last_candle['close'],
                    confidence=signal['confidence'],
                    reason=signal['reason']
                )
            
            # Wait
            print(f"\n  ⏳ Waiting 60 seconds...")
            print("-" * 60)
            time.sleep(60)
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            time.sleep(60)
            
except KeyboardInterrupt:
    print("\n\n" + "="*60)
    print("🛑 Semi-Automated Trading Stopped")
    print("="*60)
    print(f"\nSession Summary:")
    print(f"  Total Iterations: {iteration}")
    print(f"  Pending Approvals: {len(override_mgr.pending_overrides)}")
    print(f"  Approved Trades: {len(override_mgr.approved_overrides)}")
    print("\nThank you for using Antigravity Trading System!")
