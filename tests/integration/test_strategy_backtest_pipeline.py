import unittest
import os
import logging
import pandas as pd
from unittest.mock import MagicMock
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from engine.backtest import BacktestingEngine
from strategy.ruleset import StrategyRuleSet
from engine.risk import RiskEngine

# Configure logging for tests
logging.basicConfig(level=logging.INFO)

class TestStrategyBacktestPipelineIntegration(unittest.TestCase):
    def setUp(self):
        # Config
        self.config = {
            'backtest': {
                'initial_balance': 10000.0,
                'slippage': 0.0001,
                'commission': 0.001
            },
            'risk': {
                'risk_per_trade': 0.02, # 2% risk
                'max_risk_per_trade': 0.02,
                'max_drawdown_limit': 0.20
            }
        }
        
        # Mock DataStorage
        self.mock_data_storage = MagicMock()
        
        # Real Engines
        self.risk_engine = RiskEngine(self.config)
        self.strategy_engine = StrategyRuleSet(self.config)
        
        self.backtest_engine = BacktestingEngine(
            self.config, 
            self.mock_data_storage, 
            self.strategy_engine, 
            self.risk_engine
        )

    def test_simple_rsi_strategy_execution(self):
        """
        Verifies that the BacktestEngine correctly executes trades based on StrategyRuleSet signals.
        Strategy: Buy if RSI < 30, Sell if RSI > 70.
        """
        # 1. Prepare Data
        # We need to inject 'rsi' into the dataframe because BacktestEngine reads it directly from candle
        # for the current placeholder implementation.
        data = [
            # Timestamp, Open, High, Low, Close, Volume, RSI
            [1600000000000, 100.0, 105.0, 95.0, 100.0, 1000.0, 50.0], # Neutral
            [1600003600000, 95.0, 100.0, 90.0, 92.0, 1000.0, 25.0],   # Oversold (Buy Signal)
            [1600007200000, 92.0, 98.0, 91.0, 96.0, 1000.0, 40.0],    # Neutral (Hold)
            [1600010800000, 96.0, 105.0, 95.0, 102.0, 1000.0, 75.0],  # Overbought (Sell Signal)
            [1600014400000, 102.0, 103.0, 100.0, 101.0, 1000.0, 60.0] # Neutral
        ]
        
        columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'rsi']
        df = pd.DataFrame(data, columns=columns)
        
        # Mock load_data to return this dataframe
        self.mock_data_storage.load_data.return_value = df
        
        # 2. Run Backtest
        metrics = self.backtest_engine.run_backtest("BTC/USDT", "1h")
        
        # 3. Verify Trades
        history = self.backtest_engine.trade_history
        
        # Expecting 1 trade record (Closed trade)
        self.assertEqual(len(history), 1, "Should have executed 1 trade (Buy and Sell)")
        
        # Verify Buy
        # buy_trade = history[0] # Actually history records closed trades usually? 
        # Wait, BacktestEngine.execute_trade appends to history ONLY on SELL (close) or also on BUY?
        # Checking code: execute_trade appends to self.trade_history ONLY inside 'elif side == 'sell':'.
        # So we expect 1 record for the closed trade (which contains entry and exit info implicitly via PnL).
        
        # Let's re-read BacktestEngine.execute_trade...
        # Lines 193-204: trade_record is created and appended ONLY in the sell block.
        # So we expect 1 trade history record representing the completed round-trip.
        
        self.assertEqual(len(history), 1, "Should have 1 completed trade record")
        
        trade = history[0]
        self.assertEqual(trade['side'], 'sell')
        self.assertIn('Range Resistance', trade['reason']) # Sold due to RSI > 70 signal in Range
        self.assertGreater(trade['pnl'], 0, "Should be a profitable trade (Buy ~95, Sell ~102)")
        
        # 4. Verify Metrics
        self.assertGreater(metrics['total_return'], 0.0)
        self.assertEqual(metrics['winning_trades'], 1)
        self.assertEqual(metrics['losing_trades'], 0)

    def test_stop_loss_execution(self):
        """
        Verifies that Stop Loss is triggered correctly.
        """
        # 1. Prepare Data
        # Buy then crash
        data = [
            [1600000000000, 100.0, 105.0, 95.0, 100.0, 1000.0, 25.0], # Buy Signal
            [1600003600000, 100.0, 101.0, 80.0, 85.0, 1000.0, 50.0],  # Crash (Low 80 triggers SL)
        ]
        columns = ['timestamp', 'open', 'high', 'low', 'close', 'volume', 'rsi']
        df = pd.DataFrame(data, columns=columns)
        self.mock_data_storage.load_data.return_value = df
        
        # 2. Run Backtest
        self.backtest_engine.run_backtest("BTC/USDT", "1h")
        
        # 3. Verify Trade
        history = self.backtest_engine.trade_history
        self.assertEqual(len(history), 1)
        
        trade = history[0]
        self.assertEqual(trade['reason'], 'stop_loss')
        self.assertLess(trade['pnl'], 0, "Should be a losing trade")

if __name__ == '__main__':
    unittest.main()
