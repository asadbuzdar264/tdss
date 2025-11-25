import logging
from typing import List, Optional
from exchange.connector import ExchangeConnector

logger = logging.getLogger("Antigravity.DataFetcher")

class DataFetcher:
    """
    Handles fetching of historical data from the exchange.
    """
    def __init__(self, connector: ExchangeConnector):
        self.connector = connector

    def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[List[float]]:
        """
        Fetches the most recent historical OHLCV data.
        
        Args:
            symbol: Trading symbol.
            timeframe: Candle timeframe.
            limit: Number of candles.
            
        Returns:
            List of OHLCV data.
        """
        logger.info(f"Fetching {limit} candles for {symbol} {timeframe}...")
        try:
            data = self.connector.fetch_ohlcv(symbol, timeframe, limit)
            if not data:
                logger.warning(f"No data returned for {symbol} {timeframe}")
                return []
            return data
        except Exception as e:
            logger.error(f"Failed to fetch historical data: {e}")
            return []

    def get_data_since(self, symbol: str, timeframe: str, since_ms: int) -> List[List[float]]:
        """
        Fetches candles since a specific timestamp.
        Note: CCXT fetch_ohlcv 'since' parameter usage depends on exchange.
        
        Args:
            symbol: Trading symbol.
            timeframe: Candle timeframe.
            since_ms: Timestamp in milliseconds.
            
        Returns:
            List of OHLCV data.
        """
        logger.info(f"Fetching candles for {symbol} {timeframe} since {since_ms}...")
        try:
            # We use the client directly if we need specific params not exposed by connector wrapper yet,
            # or we can update connector. For now, let's assume connector's fetch_ohlcv might support kwargs
            # or we access client directly if needed. 
            # Ideally, we should update ExchangeConnector to support 'since'.
            # But for this step, let's try to use the client directly if available, or just log warning.
            
            if self.connector.client:
                return self.connector.client.fetch_ohlcv(symbol, timeframe, since=since_ms)
            else:
                logger.error("Connector client not initialized.")
                return []
        except Exception as e:
            logger.error(f"Failed to fetch data since {since_ms}: {e}")
            return []
