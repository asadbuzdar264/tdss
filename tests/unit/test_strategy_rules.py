import unittest
import os
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from strategy.ruleset import StrategyRuleSet

class TestStrategyRuleSet(unittest.TestCase):
    def setUp(self):
        config = {'strategy': {'some_param': 'value'}} # Mock config
        self.rules = StrategyRuleSet(config)
        
        # Mock Candle
        self.candle = {
            'timestamp': 1600000000000,
            'open': 100.0,
            'high': 105.0,
            'low': 95.0,
            'close': 102.0,
            'volume': 1000.0
        }

    def test_uptrend_buy_signal(self):
        """Test BUY signal generation in an uptrend."""
        indicators = {'RSI_14': 40, 'SMA_20': 90, 'EMA_50': 80} # Price > SMA > EMA
        patterns = [{'pattern': 'Engulfing', 'side': 'bullish'}]
        regime = {'primary_regime': 'uptrend', 'volatility': 'normal'}
        
        # In uptrend, dip (RSI < 45) + bullish pattern should trigger BUY
        signal = self.rules.analyze_candle(self.candle, indicators, patterns, regime)
        
        self.assertEqual(signal['signal'], 'buy')
        self.assertIn('Uptrend Dip', signal['reason'])

    def test_downtrend_sell_signal(self):
        """Test SELL signal generation in a downtrend."""
        indicators = {'RSI_14': 60, 'SMA_20': 110, 'EMA_50': 120} # Price < SMA < EMA
        patterns = [{'pattern': 'Pinbar', 'side': 'bearish'}]
        regime = {'primary_regime': 'downtrend', 'volatility': 'normal'}
        
        # In downtrend, rally (RSI > 55) + bearish pattern should trigger SELL
        signal = self.rules.analyze_candle(self.candle, indicators, patterns, regime)
        
        self.assertEqual(signal['signal'], 'sell')
        self.assertIn('Downtrend Rally', signal['reason'])

    def test_ranging_market(self):
        """Test signals in a ranging market."""
        # Ranging: Buy near support (RSI < 30), Sell near resistance (RSI > 70)
        regime = {'primary_regime': 'ranging', 'volatility': 'low'}
        
        # Case 1: Oversold -> Buy
        indicators_buy = {'RSI_14': 25}
        signal_buy = self.rules.analyze_candle(self.candle, indicators_buy, [], regime)
        self.assertEqual(signal_buy['signal'], 'buy')
        self.assertIn('Range Support', signal_buy['reason'])
        
        # Case 2: Overbought -> Sell
        indicators_sell = {'RSI_14': 75}
        signal_sell = self.rules.analyze_candle(self.candle, indicators_sell, [], regime)
        self.assertEqual(signal_sell['signal'], 'sell')
        self.assertIn('Range Resistance', signal_sell['reason'])

    def test_no_trade_zone(self):
        """Test that no signal is generated in high volatility/uncertainty."""
        indicators = {'RSI_14': 50}
        patterns = []
        regime = {'primary_regime': 'ranging', 'volatility': 'high'} # High vol in range -> dangerous
        
        signal = self.rules.analyze_candle(self.candle, indicators, patterns, regime)
        
        self.assertEqual(signal['signal'], 'hold')

if __name__ == '__main__':
    unittest.main()
