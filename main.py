import sys
import os
import asyncio
import signal
import logging
from typing import Dict, Any, Optional

# Ensure the project root is in sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import config
    from utils.logger import logger
    from exchange.connector import ExchangeConnector
    from alerts.manager import AlertManager
    from engine.risk import RiskEngine
    from engine.fusion import FusionEngine
    from core.regime import RegimeEngine
    from strategy.ruleset import StrategyRuleSet
except ImportError as e:
    print(f"Initialization Error: {e}")
    sys.exit(1)

class MasterEngine:
    """
    The MasterEngine orchestrates the entire trading system.
    It manages the lifecycle of all sub-components and the main event loop.
    """
    def __init__(self):
        self.logger = logging.getLogger("Antigravity.Master")
        self.is_running = False
        self.config = config.settings
        self.loop = None # Will be set in start()
        
        # Initialize Components
        self.logger.info("Initializing Master Engine Components...")
        
        # 0. Exchange Connector
        self.exchange_connector = ExchangeConnector()
        
        # 1. Alert Manager
        self.alert_manager = AlertManager(self.config)
        
        # 2. Risk Engine
        self.risk_engine = RiskEngine(self.config)
        
        # 3. Regime Engine
        self.regime_engine = RegimeEngine()
        
        # 4. Fusion Engine
        self.fusion_engine = FusionEngine(self.regime_engine)
        
        # 5. Strategy Engine (RuleSet)
        self.strategy_engine = StrategyRuleSet(self.config)
        
        # 6. Execution Engine (Placeholder for now)
        self.execution_engine = None

    async def start(self):
        """Start the Master Engine and main event loop."""
        self.is_running = True
        self.loop = asyncio.get_running_loop()
        self.logger.info("Master Engine Started.")
        self.alert_manager.send_alert("System", "Master Engine Started", "Trading system is now online.", "INFO")
        
        # Get symbols from config or default
        # In a real app, this would come from config.ini
        symbols = self.config.get('TRADING', 'symbols', fallback=['BTC/USDT', 'ETH/USDT'])
        if isinstance(symbols, str):
            symbols = [s.strip() for s in symbols.split(',')]
            
        self.logger.info(f"Starting trading loops for: {symbols}")
        
        try:
            # Create tasks for each symbol
            self.tasks = [asyncio.create_task(self.run_symbol_loop(symbol)) for symbol in symbols]
            
            # Add background worker task
            self.tasks.append(asyncio.create_task(self.run_background_tasks()))
            
            await asyncio.gather(*self.tasks)
            
        except asyncio.CancelledError:
            self.logger.info("Main loop cancelled.")
        except Exception as e:
            self.logger.error(f"Critical Error in Main Loop: {e}")
            self.alert_manager.send_alert("System", "Critical Error", str(e), "CRITICAL")
            raise
        finally:
            await self.stop()

    async def run_background_tasks(self):
        """Periodic background maintenance tasks."""
        self.logger.info("Background worker started.")
        while self.is_running:
            try:
                # Placeholder for maintenance tasks
                # e.g., cleanup old logs, aggregate stats, health checks
                # self.logger.debug("Running background maintenance...")
                
                # Run every 60 seconds (mocked to 1s for demo/test if needed, but keeping realistic default)
                await asyncio.sleep(60)
                
            except asyncio.CancelledError:
                self.logger.info("Background worker cancelled.")
                break
            except Exception as e:
                self.logger.error(f"Error in background worker: {e}")
                await asyncio.sleep(5)

    async def run_symbol_loop(self, symbol: str):
        """Main trading loop for a single symbol."""
        self.logger.info(f"[{symbol}] Loop started.")
        
        # Create a queue for this symbol's data
        queue = asyncio.Queue()
        
        # Define callback to put data into queue (thread-safe)
        def on_candle_update(candle):
            if self.loop and self.is_running:
                self.loop.call_soon_threadsafe(queue.put_nowait, candle)
        
        # Start WebSocket Stream
        # Note: In a real scenario, we might want to fetch initial history first
        self.exchange_connector.start_kline_stream(symbol, '1m', on_candle_update)
        
        try:
            while self.is_running:
                # Wait for new data
                # We use a timeout so we can check is_running periodically even if no data comes
                try:
                    candle = await asyncio.wait_for(queue.get(), timeout=1.0)
                    
                    # Process Candle
                    # self.logger.info(f"[{symbol}] New Candle: {candle[0]} Close: {candle[4]}")
                    
                    # 1. Update Data Storage (TODO)
                    # 2. Analyze (Strategy) (TODO)
                    # 3. Risk Check (Risk) (TODO)
                    # 4. Execute (Execution) (TODO)
                    
                except asyncio.TimeoutError:
                    continue # No data, check loop condition
                
        except asyncio.CancelledError:
            self.logger.info(f"[{symbol}] Loop cancelled.")
        except Exception as e:
            self.logger.error(f"[{symbol}] Error in loop: {e}")
        finally:
            # Cleanup
            pass # Stream stops globally in stop()

    async def stop(self):
        """Graceful shutdown of the Master Engine."""
        if not self.is_running:
            return
            
        self.logger.info("Stopping Master Engine...")
        self.is_running = False
        
        # Stop Exchange Stream
        if self.exchange_connector:
            self.exchange_connector.stop_kline_stream()
            
        # Cancel all running tasks
        if hasattr(self, 'tasks'):
            for task in self.tasks:
                if not task.done():
                    task.cancel()
            # Wait for tasks to cancel (optional, but good for clean shutdown)
            # await asyncio.gather(*self.tasks, return_exceptions=True)
            
        self.alert_manager.send_alert("System", "Master Engine Stopping", "Trading system is shutting down.", "INFO")
        # Cleanup logic here (close connections, save state, etc.)
        self.logger.info("Master Engine Stopped.")

def handle_signal(sig, frame):
    """Handle interrupt signals for graceful shutdown."""
    logger.info(f"Received signal {sig}. Initiating shutdown...")
    # In a real asyncio app, we'd set a flag or cancel tasks.
    # For this simple structure, we rely on the loop handling it.
    pass

async def main_async():
    engine = MasterEngine()
    
    # Setup signal handlers (works on Unix, limited on Windows)
    # loop = asyncio.get_running_loop()
    # for sig in (signal.SIGINT, signal.SIGTERM):
    #    loop.add_signal_handler(sig, lambda: asyncio.create_task(engine.stop()))
    
    try:
        await engine.start()
    except KeyboardInterrupt:
        await engine.stop()

def main():
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        pass # Handle manual exit

if __name__ == "__main__":
    main()
