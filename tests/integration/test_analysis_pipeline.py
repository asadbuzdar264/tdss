import unittest
import os
import logging
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.timeseries import TimeSeries
from core.indicators import IndicatorManager, SMA, RSI, ATR
from core.patterns import PatternManager, Doji, Hammer, Engulfing

# Configure logging for tests
logging.basicConfig(level=logging.INFO)

class TestAnalysisPipelineIntegration(unittest.TestCase):
    def setUp(self):
        self.symbol = "BTC/USDT"
        self.timeframe = "1h"
        self.ts = TimeSeries(self.symbol)
        
        # Sample Data (enough for indicators)
        # 20 candles
        self.raw_data = []
        base_price = 10000.0
        base_ts = 1600000000000
        
        for i in range(30):
            # Create a mix of candles
            open_ = base_price + (i * 10)
            close = open_ + 5 # Small bullish
            high = max(open_, close) + 5
            low = min(open_, close) - 5
            vol = 100.0
            
            # Inject specific patterns at specific indices
            
            # Index 10: Doji (Open ~= Close, Long Wicks)
            if i == 10:
                open_ = 10100.0
                close = 10100.1
                high = 10150.0
                low = 10050.0
            
            # Index 15: Hammer (Small body at top, long lower wick)
            if i == 15:
                open_ = 10200.0
                close = 10210.0
                high = 10215.0
                low = 10100.0 # Long lower wick
                
            # Index 20: Bullish Engulfing
            # Previous (19) needs to be red
            if i == 19:
                open_ = 10300.0
                close = 10250.0 # Red
                high = 10310.0
                low = 10240.0
            # Current (20) needs to be green and engulf
            if i == 20:
                open_ = 10240.0
                close = 10310.0 # Green, engulfs 19
                high = 10320.0
                low = 10230.0
            
            self.raw_data.append([base_ts + (i * 3600000), open_, high, low, close, vol])

        self.ts.add_data(self.timeframe, self.raw_data)
        self.df = self.ts.get_dataframe(self.timeframe)

    def test_indicator_calculation_flow(self):
        """
        Verifies that IndicatorManager correctly calculates indicators on TimeSeries data.
        """
        manager = IndicatorManager()
        manager.add_indicator("SMA_5", SMA(period=5))
        manager.add_indicator("RSI_14", RSI(period=14))
        manager.add_indicator("ATR_14", ATR(period=14))
        
        # Calculate
        results = manager.calculate_all(self.df)
        
        # Verify columns exist
        self.assertIn("SMA_5", results.columns)
        self.assertIn("RSI_14", results.columns)
        self.assertIn("ATR_14", results.columns)
        
        # Verify values are not all NaN (after warm-up period)
        self.assertFalse(results["SMA_5"].iloc[-1] != results["SMA_5"].iloc[-1]) # Check not NaN
        self.assertFalse(results["RSI_14"].iloc[-1] != results["RSI_14"].iloc[-1])
        
        # Verify integration with original dataframe index/length
        self.assertEqual(len(results), len(self.df))

    def test_pattern_detection_flow(self):
        """
        Verifies that PatternManager correctly detects patterns on TimeSeries data.
        """
        manager = PatternManager()
        manager.add_detector("Doji", Doji(body_ratio=0.1))
        manager.add_detector("Hammer", Hammer())
        manager.add_detector("Engulfing", Engulfing())
        
        # Detect
        patterns = manager.detect_all(self.df)
        
        # We expect at least the patterns we injected
        
        # Check Doji at index 10
        dojis = [p for p in patterns if p['pattern'] == 'Doji']
        self.assertTrue(len(dojis) > 0)
        # Verify timestamp matches index 10
        expected_ts_doji = self.raw_data[10][0]
        found_doji = any(p['timestamp'] == expected_ts_doji for p in dojis)
        self.assertTrue(found_doji, "Doji not found at expected timestamp")
        
        # Check Hammer at index 15
        hammers = [p for p in patterns if p['pattern'] == 'Hammer']
        self.assertTrue(len(hammers) > 0)
        expected_ts_hammer = self.raw_data[15][0]
        found_hammer = any(p['timestamp'] == expected_ts_hammer for p in hammers)
        self.assertTrue(found_hammer, "Hammer not found at expected timestamp")
        
        # Check Engulfing at index 20
        engulfings = [p for p in patterns if p['pattern'] == 'Engulfing']
        self.assertTrue(len(engulfings) > 0)
        expected_ts_engulfing = self.raw_data[20][0]
        found_engulfing = any(p['timestamp'] == expected_ts_engulfing for p in engulfings)
        self.assertTrue(found_engulfing, "Engulfing not found at expected timestamp")

    def test_full_analysis_integration(self):
        """
        Simulates a full analysis cycle: Data -> Indicators -> Patterns -> Scoring
        """
        # 1. Indicators
        ind_manager = IndicatorManager()
        ind_manager.add_indicator("SMA_20", SMA(period=20))
        indicators = ind_manager.calculate_all(self.df)
        
        # 2. Patterns
        pat_manager = PatternManager()
        pat_manager.add_detector("Engulfing", Engulfing())
        pat_manager.detect_all(self.df)
        
        # 3. Scoring (Simulate Regime)
        # Assume uptrend if price > SMA
        last_price = self.df.iloc[-1]['close']
        last_sma = indicators.iloc[-1]['SMA_20']
        
        regime = 'uptrend' if last_price > last_sma else 'downtrend'
        
        scored_patterns = pat_manager.score_patterns(regime=regime)
        
        # Verify we have scored patterns
        self.assertTrue(len(scored_patterns) > 0)
        self.assertIn('score', scored_patterns[0])
        self.assertIn('detector', scored_patterns[0])

if __name__ == '__main__':
    unittest.main()
