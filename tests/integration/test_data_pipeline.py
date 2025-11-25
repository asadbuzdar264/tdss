import unittest
import os
import shutil
import logging
from unittest.mock import MagicMock, patch
import sys

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from data.fetcher import DataFetcher
from data.validator import DataValidator
from data.storage import DataStorage
from exchange.connector import ExchangeConnector

# Configure logging for tests
logging.basicConfig(level=logging.INFO)

class TestDataPipelineIntegration(unittest.TestCase):
    def setUp(self):
        # Use a unique database for each test to avoid locking issues on Windows
        self.test_db_path = f"tests/data/test_market_data_{self.id()}.db"
        self.storage = DataStorage(db_path=self.test_db_path)
        self.validator = DataValidator()
        
        # Mock ExchangeConnector
        self.mock_connector = MagicMock(spec=ExchangeConnector)
        self.fetcher = DataFetcher(self.mock_connector)
        
        # Sample Data
        self.symbol = "BTC/USDT"
        self.timeframe = "1h"
        self.raw_data = [
            [1600000000000, 10000.0, 10100.0, 9900.0, 10050.0, 100.0], # Valid
            [1600003600000, 10050.0, 10200.0, 10000.0, 10150.0, 150.0], # Valid
            [1600007200000, -100.0, 10200.0, 10000.0, 10150.0, 150.0],  # Invalid (negative open)
            [1600010800000, 10150.0, 10300.0, 10100.0, 10250.0, 200.0], # Valid
        ]

    def tearDown(self):
        # Cleanup temporary database
        # On Windows, we might still hit permission errors if the file is locked.
        # We try to remove the specific file.
        try:
            if os.path.exists(self.test_db_path):
                os.remove(self.test_db_path)
        except PermissionError:
            logging.warning(f"Could not remove {self.test_db_path} due to lock.")
            
        # Try to remove directory if empty
        try:
            if os.path.exists("tests/data"):
                os.rmdir("tests/data")
        except OSError:
            pass # Directory not empty

    def test_fetch_validate_store_retrieve(self):
        """
        Verifies the full pipeline: Fetch -> Validate -> Store -> Retrieve
        """
        # 1. Setup Mock Return
        self.mock_connector.fetch_ohlcv.return_value = self.raw_data
        
        # 2. Fetch Data
        fetched_data = self.fetcher.get_historical_data(self.symbol, self.timeframe, limit=4)
        self.assertEqual(len(fetched_data), 4)
        
        # 3. Validate Data
        valid_data = self.validator.validate_data(fetched_data)
        self.assertEqual(len(valid_data), 3) # One invalid candle removed
        
        # 4. Store Data
        self.storage.save_data(self.symbol, self.timeframe, valid_data)
        
        # 5. Retrieve Data
        # Load back all data
        loaded_data = self.storage.load_data(self.symbol, self.timeframe, limit=10)
        
        # Verify count
        self.assertEqual(len(loaded_data), 3)
        
        # Verify values (checking first candle)
        # [timestamp, open, high, low, close, volume]
        expected_first = [1600000000000, 10000.0, 10100.0, 9900.0, 10050.0, 100.0]
        self.assertEqual(loaded_data[0], expected_first)
        
        # Verify latest timestamp
        latest_ts = self.storage.get_latest_timestamp(self.symbol, self.timeframe)
        self.assertEqual(latest_ts, 1600010800000)

    def test_gap_filling_integration(self):
        """
        Verifies gap filling logic within the pipeline.
        """
        # Data with a gap
        # 1h interval = 3600000 ms
        gap_data = [
            [1600000000000, 100.0, 110.0, 90.0, 105.0, 10.0],
            # Missing 1600003600000
            [1600007200000, 105.0, 115.0, 100.0, 110.0, 15.0],
        ]
        
        self.mock_connector.fetch_ohlcv.return_value = gap_data
        
        # Fetch
        fetched = self.fetcher.get_historical_data(self.symbol, self.timeframe)
        
        # Validate
        valid = self.validator.validate_data(fetched)
        
        # Fill Gaps
        filled = self.validator.fill_gaps(valid, self.timeframe)
        
        # Should have 3 candles now
        self.assertEqual(len(filled), 3)
        
        # Middle candle should be filled with previous close (105.0) and 0 volume
        middle_candle = filled[1]
        self.assertEqual(middle_candle[0], 1600003600000) # Timestamp
        self.assertEqual(middle_candle[1], 105.0) # Open
        self.assertEqual(middle_candle[4], 105.0) # Close
        self.assertEqual(middle_candle[5], 0.0)   # Volume

        # Store and Retrieve Filled Data
        self.storage.save_data(self.symbol, self.timeframe, filled)
        loaded = self.storage.load_data(self.symbol, self.timeframe, limit=10)
        self.assertEqual(len(loaded), 3)

if __name__ == '__main__':
    unittest.main()
