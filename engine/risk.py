import logging
import math
from typing import Dict, Any, Optional

logger = logging.getLogger("Antigravity.Risk")

class RiskEngine:
    """
    Manages risk calculations, position sizing, and trade limits.
    """
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the RiskEngine with configuration.
        
        Args:
            config: Configuration dictionary containing risk parameters.
        """
        self.config = config
        self.max_risk_per_trade = config.get('risk', {}).get('max_risk_per_trade', 0.01) # Default 1%
        self.max_drawdown_limit = config.get('risk', {}).get('max_drawdown_limit', 0.10) # Default 10%
        
        logger.info(f"RiskEngine initialized. Max Risk: {self.max_risk_per_trade*100}%, Max DD: {self.max_drawdown_limit*100}%")

    def check_risk_limits(self, current_drawdown: float) -> bool:
        """
        Check if trading should be halted due to risk limits.
        
        Args:
            current_drawdown: Current portfolio drawdown (0.0 to 1.0).
            
        Returns:
            True if trading is allowed, False if halted.
        """
        if current_drawdown >= self.max_drawdown_limit:
            logger.warning(f"Risk Limit Breached: Drawdown {current_drawdown:.2%} >= Limit {self.max_drawdown_limit:.2%}")
            return False
        return True

    def calculate_stop_loss(self, entry_price: float, signal_type: str, 
                          atr: float = 0.0, swing_low: float = 0.0, swing_high: float = 0.0, 
                          method: str = 'atr', multiplier: float = 1.5) -> float:
        """
        Calculate stop-loss price based on ATR or Swing points.
        
        Args:
            entry_price: Entry price of the trade
            signal_type: 'buy' or 'sell'
            atr: Current ATR value (required for 'atr' method)
            swing_low: Recent swing low price (required for 'swing' method on buy)
            swing_high: Recent swing high price (required for 'swing' method on sell)
            method: 'atr', 'swing', or 'hybrid'
            multiplier: ATR multiplier (default 1.5)
            
        Returns:
            Stop-loss price
        """
        stop_loss = entry_price
        
        if method == 'atr':
            if atr <= 0:
                logger.warning("ATR is 0 or negative, cannot calculate ATR stop loss.")
                return entry_price
                
            if signal_type == 'buy':
                stop_loss = entry_price - (atr * multiplier)
            elif signal_type == 'sell':
                stop_loss = entry_price + (atr * multiplier)
                
        elif method == 'swing':
            if signal_type == 'buy':
                if swing_low <= 0:
                    logger.warning("Invalid swing low for buy stop loss.")
                    return entry_price
                # Buffer of 0.1% or minimal tick
                stop_loss = swing_low - (entry_price * 0.001) 
            elif signal_type == 'sell':
                if swing_high <= 0:
                    logger.warning("Invalid swing high for sell stop loss.")
                    return entry_price
                stop_loss = swing_high + (entry_price * 0.001)
                
        elif method == 'hybrid':
            # Hybrid: Calculate both and take the one that provides a WIDER stop (safer)
            # This prevents getting stopped out by noise if the swing point is too close
            
            sl_atr = self.calculate_stop_loss(entry_price, signal_type, atr=atr, method='atr', multiplier=multiplier)
            sl_swing = self.calculate_stop_loss(entry_price, signal_type, swing_low=swing_low, swing_high=swing_high, method='swing')
            
            if signal_type == 'buy':
                # For buy, wider stop is lower price
                stop_loss = min(sl_atr, sl_swing)
            else:
                # For sell, wider stop is higher price
                stop_loss = max(sl_atr, sl_swing)
                
        return round(stop_loss, 4)

    def calculate_take_profit(self, entry_price: float, stop_loss: float, signal_type: str, 
                            ratios: list = [1.0, 2.0, 3.0]) -> Dict[str, float]:
        """
        Calculate take-profit levels based on Risk:Reward ratios.
        
        Args:
            entry_price: Entry price of the trade
            stop_loss: Stop-loss price
            signal_type: 'buy' or 'sell'
            ratios: List of R:R ratios to calculate TP for (default [1, 2, 3])
            
        Returns:
            Dictionary of TP levels (e.g., {'tp1': price, 'tp2': price, ...})
        """
        risk_amount = abs(entry_price - stop_loss)
        tps = {}
        
        if risk_amount == 0:
            logger.warning("Risk amount is 0, cannot calculate TP.")
            return {}
            
        for i, ratio in enumerate(ratios):
            key = f"tp{i+1}"
            if signal_type == 'buy':
                tp_price = entry_price + (risk_amount * ratio)
            else:
                tp_price = entry_price - (risk_amount * ratio)
            
            tps[key] = round(tp_price, 4)
            
        return tps

    def calculate_position_size(self, account_balance: float, entry_price: float, stop_loss: float) -> float:
        """
        Calculate the optimal position size based on risk parameters.
        
        Args:
            account_balance: Total account balance
            entry_price: Entry price
            stop_loss: Stop-loss price
            
        Returns:
            Position size (quantity)
        """
        if account_balance <= 0:
            logger.warning("Invalid account balance for position sizing.")
            return 0.0
            
        risk_per_trade_amount = account_balance * self.max_risk_per_trade
        risk_per_share = abs(entry_price - stop_loss)
        
        if risk_per_share == 0:
            logger.warning("Stop loss equals entry price, cannot calculate position size (infinite risk).")
            return 0.0
            
        position_size = risk_per_trade_amount / risk_per_share
        
        # Optional: Add logic to round down to nearest valid lot size/precision
        # For now, returning raw float
        return round(position_size, 4)

    def update_risk_parameters(self, max_risk_per_trade: Optional[float] = None, 
                             max_drawdown_limit: Optional[float] = None):
        """
        Update risk parameters dynamically.
        
        Args:
            max_risk_per_trade: New max risk per trade (0.0 to 1.0)
            max_drawdown_limit: New max drawdown limit (0.0 to 1.0)
        """
        if max_risk_per_trade is not None:
            if 0.0 < max_risk_per_trade <= 1.0:
                old_risk = self.max_risk_per_trade
                self.max_risk_per_trade = max_risk_per_trade
                logger.info(f"Updated max_risk_per_trade: {old_risk:.2%} -> {self.max_risk_per_trade:.2%}")
            else:
                logger.error(f"Invalid max_risk_per_trade: {max_risk_per_trade}. Must be between 0 and 1.")
                
        if max_drawdown_limit is not None:
            if 0.0 < max_drawdown_limit <= 1.0:
                old_dd = self.max_drawdown_limit
                self.max_drawdown_limit = max_drawdown_limit
                logger.info(f"Updated max_drawdown_limit: {old_dd:.2%} -> {self.max_drawdown_limit:.2%}")
            else:
                logger.error(f"Invalid max_drawdown_limit: {max_drawdown_limit}. Must be between 0 and 1.")

    def calculate_volatility_adjustment(self, current_volatility: float, baseline_volatility: float) -> float:
        """
        Calculate a position size multiplier based on volatility.
        Reduces size if current volatility is higher than baseline.
        
        Args:
            current_volatility: Current ATR or volatility metric
            baseline_volatility: Average/Baseline ATR or volatility metric
            
        Returns:
            Multiplier (0.0 to 1.0)
        """
        if baseline_volatility <= 0:
            return 1.0
            
        ratio = current_volatility / baseline_volatility
        
        # If volatility is normal or low (ratio <= 1.0), no reduction (multiplier 1.0)
        if ratio <= 1.0:
            return 1.0
            
        # If volatility is high, reduce size linearly
        # e.g., Ratio 1.5 -> Multiplier 0.67 (1/1.5)
        # e.g., Ratio 2.0 -> Multiplier 0.5
        multiplier = 1.0 / ratio
        
        return round(multiplier, 2)

    def calculate_time_decay(self, trade_duration_candles: int, max_duration: int) -> float:
        """
        Calculate a risk multiplier based on trade duration.
        Reduces risk exposure as trade gets older (Time Decay).
        
        Args:
            trade_duration_candles: How many candles the trade has been open
            max_duration: Maximum expected duration before decay starts aggressively
            
        Returns:
            Multiplier (0.0 to 1.0)
        """
        if max_duration <= 0:
            return 1.0
            
        if trade_duration_candles <= max_duration:
            return 1.0
            
        # Linear decay after max_duration
        # e.g., 10 candles past max -> reduce by 10%?
        # Let's say we want to force close or significantly reduce after 2x max_duration
        
        excess_duration = trade_duration_candles - max_duration
        decay_factor = excess_duration / max_duration # 0.0 to 1.0 at 2x duration
        
        multiplier = max(0.0, 1.0 - (decay_factor * 0.5)) # Cap decay at 50% reduction for now
        
        return round(multiplier, 2)

    def calculate_expected_move(self, current_price: float, volatility: Optional[float] = None, 
                              atr: Optional[float] = None, days: int = 1) -> Dict[str, float]:
        """
        Calculate the expected move (price range) for a given time horizon.
        
        Args:
            current_price: Current asset price
            volatility: Annualized volatility (e.g., 0.20 for 20%)
            atr: Current ATR (used if volatility is not provided)
            days: Number of days for the projection
            
        Returns:
            Dictionary with 'upper', 'lower', and 'move' values
        """
        expected_move = 0.0
        
        if volatility is not None and volatility > 0:
            # Expected Move = Price * Volatility * sqrt(days / 365)
            expected_move = current_price * volatility * math.sqrt(days / 365.0)
            
        elif atr is not None and atr > 0:
            # Approximation using ATR: ATR * sqrt(days)
            # This assumes ATR scales with sqrt of time (random walk)
            expected_move = atr * math.sqrt(days)
            
        else:
            logger.warning("Cannot calculate expected move: neither volatility nor ATR provided.")
            return {'upper': current_price, 'lower': current_price, 'move': 0.0}
            
        upper_bound = current_price + expected_move
        lower_bound = current_price - expected_move
        
        return {
            'upper': round(upper_bound, 4),
            'lower': round(lower_bound, 4),
            'move': round(expected_move, 4)
        }

    def get_risk_summary(self, account_balance: float, entry_price: float, signal_type: str, 
                       atr: float = 0.0, swing_low: float = 0.0, swing_high: float = 0.0,
                       volatility: float = 0.0, baseline_volatility: float = 0.0,
                       trade_duration: int = 0, max_duration: int = 0) -> Dict[str, Any]:
        """
        Generate a comprehensive risk summary for a potential or active trade.
        
        Args:
            account_balance: Total account balance
            entry_price: Entry price
            signal_type: 'buy' or 'sell'
            atr: Current ATR
            swing_low: Recent swing low
            swing_high: Recent swing high
            volatility: Current volatility
            baseline_volatility: Baseline volatility
            trade_duration: Duration of trade in candles
            max_duration: Max expected duration
            
        Returns:
            Dictionary containing all risk metrics
        """
        # 1. Calculate Stop Loss (Hybrid is safest default)
        stop_loss = self.calculate_stop_loss(entry_price, signal_type, atr, swing_low, swing_high, method='hybrid')
        
        # 2. Calculate Take Profit (Standard R:R)
        take_profits = self.calculate_take_profit(entry_price, stop_loss, signal_type)
        
        # 3. Calculate Position Size (Raw)
        raw_position_size = self.calculate_position_size(account_balance, entry_price, stop_loss)
        
        # 4. Apply Volatility Adjustment
        vol_adjust = self.calculate_volatility_adjustment(volatility, baseline_volatility)
        
        # 5. Apply Time Decay
        time_decay = self.calculate_time_decay(trade_duration, max_duration)
        
        # 6. Final Position Size
        final_position_size = raw_position_size * vol_adjust * time_decay
        
        # 7. Expected Move (1 day projection)
        expected_move = self.calculate_expected_move(entry_price, volatility=volatility, atr=atr, days=1)
        
        # 8. Risk/Reward Ratio (to TP1)
        risk_amount = abs(entry_price - stop_loss)
        reward_amount = abs(take_profits.get('tp1', entry_price) - entry_price)
        rr_ratio = round(reward_amount / risk_amount, 2) if risk_amount > 0 else 0.0
        
        return {
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profits': take_profits,
            'raw_position_size': round(raw_position_size, 4),
            'volatility_adjustment': vol_adjust,
            'time_decay_adjustment': time_decay,
            'final_position_size': round(final_position_size, 4),
            'expected_move_1d': expected_move,
            'risk_reward_ratio': rr_ratio,
            'risk_amount_total': round(risk_amount * final_position_size, 2)
        }
