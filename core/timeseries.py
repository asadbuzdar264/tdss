import pandas as pd
import logging
from typing import List, Dict, Optional

logger = logging.getLogger("Antigravity.TimeSeries")

class TimeSeries:
    """
    Manages OHLCV data for a specific symbol across multiple timeframes.
    """
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.dataframes: Dict[str, pd.DataFrame] = {}

    def add_data(self, timeframe: str, data: List[List[float]]):
        """
        Adds or updates data for a specific timeframe.
        
        Args:
            timeframe: Candle timeframe (e.g., '1h').
            data: List of [timestamp, open, high, low, close, volume].
        """
        if not data:
            return

        try:
            df = pd.DataFrame(data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            
            # Ensure types
            df['timestamp'] = df['timestamp'].astype('int64')
            for col in ['open', 'high', 'low', 'close', 'volume']:
                df[col] = df[col].astype('float64')
            
            # Set index to timestamp for easier lookups/merging, but keep column too?
            # Let's keep timestamp as a column and use default index for now, 
            # or set index if we want time-based operations.
            # Setting index is usually better for timeseries.
            # df.set_index('timestamp', inplace=True, drop=False) 
            # Let's keep simple integer index for now, but sort by timestamp.
            
            df.sort_values('timestamp', inplace=True)
            df.reset_index(drop=True, inplace=True)
            
            self.dataframes[timeframe] = df
            logger.debug(f"Updated {timeframe} data for {self.symbol}: {len(df)} rows")
        except Exception as e:
            logger.error(f"Failed to add data for {self.symbol} {timeframe}: {e}")

    def get_dataframe(self, timeframe: str) -> Optional[pd.DataFrame]:
        """Returns the DataFrame for a specific timeframe."""
        return self.dataframes.get(timeframe)

    def get_latest(self, timeframe: str) -> Optional[pd.Series]:
        """Returns the latest candle (row) for a specific timeframe."""
        df = self.dataframes.get(timeframe)
        if df is not None and not df.empty:
            return df.iloc[-1]
        return None

    def merge_data(self, base_tf: str, other_tf: str, suffix: str = '') -> Optional[pd.DataFrame]:
        """
        Merges data from another timeframe into the base timeframe DataFrame.
        Uses merge_asof to align timestamps (backward search).
        
        Args:
            base_tf: The primary timeframe (e.g., '5m').
            other_tf: The timeframe to merge in (e.g., '1h').
            suffix: Suffix for the merged columns (default: '_{other_tf}').
            
        Returns:
            A new DataFrame with merged data, or None if data is missing.
        """
        base_df = self.get_dataframe(base_tf)
        other_df = self.get_dataframe(other_tf)
        
        if base_df is None or base_df.empty:
            logger.warning(f"Base dataframe {base_tf} is empty or missing.")
            return None
        if other_df is None or other_df.empty:
            logger.warning(f"Other dataframe {other_tf} is empty or missing.")
            return None

        # Default suffix if not provided
        if not suffix:
            suffix = f"_{other_tf}"

        # Prepare other_df: rename columns to avoid collision (except timestamp)
        # We want to keep timestamp for merging but drop it after or rename it?
        # merge_asof needs 'on' column.
        
        other_renamed = other_df.copy()
        cols_to_rename = {col: f"{col}{suffix}" for col in other_renamed.columns if col != 'timestamp'}
        other_renamed.rename(columns=cols_to_rename, inplace=True)
        
        # Perform merge_asof
        # direction='backward': for a time T in base, find the last time t <= T in other.
        # This ensures we don't look into the future (if we are simulating real-time).
        try:
            merged_df = pd.merge_asof(
                base_df,
                other_renamed,
                on='timestamp',
                direction='backward'
            )
            return merged_df
        except Exception as e:
            logger.error(f"Failed to merge {base_tf} and {other_tf}: {e}")
            return None
