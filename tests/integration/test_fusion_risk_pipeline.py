import unittest
import os
import logging
import pandas as pd
from unittest.mock import MagicMock
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from engine.fusion import FusionEngine
from engine.risk import RiskEngine
from core.regime import RegimeEngine

# Configure logging for tests
logging.basicConfig(level=logging.INFO)

class TestFusionRiskPipelineIntegration(unittest.TestCase):
    def setUp(self):
        # Mock RegimeEngine
        self.mock_regime_engine = MagicMock(spec=RegimeEngine)
        self.mock_regime_engine.detect_regime.return_value = {
            'primary_regime': 'uptrend',
            'volatility': 'normal',
            'confidence': 0.8,
            'is_ranging': False
        }
        
        self.fusion_engine = FusionEngine(self.mock_regime_engine)
        
        # Risk Config
        self.risk_config = {
            'risk': {
                'max_risk_per_trade': 0.01, # 1%
                'max_drawdown_limit': 0.10
            }
        }
        self.risk_engine = RiskEngine(self.risk_config)
        
        # Sample Data
        self.df = pd.DataFrame({
            'timestamp': [1600000000000],
            'open': [10000.0],
            'high': [10100.0],
            'low': [9900.0],
            'close': [10050.0],
            'volume': [100.0]
        })
        # Convert timestamp to datetime and set as index (required by FusionEngine)
        self.df['timestamp'] = pd.to_datetime(self.df['timestamp'], unit='ms')
        self.df.set_index('timestamp', inplace=True)

    def test_signal_generation_and_risk_check(self):
        """
        Verifies the flow: Indicators/Patterns -> Fusion Score -> Risk Check -> Position Size
        """
        # 1. Simulate Indicators (Strong Buy)
        indicators = {
            'rsi': 40, # Neutral
            'macd': {'histogram': 10}, # Bullish
            'ema': 10000.0, # Price > EMA (Bullish)
            'bollinger': {'upper': 10200, 'lower': 9800} # Within bands
        }
        
        # 2. Simulate Patterns (Bullish Engulfing)
        patterns = [{
            'name': 'Engulfing',
            'type': 'bullish',
            'confidence': 1.0
        }]
        
        # 3. Calculate Fusion Score
        fusion_summary = self.fusion_engine.get_fusion_summary(
            self.df, indicators, patterns, higher_tf_scores={}
        )
        
        final_score = fusion_summary['final_score']
        self.assertGreater(final_score, 60.0, "Score should be bullish (>60)")
        
        # 4. Risk Check & Sizing
        # Assume we decide to trade based on score > 60
        account_balance = 10000.0
        entry_price = 10050.0
        
        # Get Risk Summary
        risk_summary = self.risk_engine.get_risk_summary(
            account_balance=account_balance,
            entry_price=entry_price,
            signal_type='buy',
            atr=50.0, # ATR for stop loss
            swing_low=9900.0,
            swing_high=10100.0
        )
        
        # Verify Stop Loss (Hybrid: min of ATR and Swing for Buy)
        # ATR SL: 10050 - (50 * 1.5) = 9975
        # Swing SL: 9900 - buffer
        # Hybrid takes min (9900 approx)
        self.assertLess(risk_summary['stop_loss'], 9975.0)
        
        # Verify Position Size
        # Risk Amount = 10000 * 0.01 = 100
        # Risk Per Share = 10050 - SL (~9900) = 150
        # Size = 100 / 150 = 0.66
        self.assertGreater(risk_summary['final_position_size'], 0.0)
        self.assertLess(risk_summary['final_position_size'], 1.0) # Rough check

    def test_risk_rejection(self):
        """
        Verifies that RiskEngine rejects trades or returns 0 size when limits are hit.
        """
        # 1. Max Drawdown Hit
        can_trade = self.risk_engine.check_risk_limits(current_drawdown=0.15) # 15% DD > 10% Limit
        self.assertFalse(can_trade)
        
        # 2. Invalid Balance
        size = self.risk_engine.calculate_position_size(account_balance=-100, entry_price=100, stop_loss=90)
        self.assertEqual(size, 0.0)

if __name__ == '__main__':
    unittest.main()
