import logging
from datetime import datetime, timedelta
import math
import random

from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR, MACD
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def run_demo():
    print("="*60)
    print(" Antigravity Trading System - Core Analysis Demo")
    print("="*60)

    # Configuration
    config = {
        'strategy': {
            'rsi_oversold': 30,
            'rsi_overbought': 70
        }
    }
    
    # 1. Setup Components
    print("\n[1] Initializing Components...")
    symbol = "BTC/USDT"
    timeframe = "1h"
    ts = TimeSeries(symbol)
    
    # Analysis engines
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
    
    print("    [OK] TimeSeries, Indicators, Patterns, Regime, Strategy initialized")

    # 2. Generate Synthetic Market Data
    print("\n[2] Generating Synthetic Market Data...")
    data = []
    base_price = 50000.0
    start_time = datetime.now() - timedelta(days=10)
    
    for i in range(100):
        # Create realistic price movement
        trend = i * 15  # Upward trend
        noise = random.uniform(-100, 100)
        cycle = math.sin(i / 8) * 800  # Cyclical movement
        
        close = base_price + trend + cycle + noise
        open_ = close - random.uniform(-80, 80)
        high = max(open_, close) + random.uniform(10, 100)
        low = min(open_, close) - random.uniform(10, 100)
        vol = random.uniform(500, 2000)
        
        timestamp = int((start_time + timedelta(hours=i)).timestamp() * 1000)
        data.append([timestamp, open_, high, low, close, vol])
    
    ts.add_data(timeframe, data)
    df = ts.get_dataframe(timeframe)
    print(f"    [OK] Generated {len(df)} candles")
    print(f"    Price range: ${df['low'].min():.2f} - ${df['high'].max():.2f}")

    # 3. Calculate Indicators
    print("\n[3] Calculating Technical Indicators...")
    indicator_results = indicators.calculate_all(df)
    
    latest = indicator_results.iloc[-1]
    print(f"    Latest SMA(20):  ${latest['SMA_20']:.2f}")
    print(f"    Latest RSI(14):  {latest['RSI_14']:.2f}")
    print(f"    Latest ATR(14):  ${latest['ATR_14']:.2f}")

    # 4. Detect Patterns
    print("\n[4] Detecting Candlestick Patterns...")
    detected_patterns = patterns.detect_all(df)
    
    if detected_patterns:
        print(f"    [OK] Found {len(detected_patterns)} patterns:")
        pattern_counts = {}
        for p in detected_patterns:
            pattern_counts[p['pattern']] = pattern_counts.get(p['pattern'], 0) + 1
        for pattern_name, count in pattern_counts.items():
            print(f"      - {pattern_name}: {count}")
    else:
        print("    No patterns detected")

    # 5. Detect Market Regime
    print("\n[5] Analyzing Market Regime...")
    regime_info = regime_engine.detect_regime(df)
    
    print(f"    Current Regime:  {regime_info['primary_regime'].upper()}")
    print(f"    Trend:           {regime_info['trend']}")
    print(f"    Volatility:      {regime_info['volatility']}")
    print(f"    Confidence:      {regime_info['confidence']:.2f}")

    # 6. Generate Trading Signal
    print("\n[6] Generating Trading Signal...")
    last_candle = df.iloc[-1]
    last_indicators = indicator_results.iloc[-1].to_dict()
    
    signal = strategy.analyze_candle(last_candle, last_indicators, detected_patterns, regime_info)
    
    print(f"    Signal Type:     {signal['signal'].upper()}")
    print(f"    Confidence:      {signal['confidence']:.2f}")
    print(f"    Reason:          {signal['reason']}")
    
    if signal['signal'] in ['buy', 'sell']:
        print(f"    Entry Price:     ${last_candle['close']:.2f}")
        if 'stop_loss' in signal:
            print(f"    Stop Loss:       ${signal['stop_loss']:.2f}")
        if 'take_profit' in signal:
            print(f"    Take Profit:     ${signal['take_profit']:.2f}")

    # 7. Summary
    print("\n" + "="*60)
    print(" Demo Complete - System is Operational!")
    print("="*60)
    print("\nNext Steps:")
    print("  • Run full backtest: python -m engine.backtest")
    print("  • Launch dashboard: streamlit run dashboard/app.py")
    print("  • Run tests: python tests/run_all.py")

if __name__ == "__main__":
    run_demo()
