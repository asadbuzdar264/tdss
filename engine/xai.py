from typing import Dict, Any, List
import logging

logger = logging.getLogger("Antigravity.XAI")

class XAIEngine:
    """
    Generates human-readable explanations for trading signals (Explainable AI).
    """
    def __init__(self):
        pass

    def generate_explanation(self, fusion_summary: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate a human-readable explanation for the fusion summary.
        
        Args:
            fusion_summary: The dictionary returned by FusionEngine.get_fusion_summary
            
        Returns:
            Dictionary with 'headline', 'context', 'drivers', 'risks'
        """
        final_score = fusion_summary.get('final_score', 50.0)
        regime = fusion_summary.get('regime', {})
        signals = fusion_summary.get('signals', {})
        analysis = fusion_summary.get('analysis', {})
        
        # 1. Headline
        sentiment = "Neutral"
        if final_score >= 75: sentiment = "Strong Buy"
        elif final_score >= 60: sentiment = "Buy"
        elif final_score <= 25: sentiment = "Strong Sell"
        elif final_score <= 40: sentiment = "Sell"
        
        primary_regime = regime.get('primary_regime', 'neutral').replace('_', ' ').title()
        headline = f"{sentiment} signal detected in {primary_regime} market."
        
        # 2. Context
        volatility = regime.get('volatility', 'normal').replace('_', ' ')
        confidence = regime.get('confidence', 0.0)
        context = f"Market is in a {primary_regime} ({confidence*100:.0f}% confidence) with {volatility} volatility."
        
        if analysis.get('no_trade_zone'):
            headline = "NO TRADE: Market conditions unfavorable."
            context += " Trading halted due to low confidence or dead market."
            
        # 3. Key Drivers
        drivers = []
        
        # Indicators
        ind_scores = signals.get('indicators', {})
        for name, score in ind_scores.items():
            if abs(score) > 0.5:
                direction = "Bullish" if score > 0 else "Bearish"
                drivers.append(f"{name.upper()} is {direction}")
                
        # Patterns
        patterns = signals.get('patterns', [])
        for pat in patterns:
            p_name = pat.get('name', '').replace('_', ' ').title()
            p_type = pat.get('type', '').title()
            drivers.append(f"{p_type} {p_name} pattern detected")
            
        # Limit to top 3 drivers (simple logic for now, could sort by weight later)
        drivers_text = ", ".join(drivers[:3]) if drivers else "No strong drivers."
        
        # 4. Risks / Conflicts
        risks = []
        if analysis.get('conflict_penalty_applied'):
            risks.append("Conflict detected between indicators and patterns.")
            
        higher_tf = fusion_summary.get('multi_timeframe', {}).get('higher_tf_scores', {})
        if higher_tf:
            avg_higher = sum(higher_tf.values()) / len(higher_tf)
            if (final_score > 60 and avg_higher < 50) or (final_score < 40 and avg_higher > 50):
                risks.append("Signal diverges from higher timeframe trend.")
                
        risks_text = " ".join(risks) if risks else "No major risks detected."
        
        
        return {
            "headline": headline,
            "context": context,
            "drivers": drivers_text,
            "risks": risks_text
        }

    def calculate_feature_importance(self, fusion_summary: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate the relative importance of each feature in the final decision.
        
        Args:
            fusion_summary: The dictionary returned by FusionEngine.get_fusion_summary
            
        Returns:
            Dictionary mapping feature names to their percentage contribution (-1.0 to 1.0)
        """
        signals = fusion_summary.get('signals', {})
        weights = fusion_summary.get('weights', {})
        
        importance = {}
        total_weight = 0.0
        
        # Indicators
        ind_scores = signals.get('indicators', {})
        ind_weights = weights.get('indicators', {})
        
        # Note: Fusion engine weights indicators at 70% and patterns at 30% (roughly)
        # We need to normalize this to show true impact
        
        for name, score in ind_scores.items():
            weight = ind_weights.get(name, 0.0)
            # Contribution = Score (-1 to 1) * Weight * GroupWeight (0.7)
            contrib = score * weight * 0.7
            importance[f"ind_{name}"] = round(contrib, 3)
            
        # Patterns
        pat_scores = signals.get('patterns', [])
        # Pattern weights are internal to the fusion engine's list processing
        # We'll reconstruct it from the summary
        
        for pat in pat_scores:
            name = pat.get('name', '')
            score = pat.get('score', 0.0)
            weight = pat.get('weight', 0.0)
            
            # Contribution = Score * Weight * GroupWeight (0.3)
            # Note: Pattern weights in fusion engine sum to 1.0 across all POTENTIAL patterns?
            # No, they are individual weights. The fusion engine sums them up.
            # For XAI, we just want to show the impact of *detected* patterns.
            
            contrib = score * weight * 0.3
            importance[f"pat_{name}"] = round(contrib, 3)
            
        return importance

    def generate_counterfactuals(self, fusion_summary: Dict[str, Any]) -> List[str]:
        """
        Generate 'What if' scenarios to explain how the signal could change.
        
        Args:
            fusion_summary: The dictionary returned by FusionEngine.get_fusion_summary
            
        Returns:
            List of counterfactual statements
        """
        final_score = fusion_summary.get('final_score', 50.0)
        signals = fusion_summary.get('signals', {})
        indicators = signals.get('indicators', {})
        
        counterfactuals = []
        
        # Scenario 1: If score is Neutral (40-60), what is needed for a Buy (>60)?
        if 40 <= final_score <= 60:
            # Check RSI
            rsi_score = indicators.get('rsi', 0)
            if rsi_score >= 0: # Not oversold
                counterfactuals.append("If RSI drops below 30 (Oversold), signal could shift to Buy.")
            
            # Check Trend (EMA)
            ema_score = indicators.get('ema', 0)
            if ema_score <= 0:
                counterfactuals.append("If Price breaks above EMA, trend confirmation would support a Buy.")
                
            # Check Patterns
            if not signals.get('patterns'):
                counterfactuals.append("A strong reversal pattern (e.g., Engulfing, Hammer) is needed for confirmation.")
                
        # Scenario 2: If score is Sell (<40), what would make it Neutral?
        elif final_score < 40:
            # Check what's driving it down
            if indicators.get('rsi', 0) == -1:
                counterfactuals.append("If RSI cools off (drops below 70), selling pressure might decrease.")
            if indicators.get('ema', 0) == -1:
                counterfactuals.append("Price reclaiming the EMA would neutralize the bearish trend.")
                
        # Scenario 3: If score is Buy (>60), what would make it Strong Buy (>75)?
        elif final_score > 60 and final_score < 75:
            # Check for missing confirmations
            if indicators.get('volume', 0) <= 0:
                counterfactuals.append("Higher volume accompanying the move would increase confidence to Strong Buy.")
            if not signals.get('patterns'):
                counterfactuals.append("A bullish continuation pattern would strengthen the signal.")
                
        return counterfactuals

    def calculate_signal_reliability(self, fusion_summary: Dict[str, Any]) -> float:
        """
        Calculate a reliability score (0-100) for the signal.
        High reliability means the data is clean, regime is clear, and signals align.
        
        Args:
            fusion_summary: The dictionary returned by FusionEngine.get_fusion_summary
            
        Returns:
            Reliability score (0-100)
        """
        base_score = 100.0
        regime = fusion_summary.get('regime', {})
        analysis = fusion_summary.get('analysis', {})
        signals = fusion_summary.get('signals', {})
        
        # 1. Regime Confidence Penalty
        confidence = regime.get('confidence', 0.0)
        if confidence < 0.5:
            base_score -= 20.0
        elif confidence < 0.7:
            base_score -= 10.0
            
        # 2. Volatility Penalty (High volatility reduces reliability of standard indicators)
        volatility = regime.get('volatility', 'normal')
        if volatility == 'high_volatility':
            base_score -= 15.0
            
        # 3. Conflict Penalty
        if analysis.get('conflict_penalty_applied'):
            base_score -= 20.0
            
        # 4. Missing Data/Indicators Penalty
        indicators = signals.get('indicators', {})
        # Check if key indicators are 0.0 (neutral/missing often looks same, but if all are 0 it's suspicious)
        non_zero_inds = sum(1 for v in indicators.values() if v != 0)
        if non_zero_inds < 2:
            base_score -= 15.0
            
        return max(0.0, min(100.0, base_score))

    def generate_risk_warnings(self, fusion_summary: Dict[str, Any]) -> List[str]:
        """
        Generate specific risk warnings for the trade.
        
        Args:
            fusion_summary: The dictionary returned by FusionEngine.get_fusion_summary
            
        Returns:
            List of warning strings
        """
        warnings = []
        regime = fusion_summary.get('regime', {})
        analysis = fusion_summary.get('analysis', {})
        final_score = fusion_summary.get('final_score', 50.0)
        
        # 1. Volatility Risk
        if regime.get('volatility') == 'high_volatility':
            warnings.append("High Volatility: Expect rapid price swings and potential slippage.")
            
        # 2. Conflict Risk
        if analysis.get('conflict_penalty_applied'):
            warnings.append("Signal Conflict: Indicators and Patterns disagree, reducing probability.")
            
        # 3. Counter-trend Risk (Higher TF)
        higher_tf = fusion_summary.get('multi_timeframe', {}).get('higher_tf_scores', {})
        if higher_tf:
            avg_higher = sum(higher_tf.values()) / len(higher_tf)
            if (final_score > 60 and avg_higher < 50):
                warnings.append("Counter-trend: Buying against higher timeframe bearish trend.")
            elif (final_score < 40 and avg_higher > 50):
                warnings.append("Counter-trend: Selling against higher timeframe bullish trend.")
                
        # 4. Low Confidence Regime
        if regime.get('confidence', 0) < 0.4:
            warnings.append("Uncertain Regime: Market structure is unclear.")
            
        return warnings

    def get_sentiment_analysis(self, symbol: str) -> Dict[str, Any]:
        """
        Placeholder for future sentiment analysis integration (News, Social, etc.).
        
        Args:
            symbol: The trading pair symbol (e.g., 'BTC/USDT')
            
        Returns:
            Dictionary containing sentiment score and summary.
        """
        # In the future, this would connect to an external API or database
        return {
            "score": 0.0, # -1.0 to 1.0
            "source": "none",
            "summary": "Sentiment data not available"
        }
