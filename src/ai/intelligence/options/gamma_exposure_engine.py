"""
🔥 GAMMA EXPOSURE ENGINE - MASTER INTELLIGENCE MODULE V2.0
=========================================================
📌 LOCATION: src/ai/intelligence/options/gamma_exposure_engine.py
📌 PURPOSE: Calculate and analyze Gamma Exposure (GEX) for market direction prediction
📌 AUTHORITY: Single source for all gamma calculations in the system

🔥 CRITICAL FIXES APPLIED:
1. GEX enforcement in decision making
2. Pin strike blocking logic
3. Gamma walls merged with technical levels
4. Mean reversion vs trending bias
5. Confidence adjustment for MoneyBrain
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import logging
from scipy import stats
from scipy.optimize import brentq
import math
import json
import os
from collections import defaultdict

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("GammaExposureEngine")


class OptionType(Enum):
    """Option type enumeration"""
    CALL = "CE"
    PUT = "PE"


class GammaRegime(Enum):
    """Market regimes based on gamma"""
    LONG_GAMMA_POSITIVE = "LONG_GAMMA_POSITIVE"   # Market stabilizes (dealers long gamma, positive spot)
    LONG_GAMMA_NEGATIVE = "LONG_GAMMA_NEGATIVE"   # Market accelerates down (dealers long gamma, negative spot)
    SHORT_GAMMA_POSITIVE = "SHORT_GAMMA_POSITIVE" # Market accelerates up (dealers short gamma, positive spot)
    SHORT_GAMMA_NEGATIVE = "SHORT_GAMMA_NEGATIVE" # Market stabilizes (dealers short gamma, negative spot)
    NEUTRAL = "NEUTRAL"                           # No significant gamma
    FLIP_ZONE = "FLIP_ZONE"                       # Gamma flipping zone (high volatility)
    
    # 🔥 NEW: Simplified categories for decision making
    @property
    def is_high_gamma(self) -> bool:
        """Check if regime indicates high gamma (mean reversion)"""
        return self in [GammaRegime.LONG_GAMMA_POSITIVE, GammaRegime.LONG_GAMMA_NEGATIVE]
    
    @property
    def is_low_gamma(self) -> bool:
        """Check if regime indicates low gamma (trending)"""
        return self in [GammaRegime.SHORT_GAMMA_POSITIVE, GammaRegime.SHORT_GAMMA_NEGATIVE]
    
    @property
    def strategy_bias(self) -> str:
        """Get recommended strategy bias based on gamma regime"""
        if self.is_high_gamma:
            return "SELL_PREMIUM"  # Mean reversion - sell options
        elif self.is_low_gamma:
            return "BUY_PREMIUM"   # Trending - buy options
        else:
            return "NEUTRAL"


@dataclass
class GammaStrike:
    """Gamma data for a single strike"""
    strike: float
    ce_gamma: float = 0.0
    pe_gamma: float = 0.0
    net_gamma: float = 0.0
    ce_oi: int = 0
    pe_oi: int = 0
    ce_iv: float = 0.0
    pe_iv: float = 0.0
    distance_from_spot: float = 0.0
    gamma_concentration: float = 0.0
    call_gamma_exposure: float = 0.0
    put_gamma_exposure: float = 0.0
    net_gex: float = 0.0
    is_pin_strike: bool = False
    is_gamma_wall: bool = False  # 🔥 NEW: Flag for gamma walls
    
    def to_dict(self) -> Dict:
        return {
            'strike': self.strike,
            'ce_gamma': round(self.ce_gamma, 2),
            'pe_gamma': round(self.pe_gamma, 2),
            'net_gamma': round(self.net_gamma, 2),
            'ce_oi': self.ce_oi,
            'pe_oi': self.pe_oi,
            'ce_iv': round(self.ce_iv * 100, 2),
            'pe_iv': round(self.pe_iv * 100, 2),
            'distance': round(self.distance_from_spot, 2),
            'concentration': round(self.gamma_concentration * 100, 2),
            'call_gex': round(self.call_gamma_exposure, 2),
            'put_gex': round(self.put_gamma_exposure, 2),
            'net_gex': round(self.net_gex, 2),
            'is_pin': self.is_pin_strike,
            'is_wall': self.is_gamma_wall
        }


@dataclass
class GammaProfile:
    """Complete gamma profile for an underlying"""
    underlying: str
    timestamp: datetime
    spot_price: float
    total_gamma: float = 0.0
    total_call_gamma: float = 0.0
    total_put_gamma: float = 0.0
    net_gamma: float = 0.0
    total_gex: float = 0.0
    call_gex: float = 0.0
    put_gex: float = 0.0
    zero_gex_level: Optional[float] = None
    max_pain: Optional[float] = None
    pin_strikes: List[float] = field(default_factory=list)
    resistance_levels: List[float] = field(default_factory=list)  # Call walls
    support_levels: List[float] = field(default_factory=list)     # Put walls
    regime: GammaRegime = GammaRegime.NEUTRAL
    regime_confidence: float = 0.0
    strikes: Dict[float, GammaStrike] = field(default_factory=dict)
    gamma_ratio: float = 0.0
    vanna_impact: float = 0.0
    charm_impact: float = 0.0
    
    # 🔥 NEW: Decision-making fields
    mean_reversion_strength: float = 0.0      # 0-1 strength of mean reversion
    trending_strength: float = 0.0            # 0-1 strength of trending
    gamma_confidence_adjustment: float = 0.0  # -0.2 to +0.2 for MoneyBrain
    
    def to_dict(self) -> Dict:
        return {
            'underlying': self.underlying,
            'timestamp': self.timestamp.isoformat(),
            'spot_price': round(self.spot_price, 2),
            'total_gamma': round(self.total_gamma, 2),
            'total_call_gamma': round(self.total_call_gamma, 2),
            'total_put_gamma': round(self.total_put_gamma, 2),
            'net_gamma': round(self.net_gamma, 2),
            'total_gex': round(self.total_gex, 2),
            'call_gex': round(self.call_gex, 2),
            'put_gex': round(self.put_gex, 2),
            'zero_gex_level': round(self.zero_gex_level, 2) if self.zero_gex_level else None,
            'max_pain': round(self.max_pain, 2) if self.max_pain else None,
            'pin_strikes': self.pin_strikes,
            'resistance_levels': self.resistance_levels,
            'support_levels': self.support_levels,
            'regime': self.regime.value,
            'regime_confidence': round(self.regime_confidence, 2),
            'gamma_ratio': round(self.gamma_ratio, 2),
            'vanna_impact': round(self.vanna_impact, 2),
            'charm_impact': round(self.charm_impact, 2),
            'mean_reversion_strength': round(self.mean_reversion_strength, 3),
            'trending_strength': round(self.trending_strength, 3),
            'gamma_confidence_adjustment': round(self.gamma_confidence_adjustment, 3),
            'strategy_bias': self.regime.strategy_bias
        }


class GammaExposureEngine:
    """
    🎯 GAMMA EXPOSURE ENGINE - MASTER INTELLIGENCE MODULE V2.0
    ======================================================
    
    🔥 NEW FEATURES:
    - Gamma regime enforcement in decision making
    - Pin strike blocking logic
    - Gamma walls merged with technical levels
    - Mean reversion vs trending bias
    - Confidence adjustment for MoneyBrain
    """
    
    def __init__(self, config: Dict = None):
        self.config = {
            'risk_free_rate': 0.05,
            'lot_size': 75,
            'contract_multiplier': 1,
            'gex_threshold': 10_000_000,
            'pin_strike_threshold': 0.15,
            'gamma_wall_threshold': 2.0,      # 2x average gamma
            'regime_confidence_threshold': 0.7,
            'cache_size': 100,
            'enable_vanna': True,
            'enable_charm': True,
            'use_spot_for_iv': True,
            'days_to_expiry': 30,
            'min_oi_for_analysis': 100,
            # 🔥 NEW thresholds
            'pin_strike_distance_pct': 0.005,   # 0.5% distance for pin strike block
            'gamma_wall_boost': 0.05,           # Boost for gamma walls
            'mean_reversion_penalty': -0.10,    # Penalty for mean reversion (sell premium)
            'trending_boost': 0.10,             # Boost for trending (buy premium)
            'flip_zone_penalty': -0.15          # Penalty for flip zone
        }
        
        if config:
            self.config.update(config)
        
        # Cache for gamma profiles
        self.profile_cache: Dict[str, List[GammaProfile]] = defaultdict(list)
        self.historical_data: Dict[str, List[Dict]] = defaultdict(list)
        self.flip_alerts: List[Dict] = []
        
        logger.info("🚀 Gamma Exposure Engine V2.0 initialized (with decision enforcement)")
        logger.info(f"   Config: {self.config}")
    
    # =================================================================
    # 1️⃣ CORE GREEK CALCULATIONS (Black-Scholes)
    # =================================================================
    
    def _calculate_d1(self, S: float, K: float, T: float, r: float, sigma: float) -> float:
        if T <= 0 or sigma <= 0:
            return 0.0
        return (math.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * math.sqrt(T))
    
    def _calculate_d2(self, d1: float, sigma: float, T: float) -> float:
        return d1 - sigma * math.sqrt(T)
    
    def _normal_pdf(self, x: float) -> float:
        return math.exp(-x * x / 2.0) / math.sqrt(2.0 * math.pi)
    
    def _normal_cdf(self, x: float) -> float:
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0
    
    def calculate_gamma(self, S: float, K: float, T: float, r: float, sigma: float,
                       option_type: OptionType = None) -> float:
        if T <= 0 or sigma <= 0 or S <= 0:
            return 0.0
        d1 = self._calculate_d1(S, K, T, r, sigma)
        nd1 = self._normal_pdf(d1)
        return nd1 / (S * sigma * math.sqrt(T))
    
    def calculate_gamma_exposure(self, S: float, K: float, T: float, r: float,
                                sigma: float, oi: int, lot_size: int = 75,
                                multiplier: float = 1.0) -> float:
        gamma = self.calculate_gamma(S, K, T, r, sigma)
        return gamma * oi * lot_size * S * multiplier
    
    # =================================================================
    # 2️⃣ GAMMA PROFILE GENERATION (WITH ENHANCEMENTS)
    # =================================================================
    
    def generate_gamma_profile(self, underlying: str, spot_price: float,
                              option_chain: List[Dict],
                              days_to_expiry: Optional[float] = None,
                              technical_levels: Dict = None) -> GammaProfile:
        """
        Generate complete gamma profile with decision-making enhancements
        
        🔥 NEW: Integrates with technical levels for merged S/R
        """
        if days_to_expiry is None:
            days_to_expiry = self.config['days_to_expiry']
        
        T = days_to_expiry / 365.0
        r = self.config['risk_free_rate']
        lot_size = self.config['lot_size']
        multiplier = self.config['contract_multiplier']
        
        profile = GammaProfile(
            underlying=underlying,
            timestamp=datetime.now(),
            spot_price=spot_price
        )
        
        total_gamma = 0.0
        total_call_gamma = 0.0
        total_put_gamma = 0.0
        total_gex = 0.0
        call_gex = 0.0
        put_gex = 0.0
        
        strikes_dict = {}
        call_walls = []
        put_walls = []
        
        # First pass: Calculate all gammas
        for strike_data in option_chain:
            strike = float(strike_data['strike'])
            ce_oi = int(strike_data.get('ce_oi', 0))
            pe_oi = int(strike_data.get('pe_oi', 0))
            ce_iv = float(strike_data.get('ce_iv', 0.2)) / 100.0
            pe_iv = float(strike_data.get('pe_iv', 0.2)) / 100.0
            
            min_oi = self.config['min_oi_for_analysis']
            if ce_oi < min_oi and pe_oi < min_oi:
                continue
            
            ce_gamma = 0.0
            ce_gamma_value = 0.0
            ce_gex_val = 0.0
            
            if ce_oi > 0 and ce_iv > 0:
                ce_gamma = self.calculate_gamma(spot_price, strike, T, r, ce_iv)
                ce_gamma_value = ce_gamma * ce_oi * lot_size
                total_call_gamma += ce_gamma_value
                total_gamma += ce_gamma_value
                ce_gex_val = self.calculate_gamma_exposure(
                    spot_price, strike, T, r, ce_iv, ce_oi, lot_size, multiplier
                )
                call_gex += ce_gex_val
                total_gex += ce_gex_val
            
            pe_gamma = 0.0
            pe_gamma_value = 0.0
            pe_gex_val = 0.0
            
            if pe_oi > 0 and pe_iv > 0:
                pe_gamma = self.calculate_gamma(spot_price, strike, T, r, pe_iv)
                pe_gamma_value = pe_gamma * pe_oi * lot_size
                total_put_gamma += pe_gamma_value
                total_gamma += pe_gamma_value
                pe_gex_val = self.calculate_gamma_exposure(
                    spot_price, strike, T, r, pe_iv, pe_oi, lot_size, multiplier
                )
                put_gex -= pe_gex_val
                total_gex -= pe_gex_val
            
            net_gamma = ce_gamma_value - pe_gamma_value
            distance = ((strike - spot_price) / spot_price) * 100
            
            gamma_strike = GammaStrike(
                strike=strike,
                ce_gamma=ce_gamma_value,
                pe_gamma=pe_gamma_value,
                net_gamma=net_gamma,
                ce_oi=ce_oi,
                pe_oi=pe_oi,
                ce_iv=ce_iv,
                pe_iv=pe_iv,
                distance_from_spot=distance,
                call_gamma_exposure=ce_gex_val,
                put_gamma_exposure=-pe_gex_val,
                net_gex=ce_gex_val - pe_gex_val
            )
            
            strikes_dict[strike] = gamma_strike
        
        # Calculate concentrations and identify pin strikes/gamma walls
        if total_gamma > 0:
            avg_gamma = total_gamma / len(strikes_dict) if strikes_dict else 0
            gamma_wall_threshold = avg_gamma * self.config['gamma_wall_threshold']
            
            for strike, gs in strikes_dict.items():
                concentration = abs(gs.net_gamma) / total_gamma
                gs.gamma_concentration = concentration
                
                # Pin strike detection
                if concentration > self.config['pin_strike_threshold']:
                    gs.is_pin_strike = True
                    profile.pin_strikes.append(strike)
                
                # Gamma wall detection
                if abs(gs.net_gamma) > gamma_wall_threshold:
                    gs.is_gamma_wall = True
                    if strike > spot_price:
                        call_walls.append(strike)
                        profile.resistance_levels.append(strike)
                    else:
                        put_walls.append(strike)
                        profile.support_levels.append(strike)
        
        # 🔥 CRITICAL: Merge with technical levels if provided
        if technical_levels:
            tech_resistance = technical_levels.get('resistance', [])
            tech_support = technical_levels.get('support', [])
            
            # Merge gamma walls with technical levels
            if tech_resistance:
                merged_resistance = sorted(set(call_walls + tech_resistance))
                profile.resistance_levels = merged_resistance
                logger.info(f"   🔥 Merged resistance: Gamma walls {call_walls} + Technical {tech_resistance}")
            
            if tech_support:
                merged_support = sorted(set(put_walls + tech_support))
                profile.support_levels = merged_support
                logger.info(f"   🔥 Merged support: Gamma walls {put_walls} + Technical {tech_support}")
        
        # Calculate zero GEX level
        sorted_strikes = sorted(strikes_dict.values(), key=lambda x: x.strike)
        cumulative_gex = 0.0
        prev_strike = None
        prev_cumulative = 0.0
        
        for gs in sorted_strikes:
            cumulative_gex += gs.net_gex
            if prev_strike is not None:
                if (prev_cumulative <= 0 and cumulative_gex >= 0) or \
                   (prev_cumulative >= 0 and cumulative_gex <= 0):
                    ratio = abs(prev_cumulative) / (abs(prev_cumulative) + abs(cumulative_gex))
                    zero_strike = prev_strike + ratio * (gs.strike - prev_strike)
                    profile.zero_gex_level = zero_strike
            prev_strike = gs.strike
            prev_cumulative = cumulative_gex
        
        # Calculate max pain
        profile.max_pain = self.calculate_max_pain(option_chain, spot_price)
        
        # Calculate gamma ratio
        if total_call_gamma > 0:
            profile.gamma_ratio = total_put_gamma / total_call_gamma
        
        # Set profile attributes
        profile.total_gamma = total_gamma
        profile.total_call_gamma = total_call_gamma
        profile.total_put_gamma = total_put_gamma
        profile.net_gamma = total_call_gamma - total_put_gamma
        profile.total_gex = total_gex
        profile.call_gex = call_gex
        profile.put_gex = put_gex
        profile.strikes = strikes_dict
        profile.resistance_levels = sorted(set(profile.resistance_levels))
        profile.support_levels = sorted(set(profile.support_levels))
        
        # Determine gamma regime
        profile.regime, profile.regime_confidence = self.classify_gamma_regime(profile)
        
        # 🔥 NEW: Calculate decision-making metrics
        self._calculate_decision_metrics(profile)
        
        # Cache profile
        self._cache_profile(profile)
        self._check_gamma_flip(underlying, profile)
        
        return profile
    
    # 🔥 NEW: Calculate decision-making metrics
    def _calculate_decision_metrics(self, profile: GammaProfile):
        """Calculate mean reversion strength, trending strength, and confidence adjustment"""
        
        # Mean reversion strength (high gamma = mean reversion)
        if profile.regime.is_high_gamma:
            profile.mean_reversion_strength = min(1.0, profile.regime_confidence + 0.2)
            profile.trending_strength = max(0.0, 1.0 - profile.mean_reversion_strength)
        elif profile.regime.is_low_gamma:
            profile.trending_strength = min(1.0, profile.regime_confidence + 0.2)
            profile.mean_reversion_strength = max(0.0, 1.0 - profile.trending_strength)
        else:
            profile.mean_reversion_strength = 0.5
            profile.trending_strength = 0.5
        
        # Calculate confidence adjustment for MoneyBrain
        adjustment = 0.0
        
        if profile.regime.is_high_gamma:
            # Mean reversion → SELL PREMIUM (reduce confidence for buyers)
            adjustment = self.config['mean_reversion_penalty']
            logger.info(f"   📉 Mean reversion regime: {adjustment:+.2f} confidence adjustment")
        
        elif profile.regime.is_low_gamma:
            # Trending → BUY PREMIUM (increase confidence for buyers)
            adjustment = self.config['trending_boost']
            logger.info(f"   📈 Trending regime: {adjustment:+.2f} confidence adjustment")
        
        elif profile.regime == GammaRegime.FLIP_ZONE:
            adjustment = self.config['flip_zone_penalty']
            logger.info(f"   ⚠️ Flip zone: {adjustment:+.2f} confidence adjustment")
        
        # Pin strike proximity adjustment
        if profile.pin_strikes and profile.spot_price:
            for pin_strike in profile.pin_strikes:
                distance_pct = abs(profile.spot_price - pin_strike) / profile.spot_price
                if distance_pct < self.config['pin_strike_distance_pct']:
                    # 🔥 CRITICAL: Pin strike proximity - major penalty
                    adjustment -= 0.15
                    logger.info(f"   🚨 Near pin strike {pin_strike} (distance {distance_pct:.2%}): -0.15 adjustment")
                    profile.mean_reversion_strength += 0.1  # Pin strike increases mean reversion
        
        # Gamma wall boost
        if profile.resistance_levels or profile.support_levels:
            adjustment += self.config['gamma_wall_boost']
            logger.info(f"   🧱 Gamma walls present: +{self.config['gamma_wall_boost']:.2f} adjustment")
        
        profile.gamma_confidence_adjustment = max(-0.3, min(adjustment, 0.3))
    
    # 🔥 NEW: Check if near pin strike (for NO_TRADE decision)
    def check_pin_strike_block(self, spot: float, pin_strikes: List[float], 
                               tolerance_pct: float = 0.005) -> Tuple[bool, Optional[float]]:
        """
        Check if spot is near a pin strike (should block trade)
        
        Args:
            spot: Current spot price
            pin_strikes: List of pin strike levels
            tolerance_pct: Tolerance percentage (default 0.5%)
            
        Returns:
            (should_block, nearest_pin_strike)
        """
        if not pin_strikes:
            return False, None
        
        for pin_strike in pin_strikes:
            distance_pct = abs(spot - pin_strike) / spot
            if distance_pct < tolerance_pct:
                logger.warning(f"🚨 PIN STRIKE BLOCK: Spot {spot:.2f} near pin {pin_strike:.2f} (dist {distance_pct:.2%})")
                return True, pin_strike
        
        return False, None
    
    # 🔥 NEW: Get strategy bias based on gamma regime
    def get_strategy_bias(self, profile: GammaProfile) -> Dict[str, Any]:
        """
        Get strategy recommendation based on gamma regime
        
        Returns:
            {
                'bias': 'SELL_PREMIUM' or 'BUY_PREMIUM' or 'NEUTRAL',
                'confidence_adjustment': float,
                'reason': str
            }
        """
        if profile.regime.is_high_gamma:
            return {
                'bias': 'SELL_PREMIUM',
                'confidence_adjustment': self.config['mean_reversion_penalty'],
                'reason': f"High gamma regime ({profile.regime.value}) → mean reversion expected"
            }
        elif profile.regime.is_low_gamma:
            return {
                'bias': 'BUY_PREMIUM',
                'confidence_adjustment': self.config['trending_boost'],
                'reason': f"Low gamma regime ({profile.regime.value}) → trending expected"
            }
        else:
            return {
                'bias': 'NEUTRAL',
                'confidence_adjustment': 0.0,
                'reason': f"Neutral gamma regime ({profile.regime.value})"
            }
    
    def calculate_max_pain(self, option_chain: List[Dict], spot_price: float) -> float:
        pain_by_strike = {}
        
        for strike_data in option_chain:
            strike = float(strike_data['strike'])
            ce_oi = int(strike_data.get('ce_oi', 0))
            pe_oi = int(strike_data.get('pe_oi', 0))
            
            total_pain = 0.0
            
            for test_strike_data in option_chain:
                test_strike = float(test_strike_data['strike'])
                
                if ce_oi > 0:
                    call_value = max(0, test_strike - strike) * ce_oi
                    total_pain += call_value
                
                if pe_oi > 0:
                    put_value = max(0, strike - test_strike) * pe_oi
                    total_pain += put_value
            
            pain_by_strike[strike] = total_pain
        
        if not pain_by_strike:
            return spot_price
        
        return min(pain_by_strike.items(), key=lambda x: x[1])[0]
    
    def classify_gamma_regime(self, profile: GammaProfile) -> Tuple[GammaRegime, float]:
        net_gex = profile.total_gex
        spot = profile.spot_price
        zero_level = profile.zero_gex_level
        
        regime = GammaRegime.NEUTRAL
        confidence = 0.5
        
        # Flip zone detection
        if zero_level and abs(spot - zero_level) / spot < 0.005:
            return GammaRegime.FLIP_ZONE, 0.9
        
        notional = spot * self.config['lot_size'] * 100
        norm_gex = net_gex / notional if notional > 0 else 0
        high_threshold = 0.1
        low_threshold = 0.03
        
        if abs(norm_gex) < low_threshold:
            return GammaRegime.NEUTRAL, 0.6
        
        if net_gex > high_threshold * notional:
            if spot > zero_level if zero_level else True:
                regime = GammaRegime.LONG_GAMMA_POSITIVE
                confidence = min(1.0, 0.7 + norm_gex)
            else:
                regime = GammaRegime.LONG_GAMMA_NEGATIVE
                confidence = min(1.0, 0.7 + norm_gex)
        
        elif net_gex < -high_threshold * notional:
            if spot > zero_level if zero_level else True:
                regime = GammaRegime.SHORT_GAMMA_POSITIVE
                confidence = min(1.0, 0.7 + abs(norm_gex))
            else:
                regime = GammaRegime.SHORT_GAMMA_NEGATIVE
                confidence = min(1.0, 0.7 + abs(norm_gex))
        
        if profile.pin_strikes:
            confidence *= 1.2
        
        return regime, min(1.0, confidence)
    
    def get_regime_interpretation(self, regime: GammaRegime) -> Dict[str, str]:
        interpretations = {
            GammaRegime.LONG_GAMMA_POSITIVE: {
                'market_behavior': 'Market stabilizes, mean-reverting',
                'dealer_action': 'Dealers buy dips, sell rips',
                'trading_implication': 'Range-bound, fade extremes',
                'volatility_forecast': 'Volatility decreases',
                'risk_level': 'LOW',
                'strategy': 'SELL_PREMIUM'
            },
            GammaRegime.LONG_GAMMA_NEGATIVE: {
                'market_behavior': 'Market accelerates downward',
                'dealer_action': 'Dealers sell more as market falls',
                'trading_implication': 'Trend-following, sell rallies',
                'volatility_forecast': 'Volatility increases',
                'risk_level': 'HIGH',
                'strategy': 'BUY_PUTS'
            },
            GammaRegime.SHORT_GAMMA_POSITIVE: {
                'market_behavior': 'Market accelerates upward',
                'dealer_action': 'Dealers buy more as market rises',
                'trading_implication': 'Trend-following, buy dips',
                'volatility_forecast': 'Volatility increases',
                'risk_level': 'HIGH',
                'strategy': 'BUY_CALLS'
            },
            GammaRegime.SHORT_GAMMA_NEGATIVE: {
                'market_behavior': 'Market stabilizes, mean-reverting',
                'dealer_action': 'Dealers cover shorts on dips',
                'trading_implication': 'Range-bound, fade extremes',
                'volatility_forecast': 'Volatility decreases',
                'risk_level': 'LOW',
                'strategy': 'SELL_PREMIUM'
            },
            GammaRegime.NEUTRAL: {
                'market_behavior': 'No strong gamma pressure',
                'dealer_action': 'Neutral positioning',
                'trading_implication': 'Follow price action',
                'volatility_forecast': 'Uncertain',
                'risk_level': 'MEDIUM',
                'strategy': 'NEUTRAL'
            },
            GammaRegime.FLIP_ZONE: {
                'market_behavior': 'Gamma flipping, unstable',
                'dealer_action': 'Rapid repositioning',
                'trading_implication': 'Wait for direction',
                'volatility_forecast': 'Very high',
                'risk_level': 'EXTREME',
                'strategy': 'WAIT'
            }
        }
        return interpretations.get(regime, interpretations[GammaRegime.NEUTRAL])
    
    def predict_direction(self, profile: GammaProfile, lookahead: str = '1h') -> Dict[str, Any]:
        prediction = {
            'direction': 'NEUTRAL',
            'confidence': profile.gamma_confidence_adjustment + 0.5,
            'target_levels': [],
            'stop_levels': [],
            'reasoning': [],
            'regime': profile.regime.value,
            'strategy_bias': profile.regime.strategy_bias,
            'mean_reversion_strength': profile.mean_reversion_strength,
            'trending_strength': profile.trending_strength
        }
        
        spot = profile.spot_price
        zero_level = profile.zero_gex_level
        resistance = profile.resistance_levels
        support = profile.support_levels
        
        regime_info = self.get_regime_interpretation(profile.regime)
        prediction['reasoning'].append(f"Regime: {regime_info['market_behavior']}")
        
        if profile.regime == GammaRegime.LONG_GAMMA_POSITIVE:
            if resistance and spot > (sum(resistance) / len(resistance)):
                prediction['direction'] = 'SELL'
                prediction['confidence'] = 0.7 + profile.mean_reversion_strength * 0.2
            elif support and spot < (sum(support) / len(support)):
                prediction['direction'] = 'BUY'
                prediction['confidence'] = 0.7 + profile.mean_reversion_strength * 0.2
            else:
                prediction['direction'] = 'RANGE'
                prediction['confidence'] = 0.6
        
        elif profile.regime == GammaRegime.SHORT_GAMMA_POSITIVE:
            prediction['direction'] = 'BUY'
            prediction['confidence'] = 0.8 + profile.trending_strength * 0.15
            if resistance:
                prediction['target_levels'] = resistance[:3]
        
        elif profile.regime == GammaRegime.SHORT_GAMMA_NEGATIVE:
            prediction['direction'] = 'SELL'
            prediction['confidence'] = 0.8 + profile.trending_strength * 0.15
            if support:
                prediction['target_levels'] = support[-3:] if len(support) > 3 else support
        
        elif profile.regime == GammaRegime.FLIP_ZONE:
            prediction['direction'] = 'WAIT'
            prediction['confidence'] = 0.9
        
        if zero_level:
            prediction['target_levels'].append(zero_level)
            prediction['reasoning'].append(f"Zero GEX target: {zero_level:.2f}")
        
        if prediction['direction'] == 'BUY' and support:
            prediction['stop_levels'] = [support[0] * 0.995]
        elif prediction['direction'] == 'SELL' and resistance:
            prediction['stop_levels'] = [resistance[-1] * 1.005]
        
        prediction['confidence'] = max(0.0, min(1.0, prediction['confidence']))
        
        return prediction
    
    def _check_gamma_flip(self, underlying: str, profile: GammaProfile):
        if underlying not in self.profile_cache:
            return
        
        cache = self.profile_cache[underlying]
        if len(cache) < 2:
            return
        
        prev_profile = cache[-2]
        
        if prev_profile.regime != profile.regime:
            flip_alert = {
                'underlying': underlying,
                'timestamp': datetime.now(),
                'prev_regime': prev_profile.regime.value,
                'new_regime': profile.regime.value,
                'spot_price': profile.spot_price,
                'zero_gex_level': profile.zero_gex_level,
                'confidence': profile.regime_confidence,
                'strategy_change': f"{prev_profile.regime.strategy_bias} → {profile.regime.strategy_bias}"
            }
            self.flip_alerts.append(flip_alert)
            logger.warning(f"⚠️ GAMMA FLIP DETECTED for {underlying}: {prev_profile.regime.value} → {profile.regime.value}")
    
    def _cache_profile(self, profile: GammaProfile):
        cache = self.profile_cache[profile.underlying]
        cache.append(profile)
        
        max_size = self.config['cache_size']
        if len(cache) > max_size:
            cache.pop(0)
        
        self.historical_data[profile.underlying].append({
            'timestamp': profile.timestamp.isoformat(),
            'spot_price': profile.spot_price,
            'total_gex': profile.total_gex,
            'regime': profile.regime.value,
            'zero_gex_level': profile.zero_gex_level,
            'mean_reversion_strength': profile.mean_reversion_strength,
            'trending_strength': profile.trending_strength,
            'confidence_adjustment': profile.gamma_confidence_adjustment
        })
    
    def get_latest_profile(self, underlying: str) -> Optional[GammaProfile]:
        cache = self.profile_cache.get(underlying, [])
        return cache[-1] if cache else None
    
    def get_recent_flips(self, underlying: Optional[str] = None, minutes: int = 60) -> List[Dict]:
        cutoff = datetime.now() - timedelta(minutes=minutes)
        flips = []
        for alert in self.flip_alerts:
            if alert['timestamp'] > cutoff:
                if underlying is None or alert['underlying'] == underlying:
                    flips.append(alert)
        return flips
    
    def get_status(self) -> Dict[str, Any]:
        return {
            'total_profiles_cached': sum(len(c) for c in self.profile_cache.values()),
            'underlyings_tracked': list(self.profile_cache.keys()),
            'recent_flips': len(self.get_recent_flips(minutes=60)),
            'config': self.config,
            'timestamp': datetime.now().isoformat()
        }


# =====================================================================
# GLOBAL SINGLETON INSTANCE
# =====================================================================

gamma_engine = GammaExposureEngine()

__all__ = [
    'GammaExposureEngine',
    'gamma_engine',
    'GammaRegime',
    'OptionType',
    'GammaProfile',
    'GammaStrike'
]