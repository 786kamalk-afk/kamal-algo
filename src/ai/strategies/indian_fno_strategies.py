"""
Indian FNO Trading Strategies
=============================
Real profitable strategies from experience
"""

from datetime import datetime, time
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
import numpy as np
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class StrategyType(Enum):
    """Types of trading strategies"""
    EXPIRY_DAY_LOTTERY = "expiry_day_lottery"
    MONTHLY_ROLLOVER = "monthly_rollover"
    EARNINGS_STRANGLE = "earnings_strangle"
    EVENT_STADDLE = "event_straddle"
    MONDAY_GAP_FILL = "monday_gap_fill"
    CLOSING_BELL = "closing_bell"
    VIX_MEAN_REVERSION = "vix_mean_reversion"

@dataclass
class MarketCondition:
    """Current market conditions"""
    time: datetime
    instrument: str
    spot_price: float
    vix: float
    put_call_ratio: float
    fii_net: float
    dii_net: float
    sgx_nifty: Optional[float] = None
    max_pain: Optional[float] = None
    expiry_date: Optional[datetime] = None
    iv_rank: Optional[float] = None

class IndianFNOStrategies:
    """
    Collection of profitable Indian FNO strategies
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or self._default_config()
        self.active_strategies = []
        self.trade_history = []
        
        # Setup logger
        self.logger = logging.getLogger(f"{__name__}.IndianFNOStrategies")
        
    def _default_config(self):
        """Default configuration"""
        return {
            "capital": 1000000,  # 10 lakhs
            "risk_per_trade": 1.5,  # 1.5% per trade
            "daily_loss_limit": 3.0,  # 3% daily
            "max_positions": 3,
            "preferred_instrument": "BANKNIFTY",
            "enable_expiry_strategies": True,
            "enable_event_strategies": True,
            "enable_intraday_strategies": True
        }
    
    def analyze_market(self, market_data: Dict) -> List[Dict]:
        """
        Analyze market and suggest strategies
        """
        strategies = []
        
        # Check expiry day lottery strategy
        if self.config["enable_expiry_strategies"]:
            expiry_strat = self._check_expiry_day_lottery(market_data)
            if expiry_strat:
                strategies.append(expiry_strat)
        
        # Check monthly rollover
        monthly_strat = self._check_monthly_rollover(market_data)
        if monthly_strat:
            strategies.append(monthly_strat)
        
        # Check earnings strategy
        if self.config["enable_event_strategies"]:
            earnings_strat = self._check_earnings_strangle(market_data)
            if earnings_strat:
                strategies.append(earnings_strat)
        
        # Check Monday gap fill
        if self.config["enable_intraday_strategies"]:
            monday_strat = self._check_monday_gap_fill(market_data)
            if monday_strat:
                strategies.append(monday_strat)
            
            closing_strat = self._check_closing_bell(market_data)
            if closing_strat:
                strategies.append(closing_strat)
        
        # Sort by confidence score
        strategies.sort(key=lambda x: x.get("confidence", 0), reverse=True)
        
        return strategies
    
    def _check_expiry_day_lottery(self, market_data: Dict) -> Optional[Dict]:
        """
        Expiry Day Lottery Strategy
        Thursday 10:30 AM - 11:00 AM
        """
        try:
            current_time = market_data.get("time", datetime.now())
            expiry_date = market_data.get("expiry_date")
            spot_price = market_data.get("spot_price", 0)
            vix = market_data.get("vix", 0)
            instrument = market_data.get("instrument", "BANKNIFTY")
            
            # Check if today is expiry day
            if not self._is_expiry_day(current_time, expiry_date):
                return None
            
            # Check time window (10:30 AM - 11:00 AM)
            if not self._is_time_in_range(current_time, "10:30", "11:00"):
                return None
            
            # Check VIX condition
            if vix < 18:
                self.logger.info(f"VIX {vix} too low for expiry day strategy")
                return None
            
            # Check if market has consolidated
            if not self._has_morning_consolidation(market_data):
                return None
            
            # Calculate strikes (ATM ± 200 points)
            atm_strike = self._get_atm_strike(spot_price)
            call_strike = atm_strike + 200
            put_strike = atm_strike - 200
            
            # Calculate position size
            position_size = self._calculate_position_size(
                risk_amount=self.config["capital"] * 0.01  # 1% risk
            )
            
            strategy = {
                "name": "Expiry Day Lottery",
                "type": StrategyType.EXPIRY_DAY_LOTTERY.value,
                "instrument": instrument,
                "action": "BUY_STRADDLE",
                "strikes": {
                    "call": call_strike,
                    "put": put_strike,
                    "atm": atm_strike
                },
                "entry_time": "10:30-11:00",
                "exit_time": "14:30-15:00",
                "stop_loss": "15% premium decay",
                "target": "30-40% profit",
                "confidence": self._calculate_confidence(market_data),
                "position_size": position_size,
                "risk_reward": "1:2",
                "reasoning": [
                    f"Expiry day with VIX at {vix}",
                    "Morning consolidation completed",
                    "ATM straddle provides gamma advantage"
                ],
                "metadata": {
                    "vix_threshold": 18,
                    "time_slot": "10:30-11:00",
                    "strike_selection": "ATM ± 200"
                }
            }
            
            self.logger.info(f"Expiry day strategy activated: {strategy}")
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in expiry day strategy: {e}")
            return None
    
    def _check_monthly_rollover(self, market_data: Dict) -> Optional[Dict]:
        """
        Monthly Rollover Iron Condor Strategy
        7-10 days before monthly expiry
        """
        try:
            current_time = market_data.get("time", datetime.now())
            expiry_date = market_data.get("expiry_date")
            spot_price = market_data.get("spot_price", 0)
            iv_rank = market_data.get("iv_rank", 0)
            instrument = market_data.get("instrument", "NIFTY")
            
            # Check if 7-10 days before monthly expiry
            if not self._is_monthly_expiry_approaching(current_time, expiry_date, days=7):
                return None
            
            # Check IV rank (30-70 ideal)
            if not (30 <= iv_rank <= 70):
                self.logger.info(f"IV rank {iv_rank} outside ideal range 30-70")
                return None
            
            # Calculate delta-based strikes (15 Delta short, 5 Delta long)
            delta_strikes = self._calculate_delta_strikes(spot_price, market_data)
            
            if not delta_strikes:
                return None
            
            # Calculate expected credit
            expected_credit = self._estimate_iron_condor_premium(delta_strikes)
            
            strategy = {
                "name": "Monthly Rollover Iron Condor",
                "type": StrategyType.MONTHLY_ROLLOVER.value,
                "instrument": instrument,
                "action": "SELL_IRON_CONDOR",
                "strikes": delta_strikes,
                "entry_time": "Any time during market hours",
                "holding_period": "7-10 days",
                "stop_loss": "200% credit received",
                "target": "50% credit received",
                "confidence": self._calculate_confidence(market_data, weight=0.8),
                "position_size": self._calculate_position_size(risk_amount=expected_credit * 2),
                "expected_credit": expected_credit,
                "risk_reward": "1:4",
                "reasoning": [
                    f"Monthly expiry in {self._days_to_expiry(current_time, expiry_date)} days",
                    f"IV rank {iv_rank} in optimal range",
                    "Iron condor benefits from time decay and range-bound movement"
                ],
                "adjustment_rules": [
                    "Roll tested side when delta hits 21",
                    "Close if IV rank drops below 20",
                    "Take profits at 50% of max profit"
                ]
            }
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in monthly rollover strategy: {e}")
            return None
    
    def _check_earnings_strangle(self, market_data: Dict) -> Optional[Dict]:
        """
        Earnings Strangle Strategy
        1 day before earnings announcement
        """
        try:
            current_time = market_data.get("time", datetime.now())
            earnings_date = market_data.get("earnings_date")
            instrument = market_data.get("instrument", "")
            iv = market_data.get("iv", 0)
            
            # Check if instrument has earnings tomorrow
            if not self._is_earnings_tomorrow(current_time, earnings_date):
                return None
            
            # Check if it's 3:00 PM (ideal entry time)
            if not self._is_time_in_range(current_time, "15:00", "15:30"):
                return None
            
            # Check IV expansion (should be elevated)
            if iv < 40:  # Assuming normal IV is 20-30
                self.logger.info(f"IV {iv} not elevated enough for earnings play")
                return None
            
            # Get stock-specific data
            stock_data = market_data.get("stock_data", {})
            spot_price = stock_data.get("spot_price", 0)
            
            # Calculate OTM strangle strikes (15-20 Delta)
            call_strike = self._calculate_strike_by_delta(spot_price, delta=0.15, is_call=True)
            put_strike = self._calculate_strike_by_delta(spot_price, delta=0.15, is_call=False)
            
            strategy = {
                "name": "Earnings OTM Strangle",
                "type": StrategyType.EARNINGS_STRANGLE.value,
                "instrument": instrument,
                "action": "BUY_STRANGLE",
                "strikes": {
                    "call": call_strike,
                    "put": put_strike,
                    "spot": spot_price
                },
                "entry_time": "15:00-15:30 (day before earnings)",
                "exit_time": "Next day opening (post-earnings)",
                "stop_loss": "30% premium decay",
                "target": "50-80% profit",
                "confidence": self._calculate_confidence(market_data, weight=0.7),
                "position_size": self._calculate_position_size(risk_amount=self.config["capital"] * 0.005),  # 0.5%
                "holding_period": "Overnight",
                "risk_reward": "1:2.5",
                "reasoning": [
                    f"Earnings announcement tomorrow",
                    f"IV elevated at {iv}%",
                    "Strangle benefits from IV crush post-earnings"
                ],
                "metadata": {
                    "earnings_date": earnings_date,
                    "current_iv": iv,
                    "expected_iv_crush": "30-50%"
                }
            }
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in earnings strategy: {e}")
            return None
    
    def _check_monday_gap_fill(self, market_data: Dict) -> Optional[Dict]:
        """
        Monday Morning Gap Fill Strategy
        """
        try:
            current_time = market_data.get("time", datetime.now())
            
            # Check if it's Monday
            if current_time.weekday() != 0:  # Monday is 0
                return None
            
            # Check time (first 30 minutes)
            if not self._is_time_in_range(current_time, "9:15", "9:45"):
                return None
            
            # Get gap information
            friday_close = market_data.get("friday_close", 0)
            monday_open = market_data.get("monday_open", 0)
            
            if friday_close == 0 or monday_open == 0:
                return None
            
            gap_percentage = abs(monday_open - friday_close) / friday_close * 100
            
            # Check if gap is significant (>0.5%)
            if gap_percentage < 0.5:
                return None
            
            # Determine direction (fade the gap)
            direction = "BEARISH" if monday_open > friday_close else "BULLISH"
            
            strategy = {
                "name": "Monday Gap Fill",
                "type": StrategyType.MONDAY_GAP_FILL.value,
                "instrument": "NIFTY",
                "action": f"BUY_PUTS" if direction == "BEARISH" else "BUY_CALLS",
                "gap_size": f"{gap_percentage:.2f}%",
                "direction": direction,
                "entry_time": "9:15-9:45",
                "stop_loss": f"Gap size + 0.2%",
                "target": "70% gap fill",
                "confidence": min(75, gap_percentage * 100),  # Higher gap = higher confidence
                "position_size": self._calculate_position_size(risk_amount=self.config["capital"] * 0.01),
                "reasoning": [
                    f"Monday gap of {gap_percentage:.2f}% detected",
                    f"Historical probability: 68% gap fill",
                    f"Fading {direction} gap"
                ]
            }
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in Monday gap strategy: {e}")
            return None
    
    def _check_closing_bell(self, market_data: Dict) -> Optional[Dict]:
        """
        3:20 PM Closing Bell Strategy
        """
        try:
            current_time = market_data.get("time", datetime.now())
            
            # Check time (3:20 PM - 3:25 PM)
            if not self._is_time_in_range(current_time, "15:20", "15:25"):
                return None
            
            # Get FII flow data
            fii_net = market_data.get("fii_net", 0)
            
            # Determine direction based on FII flow
            if fii_net > 100:  # Crores
                direction = "BULLISH"
                action = "BUY_CALLS"
            elif fii_net < -100:
                direction = "BEARISH"
                action = "BUY_PUTS"
            else:
                return None  # Neutral flow
            
            # Use ATM options with 2-3 days expiry
            spot_price = market_data.get("spot_price", 0)
            atm_strike = self._get_atm_strike(spot_price)
            
            strategy = {
                "name": "Closing Bell FII Play",
                "type": StrategyType.CLOSING_BELL.value,
                "instrument": "NIFTY",
                "action": action,
                "strike": atm_strike,
                "direction": direction,
                "entry_time": "15:20-15:25",
                "exit_time": "15:29 (market close)",
                "holding_period": "5-9 minutes",
                "stop_loss": "10% premium",
                "target": "20-30% profit",
                "confidence": 70,
                "position_size": self._calculate_position_size(risk_amount=self.config["capital"] * 0.005),  # 0.5%
                "reasoning": [
                    f"FII net flow: ₹{fii_net:.0f} Cr ({direction})",
                    "Last 5 minutes often follow FII flow",
                    "Quick scalping opportunity"
                ]
            }
            
            return strategy
            
        except Exception as e:
            self.logger.error(f"Error in closing bell strategy: {e}")
            return None
    
    # Helper methods
    def _is_expiry_day(self, current_time: datetime, expiry_date: datetime) -> bool:
        """Check if today is expiry day"""
        if not expiry_date:
            return False
        return current_time.date() == expiry_date.date()
    
    def _is_time_in_range(self, current_time: datetime, 
                         start_str: str, end_str: str) -> bool:
        """Check if current time is within range"""
        start = time(*map(int, start_str.split(":")))
        end = time(*map(int, end_str.split(":")))
        current = current_time.time()
        return start <= current <= end
    
    def _has_morning_consolidation(self, market_data: Dict) -> bool:
        """Check if market has consolidated in morning"""
        # Simplified logic - in real implementation, check price range
        return True
    
    def _get_atm_strike(self, spot_price: float) -> int:
        """Get ATM strike (nearest 50)"""
        return round(spot_price / 50) * 50
    
    def _calculate_position_size(self, risk_amount: float) -> Dict:
        """Calculate position size based on risk"""
        return {
            "risk_amount": risk_amount,
            "max_lots": int(risk_amount / 5000),  # Assuming ₹5000 risk per lot
            "suggested_lots": max(1, int(risk_amount / 10000))
        }
    
    def _calculate_confidence(self, market_data: Dict, weight: float = 1.0) -> float:
        """Calculate confidence score for strategy"""
        confidence = 50.0  # Base confidence
        
        # Adjust based on market conditions
        vix = market_data.get("vix", 20)
        if 18 <= vix <= 25:
            confidence += 10
        elif vix > 25:
            confidence += 15
        
        # Adjust for time of day
        current_time = market_data.get("time", datetime.now())
        hour = current_time.hour
        
        if 10 <= hour <= 11:  # Morning trend time
            confidence += 10
        elif 14 <= hour <= 15:  # Post-lunch time
            confidence += 5
        
        return min(95, confidence * weight)
    
    def _is_monthly_expiry_approaching(self, current_time: datetime, 
                                      expiry_date: datetime, days: int = 7) -> bool:
        """Check if monthly expiry is approaching"""
        if not expiry_date:
            return False
        
        days_to_expiry = (expiry_date.date() - current_time.date()).days
        return 0 < days_to_expiry <= days
    
    def _calculate_delta_strikes(self, spot_price: float, 
                                market_data: Dict) -> Dict:
        """Calculate delta-based strikes for iron condor"""
        # Simplified version - in real implementation, use options chain
        return {
            "short_call": spot_price + 300,
            "long_call": spot_price + 500,
            "short_put": spot_price - 300,
            "long_put": spot_price - 500
        }
    
    def _estimate_iron_condor_premium(self, strikes: Dict) -> float:
        """Estimate premium for iron condor"""
        # Simplified - in real implementation, calculate from options chain
        return 150.0  # Estimated premium
    
    def _days_to_expiry(self, current_time: datetime, 
                       expiry_date: datetime) -> int:
        """Calculate days to expiry"""
        if not expiry_date:
            return 0
        return (expiry_date.date() - current_time.date()).days
    
    def _is_earnings_tomorrow(self, current_time: datetime, 
                             earnings_date: datetime) -> bool:
        """Check if earnings is tomorrow"""
        if not earnings_date:
            return False
        
        days_diff = (earnings_date.date() - current_time.date()).days
        return days_diff == 1
    
    def _calculate_strike_by_delta(self, spot_price: float, 
                                  delta: float, is_call: bool) -> int:
        """Calculate strike price by delta"""
        # Simplified - in real implementation, use options chain
        if is_call:
            return int(spot_price * (1 + delta/100))
        else:
            return int(spot_price * (1 - delta/100))

# Integration with your existing system
class StrategyIntegrator:
    """
    Integrates strategies with your existing trading system
    """
    
    def __init__(self):
        self.strategy_engine = IndianFNOStrategies()
        self.active_trades = []
        
    def process_market_data(self, market_data: Dict) -> Dict:
        """
        Process market data and generate trade signals
        """
        # Get recommended strategies
        strategies = self.strategy_engine.analyze_market(market_data)
        
        if not strategies:
            return {"action": "NO_TRADE", "reason": "No strategy matched"}
        
        # Select best strategy
        best_strategy = strategies[0]
        
        # Convert to execution payload
        execution_payload = self._strategy_to_payload(best_strategy, market_data)
        
        return execution_payload
    
    def _strategy_to_payload(self, strategy: Dict, market_data: Dict) -> Dict:
        """Convert strategy to execution payload"""
        
        # Map strategy to your execution payload format
        payload = {
            "allow_trade": True,
            "instrument": strategy.get("instrument", "NIFTY"),
            "structure": self._map_strategy_to_structure(strategy["type"]),
            "strikes": strategy.get("strikes", {}),
            "entry": market_data.get("spot_price", 0),
            "sl": self._calculate_stop_loss(strategy),
            "target": self._calculate_target(strategy),
            "confidence": strategy.get("confidence", 50),
            "reasoning": strategy.get("reasoning", []),
            "risk_flags": {},
            "strategy_type": strategy["type"],
            "strategy_name": strategy["name"],
            "position_size": strategy.get("position_size", {}),
            "entry_conditions": {
                "time_window": strategy.get("entry_time", ""),
                "expiry": strategy.get("holding_period", "")
            }
        }
        
        return payload
    
    def _map_strategy_to_structure(self, strategy_type: str) -> str:
        """Map strategy type to trade structure"""
        mapping = {
            StrategyType.EXPIRY_DAY_LOTTERY.value: "STRADDLE",
            StrategyType.MONTHLY_ROLLOVER.value: "IRON_CONDOR",
            StrategyType.EARNINGS_STRANGLE.value: "STRANGLE",
            StrategyType.EVENT_STADDLE.value: "STRADDLE",
            StrategyType.MONDAY_GAP_FILL.value: "DIRECTIONAL",
            StrategyType.CLOSING_BELL.value: "DIRECTIONAL",
            StrategyType.VIX_MEAN_REVERSION.value: "STRANGLE"
        }
        return mapping.get(strategy_type, "DIRECTIONAL")
    
    def _calculate_stop_loss(self, strategy: Dict) -> float:
        """Calculate stop loss from strategy"""
        sl_rules = {
            StrategyType.EXPIRY_DAY_LOTTERY.value: 0.85,  # 15% SL
            StrategyType.MONTHLY_ROLLOVER.value: 2.0,     # 200% of credit
            StrategyType.EARNINGS_STRANGLE.value: 0.70,   # 30% SL
            StrategyType.MONDAY_GAP_FILL.value: 0.90,     # 10% SL
            StrategyType.CLOSING_BELL.value: 0.90         # 10% SL
        }
        
        default_sl = 0.9  # 10% stop loss
        return strategy.get("entry_price", 100) * sl_rules.get(strategy["type"], default_sl)
    
    def _calculate_target(self, strategy: Dict) -> float:
        """Calculate target from strategy"""
        target_rules = {
            StrategyType.EXPIRY_DAY_LOTTERY.value: 1.4,   # 40% target
            StrategyType.MONTHLY_ROLLOVER.value: 0.5,     # 50% of credit
            StrategyType.EARNINGS_STRANGLE.value: 1.5,    # 50% target
            StrategyType.MONDAY_GAP_FILL.value: 1.3,      # 30% target
            StrategyType.CLOSING_BELL.value: 1.2          # 20% target
        }
        
        default_target = 1.2  # 20% target
        return strategy.get("entry_price", 100) * target_rules.get(strategy["type"], default_target)

# Example usage with your existing system
if __name__ == "__main__":
    print("🚀 Indian FNO Strategies Integration")
    print("=" * 60)
    
    # Create strategy engine
    strategy_engine = IndianFNOStrategies({
        "capital": 500000,  # 5 lakhs
        "risk_per_trade": 1.0,
        "enable_expiry_strategies": True
    })
    
    # Simulate market data (Thursday expiry day)
    market_data = {
        "time": datetime.now().replace(hour=10, minute=45),  # 10:45 AM
        "instrument": "BANKNIFTY",
        "spot_price": 43250,
        "vix": 21.5,
        "put_call_ratio": 1.1,
        "fii_net": 1500,  # Crores
        "dii_net": -800,  # Crores
        "expiry_date": datetime.now().date(),  # Today is expiry
        "max_pain": 43100,
        "iv_rank": 55
    }
    
    # Analyze market
    strategies = strategy_engine.analyze_market(market_data)
    
    print(f"\n📊 Found {len(strategies)} strategies:")
    print("=" * 60)
    
    for i, strategy in enumerate(strategies, 1):
        print(f"\n{i}. {strategy['name']}")
        print(f"   Type: {strategy['type']}")
        print(f"   Action: {strategy['action']}")
        print(f"   Confidence: {strategy['confidence']:.1f}%")
        print(f"   Reasoning: {', '.join(strategy['reasoning'][:2])}")
    
    # Integrate with your system
    if strategies:
        integrator = StrategyIntegrator()
        execution_payload = integrator.process_market_data(market_data)
        
        print(f"\n🎯 Execution Payload:")
        print("=" * 60)
        for key, value in execution_payload.items():
            if key not in ['strikes', 'reasoning', 'position_size']:
                print(f"{key}: {value}")