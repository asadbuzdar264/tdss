import time
import random

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from data.storage import DataStorage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("BenchmarkDB")

DB_PATH = "tests/performance/bench_data.db"

def generate_data(n_candles=100000):
    """Generates synthetic candle data."""
    data = []
    start_ts = 1600000000000
    price = 10000.0
    
    for i in range(n_candles):
        ts = start_ts + (i * 60000) # 1 min candles
        price += random.uniform(-10, 10)
        candle = [
            ts,
            price,
            price + random.uniform(0, 5),
            price - random.uniform(0, 5),
            price + random.uniform(-2, 2),
            random.uniform(100, 500)
        ]
        data.append(candle)
    return data

def run_benchmark():
    # Cleanup
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    storage = DataStorage(db_path=DB_PATH)
    
    # 1. Benchmark Insert
    n_candles = 100000
    data = generate_data(n_candles)
    
    logger.info(f"Inserting {n_candles} candles...")
    start_time = time.time()
    
    # Insert in chunks of 1000 to simulate realistic batching
    chunk_size = 1000
    for i in range(0, len(data), chunk_size):
        chunk = data[i:i+chunk_size]
        storage.save_data("BTC/USDT", "1m", chunk)
        
    end_time = time.time()
    insert_duration = end_time - start_time
    logger.info(f"Insert Duration: {insert_duration:.4f}s ({n_candles / insert_duration:.2f} candles/sec)")
    
    # 2. Benchmark Query (Range)
    logger.info("Querying range of 1000 candles...")
    start_time = time.time()
    
    # Query middle range
    mid_idx = n_candles // 2
    start_ts = data[mid_idx][0]
    end_ts = data[mid_idx + 1000][0]
    
    results = storage.load_data("BTC/USDT", "1m", limit=2000, start_ts=start_ts, end_ts=end_ts)
    
    end_time = time.time()
    query_duration = end_time - start_time
    logger.info(f"Query Duration: {query_duration:.4f}s")
    logger.info(f"Retrieved {len(results)} candles.")
    
    # Cleanup
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

if __name__ == "__main__":
    run_benchmark()
