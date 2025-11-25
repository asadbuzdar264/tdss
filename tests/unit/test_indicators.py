import unittest
import pandas as pd
import os
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.indicators import SMA, EMA, RSI, BollingerBands

class TestIndicators(unittest.TestCase):
    def setUp(self):
        # Create a simple linear price series
        self.data = pd.DataFrame({
            'close': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
            'high': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20],
            'low': [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
        })

    def test_sma_calculation(self):
        """Test Simple Moving Average calculation."""
        # SMA(5) of [16, 17, 18, 19, 20] is 18
        sma = SMA(period=5)
        result = sma.calculate(self.data)
        
        # Last value should be 18.0
        self.assertAlmostEqual(result.iloc[-1], 18.0)
        # First 4 values should be NaN
        self.assertTrue(pd.isna(result.iloc[3]))

    def test_ema_calculation(self):
        """Test Exponential Moving Average calculation."""
        ema = EMA(period=5)
        result = ema.calculate(self.data)
        
        # EMA calculation is recursive, but for linear data it should track close
        self.assertFalse(pd.isna(result.iloc[-1]))
        # Check against pandas ewm
        expected = self.data['close'].ewm(span=5, adjust=False).mean()
        self.assertAlmostEqual(result.iloc[-1], expected.iloc[-1])

    def test_rsi_calculation(self):
        """Test Relative Strength Index calculation."""
        # Create data with clear up/down moves
        # Up, Up, Up, Down, Down
        prices = [10, 12, 14, 16, 15, 14, 13, 12, 14, 16, 18]
        df = pd.DataFrame({'close': prices})
        
        rsi = RSI(period=5) # Short period for small dataset
        result = rsi.calculate(df)
        
        # Should return a series
        self.assertEqual(len(result), len(prices))
        # RSI should be between 0 and 100
        last_rsi = result.iloc[-1]
        self.assertTrue(0 <= last_rsi <= 100)

    def test_bollinger_bands(self):
        """Test Bollinger Bands calculation."""
        bb = BollingerBands(period=5, std_dev=2)
        result = bb.calculate(self.data)
        
        self.assertIn('upper', result.columns)
        self.assertIn('middle', result.columns)
        self.assertIn('lower', result.columns)
        
        # Middle band is SMA
        self.assertAlmostEqual(result['middle'].iloc[-1], 18.0)
        
        # Std dev of [16, 17, 18, 19, 20] is sqrt(2) ~= 1.414
        # Upper = 18 + 2 * 1.414 = 20.828
        # Lower = 18 - 2 * 1.414 = 15.172
        # Note: Pandas std uses N-1 (sample), numpy uses N (population) by default. 
        # Pandas rolling().std() uses N-1.
        std = self.data['close'].rolling(5).std().iloc[-1]
        expected_upper = 18.0 + 2 * std
        
        self.assertAlmostEqual(result['upper'].iloc[-1], expected_upper)

if __name__ == '__main__':
    unittest.main()
