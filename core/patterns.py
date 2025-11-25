from abc import ABC, abstractmethod
import pandas as pd
from typing import List, Dict, Any
import logging

logger = logging.getLogger("Antigravity.Patterns")

class PatternDetector(ABC):
    """
    Abstract base class for candlestick pattern detectors.
    """
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Scans the DataFrame for the pattern.
        
        Args:
            data: Input DataFrame with OHLCV data.
            
        Returns:
            List of dictionaries, each representing a detected pattern instance.
            Example: [{'timestamp': 123456789, 'pattern': 'Doji', 'confidence': 1.0, 'side': 'bullish'}]
        """
        pass

class Doji(PatternDetector):
    """
    Doji pattern: Small body with long wicks (indecision).
    """
    def __init__(self, body_ratio: float = 0.1):
        super().__init__("Doji")
        self.body_ratio = body_ratio

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for Doji detection.")
            return []

        body = (data['close'] - data['open']).abs()
        total_range = data['high'] - data['low']
        
        # Avoid division by zero
        mask = (total_range > 0) & ((body / total_range) < self.body_ratio)
        
        detected = data[mask].copy()
        if detected.empty:
            return []
            
        detected['pattern'] = self.name
        detected['confidence'] = 1.0 - (body[mask] / total_range[mask])
        detected['side'] = 'neutral'
        
        return detected[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records')

class Hammer(PatternDetector):
    """
    Hammer pattern: Small body at top, long lower wick (bullish reversal).
    """
    def __init__(self, wick_ratio: float = 2.0):
        super().__init__("Hammer")
        self.wick_ratio = wick_ratio

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for Hammer detection.")
            return []

        body = (data['close'] - data['open']).abs()
        lower_wick = data[['open', 'close']].min(axis=1) - data['low']
        upper_wick = data['high'] - data[['open', 'close']].max(axis=1)
        
        # Conditions: Long lower wick, small upper wick
        mask = (body > 0) & \
               (lower_wick >= self.wick_ratio * body) & \
               (upper_wick <= body)
               
        detected = data[mask].copy()
        if detected.empty:
            return []
            
        detected['pattern'] = self.name
        # confidence = min(1.0, lower_wick / (ratio * body))
        # Vectorized min(1.0, ...)
        conf = lower_wick[mask] / (self.wick_ratio * body[mask])
        detected['confidence'] = conf.clip(upper=1.0)
        detected['side'] = 'bullish'
        
        return detected[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records')

class Pinbar(PatternDetector):
    """
    Pinbar pattern: Long wick (rejection), small body.
    """
    def __init__(self, wick_ratio: float = 0.66):
        super().__init__("Pinbar")
        self.wick_ratio = wick_ratio

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for Pinbar detection.")
            return []

        total_range = data['high'] - data['low']
        lower_wick = data[['open', 'close']].min(axis=1) - data['low']
        upper_wick = data['high'] - data[['open', 'close']].max(axis=1)
        
        # Bullish Pinbar
        bull_mask = (total_range > 0) & (lower_wick >= self.wick_ratio * total_range)
        
        # Bearish Pinbar
        bear_mask = (total_range > 0) & (upper_wick >= self.wick_ratio * total_range)
        
        results = []
        
        # Process Bullish
        bullish = data[bull_mask].copy()
        if not bullish.empty:
            bullish['pattern'] = self.name
            bullish['confidence'] = (lower_wick[bull_mask] / total_range[bull_mask]).clip(upper=1.0)
            bullish['side'] = 'bullish'
            results.extend(bullish[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records'))
            
        # Process Bearish
        bearish = data[bear_mask].copy()
        if not bearish.empty:
            bearish['pattern'] = self.name
            bearish['confidence'] = (upper_wick[bear_mask] / total_range[bear_mask]).clip(upper=1.0)
            bearish['side'] = 'bearish'
            results.extend(bearish[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records'))
            
        return results

class Engulfing(PatternDetector):
    """
    Engulfing pattern: Current candle body engulfs previous candle body.
    """
    def __init__(self):
        super().__init__("Engulfing")

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for Engulfing detection.")
            return []

        # Previous candle
        prev_open = data['open'].shift(1)
        prev_close = data['close'].shift(1)
        prev_body_top = prev_open.combine(prev_close, max)
        prev_body_bottom = prev_open.combine(prev_close, min)
        
        # Current candle
        curr_open = data['open']
        curr_close = data['close']
        curr_body_top = curr_open.combine(curr_close, max)
        curr_body_bottom = curr_open.combine(curr_close, min)
        
        # Bullish Engulfing
        # Prev red, Curr green, Engulfs
        bull_mask = (prev_close < prev_open) & \
                    (curr_close > curr_open) & \
                    (curr_body_bottom < prev_body_bottom) & \
                    (curr_body_top > prev_body_top)
                    
        # Bearish Engulfing
        # Prev green, Curr red, Engulfs
        bear_mask = (prev_close > prev_open) & \
                    (curr_close < curr_open) & \
                    (curr_body_bottom < prev_body_bottom) & \
                    (curr_body_top > prev_body_top)
                    
        results = []
        
        bullish = data[bull_mask].copy()
        if not bullish.empty:
            bullish['pattern'] = self.name
            bullish['confidence'] = 1.0
            bullish['side'] = 'bullish'
            results.extend(bullish[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records'))
            
        bearish = data[bear_mask].copy()
        if not bearish.empty:
            bearish['pattern'] = self.name
            bearish['confidence'] = 1.0
            bearish['side'] = 'bearish'
            results.extend(bearish[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records'))
            
        return results

class TweezerTop(PatternDetector):
    """
    Tweezer Top: Two consecutive candles with similar highs (bearish reversal).
    """
    def __init__(self, tolerance: float = 0.002):
        super().__init__("TweezerTop")
        self.tolerance = tolerance

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for TweezerTop detection.")
            return []

        prev_high = data['high'].shift(1)
        curr_high = data['high']
        
        high_diff = (curr_high - prev_high).abs()
        avg_high = (curr_high + prev_high) / 2
        
        mask = (avg_high > 0) & ((high_diff / avg_high) < self.tolerance)
        
        detected = data[mask].copy()
        if detected.empty:
            return []
            
        detected['pattern'] = self.name
        
        # Calculate confidence
        # Need to align vectors for calculation
        hd = high_diff[mask]
        ah = avg_high[mask]
        
        conf = 1.0 - (hd / ah)
        
        # Boost if current is bearish
        is_bearish = detected['close'] < detected['open']
        conf = conf * (1.0 + (is_bearish * 0.2)) # Boost by 20% if bearish
        
        detected['confidence'] = conf.clip(upper=1.0)
        detected['side'] = 'bearish'
        
        return detected[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records')

class TweezerBottom(PatternDetector):
    """
    Tweezer Bottom: Two consecutive candles with similar lows (bullish reversal).
    """
    def __init__(self, tolerance: float = 0.002):
        super().__init__("TweezerBottom")
        self.tolerance = tolerance

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for TweezerBottom detection.")
            return []

        prev_low = data['low'].shift(1)
        curr_low = data['low']
        
        low_diff = (curr_low - prev_low).abs()
        avg_low = (curr_low + prev_low) / 2
        
        mask = (avg_low > 0) & ((low_diff / avg_low) < self.tolerance)
        
        detected = data[mask].copy()
        if detected.empty:
            return []
            
        detected['pattern'] = self.name
        
        # Calculate confidence
        ld = low_diff[mask]
        al = avg_low[mask]
        
        conf = 1.0 - (ld / al)
        
        # Boost if current is bullish
        is_bullish = detected['close'] > detected['open']
        conf = conf * (1.0 + (is_bullish * 0.2))
        
        detected['confidence'] = conf.clip(upper=1.0)
        detected['side'] = 'bullish'
        
        return detected[['timestamp', 'pattern', 'confidence', 'side']].to_dict('records')

class MarketStructure:
    """
    Analyzes market structure: swing points, HH/HL/LH/LL patterns.
    """
    def __init__(self, lookback: int = 2):
        self.lookback = lookback
        self.swing_highs = []
        self.swing_lows = []

    def find_swing_highs(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identifies swing highs (local maxima).
        """
        swings = []
        
        if 'high' not in data.columns or 'timestamp' not in data.columns:
            logger.error("Missing required columns for swing high detection.")
            return swings
            
        for i in range(self.lookback, len(data) - self.lookback):
            current_high = data.iloc[i]['high']
            
            # Check if current is higher than lookback bars on both sides
            is_swing = True
            for j in range(1, self.lookback + 1):
                if (data.iloc[i - j]['high'] >= current_high or 
                    data.iloc[i + j]['high'] >= current_high):
                    is_swing = False
                    break
                    
            if is_swing:
                swings.append({
                    'timestamp': data.iloc[i]['timestamp'],
                    'index': i,
                    'price': current_high,
                    'type': 'swing_high'
                })
        
        self.swing_highs = swings
        return swings

    def find_swing_lows(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Identifies swing lows (local minima).
        """
        swings = []
        
        if 'low' not in data.columns or 'timestamp' not in data.columns:
            logger.error("Missing required columns for swing low detection.")
            return swings
            
        for i in range(self.lookback, len(data) - self.lookback):
            current_low = data.iloc[i]['low']
            
            # Check if current is lower than lookback bars on both sides
            is_swing = True
            for j in range(1, self.lookback + 1):
                if (data.iloc[i - j]['low'] <= current_low or 
                    data.iloc[i + j]['low'] <= current_low):
                    is_swing = False
                    break
                    
            if is_swing:
                swings.append({
                    'timestamp': data.iloc[i]['timestamp'],
                    'index': i,
                    'price': current_low,
                    'type': 'swing_low'
                })
        
        self.swing_lows = swings
        return swings

    def classify_structure(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Classifies market structure as HH, HL, LH, LL.
        Returns list of structure changes.
        """
        self.find_swing_highs(data)
        self.find_swing_lows(data)
        
        structures = []
        
        # Classify swing highs
        for i in range(1, len(self.swing_highs)):
            prev_high = self.swing_highs[i - 1]['price']
            curr_high = self.swing_highs[i]['price']
            
            if curr_high > prev_high:
                structures.append({
                    'timestamp': self.swing_highs[i]['timestamp'],
                    'type': 'HH',  # Higher High
                    'price': curr_high,
                    'prev_price': prev_high
                })
            else:
                structures.append({
                    'timestamp': self.swing_highs[i]['timestamp'],
                    'type': 'LH',  # Lower High
                    'price': curr_high,
                    'prev_price': prev_high
                })
        
        # Classify swing lows
        for i in range(1, len(self.swing_lows)):
            prev_low = self.swing_lows[i - 1]['price']
            curr_low = self.swing_lows[i]['price']
            
            if curr_low > prev_low:
                structures.append({
                    'timestamp': self.swing_lows[i]['timestamp'],
                    'type': 'HL',  # Higher Low
                    'price': curr_low,
                    'prev_price': prev_low
                })
            else:
                structures.append({
                    'timestamp': self.swing_lows[i]['timestamp'],
                    'type': 'LL',  # Lower Low
                    'price': curr_low,
                    'prev_price': prev_low
                })
        
        # Sort by timestamp
        structures.sort(key=lambda x: x['timestamp'])
        
        return structures

    def detect_trend(self, data: pd.DataFrame) -> str:
        """
        Detects overall trend based on structure.
        Returns: 'uptrend', 'downtrend', or 'ranging'.
        """
        structures = self.classify_structure(data)
        
        if len(structures) < 2:
            return 'ranging'
        
        # Count recent structures (last 4)
        recent = structures[-4:] if len(structures) >= 4 else structures
        
        hh_count = sum(1 for s in recent if s['type'] == 'HH')
        hl_count = sum(1 for s in recent if s['type'] == 'HL')
        lh_count = sum(1 for s in recent if s['type'] == 'LH')
        ll_count = sum(1 for s in recent if s['type'] == 'LL')
        
        # Uptrend: more HH and HL
        if hh_count + hl_count > lh_count + ll_count:
            return 'uptrend'
        # Downtrend: more LH and LL
        elif lh_count + ll_count > hh_count + hl_count:
            return 'downtrend'
        else:
            return 'ranging'

    def detect_bos(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Detects Break of Structure (BOS).
        Returns list of BOS events.
        """
        self.find_swing_highs(data)
        self.find_swing_lows(data)
        
        bos_events = []
        
        if 'high' not in data.columns or 'low' not in data.columns or 'timestamp' not in data.columns:
            logger.error("Missing required columns for BOS detection.")
            return bos_events
        
        # Check for bullish BOS (price breaks above previous swing high)
        for swing in self.swing_highs:
            swing_idx = swing['index']
            swing_price = swing['price']
            
            # Look for candles after this swing
            for i in range(swing_idx + 1, len(data)):
                if data.iloc[i]['high'] > swing_price:
                    bos_events.append({
                        'timestamp': data.iloc[i]['timestamp'],
                        'type': 'bullish_bos',
                        'price': swing_price,
                        'break_price': data.iloc[i]['high']
                    })
                    break  # Only first break counts
        
        # Check for bearish BOS (price breaks below previous swing low)
        for swing in self.swing_lows:
            swing_idx = swing['index']
            swing_price = swing['price']
            
            # Look for candles after this swing
            for i in range(swing_idx + 1, len(data)):
                if data.iloc[i]['low'] < swing_price:
                    bos_events.append({
                        'timestamp': data.iloc[i]['timestamp'],
                        'type': 'bearish_bos',
                        'price': swing_price,
                        'break_price': data.iloc[i]['low']
                    })
                    break  # Only first break counts
        
        # Sort by timestamp
        bos_events.sort(key=lambda x: x['timestamp'])
        
        return bos_events

    def detect_liquidity_sweep(self, data: pd.DataFrame, tolerance: float = 0.001, lookahead: int = 10) -> List[Dict[str, Any]]:
        """
        Detects liquidity sweeps (stop hunts).
        Price wicks beyond swing point but closes back inside.
        
        Args:
            data: OHLCV DataFrame
            tolerance: Percentage tolerance for the sweep
            lookahead: Number of candles after swing point to check for sweep
        """
        self.find_swing_highs(data)
        self.find_swing_lows(data)
        
        sweeps = []
        
        if not all(col in data.columns for col in ['open', 'high', 'low', 'close', 'timestamp']):
            logger.error("Missing required columns for liquidity sweep detection.")
            return sweeps
        
        # Check for bullish sweep (wick below swing low, close above)
        for swing in self.swing_lows:
            swing_idx = swing['index']
            swing_price = swing['price']
            
            # Look for candles after this swing
            for i in range(swing_idx + 1, min(swing_idx + lookahead, len(data))):  # Check next 'lookahead' candles
                candle = data.iloc[i]
                
                # Wick goes below swing low
                if candle['low'] < swing_price * (1 - tolerance):
                    # But closes above swing low
                    if candle['close'] > swing_price:
                        sweeps.append({
                            'timestamp': candle['timestamp'],
                            'type': 'bullish_sweep',
                            'swing_price': swing_price,
                            'sweep_low': candle['low'],
                            'close': candle['close']
                        })
                        break
        
        # Check for bearish sweep (wick above swing high, close below)
        for swing in self.swing_highs:
            swing_idx = swing['index']
            swing_price = swing['price']
            
            # Look for candles after this swing
            for i in range(swing_idx + 1, min(swing_idx + lookahead, len(data))):
                candle = data.iloc[i]
                
                # Wick goes above swing high
                if candle['high'] > swing_price * (1 + tolerance):
                    # But closes below swing high
                    if candle['close'] < swing_price:
                        sweeps.append({
                            'timestamp': candle['timestamp'],
                            'type': 'bearish_sweep',
                            'swing_price': swing_price,
                            'sweep_high': candle['high'],
                            'close': candle['close']
                        })
                        break
        
        # Sort by timestamp
        sweeps.sort(key=lambda x: x['timestamp'])
        
        return sweeps

class Orderblock(PatternDetector):
    """
    Orderblock: Last opposing candle before strong move (institutional entry zone).
    """
    def __init__(self, strength_threshold: float = 0.02):
        super().__init__("Orderblock")
        self.strength_threshold = strength_threshold

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        results = []
        
        if not all(col in data.columns for col in ['timestamp', 'open', 'high', 'low', 'close']):
            logger.error("Missing required columns for Orderblock detection.")
            return results
            
        for i in range(2, len(data)):
            prev_prev = data.iloc[i-2]
            prev = data.iloc[i-1]
            curr = data.iloc[i]
            
            # Bullish OB: Last down candle before strong up move
            if (prev['close'] < prev['open'] and  # Previous is bearish
                curr['close'] > curr['open'] and  # Current is bullish
                (curr['close'] - curr['open']) / curr['open'] > self.strength_threshold):  # Strong move
                results.append({
                    'timestamp': prev['timestamp'],
                    'pattern': self.name,
                    'type': 'bullish_ob',
                    'high': prev['high'],
                    'low': prev['low'],
                    'confidence': min(1.0, (curr['close'] - curr['open']) / curr['open'] / self.strength_threshold)
                })
            
            # Bearish OB: Last up candle before strong down move
            elif (prev['close'] > prev['open'] and  # Previous is bullish
                  curr['close'] < curr['open'] and  # Current is bearish
                  (curr['open'] - curr['close']) / curr['open'] > self.strength_threshold):  # Strong move
                results.append({
                    'timestamp': prev['timestamp'],
                    'pattern': self.name,
                    'type': 'bearish_ob',
                    'high': prev['high'],
                    'low': prev['low'],
                    'confidence': min(1.0, (curr['open'] - curr['close']) / curr['open'] / self.strength_threshold)
                })
        
        return results

class FairValueGap(PatternDetector):
    """
    Fair Value Gap (FVG): Imbalance/gap between candle wicks.
    """
    def __init__(self):
        super().__init__("FVG")

    def detect(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        results = []
        
        if not all(col in data.columns for col in ['timestamp', 'high', 'low']):
            logger.error("Missing required columns for FVG detection.")
            return results
            
        for i in range(1, len(data) - 1):
            prev = data.iloc[i-1]
            curr = data.iloc[i]
            next_candle = data.iloc[i+1]
            
            # Bullish FVG: Gap up (prev high < next low)
            if prev['high'] < next_candle['low']:
                gap_size = next_candle['low'] - prev['high']
                results.append({
                    'timestamp': curr['timestamp'],
                    'pattern': self.name,
                    'type': 'bullish_fvg',
                    'gap_high': next_candle['low'],
                    'gap_low': prev['high'],
                    'gap_size': gap_size,
                    'confidence': 1.0
                })
            
            # Bearish FVG: Gap down (prev low > next high)
            elif prev['low'] > next_candle['high']:
                gap_size = prev['low'] - next_candle['high']
                results.append({
                    'timestamp': curr['timestamp'],
                    'pattern': self.name,
                    'type': 'bearish_fvg',
                    'gap_high': prev['low'],
                    'gap_low': next_candle['high'],
                    'gap_size': gap_size,
                    'confidence': 1.0
                })
        
        return results

class PatternManager:
    """
    Manages pattern detection, scoring, and export.
    """
    def __init__(self):
        self.detectors: Dict[str, PatternDetector] = {}
        self.detected_patterns: List[Dict[str, Any]] = []

    def add_detector(self, name: str, detector: PatternDetector):
        """Register a pattern detector."""
        self.detectors[name] = detector

    def detect_all(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Run all registered detectors and collect results.
        """
        all_patterns = []
        
        for name, detector in self.detectors.items():
            try:
                patterns = detector.detect(data)
                # Add detector name to each pattern
                for pattern in patterns:
                    pattern['detector'] = name
                all_patterns.extend(patterns)
            except Exception as e:
                logger.error(f"Error detecting patterns with {name}: {e}")
        
        self.detected_patterns = all_patterns
        return all_patterns

    def score_patterns(self, regime: str = 'neutral') -> List[Dict[str, Any]]:
        """
        Score patterns based on confidence and market regime.
        
        Args:
            regime: Current market regime ('uptrend', 'downtrend', 'ranging')
            
        Returns:
            Scored patterns sorted by score (highest first)
        """
        scored = []
        
        for pattern in self.detected_patterns:
            base_confidence = pattern.get('confidence', 0.5)
            pattern_type = pattern.get('type', '')
            side = pattern.get('side', 'neutral')
            
            # Regime bonus
            regime_bonus = 0.0
            if regime == 'uptrend' and side == 'bullish':
                regime_bonus = 0.2
            elif regime == 'downtrend' and side == 'bearish':
                regime_bonus = 0.2
            elif regime == 'ranging' and side == 'neutral':
                regime_bonus = 0.1
            
            # Pattern type weights (some patterns are more reliable)
            pattern_weight = 1.0
            if 'engulfing' in pattern_type.lower():
                pattern_weight = 1.2
            elif 'fvg' in pattern_type.lower() or 'bos' in pattern_type.lower():
                pattern_weight = 1.3
            elif 'doji' in pattern_type.lower():
                pattern_weight = 0.8
            
            # Calculate final score (0-100)
            score = min(100, (base_confidence + regime_bonus) * pattern_weight * 100)
            
            pattern_copy = pattern.copy()
            pattern_copy['score'] = round(score, 2)
            scored.append(pattern_copy)
        
        # Sort by score descending
        scored.sort(key=lambda x: x['score'], reverse=True)
        
        return scored

    def export_to_dict(self, regime: str = 'neutral') -> Dict[str, Any]:
        """
        Export patterns as dictionary for JSON serialization.
        """
        scored_patterns = self.score_patterns(regime)
        
        return {
            'total_patterns': len(scored_patterns),
            'regime': regime,
            'patterns': scored_patterns,
            'top_pattern': scored_patterns[0] if scored_patterns else None,
            'bullish_count': sum(1 for p in scored_patterns if p.get('side') == 'bullish'),
            'bearish_count': sum(1 for p in scored_patterns if p.get('side') == 'bearish'),
            'neutral_count': sum(1 for p in scored_patterns if p.get('side') == 'neutral')
        }

    def get_top_patterns(self, n: int = 5, regime: str = 'neutral') -> List[Dict[str, Any]]:
        """
        Get top N patterns by score.
        """
        scored = self.score_patterns(regime)
        return scored[:n]
