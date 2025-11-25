from abc import ABC, abstractmethod
import pandas as pd
import logging
from typing import Dict, List, Optional
import numpy as np

logger = logging.getLogger("Antigravity.Indicators")

class Indicator(ABC):
    """
    Abstract base class for technical indicators.
    """
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def calculate(self, data: pd.DataFrame) -> pd.DataFrame | pd.Series:
        """
        Calculates the indicator values.
        
        Args:
            data: Input DataFrame with OHLCV data.
            
        Returns:
            DataFrame or Series with indicator values.
        """
        pass

class SMA(Indicator):
    """
    Simple Moving Average (SMA).
    """
    def __init__(self, period: int, source: str = 'close'):
        super().__init__(f"SMA_{period}")
        self.period = period
        self.source = source

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates SMA.
        """
        if self.source not in data.columns:
            logger.error(f"Column {self.source} not found in data.")
            return pd.Series()
            
        return data[self.source].rolling(window=self.period).mean()

class EMA(Indicator):
    """
    Exponential Moving Average (EMA).
    """
    def __init__(self, period: int, source: str = 'close'):
        super().__init__(f"EMA_{period}")
        self.period = period
        self.source = source

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates EMA.
        """
        if self.source not in data.columns:
            logger.error(f"Column {self.source} not found in data.")
            return pd.Series()
            
        return data[self.source].ewm(span=self.period, adjust=False).mean()

class RSI(Indicator):
    """
    Relative Strength Index (RSI).
    """
    def __init__(self, period: int = 14, source: str = 'close'):
        super().__init__(f"RSI_{period}")
        self.period = period
        self.source = source

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates RSI.
        """
        if self.source not in data.columns:
            logger.error(f"Column {self.source} not found in data.")
            return pd.Series()
            
        delta = data[self.source].diff()
        
        # Separate gains and losses
        gain = (delta.where(delta > 0, 0))
        loss = (-delta.where(delta < 0, 0))
        
        # Calculate smoothed averages (Wilder's Smoothing)
        # First value is simple average
        avg_gain = gain.ewm(alpha=1/self.period, min_periods=self.period, adjust=False).mean()
        avg_loss = loss.ewm(alpha=1/self.period, min_periods=self.period, adjust=False).mean()
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi

class MACD(Indicator):
    """
    Moving Average Convergence Divergence (MACD).
    """
    def __init__(self, fast_period: int = 12, slow_period: int = 26, signal_period: int = 9, source: str = 'close'):
        super().__init__(f"MACD_{fast_period}_{slow_period}_{signal_period}")
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period
        self.source = source

    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates MACD, Signal, and Histogram.
        Returns DataFrame with columns: ['macd', 'signal', 'histogram']
        """
        if self.source not in data.columns:
            logger.error(f"Column {self.source} not found in data.")
            return pd.DataFrame()
            
        fast_ema = data[self.source].ewm(span=self.fast_period, adjust=False).mean()
        slow_ema = data[self.source].ewm(span=self.slow_period, adjust=False).mean()
        
        macd_line = fast_ema - slow_ema
        signal_line = macd_line.ewm(span=self.signal_period, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return pd.DataFrame({
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        })

class ATR(Indicator):
    """
    Average True Range (ATR).
    """
    def __init__(self, period: int = 14):
        super().__init__(f"ATR_{period}")
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates ATR.
        """
        if not all(col in data.columns for col in ['high', 'low', 'close']):
            logger.error("Columns high, low, close needed for ATR.")
            return pd.Series()
            
        high = data['high']
        low = data['low']
        close = data['close']
        prev_close = close.shift(1)
        
        tr1 = high - low
        tr2 = (high - prev_close).abs()
        tr3 = (low - prev_close).abs()
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # Wilder's Smoothing
        atr = tr.ewm(alpha=1/self.period, min_periods=self.period, adjust=False).mean()
        
        return atr

class BollingerBands(Indicator):
    """
    Bollinger Bands (BB).
    """
    def __init__(self, period: int = 20, std_dev: float = 2.0, source: str = 'close'):
        super().__init__(f"BB_{period}_{std_dev}")
        self.period = period
        self.std_dev = std_dev
        self.source = source

    def calculate(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates Bollinger Bands.
        Returns DataFrame with columns: ['upper', 'middle', 'lower']
        """
        if self.source not in data.columns:
            logger.error(f"Column {self.source} not found in data.")
            return pd.DataFrame()
            
        middle = data[self.source].rolling(window=self.period).mean()
        std = data[self.source].rolling(window=self.period).std()
        
        upper = middle + (std * self.std_dev)
        lower = middle - (std * self.std_dev)
        
        return pd.DataFrame({
            'upper': upper,
            'middle': middle,
            'lower': lower
        })
        
import numpy as np

class VolumeSMA(Indicator):
    """
    Volume Simple Moving Average.
    """
    def __init__(self, period: int = 20):
        super().__init__(f"VolSMA_{period}")
        self.period = period

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates Volume SMA.
        """
        if 'volume' not in data.columns:
            logger.error("Column volume not found in data.")
            return pd.Series()
            
        return data['volume'].rolling(window=self.period).mean()

class OBV(Indicator):
    """
    On-Balance Volume (OBV).
    """
    def __init__(self):
        super().__init__("OBV")

    def calculate(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculates OBV.
        """
        if not all(col in data.columns for col in ['close', 'volume']):
            logger.error("Columns close, volume needed for OBV.")
            return pd.Series()
            
        # Calculate price change direction
        # 1 if close > prev_close, -1 if close < prev_close, 0 if equal
        change = data['close'].diff()
        direction = np.sign(change)
        
        # Replace NaN direction (first row) with 0
        direction.iloc[0] = 0
        
        # Calculate flow
        flow = direction * data['volume']
        
        # Cumulative sum
        obv = flow.cumsum()
        
        return obv

class IndicatorManager:
    """
    Manages multiple indicators and their calculations.
    """
    def __init__(self):
        self.indicators: Dict[str, Indicator] = {}
        self.cache: pd.DataFrame = pd.DataFrame()

    def add_indicator(self, name: str, indicator: Indicator):
        """
        Registers an indicator.
        """
        self.indicators[name] = indicator

    def calculate_all(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates all registered indicators and caches the results.
        Returns a DataFrame containing all indicator values combined with the original data index.
        """
        if data.empty:
            return pd.DataFrame()

        results = {}
        
        for name, indicator in self.indicators.items():
            try:
                res = indicator.calculate(data)
                
                # If Series, name it
                if isinstance(res, pd.Series):
                    results[name] = res
                # If DataFrame, prefix columns with indicator name
                elif isinstance(res, pd.DataFrame):
                    for col in res.columns:
                        results[f"{name}_{col}"] = res[col]
            except Exception as e:
                logger.error(f"Failed to calculate indicator {name}: {e}")

        # Combine all results
        if results:
            self.cache = pd.DataFrame(results, index=data.index)
        else:
            self.cache = pd.DataFrame(index=data.index)
            
        return self.cache

    def get_value(self, indicator_name: str, column: str = None) -> pd.Series:
        """
        Retrieves cached values for an indicator.
        """
        if self.cache.empty:
            return pd.Series()
            
        if column:
            key = f"{indicator_name}_{column}"
        else:
            key = indicator_name
            
        if key in self.cache.columns:
            return self.cache[key]
        else:
            logger.warning(f"Indicator value {key} not found in cache.")
            return pd.Series()

    def update(self, data: pd.DataFrame):
        """
        Updates indicators with new data.
        Currently re-calculates everything, but could be optimized for incremental updates.
        """
        logger.debug(f"Updating indicators with {len(data)} rows of data.")
        self.calculate_all(data)
