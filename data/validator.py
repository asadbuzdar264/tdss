import logging
from typing import List

logger = logging.getLogger("Antigravity.DataValidator")

class DataValidator:
    """
    Validates OHLCV data integrity.
    """
    def validate_data(self, data: List[List[float]]) -> List[List[float]]:
        """
        Validates a list of OHLCV candles.
        Removes invalid candles and logs warnings.
        
        Args:
            data: List of [timestamp, open, high, low, close, volume]
            
        Returns:
            List of valid candles.
        """
        valid_data = []
        for candle in data:
            if self._is_valid_candle(candle):
                valid_data.append(candle)
            else:
                logger.warning(f"Invalid candle detected and removed: {candle}")
        
        if len(valid_data) < len(data):
            logger.info(f"Removed {len(data) - len(valid_data)} invalid candles.")
            
        return valid_data

    def _is_valid_candle(self, candle: List[float]) -> bool:
        """
        Checks if a single candle is valid.
        """
        if not candle or len(candle) < 6:
            return False
            
        timestamp, open_, high, low, close, volume = candle[:6]
        
        # Check for None
        if any(x is None for x in [timestamp, open_, high, low, close, volume]):
            return False
            
        # Check for positive prices
        if open_ <= 0 or high <= 0 or low <= 0 or close <= 0:
            return False
            
        # Check for non-negative volume
        if volume < 0:
            return False
            
        # Check logical consistency
        if high < low:
            return False
        if high < open_ or high < close:
            return False
        if low > open_ or low > close:
            return False
            
        return True

    def fill_gaps(self, data: List[List[float]], timeframe: str) -> List[List[float]]:
        """
        Fills gaps in OHLCV data by forward-filling the previous close price.
        
        Args:
            data: List of valid candles.
            timeframe: Candle timeframe (e.g., '1h').
            
        Returns:
            List of candles with gaps filled.
        """
        if not data:
            return []
            
        from utils import helpers
        
        interval = helpers.timeframe_to_ms(timeframe)
        filled_data = []
        
        # Sort data by timestamp just in case
        data.sort(key=lambda x: x[0])
        
        prev_candle = data[0]
        filled_data.append(prev_candle)
        
        for i in range(1, len(data)):
            current_candle = data[i]
            prev_ts = prev_candle[0]
            current_ts = current_candle[0]
            
            # Check for gap
            if current_ts - prev_ts > interval:
                # Calculate number of missing candles
                missing_count = int((current_ts - prev_ts) / interval) - 1
                
                if missing_count > 0:
                    logger.info(f"Gap detected between {prev_ts} and {current_ts}. Filling {missing_count} candles.")
                    
                    # Forward fill logic
                    fill_price = prev_candle[4] # Previous close
                    
                    for j in range(1, missing_count + 1):
                        fill_ts = prev_ts + (j * interval)
                        # [timestamp, open, high, low, close, volume]
                        filled_candle = [
                            fill_ts,
                            fill_price, # Open
                            fill_price, # High
                            fill_price, # Low
                            fill_price, # Close
                            0.0         # Volume
                        ]
                        filled_data.append(filled_candle)
            
            filled_data.append(current_candle)
            prev_candle = current_candle
            
        return filled_data
