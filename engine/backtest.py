import logging
from typing import Dict, Any, List, Optional
import pandas as pd

logger = logging.getLogger("Antigravity.Backtest")

class BacktestingEngine:
    """
    Simulates trading strategies against historical data.
    Manages portfolio state, trade execution, and performance tracking.
    """
    def __init__(self, config: Dict[str, Any], data_storage: Any, 
                 strategy_engine: Any, risk_engine: Any):
        """
        Initialize the BacktestingEngine.
        
        Args:
            config: Configuration dictionary
            data_storage: Reference to DataStorage engine
            strategy_engine: Reference to StrategyEngine (RuleSet)
            risk_engine: Reference to RiskEngine
        """
        self.config = config
        self.data_storage = data_storage
        self.strategy_engine = strategy_engine
        self.risk_engine = risk_engine
        
        # Portfolio State
        self.initial_balance = config.get('backtest', {}).get('initial_balance', 10000.0)
        self.current_balance = self.initial_balance
        self.positions: Dict[str, Any] = {} # Symbol -> Position Details
        self.trade_history: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {}
        
        logger.info(f"BacktestingEngine initialized. Initial Balance: ${self.initial_balance:,.2f}")

    def reset(self):
        """
        Reset the engine to its initial state for a new simulation.
        """
        self.current_balance = self.initial_balance
        self.positions = {}
        self.trade_history = []
        self.metrics = {}
        logger.info("BacktestingEngine reset.")

    def run_backtest(self, symbol: str, timeframe: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
        """
        Run a backtest simulation for the specified symbol and timeframe.
        
        Args:
            symbol: Trading pair symbol (e.g., 'BTC/USDT')
            timeframe: Timeframe (e.g., '1h')
            start_date: Start date for data loading
            end_date: End date for data loading
            
        Returns:
            Dictionary containing performance metrics
        """
        logger.info(f"Starting backtest for {symbol} {timeframe}...")
        
        # 1. Load Data
        try:
            data = self.data_storage.load_data(symbol, timeframe, start_date, end_date)
        except Exception as e:
            logger.error(f"Failed to load data for backtest: {e}")
            return {}
            
        if data is None or data.empty:
            logger.warning("No data found for backtest.")
            return {}
            
        # 2. Reset State
        self.reset()
        
        # 3. Simulation Loop
        total_candles = len(data)
        logger.info(f"Processing {total_candles} candles...")
        
        for index, row in data.iterrows():
            self.process_candle(row, symbol)
            
        logger.info("Backtest completed.")
        self.calculate_metrics()
        return self.metrics

    def calculate_slippage(self, price: float, side: str) -> float:
        """
        Calculate executed price including slippage.
        
        Args:
            price: Intended execution price
            side: 'buy' or 'sell'
            
        Returns:
            Price with slippage applied
        """
        slippage_pct = self.config.get('backtest', {}).get('slippage', 0.0001) # Default 0.01%
        
        if side == 'buy':
            # Buying -> Price increases (worse)
            return price * (1 + slippage_pct)
        else:
            # Selling -> Price decreases (worse)
            return price * (1 - slippage_pct)

    def calculate_commission(self, trade_value: float) -> float:
        """
        Calculate commission cost.
        
        Args:
            trade_value: Total value of the trade (price * amount)
            
        Returns:
            Commission amount
        """
        commission_pct = self.config.get('backtest', {}).get('commission', 0.001) # Default 0.1%
        return trade_value * commission_pct

    def execute_trade(self, symbol: str, side: str, price: float, amount: float, 
                     timestamp: Any, reason: str = 'signal', stop_loss: float = 0.0, 
                     take_profit: float = 0.0) -> Optional[Dict[str, Any]]:
        """
        Execute a trade simulation.
        
        Args:
            symbol: Trading pair symbol
            side: 'buy' or 'sell'
            price: Current market price (before slippage)
            amount: Quantity to trade
            timestamp: Time of execution
            reason: Reason for trade (e.g., 'signal', 'stop_loss', 'take_profit')
            stop_loss: Stop loss price (for new positions)
            take_profit: Take profit price (for new positions)
            
        Returns:
            Trade details dictionary or None if failed
        """
        if amount <= 0:
            logger.warning(f"Cannot execute trade with amount {amount}")
            return None
            
        # 1. Apply Slippage
        exec_price = self.calculate_slippage(price, side)
        trade_value = exec_price * amount
        
        # 2. Calculate Commission
        commission = self.calculate_commission(trade_value)
        
        # 3. Update Balance and Positions
        if side == 'buy':
            total_cost = trade_value + commission
            if total_cost > self.current_balance:
                logger.warning(f"Insufficient balance for buy. Cost: {total_cost}, Balance: {self.current_balance}")
                return None
                
            self.current_balance -= total_cost
            
            # Add/Update Position
            if symbol not in self.positions:
                self.positions[symbol] = {
                    'amount': 0.0, 'entry_price': 0.0, 'cost_basis': 0.0,
                    'stop_loss': 0.0, 'take_profit': 0.0
                }
            
            pos = self.positions[symbol]
            # Weighted average entry price
            new_total_amount = pos['amount'] + amount
            new_cost_basis = pos['cost_basis'] + trade_value
            pos['entry_price'] = new_cost_basis / new_total_amount if new_total_amount > 0 else 0.0
            pos['amount'] = new_total_amount
            pos['cost_basis'] = new_cost_basis
            pos['stop_loss'] = stop_loss if stop_loss > 0 else pos['stop_loss']
            pos['take_profit'] = take_profit if take_profit > 0 else pos['take_profit']
            
        elif side == 'sell':
            # Check if we have enough to sell
            if symbol not in self.positions or self.positions[symbol]['amount'] < amount:
                logger.warning(f"Insufficient position for sell. Have: {self.positions.get(symbol, {}).get('amount', 0)}, Need: {amount}")
                return None
                
            total_proceeds = trade_value - commission
            self.current_balance += total_proceeds
            
            pos = self.positions[symbol]
            pos['amount'] -= amount
            pos['cost_basis'] -= (pos['entry_price'] * amount) # Reduce cost basis proportionally
            
            # Calculate PnL for this trade
            # PnL = (Sell Price - Avg Entry Price) * Amount - Commission
            pnl = (exec_price - pos['entry_price']) * amount - commission
            
            # Record Trade
            trade_record = {
                'symbol': symbol,
                'side': side,
                'price': exec_price,
                'amount': amount,
                'commission': commission,
                'pnl': pnl,
                'timestamp': timestamp,
                'reason': reason,
                'balance_after': self.current_balance
            }
            self.trade_history.append(trade_record)
            
            # Cleanup empty position
            if pos['amount'] <= 1e-8: # Epsilon for float comparison
                del self.positions[symbol]
                
        logger.info(f"Executed {side.upper()} {symbol}: {amount} @ {exec_price:.2f} (Reason: {reason})")
        return {'price': exec_price, 'commission': commission}

    def process_candle(self, candle: pd.Series, symbol: str = "Unknown"):
        """
        Process a single candle in the simulation loop.
        
        Args:
            candle: Row from the DataFrame containing OHLCV data
            symbol: Trading pair symbol
        """
        timestamp = candle.get('timestamp')
        open_price = candle.get('open')
        high_price = candle.get('high')
        low_price = candle.get('low')
        close_price = candle.get('close')
        
        # 1. Check Exits (Stop Loss / Take Profit) on Open Positions
        # Iterate over a copy of keys since we might delete positions
        for symbol in list(self.positions.keys()):
            pos = self.positions[symbol]
            amount = pos['amount']
            
            # Check Stop Loss
            if pos['stop_loss'] > 0 and low_price <= pos['stop_loss']:
                # Assume execution at SL price (or Open if gap down)
                # Worst case: max(Open, SL) if gap down? No, min(Open, SL) for sell stop?
                # If market gaps down below SL, we exit at Open. If SL is hit intraday, we exit at SL.
                exec_price = pos['stop_loss']
                if open_price < pos['stop_loss']:
                    exec_price = open_price # Gap down logic
                    
                self.execute_trade(symbol, 'sell', exec_price, amount, timestamp, reason='stop_loss')
                continue # Position closed, skip TP check
                
            # Check Take Profit
            if pos['take_profit'] > 0 and high_price >= pos['take_profit']:
                # Assume execution at TP price (or Open if gap up)
                exec_price = pos['take_profit']
                if open_price > pos['take_profit']:
                    exec_price = open_price # Gap up logic
                    
                self.execute_trade(symbol, 'sell', exec_price, amount, timestamp, reason='take_profit')
                
        # 2. Entry/Exit Logic based on Strategy Signal
        # We need indicators for the current candle. 
        # In a real scenario, these would be pre-calculated or calculated on the fly.
        # For this step, we assume the strategy engine can handle raw candle or we pass mock indicators.
        
        # Mock indicators for testing (since we don't have full indicator pipeline in backtest loop yet)
        # In Step 56, we just loaded OHLCV. In a full system, DataStorage or a separate processor 
        # would provide indicators.
        # For now, let's assume 'indicators' are available or derived.
        
        # TODO: Integrate full IndicatorEngine here or assume data contains indicators
        indicators = {
            'rsi': candle.get('rsi', 50), # Default to neutral if not present
            'sma_50': candle.get('sma_50'),
            'sma_200': candle.get('sma_200')
        }
        patterns = [] # Placeholder
        regime = {} # Placeholder
        
        decision = self.strategy_engine.analyze_candle(candle, indicators, patterns, regime)
        signal = decision.get('signal')
        
        if signal == 'buy':
            # Check if we already have a position
            if symbol not in self.positions:
                # Calculate Position Size (Risk Engine)
                # For now, fixed amount or % of balance
                risk_per_trade = self.config.get('risk', {}).get('risk_per_trade', 0.01)
                
                stop_loss_price = decision.get('stop_loss', 0.0)
                if stop_loss_price <= 0:
                    stop_loss_price = low_price * 0.95 # Default 5% SL if not provided
                
                # Simple sizing: Risk Amount / (Entry - SL)
                risk_amount = self.current_balance * risk_per_trade
                price_diff = open_price - stop_loss_price
                
                amount = 0.0
                if price_diff > 0:
                    amount = risk_amount / price_diff
                else:
                    # Fallback if SL is invalid or not provided
                    amount = (self.current_balance * 0.1) / open_price # 10% of equity
                
                self.execute_trade(
                    symbol, 'buy', open_price, amount, timestamp, 
                    reason=decision.get('reason', 'signal'),
                    stop_loss=stop_loss_price,
                    take_profit=decision.get('take_profit', 0.0)
                )
                
        elif signal == 'sell':
            # Check if we have a position to close
            if symbol in self.positions:
                amount = self.positions[symbol]['amount']
                self.execute_trade(
                    symbol, 'sell', open_price, amount, timestamp,
                    reason=decision.get('reason', 'signal')
                )

    def calculate_metrics(self) -> Dict[str, Any]:
        """
        Calculate performance metrics from trade history.
        
        Returns:
            Dictionary containing key performance indicators (KPIs)
        """
        if not self.trade_history:
            return {
                'total_return': 0.0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0
            }
            
        # 1. Basic Counts
        total_trades = len(self.trade_history)
        winning_trades = len([t for t in self.trade_history if t['pnl'] > 0])
        losing_trades = len([t for t in self.trade_history if t['pnl'] <= 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0.0
        
        # 2. Financials
        gross_profit = sum([t['pnl'] for t in self.trade_history if t['pnl'] > 0])
        gross_loss = abs(sum([t['pnl'] for t in self.trade_history if t['pnl'] < 0]))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        total_pnl = sum([t['pnl'] for t in self.trade_history])
        final_balance = self.current_balance
        total_return = (final_balance - self.initial_balance) / self.initial_balance
        
        # 3. Max Drawdown (Simplified based on trade history balance points)
        # Ideally this should use the equity curve from every candle, but using closed trade balance is a good approximation for now
        balance_curve = [self.initial_balance] + [t['balance_after'] for t in self.trade_history]
        peak = balance_curve[0]
        max_dd = 0.0
        
        for balance in balance_curve:
            if balance > peak:
                peak = balance
            dd = (peak - balance) / peak
            if dd > max_dd:
                max_dd = dd
                
        # 4. Store Metrics
        self.metrics = {
            'total_return': round(total_return, 4),
            'win_rate': round(win_rate, 4),
            'profit_factor': round(profit_factor, 2),
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'max_drawdown': round(max_dd, 4),
            'total_pnl': round(total_pnl, 2),
            'final_balance': round(final_balance, 2)
        }
        
        return self.metrics

    def save_results(self, filename_prefix: str = "backtest_results"):
        """
        Save backtest results (trades and metrics) to files.
        
        Args:
            filename_prefix: Prefix for output filenames
        """
        import os
        import json
        
        # Ensure directory exists
        output_dir = "backtests"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        # 1. Save Trade History (CSV)
        if self.trade_history:
            df = pd.DataFrame(self.trade_history)
            csv_path = os.path.join(output_dir, f"{filename_prefix}_trades.csv")
            df.to_csv(csv_path, index=False)
            logger.info(f"Saved trade history to {csv_path}")
        else:
            logger.warning("No trade history to save.")
            
        # 2. Save Metrics (JSON)
        if self.metrics:
            json_path = os.path.join(output_dir, f"{filename_prefix}_metrics.json")
            with open(json_path, 'w') as f:
                json.dump(self.metrics, f, indent=4)
            logger.info(f"Saved metrics to {json_path}")
        else:
            logger.warning("No metrics to save.")
