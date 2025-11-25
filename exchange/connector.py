import logging
from typing import Optional, Dict, List, Any
import config

logger = logging.getLogger("Antigravity.Exchange")

import ccxt
import websockets
import asyncio
import json
import threading

class ExchangeConnector:
    """
    Base class for exchange interactions.
    Handles configuration loading and defines the interface for specific implementations.
    """
    def __init__(self):
        self.exchange_name = config.settings.get('EXCHANGE', 'name', fallback='binance')
        self.api_key = config.settings.get('EXCHANGE', 'api_key', fallback=None)
        self.api_secret = config.settings.get('EXCHANGE', 'api_secret', fallback=None)
        self.sandbox = config.settings.get_boolean('EXCHANGE', 'sandbox', fallback=False)
        
        self._validate_config()
        self._init_ccxt()

    def _validate_config(self):
        """Validates that API keys are present."""
        if not self.api_key or not self.api_secret:
            logger.warning("API Key or Secret is missing in config. Exchange functionality will be limited.")
        else:
            logger.info(f"ExchangeConnector initialized for {self.exchange_name} (Sandbox: {self.sandbox})")

    def _init_ccxt(self):
        """Initializes the CCXT exchange client."""
        try:
            exchange_class = getattr(ccxt, self.exchange_name)
            self.client = exchange_class({
                'apiKey': self.api_key,
                'secret': self.api_secret,
                'enableRateLimit': True,
            })
            if self.sandbox:
                self.client.set_sandbox_mode(True)
        except AttributeError:
            logger.error(f"Exchange '{self.exchange_name}' not found in CCXT.")
            self.client = None
        except Exception as e:
            logger.error(f"Failed to initialize CCXT client: {e}")
            self.client = None

    def fetch_ohlcv(self, symbol: str, timeframe: str, limit: int = 100) -> List[List[float]]:
        """
        Fetches historical OHLCV data.
        """
        if not self.client:
            logger.error("CCXT client not initialized.")
            return []
        
        try:
            return self.client.fetch_ohlcv(symbol, timeframe, limit=limit)
        except Exception as e:
            logger.error(f"Error fetching OHLCV for {symbol}: {e}")
            return []

    def fetch_balance(self) -> Dict[str, float]:
        """Fetches account balance."""
        if not self.client:
            logger.error("CCXT client not initialized.")
            return {}
            
        try:
            return self.client.fetch_balance()
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return {}

    def create_order(self, symbol: str, type: str, side: str, amount: float, price: Optional[float] = None):
        """Creates a new order."""
        if not self.client:
            logger.error("CCXT client not initialized.")
            return None
            
        try:
            return self.client.create_order(symbol, type, side, amount, price)
        except Exception as e:
            logger.error(f"Error creating order: {e}")
            return None

    def cancel_order(self, id: str, symbol: str):
        """Cancels an existing order."""
        if not self.client:
            logger.error("CCXT client not initialized.")
            return None
            
        try:
            return self.client.cancel_order(id, symbol)
        except Exception as e:
            logger.error(f"Error canceling order: {e}")
            return None

    # --- WebSocket Implementation ---

    def start_kline_stream(self, symbol: str, timeframe: str, callback):
        """
        Starts a real-time WebSocket stream for OHLCV data (K-lines).
        Currently supports Binance.
        
        Args:
            symbol: Trading symbol (e.g., 'BTC/USDT').
            timeframe: Candle timeframe (e.g., '1h').
            callback: Function to call with new candle data.
        """
        if self.exchange_name.lower() != 'binance':
            logger.warning(f"WebSocket stream not implemented for {self.exchange_name}")
            return

        self._stop_stream = False
        self._stream_thread = threading.Thread(
            target=self._run_stream_loop,
            args=(symbol, timeframe, callback),
            daemon=True
        )
        self._stream_thread.start()
        logger.info(f"Started WebSocket stream for {symbol} {timeframe}")

    def stop_kline_stream(self):
        """Stops the WebSocket stream."""
        self._stop_stream = True
        logger.info("Stopping WebSocket stream...")

    def _run_stream_loop(self, symbol: str, timeframe: str, callback):
        """Internal method to run the asyncio loop for WebSocket."""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._ws_connect(symbol, timeframe, callback))
        loop.close()

    async def _ws_connect(self, symbol: str, timeframe: str, callback):
        """Async WebSocket connection logic."""
        # Format symbol for Binance (lowercase, no slash)
        ws_symbol = symbol.replace('/', '').lower()
        url = f"wss://stream.binance.com:9443/ws/{ws_symbol}@kline_{timeframe}"
        
        logger.info(f"Connecting to {url}")
        
        while not self._stop_stream:
            try:
                async with websockets.connect(url) as websocket:
                    while not self._stop_stream:
                        message = await websocket.recv()
                        data = json.loads(message)
                        
                        # Parse Binance Kline format
                        if 'k' in data:
                            k = data['k']
                            candle = [
                                k['t'],           # Timestamp
                                float(k['o']),    # Open
                                float(k['h']),    # High
                                float(k['l']),    # Low
                                float(k['c']),    # Close
                                float(k['v'])     # Volume
                            ]
                            callback(candle)
            except Exception as e:
                logger.error(f"WebSocket error: {e}")
                if not self._stop_stream:
                    await asyncio.sleep(5) # Retry delay
