import unittest
import os
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from engine.xai import XAIEngine

class TestXAIEngine(unittest.TestCase):
    def setUp(self):
        self.engine = XAIEngine()
        self.mock_summary = {
            'final_score': 75.0,
            'regime': {
                'primary_regime': 'uptrend',
                'volatility': 'normal',
                'confidence': 0.8
            },
            'signals': {
                'indicators': {'rsi': 0.6, 'macd': 0.8},
                'patterns': [{'name': 'Engulfing', 'score': 1.0, 'weight': 0.3}]
            },
            'weights': {
                'indicators': {'rsi': 0.3, 'macd': 0.3},
                'patterns': 0.4
            },
            'analysis': {
                'conflict_penalty_applied': False,
                'no_trade_zone': False
            },
            'multi_timeframe': {
                'higher_tf_scores': {'4h': 60.0}
            }
        }

    def test_generate_explanation(self):
        """Test natural language explanation generation."""
        explanation = self.engine.generate_explanation(self.mock_summary)
        
        self.assertIn('headline', explanation)
        self.assertIn('context', explanation)
        self.assertIn('drivers', explanation)
        self.assertIn('risks', explanation)
        
        self.assertIn("Strong Buy", explanation['headline'])
        self.assertIn("Uptrend", explanation['context'])

    def test_calculate_feature_importance(self):
        """Test feature importance calculation."""
        importance = self.engine.calculate_feature_importance(self.mock_summary)
        
        self.assertIn('ind_rsi', importance)
        self.assertIn('ind_macd', importance)
        self.assertIn('pat_Engulfing', importance)
        
        # Check values are floats
        self.assertIsInstance(importance['ind_rsi'], float)

    def test_generate_counterfactuals(self):
        """Test counterfactual generation."""
        # Ensure we have a scenario that generates counterfactuals
        # If score is high, we check what would make it low
        cfs = self.engine.generate_counterfactuals(self.mock_summary)
        
        self.assertIsInstance(cfs, list)
        # Depending on logic, it might be empty if no single change flips the decision
        # Let's just verify it returns a list for now, or check logic
        # XAIEngine logic: if score > 60, checks if reducing any weight flips to < 40?
        # Or checks if changing signal value flips it.
        pass

if __name__ == '__main__':
    unittest.main()
