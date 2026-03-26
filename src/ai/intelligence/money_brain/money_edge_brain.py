"""
MONEY EDGE BRAIN
Real edge calculation - Asli paisa banane ka advantage hai ya nahi
"""

from typing import Dict, Any, Tuple
import numpy as np

class MoneyEdgeBrain:
    """Calculates the REAL trading edge - not just signals"""
    
    def __init__(self):
        self.edge_thresholds = {
            "NO_TRADE": 0.55,
            "SMALL_TRADE": 0.65,
            "CONVICTION_TRADE": 0.75,
            "MAX_CONVICTION": 0.85
        }
    
    def calculate_edge(self, context: Dict[str, Any]) -> float:
        """
        Calculate comprehensive edge score (0.0 to 1.0)
        
        Edge components:
        1. Volatility mismatch (IV vs HV)
        2. Option chain positioning
        3. Time decay advantage
        4. Structure location (Support/Resistance)
        5. News/event risk
        6. Institutional alignment
        """
        edge_score = 0.0
        
        # 1. Volatility Edge (30%)
        volatility_edge = self._calculate_volatility_edge(context)
        edge_score += volatility_edge * 0.30
        
        # 2. Positioning Edge (25%)
        positioning_edge = self._calculate_positioning_edge(context)
        edge_score += positioning_edge * 0.25
        
        # 3. Time Edge (20%)
        time_edge = self._calculate_time_edge(context)
        edge_score += time_edge * 0.20
        
        # 4. Structure Edge (15%)
        structure_edge = self._calculate_structure_edge(context)
        edge_score += structure_edge * 0.15
        
        # 5. News Edge (10%)
        news_edge = self._calculate_news_edge(context)
        edge_score += news_edge * 0.10
        
        # Ensure score is between 0 and 1
        edge_score = min(1.0, max(0.0, edge_score))
        
        # Round to 2 decimal places
        return round(edge_score, 2)
    
    def _calculate_volatility_edge(self, context: Dict[str, Any]) -> float:
        """Implied vs Historical volatility mismatch"""
        iv = context.get("implied_vol", 0)
        hv = context.get("realized_vol", 0)
        
        if iv == 0 or hv == 0:
            return 0.0
        
        # IV > HV by 20% = Edge (selling premium)
        if iv > hv * 1.2:
            return 0.9
        # HV > IV by 20% = Edge (buying premium)
        elif hv > iv * 1.2:
            return 0.8
        # Within 20% = No edge
        else:
            return 0.3
    
    def _calculate_positioning_edge(self, context: Dict[str, Any]) -> float:
        """Option chain positioning analysis"""
        oi_data = context.get("option_chain", {})
        
        if not oi_data:
            return 0.0
        
        put_call_ratio = oi_data.get("put_call_ratio", 1.0)
        max_pain = oi_data.get("max_pain", 0)
        current_price = context.get("current_price", 0)
        
        if current_price == 0:
            return 0.0
        
        edge = 0.5  # Neutral
        
        # PCR analysis
        if put_call_ratio > 1.3:  # Bearish sentiment
            if current_price < max_pain:  # Price below max pain = bullish edge
                edge = 0.8
        elif put_call_ratio < 0.7:  # Bullish sentiment
            if current_price > max_pain:  # Price above max pain = bearish edge
                edge = 0.8
        
        # OI concentration analysis
        oi_concentration = oi_data.get("oi_concentration", 0)
        if oi_concentration > 0.7:  # High concentration at strikes
            edge = max(edge, 0.7)
        
        return edge
    
    def _calculate_time_edge(self, context: Dict[str, Any]) -> float:
        """Time decay (theta) advantage calculation"""
        days_to_expiry = context.get("days_to_expiry", 7)
        strategy_type = context.get("strategy_type", "NEUTRAL")
        
        # Theta decay accelerates in last 7 days
        if days_to_expiry <= 7:
            if strategy_type in ["SELLING", "CREDIT_SPREAD", "IRON_CONDOR"]:
                return 0.9  # High edge for sellers
            else:
                return 0.3  # Low edge for buyers
        elif days_to_expiry <= 14:
            return 0.7 if strategy_type == "SELLING" else 0.5
        else:
            return 0.5  # Neutral
    
    def _calculate_structure_edge(self, context: Dict[str, Any]) -> float:
        """Price location relative to structure"""
        current_price = context.get("current_price", 0)
        support = context.get("support", 0)
        resistance = context.get("resistance", 0)
        
        if current_price == 0 or support == 0 or resistance == 0:
            return 0.0
        
        range_height = resistance - support
        if range_height == 0:
            return 0.0
        
        # How close to support/resistance (normalized)
        dist_to_support = abs(current_price - support) / range_height
        dist_to_resistance = abs(current_price - resistance) / range_height
        
        # Near structure = higher edge
        if dist_to_support < 0.1:  # Within 10% of support
            return 0.8
        elif dist_to_resistance < 0.1:  # Within 10% of resistance
            return 0.8
        elif dist_to_support < 0.2 or dist_to_resistance < 0.2:
            return 0.6
        else:
            return 0.4  # Middle of range
    
    def _calculate_news_edge(self, context: Dict[str, Any]) -> float:
        """Event/news risk assessment"""
        has_scheduled_event = context.get("has_scheduled_event", False)
        event_importance = context.get("event_importance", 0)
        time_to_event = context.get("time_to_event_hours", 24)
        
        if not has_scheduled_event:
            return 0.9  # No event risk = high edge
        
        # High importance event soon = low edge
        if event_importance > 0.7 and time_to_event < 4:
            return 0.2
        elif event_importance > 0.5 and time_to_event < 12:
            return 0.4
        elif event_importance > 0.3 and time_to_event < 24:
            return 0.6
        else:
            return 0.8
    
    def get_edge_category(self, edge_score: float) -> Tuple[str, str]:
        """Get edge category and trading recommendation"""
        if edge_score >= self.edge_thresholds["MAX_CONVICTION"]:
            return "MAX_CONVICTION", "FULL SIZE - STRONG EDGE"
        elif edge_score >= self.edge_thresholds["CONVICTION_TRADE"]:
            return "CONVICTION", "NORMAL SIZE - GOOD EDGE"
        elif edge_score >= self.edge_thresholds["SMALL_TRADE"]:
            return "SMALL_EDGE", "REDUCED SIZE - MODERATE EDGE"
        elif edge_score >= self.edge_thresholds["NO_TRADE"]:
            return "MINIMAL", "VERY SMALL SIZE - MINIMAL EDGE"
        else:
            return "NO_TRADE", "NO TRADE - INSUFFICIENT EDGE"
    
    def should_trade(self, edge_score: float) -> bool:
        """Binary decision: Trade or No Trade"""
        return edge_score >= self.edge_thresholds["NO_TRADE"]