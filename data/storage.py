import sqlite3
import logging
import os
from typing import List, Optional, Tuple

logger = logging.getLogger("Antigravity.DataStorage")

class DataStorage:
    """
    Handles local storage of OHLCV data using SQLite.
    """
    def __init__(self, db_path: str = "data/market_data.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initializes the database and creates tables if they don't exist."""
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            with sqlite3.connect(self.db_path) as conn:
                # Enable WAL mode for better concurrency and performance
                conn.execute("PRAGMA journal_mode=WAL;")
                conn.execute("PRAGMA synchronous=NORMAL;")
                
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS ohlcv (
                        symbol TEXT,
                        timeframe TEXT,
                        timestamp INTEGER,
                        open REAL,
                        high REAL,
                        low REAL,
                        close REAL,
                        volume REAL,
                        PRIMARY KEY (symbol, timeframe, timestamp)
                    )
                """)
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    def save_data(self, symbol: str, timeframe: str, data: List[List[float]]):
        """
        Saves OHLCV data to the database.
        Uses INSERT OR REPLACE to handle duplicates (updates existing candles).
        
        Args:
            symbol: Trading symbol.
            timeframe: Candle timeframe.
            data: List of [timestamp, open, high, low, close, volume].
        """
        if not data:
            return

        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                # Prepare data for insertion (add symbol and timeframe)
                rows = [
                    (symbol, timeframe, candle[0], candle[1], candle[2], candle[3], candle[4], candle[5])
                    for candle in data
                ]
                cursor.executemany("""
                    INSERT OR REPLACE INTO ohlcv (symbol, timeframe, timestamp, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, rows)
                conn.commit()
            logger.info(f"Saved {len(data)} candles for {symbol} {timeframe}")
        except Exception as e:
            logger.error(f"Failed to save data for {symbol} {timeframe}: {e}")

    def load_data(self, symbol: str, timeframe: str, limit: int = 100, start_ts: Optional[int] = None, end_ts: Optional[int] = None) -> List[List[float]]:
        """
        Loads OHLCV data from the database.
        
        Args:
            symbol: Trading symbol.
            timeframe: Candle timeframe.
            limit: Max number of candles to return (most recent first if no range, or based on query).
            start_ts: Filter by start timestamp (inclusive).
            end_ts: Filter by end timestamp (inclusive).
            
        Returns:
            List of OHLCV data sorted by timestamp ascending.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                query = "SELECT timestamp, open, high, low, close, volume FROM ohlcv WHERE symbol = ? AND timeframe = ?"
                params = [symbol, timeframe]
                
                if start_ts:
                    query += " AND timestamp >= ?"
                    params.append(start_ts)
                if end_ts:
                    query += " AND timestamp <= ?"
                    params.append(end_ts)
                
                query += " ORDER BY timestamp DESC LIMIT ?"
                params.append(limit)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                # Sort back to ascending for processing
                rows.reverse()
                
                # Convert tuples to lists
                return [list(row) for row in rows]
        except Exception as e:
            logger.error(f"Failed to load data for {symbol} {timeframe}: {e}")
            return []

    def get_latest_timestamp(self, symbol: str, timeframe: str) -> Optional[int]:
        """Returns the timestamp of the latest stored candle."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT MAX(timestamp) FROM ohlcv 
                    WHERE symbol = ? AND timeframe = ?
                """, (symbol, timeframe))
                result = cursor.fetchone()
                return result[0] if result else None
        except Exception as e:
            logger.error(f"Failed to get latest timestamp for {symbol} {timeframe}: {e}")
            return None
