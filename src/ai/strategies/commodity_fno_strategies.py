"""
Commodity FNO Trading Strategies
=================================
Crude Oil, Gold, Silver, Natural Gas, Copper के लिए specialized strategies
"""

from datetime import datetime, time, timedelta
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import numpy as np
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class CommodityType(Enum):
    """Types of commodities"""
    CRUDE_OIL = "CRUDEOIL"
    GOLD = "GOLD"
    SILVER = "SILVER"
    NATURAL_GAS = "NATURALGAS"
    COPPER = "COPPER"
    ZINC = "ZINC"
    LEAD = "LEAD"

class CommodityStrategy(Enum):
    """Commodity specific strategies"""
    INVENTORY_PLAY = "inventory_play"  # EIA/API inventory reports
    GOLD_SILVER_RATIO = "gold_silver_ratio"
    CRACK_SPREAD = "crack_spread"  # Refining margin
    CALENDAR_SPREAD = "calendar_spread"
    SEASONAL_PATTERN = "seasonal_pattern"
    DOLLAR_CORRELATION = "dollar_correlation"
    GEOPOLITICAL_PLAY = "geopolitical_play"

@dataclass
class CommodityData:
    """Commodity market data"""
    symbol: str
    current_price: float
    open_price: float
    high_price: float
    low_price: float
    volume: int
    open_interest: int
    expiry_date: datetime
    lot_size: int
    tick_size: float
    
    # Specific to commodities
    inventory_data: Optional[Dict] = None
    dollar_index: Optional[float] = None
    geopolitical_risk: Optional[float] = None
    seasonality_factor: Optional[float] = None

class CommodityFNOStrategies:
    """
    Profit-making strategies for Indian Commodity FNO
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or self._default_config()
        self.seasonal_patterns = self._load_seasonal_patterns()
        self.inventory_schedule = self._get_inventory_schedule()
        
        # Setup logger
        self.logger = logging.getLogger(f"{__name__}.CommodityFNOStrategies")
        
    def _default_config(self):
        """Default configuration for commodity trading"""
        return {
            "capital": 1000000,  # 10 lakhs
            "risk_per_trade": 2.0,  # 2% - commodities are more volatile
            "daily_loss_limit": 4.0,  # 4% daily
            "max_positions": 2,
            "preferred_commodities": ["CRUDEOIL", "GOLD"],
            "enable_inventory_plays": True,
            "enable_spread_trading": True,
            "enable_seasonal": True,
            "timezone": "IST",
            "mcx_timings": {
                "open": time(9, 0),
                "close": time(23, 30),
                "active_hours": ["10:00-11:30", "14:00-15:30", "20:00-21:30"]
            }
        }
    
    def analyze_commodity(self, commodity_data: CommodityData, 
                         market_context: Dict) -> List[Dict]:
        """
        Analyze commodity and suggest strategies
        """
        strategies = []
        
        # Check inventory play strategy
        if self.config["enable_inventory_plays"]:
            inventory_strat = self._check_inventory_play(commodity_data, market_context)
            if inventory_strat:
                strategies.append(inventory_strat)
        
        # Check gold-silver ratio
        if commodity_data.symbol in ["GOLD", "SILVER"]:
            ratio_strat = self._check_gold_silver_ratio(commodity_data, market_context)
            if ratio_strat:
                strategies.append(ratio_strat)
        
        # Check crack spread (for crude oil)
        if commodity_data.symbol == "CRUDEOIL" and self.config["enable_spread_trading"]:
            crack_strat = self._check_crack_spread(commodity_data, market_context)
            if crack_strat:
                strategies.append(crack_strat)
        
        # Check seasonal patterns
        if self.config["enable_seasonal"]:
            seasonal_strat = self._check_seasonal_pattern(commodity_data, market_context)
            if seasonal_strat:
                strategies.append(seasonal_strat)
        
        # Check dollar correlation play
        dollar_strat = self._check_dollar_correlation(commodity_data, market_context)
        if dollar_strat:
            strategies.append(dollar_strat)
        
        # Sort by confidence
        strategies.sort(key=lambda x: x.get("confidence", 0), reverse=True)
        
        return strategies
    
    def _check_inventory_play(self, commodity_data: CommodiaData,
                            market_context: Dict) -> Optional[Dict]:
        """
        EIA/API Inventory Report Play
        Weekly inventory reports create volatility
        """
        try:
            symbol = commodity_data.symbol
            current_time = market_context.get("time", datetime.now())
            
            # Check if today is inventory report day
            report_day = self._get_inventory_report_day(symbol)
            if not report_day or current_time.weekday() != report_day:
                return None
            
            # Check time (report usually at 8:30 PM IST for EIA)
            if not self._is_time_in_range(current_time, "20:00", "21:30"):
                return None
            
            # Get inventory expectations
            expected_change = market_context.get("inventory_expected", 0)
            previous_change = market_context.get("inventory_previous", 0)
            
            # Determine direction based on expected vs actual
            actual_change = market_context.get("inventory_actual")
            
            if actual_change is None:
                # Pre-report straddle
                strategy = {
                    "name": f"{symbol} Inventory Straddle",
                    "type": CommodityStrategy.INVENTORY_PLAY.value,
                    "symbol": symbol,
                    "action": "BUY_ATM_STRADDLE",
                    "entry_time": "20:15-20:25",
                    "exit_time": "21:00-21:30",
                    "stop_loss": "20% premium",
                    "target": "50-80% profit",
                    "confidence": 65,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.01),  # 1%
                    "reasoning": [
                        f"{symbol} weekly inventory report today",
                        f"Expected change: {expected_change:.1f}M barrels",
                        "IV expansion before report, crush after"
                    ],
                    "metadata": {
                        "report_time": "20:30 IST",
                        "expected_vol_move": "2-3%",
                        "holding_period": "30-60 minutes"
                    }
                }
            else:
                # Post-report directional play
                direction = "BEARISH" if actual_change > expected_change else "BULLISH"
                
                strategy = {
                    "name": f"{symbol} Post-Inventory {direction}",
                    "type": CommodityStrategy.INVENTORY_PLAY.value,
                    "symbol": symbol,
                    "action": f"BUY_{'PUTS' if direction == 'BEARISH' else 'CALLS'}",
                    "direction": direction,
                    "entry_time": "20:35-20:45",
                    "exit_time": "Next day open",
                    "stop_loss": "15%",
                    "target": "30-40%",
                    "confidence": 70,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.015),  # 1.5%
                    "reasoning": [
                        f"Inventory actual: {actual_change:.1f}M vs expected: {expected_change:.1f}M",
                        f"Build = Bearish, Draw = Bullish",
                        "Post-report trend usually continues for few hours"
                    ]
                }
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in inventory play: {e}")
            return None
    
    def _check_gold_silver_ratio(self, commodity_data: CommodityData,
                               market_context: Dict) -> Optional[Dict]:
        """
        Gold-Silver Ratio Mean Reversion Strategy
        Historical ratio: 60-80, extremes indicate opportunities
        """
        try:
            symbol = commodity_data.symbol
            gold_price = market_context.get("gold_price", 0)
            silver_price = market_context.get("silver_price", 0)
            
            if gold_price == 0 or silver_price == 0:
                return None
            
            # Calculate ratio
            ratio = gold_price / silver_price
            
            # Historical mean: 65-75
            if symbol == "GOLD" and ratio > 80:
                # Ratio too high - Silver cheap relative to Gold
                # Mean reversion: Sell Gold, Buy Silver
                strategy = {
                    "name": "Gold-Silver Ratio Mean Reversion (Sell Gold)",
                    "type": CommodityStrategy.GOLD_SILVER_RATIO.value,
                    "symbol": "GOLD",
                    "action": "SELL_CALL_SPREAD",  # Bearish on Gold
                    "ratio": f"{ratio:.1f}",
                    "entry_condition": "Ratio > 80",
                    "target_ratio": "70-75",
                    "confidence": 75,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.02),  # 2%
                    "reasoning": [
                        f"Gold-Silver ratio at {ratio:.1f} (historically high)",
                        "Mean reversion expected: Gold underperform, Silver outperform",
                        "Ratio typically reverts to 65-75 range"
                    ],
                    "pair_trade": {
                        "other_leg": "BUY_SILVER_FUTURES",
                        "ratio_hedge": "1:60"  # 1 Gold : 60 Silver
                    }
                }
                
            elif symbol == "SILVER" and ratio < 60:
                # Ratio too low - Gold cheap relative to Silver
                strategy = {
                    "name": "Gold-Silver Ratio Mean Reversion (Buy Gold)",
                    "type": CommodityStrategy.GOLD_SILVER_RATIO.value,
                    "symbol": "SILVER",
                    "action": "SELL_PUT_SPREAD",  # Bullish on Silver
                    "ratio": f"{ratio:.1f}",
                    "entry_condition": "Ratio < 60",
                    "target_ratio": "65-70",
                    "confidence": 75,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.02),
                    "reasoning": [
                        f"Gold-Silver ratio at {ratio:.1f} (historically low)",
                        "Mean reversion expected: Silver underperform, Gold outperform"
                    ],
                    "pair_trade": {
                        "other_leg": "BUY_GOLD_FUTURES",
                        "ratio_hedge": "1:0.016"  # 1 Silver : 0.016 Gold
                    }
                }
            else:
                return None
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in gold-silver ratio: {e}")
            return None
    
    def _check_crack_spread(self, commodity_data: CommodityData,
                          market_context: Dict) -> Optional[Dict]:
        """
        Crack Spread Strategy (Refining Margin)
        Buy Crude Oil, Sell Petroleum Products
        """
        try:
            crude_price = commodity_data.current_price
            gasoline_price = market_context.get("gasoline_price", 0)
            heating_oil_price = market_context.get("heating_oil_price", 0)
            
            if gasoline_price == 0:
                return None
            
            # Calculate crack spread (3:2:1 crack)
            # 3 barrels crude -> 2 barrels gasoline + 1 barrel heating oil
            crack_spread = (2 * gasoline_price + heating_oil_price) - (3 * crude_price)
            
            # Historical crack spread range
            if crack_spread < 15:  # Too low - refining unprofitable
                # Expect spread to widen - Buy crack spread
                strategy = {
                    "name": "Long Crack Spread",
                    "type": CommodityStrategy.CRACK_SPREAD.value,
                    "symbol": "CRUDEOIL",
                    "action": "BUY_CRACK_SPREAD",
                    "spread_value": f"${crack_spread:.2f}",
                    "entry_condition": "Spread < $15",
                    "target_spread": "$20-25",
                    "confidence": 70,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.015),
                    "spread_legs": {
                        "long": "2 GASOLINE + 1 HEATING_OIL",
                        "short": "3 CRUDEOIL",
                        "ratio": "3:2:1"
                    },
                    "reasoning": [
                        f"Crack spread at ${crack_spread:.2f} (historically low)",
                        "Low spread indicates refining margin pressure",
                        "Seasonal demand should increase spread"
                    ]
                }
                
            elif crack_spread > 30:  # Too high - refining very profitable
                # Expect spread to narrow - Sell crack spread
                strategy = {
                    "name": "Short Crack Spread",
                    "type": CommodityStrategy.CRACK_SPREAD.value,
                    "symbol": "CRUDEOIL",
                    "action": "SELL_CRACK_SPREAD",
                    "spread_value": f"${crack_spread:.2f}",
                    "entry_condition": "Spread > $30",
                    "target_spread": "$20-25",
                    "confidence": 65,
                    "position_size": self._calculate_commodity_position(commodity_data, 0.01),
                    "reasoning": [
                        f"Crack spread at ${crack_spread:.2f} (historically high)",
                        "High margins attract more refining capacity",
                        "Spread likely to mean revert"
                    ]
                }
            else:
                return None
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in crack spread: {e}")
            return None
    
    def _check_seasonal_pattern(self, commodity_data: CommodityData,
                              market_context: Dict) -> Optional[Dict]:
        """
        Commodity Seasonal Patterns
        Each commodity has predictable seasonal trends
        """
        try:
            symbol = commodity_data.symbol
            current_month = datetime.now().month
            
            # Get seasonal pattern for this month
            pattern = self.seasonal_patterns.get(symbol, {}).get(current_month)
            
            if not pattern:
                return None
            
            direction = pattern.get("direction")
            strength = pattern.get("strength", 0)  # 0-100
            
            if strength < 60:  # Weak seasonal pattern
                return None
            
            # Check if price is following seasonal pattern
            current_trend = self._get_current_trend(commodity_data)
            
            if direction == "BULLISH" and current_trend != "UP":
                # Seasonal says up, but price is down - buying opportunity
                strategy = {
                    "name": f"{symbol} Seasonal Bullish",
                    "type": CommodityStrategy.SEASONAL_PATTERN.value,
                    "symbol": symbol,
                    "action": "BUY_CALLS",
                    "seasonal_month": current_month,
                    "seasonal_strength": strength,
                    "pattern": pattern.get("description", ""),
                    "confidence": min(75, strength),
                    "position_size": self._calculate_commodity_position(commodity_data, 0.01),
                    "holding_period": "1-4 weeks",
                    "reasoning": [
                        f"{symbol} historically bullish in {datetime.now().strftime('%B')}",
                        f"Seasonal strength: {strength}/100",
                        pattern.get("reason", "")
                    ]
                }
                
            elif direction == "BEARISH" and current_trend != "DOWN":
                strategy = {
                    "name": f"{symbol} Seasonal Bearish",
                    "type": CommodityStrategy.SEASONAL_PATTERN.value,
                    "symbol": symbol,
                    "action": "BUY_PUTS",
                    "seasonal_month": current_month,
                    "seasonal_strength": strength,
                    "pattern": pattern.get("description", ""),
                    "confidence": min(75, strength),
                    "position_size": self._calculate_commodity_position(commodity_data, 0.01),
                    "holding_period": "1-4 weeks",
                    "reasoning": [
                        f"{symbol} historically bearish in {datetime.now().strftime('%B')}",
                        f"Seasonal strength: {strength}/100",
                        pattern.get("reason", "")
                    ]
                }
            else:
                return None
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in seasonal pattern: {e}")
            return None
    
    def _check_dollar_correlation(self, commodity_data: CommodityData,
                                market_context: Dict) -> Optional[Dict]:
        """
        Dollar Index Correlation Play
        Commodities (especially Gold) inverse correlate with USD
        """
        try:
            symbol = commodity_data.symbol
            dollar_index = market_context.get("dollar_index", 0)
            
            if dollar_index == 0:
                return None
            
            # Get correlation for this commodity
            correlation = self._get_dollar_correlation(symbol)
            
            # Strong inverse correlation for Gold (-0.8 to -0.9)
            if abs(correlation) < 0.7:
                return None
            
            # Check if dollar is at extreme
            dollar_ma = market_context.get("dollar_ma_50", 0)
            
            if dollar_index > dollar_ma * 1.05:  # Dollar strong
                # For inverse correlated commodities, expect price drop
                if correlation < -0.7:  # Strong inverse correlation
                    strategy = {
                        "name": f"{symbol} Dollar Strength Play",
                        "type": CommodityStrategy.DOLLAR_CORRELATION.value,
                        "symbol": symbol,
                        "action": "BUY_PUTS",
                        "dollar_index": dollar_index,
                        "correlation": correlation,
                        "relationship": "INVERSE",
                        "confidence": 70,
                        "position_size": self._calculate_commodity_position(commodity_data, 0.012),
                        "reasoning": [
                            f"Dollar index strong at {dollar_index:.2f}",
                            f"{symbol} has {correlation:.2f} inverse correlation with USD",
                            "Strong dollar typically pressures commodity prices"
                        ]
                    }
                    
            elif dollar_index < dollar_ma * 0.95:  # Dollar weak
                if correlation < -0.7:
                    strategy = {
                        "name": f"{symbol} Dollar Weakness Play",
                        "type": CommodityStrategy.DOLLAR_CORRELATION.value,
                        "symbol": symbol,
                        "action": "BUY_CALLS",
                        "dollar_index": dollar_index,
                        "correlation": correlation,
                        "relationship": "INVERSE",
                        "confidence": 70,
                        "position_size": self._calculate_commodity_position(commodity_data, 0.012),
                        "reasoning": [
                            f"Dollar index weak at {dollar_index:.2f}",
                            f"{symbol} has {correlation:.2f} inverse correlation with USD",
                            "Weak dollar typically supports commodity prices"
                        ]
                    }
                else:
                    return None
            else:
                return None
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in dollar correlation: {e}")
            return None
    
    # Helper methods
    def _load_seasonal_patterns(self) -> Dict:
        """Load commodity seasonal patterns"""
        return {
            "CRUDEOIL": {
                1: {"direction": "BULLISH", "strength": 65, 
                    "description": "Winter demand, refinery maintenance"},
                2: {"direction": "BULLISH", "strength": 60, 
                    "description": "Refinery maintenance continues"},
                3: {"direction": "BEARISH", "strength": 70, 
                    "description": "Refineries return, demand drops"},
                4: {"direction": "BULLISH", "strength": 75, 
                    "description": "Summer driving season anticipation"},
                5: {"direction": "BULLISH", "strength": 80, 
                    "description": "Summer driving season starts"},
                6: {"direction": "BULLISH", "strength": 70, 
                    "description": "Peak driving season"},
                7: {"direction": "BULLISH", "strength": 65, 
                    "description": "Summer travel"},
                8: {"direction": "BEARISH", "strength": 60, 
                    "description": "Driving season ends"},
                9: {"direction": "BEARISH", "strength": 65, 
                    "description": "Refinery maintenance begins"},
                10: {"direction": "NEUTRAL", "strength": 50, 
                     "description": "Shoulder season"},
                11: {"direction": "BULLISH", "strength": 70, 
                     "description": "Winter heating demand"},
                12: {"direction": "BULLISH", "strength": 75, 
                     "description": "Winter demand peaks"}
            },
            "GOLD": {
                1: {"direction": "BULLISH", "strength": 80, 
                    "description": "Chinese New Year demand"},
                2: {"direction": "BULLISH", "strength": 75, 
                    "description": "Wedding season in India"},
                8: {"direction": "BULLISH", "strength": 70, 
                    "description": "Indian festival season starts"},
                9: {"direction": "BULLISH", "strength": 85, 
                    "description": "Diwali, Dhanteras - peak Indian demand"},
                10: {"direction": "BULLISH", "strength": 80, 
                     "description": "Festival season continues"},
                11: {"direction": "BULLISH", "strength": 75, 
                     "description": "Wedding season continues"},
                12: {"direction": "BULLISH", "strength": 70, 
                     "description": "Year-end demand"}
            },
            "SILVER": {
                1: {"direction": "BULLISH", "strength": 70, 
                    "description": "Industrial restocking"},
                2: {"direction": "BULLISH", "strength": 65, 
                    "description": "Solar panel demand"},
                9: {"direction": "BULLISH", "strength": 80, 
                    "description": "Indian festival demand"},
                10: {"direction": "BULLISH", "strength": 85, 
                     "description": "Diwali silver buying"},
                11: {"direction": "BULLISH", "strength": 70, 
                     "description": "Industrial demand"}
            },
            "NATURALGAS": {
                1: {"direction": "BULLISH", "strength": 90, 
                    "description": "Peak winter heating demand"},
                2: {"direction": "BULLISH", "strength": 80, 
                    "description": "Winter demand"},
                3: {"direction": "BEARISH", "strength": 85, 
                    "description": "Winter ends, injection season"},
                4: {"direction": "BEARISH", "strength": 75, 
                    "description": "Storage builds"},
                5: {"direction": "NEUTRAL", "strength": 50, 
                    "description": "Shoulder season"},
                6: {"direction": "BULLISH", "strength": 65, 
                    "description": "Summer cooling demand starts"},
                7: {"direction": "BULLISH", "strength": 70, 
                    "description": "Peak cooling demand"},
                8: {"direction": "BULLISH", "strength": 75, 
                    "description": "Hurricane season risk premium"},
                9: {"direction": "BEARISH", "strength": 80, 
                    "description": "Cooling demand ends"},
                10: {"direction": "BEARISH", "strength": 75, 
                     "description": "Storage builds continue"},
                11: {"direction": "BULLISH", "strength": 70, 
                     "description": "Winter anticipation"},
                12: {"direction": "BULLISH", "strength": 85, 
                     "description": "Winter heating demand"}
            },
            "COPPER": {
                1: {"direction": "BULLISH", "strength": 70, 
                    "description": "Chinese pre-holiday restocking"},
                2: {"direction": "NEUTRAL", "strength": 50, 
                    "description": "Chinese New Year holiday"},
                3: {"direction": "BULLISH", "strength": 75, 
                    "description": "Post-holiday restocking"},
                4: {"direction": "BULLISH", "strength": 70, 
                    "description": "Construction season starts"},
                9: {"direction": "BULLISH", "strength": 65, 
                    "description": "Autumn construction"},
                10: {"direction": "BULLISH", "strength": 70, 
                     "description": "Infrastructure projects"}
            }
        }
    
    def _get_inventory_schedule(self) -> Dict:
        """Get inventory report schedule"""
        return {
            "CRUDEOIL": {
                "report_day": 2,  # Wednesday
                "report_time": "20:30",  # IST
                "source": "EIA",
                "volatility_impact": "HIGH"
            },
            "NATURALGAS": {
                "report_day": 3,  # Thursday
                "report_time": "20:30",  # IST
                "source": "EIA",
                "volatility_impact": "HIGH"
            }
        }
    
    def _get_inventory_report_day(self, symbol: str) -> Optional[int]:
        """Get inventory report day for commodity"""
        schedule = self.inventory_schedule.get(symbol)
        return schedule.get("report_day") if schedule else None
    
    def _is_time_in_range(self, current_time: datetime, 
                         start_str: str, end_str: str) -> bool:
        """Check if current time is within range"""
        start = time(*map(int, start_str.split(":")))
        end = time(*map(int, end_str.split(":")))
        current = current_time.time()
        return start <= current <= end
    
    def _calculate_commodity_position(self, commodity_data: CommodityData,
                                    risk_percent: float) -> Dict:
        """Calculate position size for commodity"""
        risk_amount = self.config["capital"] * risk_percent
        margin_per_lot = self._get_margin_requirement(commodity_data.symbol)
        
        max_lots = int(risk_amount / (margin_per_lot * 0.1))  # 10% of margin as risk
        suggested_lots = max(1, int(max_lots * 0.5))
        
        return {
            "risk_amount": risk_amount,
            "margin_per_lot": margin_per_lot,
            "max_lots": max_lots,
            "suggested_lots": suggested_lots,
            "notional_value": suggested_lots * commodity_data.current_price * commodity_data.lot_size
        }
    
    def _get_margin_requirement(self, symbol: str) -> float:
        """Get margin requirement for commodity"""
        margins = {
            "CRUDEOIL": 75000,    # Approx margin
            "GOLD": 120000,
            "SILVER": 80000,
            "NATURALGAS": 50000,
            "COPPER": 90000,
            "ZINC": 60000,
            "LEAD": 55000
        }
        return margins.get(symbol, 50000)
    
    def _get_current_trend(self, commodity_data: CommodityData) -> str:
        """Get current price trend"""
        # Simplified - in real implementation, use technical analysis
        if commodity_data.current_price > commodity_data.open_price:
            return "UP"
        elif commodity_data.current_price < commodity_data.open_price:
            return "DOWN"
        else:
            return "SIDEWAYS"
    
    def _get_dollar_correlation(self, symbol: str) -> float:
        """Get historical dollar correlation for commodity"""
        correlations = {
            "GOLD": -0.85,
            "SILVER": -0.75,
            "CRUDEOIL": -0.60,
            "COPPER": -0.55,
            "NATURALGAS": -0.40
        }
        return correlations.get(symbol, -0.50)

# Commodity specific trading hours
class CommodityTradingHours:
    """MCX trading hours and active sessions"""
    
    MCX_SESSIONS = {
        "normal": {
            "day": {"open": time(9, 0), "close": time(23, 30)},
            "active_periods": [
                {"start": time(10, 0), "end": time(11, 30)},   # Morning session
                {"start": time(14, 0), "end": time(15, 30)},   # Afternoon session
                {"start": time(20, 0), "end": time(21, 30)}    # Evening session
            ]
        },
        "special": {
            "GOLD": {"evening_volume_peak": time(20, 30)},
            "CRUDEOIL": {"eia_impact": time(20, 30)},
            "SILVER": {"liquidity_hours": [time(10, 30), time(20, 30)]}
        }
    }
    
    @classmethod
    def is_active_session(cls, current_time: datetime, symbol: str = None) -> bool:
        """Check if current time is in active trading session"""
        current = current_time.time()
        
        for period in cls.MCX_SESSIONS["normal"]["active_periods"]:
            if period["start"] <= current <= period["end"]:
                return True
        
        # Check symbol specific active times
        if symbol and symbol in cls.MCX_SESSIONS["special"]:
            special_times = cls.MCX_SESSIONS["special"][symbol]
            if "liquidity_hours" in special_times:
                for hour in special_times["liquidity_hours"]:
                    if abs((current.hour * 60 + current.minute) - 
                          (hour.hour * 60 + hour.minute)) <= 30:
                        return True
        
        return False

# Integration with your system
class CommodityStrategyIntegrator:
    """
    Integrates commodity strategies with your trading system
    """
    
    def __init__(self):
        self.strategy_engine = CommodityFNOStrategies()
        self.trading_hours = CommodityTradingHours()
        
    def process_commodity_signal(self, commodity_data: CommodityData,
                               market_context: Dict) -> Optional[Dict]:
        """
        Process commodity data and generate trade signal
        """
        # Check if in active trading session
        if not self.trading_hours.is_active_session(datetime.now(), commodity_data.symbol):
            return None
        
        # Get strategies
        strategies = self.strategy_engine.analyze_commodity(commodity_data, market_context)
        
        if not strategies:
            return None
        
        # Select best strategy
        best_strategy = strategies[0]
        
        # Convert to execution format
        execution_payload = self._strategy_to_payload(best_strategy, commodity_data)
        
        return execution_payload
    
    def _strategy_to_payload(self, strategy: Dict, 
                            commodity_data: CommodityData) -> Dict:
        """Convert commodity strategy to execution payload"""
        
        payload = {
            "allow_trade": True,
            "instrument": "COMMODITY",
            "commodity_type": commodity_data.symbol,
            "strategy_type": strategy["type"],
            "strategy_name": strategy["name"],
            "action": strategy["action"],
            "confidence": strategy.get("confidence", 50),
            "reasoning": strategy.get("reasoning", []),
            "position_size": strategy.get("position_size", {}),
            "risk_parameters": {
                "stop_loss": strategy.get("stop_loss"),
                "target": strategy.get("target"),
                "holding_period": strategy.get("holding_period", "")
            },
            "entry_conditions": {
                "time_window": strategy.get("entry_time", ""),
                "expiry": commodity_data.expiry_date.strftime("%Y-%m-%d")
            },
            "commodity_specific": {
                "lot_size": commodity_data.lot_size,
                "tick_size": commodity_data.tick_size,
                "margin_required": self.strategy_engine._get_margin_requirement(commodity_data.symbol)
            }
        }
        
        # Add strike information if available
        if "strikes" in strategy:
            payload["strikes"] = strategy["strikes"]
        
        return payload

# Example usage
if __name__ == "__main__":
    print("🛢️ Commodity FNO Strategies")
    print("=" * 60)
    
    # Create strategy engine
    strategy_engine = CommodityFNOStrategies({
        "capital": 500000,
        "risk_per_trade": 1.5,
        "preferred_commodities": ["CRUDEOIL", "GOLD"]
    })
    
    # Simulate Crude Oil data (Wednesday - inventory day)
    crude_data = CommodityData(
        symbol="CRUDEOIL",
        current_price=6200,
        open_price=6150,
        high_price=6250,
        low_price=6100,
        volume=50000,
        open_interest=150000,
        expiry_date=datetime.now() + timedelta(days=15),
        lot_size=100,
        tick_size=1.0
    )
    
    # Market context
    market_context = {
        "time": datetime.now().replace(hour=20, minute=15),  # 8:15 PM
        "gold_price": 62000,
        "silver_price": 75000,
        "dollar_index": 105.5,
        "dollar_ma_50": 104.0,
        "inventory_expected": -2.5,  # Expected draw of 2.5M barrels
        "inventory_previous": -1.8,
        "gasoline_price": 85.50,
        "heating_oil_price": 82.30
    }
    
    # Analyze commodity
    strategies = strategy_engine.analyze_commodity(crude_data, market_context)
    
    print(f"\n📊 Found {len(strategies)} commodity strategies:")
    print("=" * 60)
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n{i}. {strategy['name']}")
        print(f"   Type: {strategy['type']}")
        print(f"   Action: {strategy['action']}")
        print(f"   Confidence: {strategy['confidence']:.1f}%")
        print(f"   Reasoning: {strategy['reasoning'][0]}")
    
    # Integrate with system
    if strategies:
        integrator = CommodityStrategyIntegrator()
        execution_payload = integrator.process_commodity_signal(crude_data, market_context)
        
        print(f"\n🎯 Execution Payload for Commodity:")
        print("=" * 60)
        for key, value in execution_payload.items():
            if key not in ['reasoning', 'position_size', 'commodity_specific']:
                print(f"{key}: {value}")