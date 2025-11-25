import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API keys
api_key = os.getenv('BINANCE_API_KEY')
api_secret = os.getenv('BINANCE_API_SECRET')

if not api_key or not api_secret:
    print("❌ Error: API keys not found in .env file")
    sys.exit(1)

print("="*60)
print("🤖 Paper Trading Bot - Binance Testnet")
print("="*60)
print("This bot analyzes REAL market data but does NOT execute trades")
print("Press Ctrl+C to stop")
print("="*60)

# Import CCXT for exchange connection
import ccxt

# Import analysis components
from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing
from core.regime import RegimeEngine
from strategy.ruleset import StrategyRuleSet

# Initialize exchange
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

print(f"\n📊 Configuration:")
print(f"  Symbol:     {symbol}")
print(f"  Timeframe:  {timeframe}")
print(f"  Exchange:   Binance Testnet")
print(f"  Mode:       Paper Trading (No Real Trades)")
print("-" * 60)

# Track signals
signal_count = {'buy': 0, 'sell': 0, 'hold': 0}

# Main loop
iteration = 0
try:
    while True:
        iteration += 1
        print(f"\n[Iteration {iteration}] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Fetch latest data
            print("  Fetching latest market data...")
            data = exchange.fetch_ohlcv(symbol, timeframe, limit=100)
            
            if not data:
                print("  ⚠️  Failed to fetch data, retrying in 60 seconds...")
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
            
            # Update signal count
            signal_count[signal['signal']] += 1
            
            # Display analysis
            print(f"\n  💰 Market Data:")
            print(f"     Price:    ${last_candle['close']:,.2f}")
            print(f"     Volume:   {last_candle['volume']:,.2f}")
            
            print(f"\n  📊 Indicators:")
            print(f"     SMA(20):  ${last_indicators.get('SMA_20', 0):,.2f}")
            print(f"     RSI(14):  {last_indicators.get('RSI_14', 0):.2f}")
            print(f"     ATR(14):  ${last_indicators.get('ATR_14', 0):.2f}")
            
            print(f"\n  🎯 Market Regime:")
            print(f"     Regime:     {regime_info['primary_regime'].upper()}")
            print(f"     Trend:      {regime_info['trend']}")
            print(f"     Volatility: {regime_info['volatility']}")
            print(f"     Confidence: {regime_info['confidence']:.2f}")
            
            print(f"\n  🔔 Trading Signal:")
            print(f"     Signal:     {signal['signal'].upper()}")
            print(f"     Confidence: {signal['confidence']:.2f}")
            print(f"     Reason:     {signal['reason']}")
            
            if signal['signal'] in ['buy', 'sell']:
                print(f"\n  ⚠️  SIGNAL DETECTED: {signal['signal'].upper()}")
                print(f"     Entry Price: ${last_candle['close']:,.2f}")
                print(f"     (Paper trading - no actual trade executed)")
            
            print(f"\n  📈 Signal Summary:")
            print(f"     Buy:  {signal_count['buy']}")
            print(f"     Sell: {signal_count['sell']}")
            print(f"     Hold: {signal_count['hold']}")
            
            # Wait before next check
            wait_time = 60  # Check every 60 seconds
            print(f"\n  ⏳ Waiting {wait_time} seconds before next check...")
            print("-" * 60)
            time.sleep(wait_time)
            
        except Exception as e:
            print(f"  ❌ Error in iteration: {e}")
            print(f"  Retrying in 60 seconds...")
            time.sleep(60)
            
except KeyboardInterrupt:
    print("\n\n" + "="*60)
    print("🛑 Paper Trading Bot Stopped")
    print("="*60)
    print(f"\nSession Summary:")
    print(f"  Total Iterations: {iteration}")
    print(f"  Buy Signals:  {signal_count['buy']}")
    print(f"  Sell Signals: {signal_count['sell']}")
    print(f"  Hold Signals: {signal_count['hold']}")
    print("\nThank you for using Antigravity Trading System!")
