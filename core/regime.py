import pandas as pd
import numpy as np
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger("Antigravity.Regime")

class TrendRegimeDetector:
    """
    Detects trend regime using multiple methods.
    """
    def __init__(self, ema_fast: int = 20, ema_slow: int = 50):
        self.ema_fast = ema_fast
        self.ema_slow = ema_slow

    def detect_by_ema(self, data: pd.DataFrame) -> str:
        """
        Detect trend using EMA crossover.
        
        Returns:
            'uptrend', 'downtrend', or 'neutral'
        """
        if 'close' not in data.columns or len(data) < self.ema_slow:
            return 'neutral'
        
        # Calculate EMAs
        ema_fast = data['close'].ewm(span=self.ema_fast, adjust=False).mean()
        ema_slow = data['close'].ewm(span=self.ema_slow, adjust=False).mean()
        
        # Get latest values
        fast_val = ema_fast.iloc[-1]
        slow_val = ema_slow.iloc[-1]
        
        if fast_val > slow_val:
            return 'uptrend'
        elif fast_val < slow_val:
            return 'downtrend'
        else:
            return 'neutral'

    def detect_by_price_action(self, data: pd.DataFrame, lookback: int = 20) -> str:
        """
        Detect trend using price action (higher highs/lower lows).
        
        Returns:
            'uptrend', 'downtrend', or 'neutral'
        """
        if 'high' not in data.columns or 'low' not in data.columns or len(data) < lookback:
            return 'neutral'
        
        recent = data.tail(lookback)
        
        # Check if making higher highs
        highs = recent['high'].values
        higher_highs = sum(1 for i in range(1, len(highs)) if highs[i] > highs[i-1])
        
        # Check if making lower lows
        lows = recent['low'].values
        lower_lows = sum(1 for i in range(1, len(lows)) if lows[i] < lows[i-1])
        
        hh_ratio = higher_highs / (lookback - 1)
        ll_ratio = lower_lows / (lookback - 1)
        
        if hh_ratio > 0.6:
            return 'uptrend'
        elif ll_ratio > 0.6:
            return 'downtrend'
        else:
            return 'neutral'

    def detect_by_slope(self, data: pd.DataFrame, period: int = 20) -> str:
        """
        Detect trend using price slope.
        
        Returns:
            'uptrend', 'downtrend', or 'neutral'
        """
        if 'close' not in data.columns or len(data) < period:
            return 'neutral'
        
        recent = data['close'].tail(period)
        
        # Calculate linear regression slope
        x = np.arange(len(recent))
        y = recent.values
        
        # Simple slope calculation
        slope = (y[-1] - y[0]) / len(y)
        avg_price = np.mean(y)
        
        # Normalize slope by average price
        normalized_slope = slope / avg_price if avg_price != 0 else 0
        
        threshold = 0.001  # 0.1% per candle
        
        if normalized_slope > threshold:
            return 'uptrend'
        elif normalized_slope < -threshold:
            return 'downtrend'
        else:
            return 'neutral'

    def detect(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Combine multiple detection methods.
        
        Returns:
            Dictionary with regime and confidence
        """
        # Get results from each method
        ema_regime = self.detect_by_ema(data)
        pa_regime = self.detect_by_price_action(data)
        slope_regime = self.detect_by_slope(data)
        
        # Count votes
        regimes = [ema_regime, pa_regime, slope_regime]
        uptrend_votes = regimes.count('uptrend')
        downtrend_votes = regimes.count('downtrend')
        neutral_votes = regimes.count('neutral')
        
        # Determine final regime
        if uptrend_votes >= 2:
            final_regime = 'uptrend'
            confidence = uptrend_votes / 3
        elif downtrend_votes >= 2:
            final_regime = 'downtrend'
            confidence = downtrend_votes / 3
        else:
            final_regime = 'neutral'
            confidence = neutral_votes / 3
        
        return {
            'regime': final_regime,
            'confidence': round(confidence, 2),
            'methods': {
                'ema': ema_regime,
                'price_action': pa_regime,
                'slope': slope_regime
            }
        }

class RangeRegimeDetector:
    """
    Detects range-bound (sideways) market conditions.
    """
    def __init__(self, lookback: int = 50):
        self.lookback = lookback

    def detect_by_price_range(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Detect ranging market by analyzing price range compression.
        
        Returns:
            Dictionary with is_ranging flag and confidence
        """
        if 'high' not in data.columns or 'low' not in data.columns or len(data) < self.lookback:
            return {'is_ranging': False, 'confidence': 0.0}
        
        recent = data.tail(self.lookback)
        
        # Calculate overall range
        overall_high = recent['high'].max()
        overall_low = recent['low'].min()
        overall_range = overall_high - overall_low
        
        if overall_range == 0:
            return {'is_ranging': True, 'confidence': 1.0}
        
        # Calculate how many times price touches upper/lower bounds
        tolerance = overall_range * 0.05  # 5% tolerance
        
        upper_touches = sum(1 for h in recent['high'] if h >= overall_high - tolerance)
        lower_touches = sum(1 for l in recent['low'] if l <= overall_low + tolerance)
        
        # Range-bound if price frequently touches both bounds
        total_touches = upper_touches + lower_touches
        touch_ratio = total_touches / len(recent)
        
        is_ranging = touch_ratio > 0.3  # At least 30% of candles touch bounds
        confidence = min(1.0, touch_ratio / 0.5)  # Normalize to 0-1
        
        return {
            'is_ranging': is_ranging,
            'confidence': round(confidence, 2),
            'upper_bound': overall_high,
            'lower_bound': overall_low,
            'range_size': overall_range
        }

    def detect_by_volatility(self, data: pd.DataFrame, period: int = 20) -> Dict[str, Any]:
        """
        Detect ranging by low volatility (small price movements).
        
        Returns:
            Dictionary with is_ranging flag and confidence
        """
        if 'close' not in data.columns or len(data) < period:
            return {'is_ranging': False, 'confidence': 0.0}
        
        recent = data['close'].tail(period)
        
        # Calculate standard deviation
        std_dev = recent.std()
        mean_price = recent.mean()
        
        if mean_price == 0:
            return {'is_ranging': False, 'confidence': 0.0}
        
        # Coefficient of variation (CV)
        cv = std_dev / mean_price
        
        # Low CV indicates ranging (threshold: 0.02 = 2%)
        threshold = 0.02
        is_ranging = cv < threshold
        confidence = max(0.0, min(1.0, 1.0 - (cv / threshold)))
        
        return {
            'is_ranging': is_ranging,
            'confidence': round(confidence, 2),
            'volatility': round(cv, 4)
        }

    def detect(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Combine multiple detection methods.
        
        Returns:
            Dictionary with regime and confidence
        """
        price_range_result = self.detect_by_price_range(data)
        volatility_result = self.detect_by_volatility(data)
        
        # Combine results
        is_ranging_votes = sum([
            price_range_result['is_ranging'],
            volatility_result['is_ranging']
        ])
        
        avg_confidence = (price_range_result['confidence'] + volatility_result['confidence']) / 2
        
        is_ranging = is_ranging_votes >= 1  # At least one method agrees
        
        return {
            'regime': 'ranging' if is_ranging else 'trending',
            'confidence': round(avg_confidence, 2),
            'methods': {
                'price_range': price_range_result,
                'volatility': volatility_result
            }
        }

class VolatilityRegimeDetector:
    """
    Detects volatility regime using ATR and other volatility measures.
    """
    def __init__(self, atr_period: int = 14, lookback: int = 50):
        self.atr_period = atr_period
        self.lookback = lookback

    def calculate_atr(self, data: pd.DataFrame) -> pd.Series:
        """Calculate Average True Range."""
        if not all(col in data.columns for col in ['high', 'low', 'close']):
            return pd.Series()
        
        high = data['high']
        low = data['low']
        close = data['close']
        
        # True Range
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        
        # ATR (simple moving average of TR)
        atr = tr.rolling(window=self.atr_period).mean()
        
        return atr

    def detect_by_atr(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Detect volatility regime using ATR.
        
        Returns:
            Dictionary with regime and confidence
        """
        if len(data) < self.atr_period + self.lookback:
            return {'regime': 'normal', 'confidence': 0.0}
        
        atr = self.calculate_atr(data)
        
        if atr.empty or len(atr) < self.lookback:
            return {'regime': 'normal', 'confidence': 0.0}
        
        # Get recent ATR values
        recent_atr = atr.tail(self.lookback)
        current_atr = atr.iloc[-1]
        
        # Calculate percentile
        percentile = (recent_atr < current_atr).sum() / len(recent_atr)
        
        # Classify
        if percentile > 0.8:
            regime = 'high_volatility'
            confidence = (percentile - 0.8) / 0.2
        elif percentile < 0.2:
            regime = 'low_volatility'
            confidence = (0.2 - percentile) / 0.2
        else:
            regime = 'normal'
            confidence = 1.0 - abs(percentile - 0.5) / 0.5
        
        return {
            'regime': regime,
            'confidence': round(confidence, 2),
            'atr_value': round(current_atr, 4),
            'atr_percentile': round(percentile, 2)
        }

    def detect_by_price_swings(self, data: pd.DataFrame, period: int = 20) -> Dict[str, Any]:
        """
        Detect volatility by analyzing price swing magnitude.
        
        Returns:
            Dictionary with regime and confidence
        """
        if 'high' not in data.columns or 'low' not in data.columns or len(data) < period:
            return {'regime': 'normal', 'confidence': 0.0}
        
        recent = data.tail(period)
        
        # Calculate average swing size
        swings = recent['high'] - recent['low']
        avg_swing = swings.mean()
        current_swing = swings.iloc[-1]
        
        # Compare current to average
        if avg_swing == 0:
            return {'regime': 'normal', 'confidence': 0.5}
        
        ratio = current_swing / avg_swing
        
        if ratio > 1.5:
            regime = 'high_volatility'
            confidence = min(1.0, (ratio - 1.5) / 0.5)
        elif ratio < 0.5:
            regime = 'low_volatility'
            confidence = min(1.0, (0.5 - ratio) / 0.5)
        else:
            regime = 'normal'
            confidence = 1.0 - abs(ratio - 1.0)
        
        return {
            'regime': regime,
            'confidence': round(confidence, 2),
            'swing_ratio': round(ratio, 2)
        }

    def detect(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Combine multiple volatility detection methods.
        
        Returns:
            Dictionary with regime and confidence
        """
        atr_result = self.detect_by_atr(data)
        swing_result = self.detect_by_price_swings(data)
        
        # Vote on regime
        regimes = [atr_result['regime'], swing_result['regime']]
        
        # Count votes
        high_vol_votes = regimes.count('high_volatility')
        low_vol_votes = regimes.count('low_volatility')
        normal_votes = regimes.count('normal')
        
        # Determine final regime
        if high_vol_votes >= 1:
            final_regime = 'high_volatility'
        elif low_vol_votes >= 1:
            final_regime = 'low_volatility'
        else:
            final_regime = 'normal'
        
        # Average confidence
        avg_confidence = (atr_result['confidence'] + swing_result['confidence']) / 2
        
        return {
            'regime': final_regime,
            'confidence': round(avg_confidence, 2),
            'methods': {
                'atr': atr_result,
                'price_swings': swing_result
            }
        }

class RegimeEngine:
    """
    Combines all regime detectors with weighted consensus.
    """
    def __init__(self):
        self.trend_detector = TrendRegimeDetector()
        self.range_detector = RangeRegimeDetector()
        self.volatility_detector = VolatilityRegimeDetector()
        self.history = []

    def detect_regime(self, data: pd.DataFrame, weights: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        Detect market regime using all detectors.
        
        Args:
            data: OHLCV DataFrame
            weights: Optional weights for each detector {'trend': 0.4, 'range': 0.3, 'volatility': 0.3}
            
        Returns:
            Dictionary with combined regime analysis
        """
        # Default weights
        if weights is None:
            weights = {
                'trend': 0.5,
                'range': 0.3,
                'volatility': 0.2
            }
        
        # Get results from each detector
        trend_result = self.trend_detector.detect(data)
        range_result = self.range_detector.detect(data)
        volatility_result = self.volatility_detector.detect(data)
        
        # Calculate overall confidence
        weighted_confidence = (
            trend_result['confidence'] * weights['trend'] +
            range_result['confidence'] * weights['range'] +
            volatility_result['confidence'] * weights['volatility']
        )
        
        # Determine primary regime
        trend_regime = trend_result['regime']
        is_ranging = range_result['regime'] == 'ranging'
        volatility_regime = volatility_result['regime']
        
        # Combine into final regime classification
        if is_ranging:
            primary_regime = 'ranging'
        else:
            primary_regime = trend_regime
        
        # Create regime descriptor
        regime_descriptor = f"{primary_regime}_{volatility_regime}"
        
        result = {
            'primary_regime': primary_regime,
            'trend': trend_regime,
            'is_ranging': is_ranging,
            'volatility': volatility_regime,
            'regime_descriptor': regime_descriptor,
            'confidence': round(weighted_confidence, 2),
            'details': {
                'trend': trend_result,
                'range': range_result,
                'volatility': volatility_result
            },
            'weights': weights
        }
        
        # Store in history
        self.history.append(result)
        
        return result

    def get_regime_summary(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Get a concise regime summary for decision making.
        
        Returns:
            Simplified regime information
        """
        regime = self.detect_regime(data)
        
        return {
            'regime': regime['primary_regime'],
            'volatility': regime['volatility'],
            'confidence': regime['confidence'],
            'is_ranging': regime['is_ranging'],
            'descriptor': regime['regime_descriptor']
        }

    def get_history(self, n: int = 10) -> list:
        """
        Get recent regime history.
        
        Args:
            n: Number of recent entries to return
            
        Returns:
            List of recent regime detections
        """
        return self.history[-n:] if self.history else []

    def clear_history(self):
        """Clear regime history."""
        self.history = []

    def export_to_json(self, data: pd.DataFrame) -> str:
        """
        Export current regime analysis to JSON string.
        
        Returns:
            JSON string with regime analysis
        """
        import json
        
        regime = self.detect_regime(data)
        
        # Create exportable dict (remove non-serializable objects)
        export_data = {
            'primary_regime': regime['primary_regime'],
            'trend': regime['trend'],
            'is_ranging': regime['is_ranging'],
            'volatility': regime['volatility'],
            'regime_descriptor': regime['regime_descriptor'],
            'confidence': regime['confidence'],
            'weights': regime['weights']
        }
        
        return json.dumps(export_data, indent=2)

    def save_history_to_file(self, filepath: str):
        """
        Save regime history to JSON file.
        
        Args:
            filepath: Path to save the history
        """
        import json
        
        # Prepare history for export (remove complex nested objects)
        export_history = []
        for entry in self.history:
            export_entry = {
                'primary_regime': entry['primary_regime'],
                'trend': entry['trend'],
                'is_ranging': entry['is_ranging'],
                'volatility': entry['volatility'],
                'confidence': entry['confidence'],
                'regime_descriptor': entry['regime_descriptor']
            }
            export_history.append(export_entry)
        
        with open(filepath, 'w') as f:
            json.dump(export_history, f, indent=2)
        
        logger.info(f"Saved {len(export_history)} regime entries to {filepath}")
