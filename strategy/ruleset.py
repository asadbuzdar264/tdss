from abc import ABC, abstractmethod
from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Optional, List
import pandas as pd
import logging

logger = logging.getLogger("Antigravity.Strategy")

class SignalType(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    EXIT = "EXIT"

@dataclass
class StrategySignal:
    type: SignalType
    price: float
    timestamp: Any
    reason: str
    confidence: float = 1.0
    metadata: Optional[Dict[str, Any]] = None

class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.
    """
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def analyze(self, data: pd.DataFrame, indicators: Dict[str, Any], 
                patterns: List[Dict[str, Any]], regime: Dict[str, Any]) -> StrategySignal:
        """
        Analyze market data and generate a signal.
        
        Args:
            data: OHLCV DataFrame
            indicators: Dictionary of calculated indicators
            patterns: List of detected patterns
            regime: Current market regime analysis
            
        Returns:
            StrategySignal
        """
        pass

    def check_sell_conditions(self, conditions: List[bool]) -> bool:
        """Helper to check if all sell conditions are met."""
        return all(conditions)

class StrategyRuleSet(BaseStrategy):
    """
    Concrete strategy implementation using the Fusion Engine and Risk Engine.
    """
    def __init__(self, config: Dict[str, Any]):
        super().__init__("StandardStrategy")
        self.config = config
        
    def analyze_candle(self, candle: pd.Series, indicators: Dict[str, Any], 
                      patterns: List[Dict[str, Any]], regime: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single candle and return a trading decision.
        
        Args:
            candle: Current candle data
            indicators: Calculated indicators
            patterns: Detected patterns
            regime: Market regime info
            
        Returns:
            Dictionary containing signal details
        """
        # Placeholder logic for now - will be expanded with FusionEngine integration
        # For Step 60, we implement a basic structure that can be tested
        
        # Extract RSI (handle different key names like 'RSI_14' or 'rsi')
        rsi = None
        for k, v in indicators.items():
            if 'RSI' in k.upper():
                rsi = v
                break
        
        primary_regime = regime.get('primary_regime', 'ranging')
        volatility = regime.get('volatility', 'normal')
        
        # Default to HOLD
        signal = 'hold'
        confidence = 0.0
        reason = "No Signal"
        
        if rsi is not None:
            # Logic based on Regime
            if primary_regime == 'uptrend':
                # Buy the dip in uptrend
                if rsi < 45:
                    signal = 'buy'
                    confidence = 0.8
                    reason = f"Uptrend Dip (RSI {rsi:.2f})"
                    
            elif primary_regime == 'downtrend':
                # Sell the rally in downtrend
                if rsi > 55:
                    signal = 'sell'
                    confidence = 0.8
                    reason = f"Downtrend Rally (RSI {rsi:.2f})"
                    
            elif primary_regime == 'ranging':
                # Mean reversion in range
                if rsi < 30:
                    signal = 'buy'
                    confidence = 0.7
                    reason = f"Range Support (RSI {rsi:.2f})"
                elif rsi > 70:
                    signal = 'sell'
                    confidence = 0.7
                    reason = f"Range Resistance (RSI {rsi:.2f})"
                    
        # Filter by Volatility (No Trade Zone)
        if volatility == 'high' and primary_regime == 'ranging':
            signal = 'hold'
            reason = "High Volatility in Range - No Trade"
            
        return {
            'signal': signal,
            'confidence': confidence,
            'reason': reason,
            'stop_loss': 0.0,
            'take_profit': 0.0
        }

    def analyze(self, data: pd.DataFrame, indicators: Dict[str, Any], 
                patterns: List[Dict[str, Any]], regime: Dict[str, Any]) -> StrategySignal:
        # Adapter for the abstract method if needed, or just use analyze_candle
        pass
