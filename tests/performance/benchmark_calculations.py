import time
import pandas as pd
import numpy as np
import os
import sys
import logging

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.patterns import PatternManager, Doji, Hammer, Engulfing, TweezerTop, TweezerBottom

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Benchmark")

def generate_large_dataset(n_candles=10000):
    """Generates a large synthetic dataset."""
    logger.info(f"Generating {n_candles} candles...")
    
    timestamps = pd.date_range(start='2020-01-01', periods=n_candles, freq='1h')
    
    # Random walk for price
    np.random.seed(42)
    price_changes = np.random.normal(0, 1, n_candles)
    prices = 10000 + np.cumsum(price_changes)
    
    data = {
        'timestamp': timestamps,
        'open': prices,
        'high': prices + np.random.uniform(0, 10, n_candles),
        'low': prices - np.random.uniform(0, 10, n_candles),
        'close': prices + np.random.normal(0, 2, n_candles),
        'volume': np.random.uniform(100, 1000, n_candles)
    }
    
    df = pd.DataFrame(data)
    return df

def run_benchmark():
    df = generate_large_dataset(n_candles=10000)
    
    manager = PatternManager()
    manager.add_detector("Doji", Doji())
    manager.add_detector("Hammer", Hammer())
    manager.add_detector("Engulfing", Engulfing())
    manager.add_detector("TweezerTop", TweezerTop())
    manager.add_detector("TweezerBottom", TweezerBottom())
    
    logger.info("Starting pattern detection benchmark...")
    start_time = time.time()
    
    patterns = manager.detect_all(df)
    
    end_time = time.time()
    duration = end_time - start_time
    
    logger.info(f"Detected {len(patterns)} patterns in {duration:.4f} seconds.")
    logger.info(f"Speed: {len(df) / duration:.2f} candles/sec")

if __name__ == "__main__":
    run_benchmark()
