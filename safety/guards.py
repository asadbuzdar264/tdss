"""
TDSS 3.0 Safety Guards
Hard stops for volatility, consecutive losses, and spreads.
"""

import logging

logger = logging.getLogger(__name__)

class SafetyGuards:
    """
    Independent risk checks that can veto trades or halt the system.
    """
    
    def __init__(self, config):
        self.max_volatility = config.get("MAX_VOLATILITY", 0.05) # 5% move
        self.max_spread = config.get("MAX_SPREAD", 0.01) # 1% spread
        self.max_consecutive_losses = config.get("MAX_CONSECUTIVE_LOSSES", 5)
        
        self.consecutive_losses = 0
        
    def check_volatility(self, candles) -> bool:
        """Check if recent volatility is too extreme."""
        # Mock logic: Check high-low range of last candle
        if not candles:
            return True
        last = candles[-1]
        change = (last['high'] - last['low']) / last['close']
        if change > self.max_volatility:
            logger.warning(f"Volatility Guard: {change:.2%} > {self.max_volatility:.2%}")
            return False
        return True

    def check_spread(self, bid: float, ask: float) -> bool:
        """Check if spread is too wide."""
        spread = (ask - bid) / bid
        if spread > self.max_spread:
            logger.warning(f"Spread Guard: {spread:.2%} > {self.max_spread:.2%}")
            return False
        return True

    def record_loss(self):
        """Record a losing trade."""
        self.consecutive_losses += 1
        if self.consecutive_losses >= self.max_consecutive_losses:
            logger.critical(f"Consecutive Loss Guard: {self.consecutive_losses} losses. HALTING.")
            return False # Halt signal
        return True

    def record_win(self):
        """Reset loss counter."""
        self.consecutive_losses = 0
